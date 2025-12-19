from fastapi import FastAPI
from pydantic import BaseModel
from kafka import KafkaProducer
from prometheus_fastapi_instrumentator import Instrumentator
import json
import os

app = FastAPI()
Instrumentator().instrument(app).expose(app)  # pour prometheus

# config kafka
kafka_server = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
topic = os.getenv("KAFKA_TOPIC", "shop-tickets")

producer = KafkaProducer(
    bootstrap_servers=kafka_server,
    value_serializer=lambda x: json.dumps(x).encode('utf-8')  # convertir en json
)

# structure d'un article
class TicketItem(BaseModel):
    product_name: str
    quantity: int
    price: float

# structure d'un ticket
class Ticket(BaseModel):
    magasin: str
    caisse: str
    vendeur: str
    items: list[TicketItem]
    prix_final: float

# recevoir un ticket et l'envoyer a kafka
@app.post("/tickets/")
def create_ticket(ticket: Ticket):
    data = {
        "magasin": ticket.magasin,
        "caisse": ticket.caisse,
        "vendeur": ticket.vendeur,
        "items": [],
        "prix_final": ticket.prix_final
    }
    for item in ticket.items:
        data["items"].append({
            "product_name": item.product_name,
            "quantity": item.quantity,
            "price": item.price
        })
    
    producer.send(topic, value=data)  # envoyer a kafka
    return {"message": "OK"}
