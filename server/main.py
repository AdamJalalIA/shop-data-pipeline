# on importe FastAPI pour créer une API web
from fastapi import FastAPI
# BaseModel sert à définir la structure des données qu'on reçoit
from pydantic import BaseModel
from datetime import datetime  # pour avoir la date/heure
import json  # pour convertir en JSON
import os    # pour lire les variables d'environnement
# KafkaProducer sert à envoyer des messages dans Kafka
from kafka import KafkaProducer

# on crée l'application FastAPI (c'est comme créer un serveur web)
app = FastAPI()

# on récupère l'adresse de Kafka depuis les variables d'environnement
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
# on récupère le nom du topic Kafka (c'est comme le nom d'une boîte aux lettres)
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "shop-tickets")

# on crée un "producteur" Kafka (celui qui envoie des messages)
# bootstrap_servers = l'adresse de Kafka
# value_serializer = fonction qui convertit nos données en JSON puis en bytes
producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)


class TicketItem(BaseModel):
    """
    définition de ce qu'est un article dans un ticket
    BaseModel vérifie automatiquement que les données sont du bon type
    """
    product_name: str   # nom du produit (texte)
    quantity: int       # quantité (nombre entier)
    price: float        # prix (nombre décimal)


class Ticket(BaseModel):
    """
    définition de ce qu'est un ticket complet
    FastAPI utilise ça pour valider les données qu'on reçoit
    """
    magasin: str                    # nom du magasin
    caisse: str                     # nom de la caisse
    vendeur: str                    # nom du vendeur
    items: list[TicketItem]         # liste d'articles (chaque article est un TicketItem)
    prix_final: float               # prix total du ticket
    timestamp: str = None           # date/heure (optionnelle, si pas fournie on la met nous-même)


@app.post("/tickets/")
def create_ticket(ticket: Ticket):
    """
    route POST pour recevoir un ticket
    quand quelqu'un envoie un ticket à /tickets/, cette fonction est appelée
    """
    # si le timestamp n'est pas fourni, on le met nous-même
    if not ticket.timestamp:
        ticket.timestamp = datetime.now().isoformat()
    
    # on convertit le ticket en dictionnaire Python simple
    # item.dict() convertit chaque TicketItem en dictionnaire
    ticket_data = {
        "magasin": ticket.magasin,
        "caisse": ticket.caisse,
        "vendeur": ticket.vendeur,
        "items": [item.dict() for item in ticket.items],  # on convertit chaque article
        "prix_final": ticket.prix_final,
        "timestamp": ticket.timestamp
    }
    
    # on envoie le ticket dans Kafka (comme mettre une lettre dans une boîte aux lettres)
    # KAFKA_TOPIC = le nom de la boîte (topic)
    # value = les données à envoyer
    producer.send(KAFKA_TOPIC, value=ticket_data)
    
    # on retourne un message de confirmation
    return {"message": "Ticket sent to Kafka"}
