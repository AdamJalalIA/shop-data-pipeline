# on importe ce dont on a besoin
import os
import json
# KafkaConsumer sert à lire les messages de Kafka (comme lire une boîte aux lettres)
from kafka import KafkaConsumer
# psycopg2 sert à se connecter à PostgreSQL (la base de données)
import psycopg2
import time

# configuration de Kafka (où il se trouve)
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
# le nom du topic qu'on écoute (la boîte aux lettres qu'on surveille)
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "shop-tickets")

# configuration de PostgreSQL (la base de données)
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_DB = os.getenv("POSTGRES_DB", "shopdb")
POSTGRES_USER = os.getenv("POSTGRES_USER", "shopuser")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "shoppass")


def get_db():
    """
    fonction pour se connecter à PostgreSQL
    elle retourne une connexion qu'on peut utiliser pour faire des requêtes SQL
    """
    return psycopg2.connect(
        host=POSTGRES_HOST,      # adresse de la base de données
        database=POSTGRES_DB,    # nom de la base
        user=POSTGRES_USER,       # nom d'utilisateur
        password=POSTGRES_PASSWORD  # mot de passe
    )


def init_db():
    """
    fonction pour créer les tables dans PostgreSQL si elles n'existent pas
    on appelle ça une seule fois au démarrage
    """
    # on se connecte à la base
    conn = get_db()
    # autocommit = True signifie qu'on valide automatiquement chaque requête
    conn.autocommit = True
    # cursor = objet qui permet d'exécuter des requêtes SQL
    cur = conn.cursor()
    
    # on crée la table tickets si elle n'existe pas
    # SERIAL PRIMARY KEY = id qui s'incrémente automatiquement
    # VARCHAR = texte de longueur variable
    # DECIMAL = nombre décimal
    # TIMESTAMP = date et heure
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id SERIAL PRIMARY KEY,
            magasin VARCHAR(100), 
            caisse VARCHAR(100), 
            vendeur VARCHAR(100),
            prix_final DECIMAL(10,2), 
            timestamp TIMESTAMP
        )
    """)
    
    # on crée la table ticket_items (les articles d'un ticket)
    # REFERENCES tickets(id) = lien vers la table tickets (clé étrangère)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ticket_items (
            id SERIAL PRIMARY KEY, 
            ticket_id INTEGER REFERENCES tickets(id),
            product_name VARCHAR(200), 
            quantity INTEGER, 
            price DECIMAL(10,2)
        )
    """)
    
    # on crée la table stock
    # DEFAULT 100 = valeur par défaut = 100
    # UNIQUE = on ne peut pas avoir deux fois le même produit dans le même magasin
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id SERIAL PRIMARY KEY, 
            product_name VARCHAR(200), 
            magasin VARCHAR(100),
            quantity_initial INTEGER DEFAULT 100,  # stock initial = 100
            quantity_current INTEGER DEFAULT 100,  # stock actuel = 100
            UNIQUE(product_name, magasin)
        )
    """)
    
    # on crée la table alerts (pour les alertes de stock faible)
    # BOOLEAN = vrai ou faux
    # DEFAULT CURRENT_TIMESTAMP = date/heure actuelle par défaut
    cur.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id SERIAL PRIMARY KEY, 
            product_name VARCHAR(200), 
            magasin VARCHAR(100),
            stock_percentage DECIMAL(5,2), 
            quantity_remaining INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
            resolved BOOLEAN DEFAULT FALSE
        )
    """)
    
    # on ferme le cursor et la connexion
    cur.close()
    conn.close()


def save_ticket(ticket):
    """
    fonction pour sauvegarder un ticket dans PostgreSQL
    ticket = dictionnaire avec les infos du ticket
    """
    # on se connecte à la base
    conn = get_db()
    cur = conn.cursor()
    
    # 1. on insère le ticket dans la table tickets
    # RETURNING id = on récupère l'id du ticket qu'on vient de créer
    # %s = placeholder pour les valeurs (pour éviter les injections SQL)
    cur.execute("""
        INSERT INTO tickets (magasin, caisse, vendeur, prix_final, timestamp)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
    """, (ticket['magasin'], ticket['caisse'], ticket['vendeur'], 
          ticket['prix_final'], ticket['timestamp']))
    # on récupère l'id du ticket créé
    ticket_id = cur.fetchone()[0]
    
    # 2. pour chaque article du ticket
    for item in ticket['items']:
        # on insère l'article dans la table ticket_items
        cur.execute("""
            INSERT INTO ticket_items (ticket_id, product_name, quantity, price)
            VALUES (%s, %s, %s, %s)
        """, (ticket_id, item['product_name'], item['quantity'], item['price']))
        
        # on met à jour le stock
        # ON CONFLICT = si le produit existe déjà dans ce magasin
        # DO UPDATE = on met à jour au lieu d'insérer
        # on enlève la quantité vendue du stock actuel
        cur.execute("""
            INSERT INTO stock (product_name, magasin, quantity_initial, quantity_current)
            VALUES (%s, %s, 100, 100)
            ON CONFLICT (product_name, magasin)
            DO UPDATE SET quantity_current = stock.quantity_current - %s
        """, (item['product_name'], ticket['magasin'], item['quantity']))
    
    # on sauvegarde tout (commit = valider les changements)
    conn.commit()
    cur.close()
    conn.close()


# programme principal
# on attend 5 secondes que la base de données soit prête
time.sleep(5)
# on crée les tables si elles n'existent pas
init_db()

# on crée un "consommateur" Kafka (celui qui lit les messages)
# KAFKA_TOPIC = le topic qu'on écoute
# bootstrap_servers = l'adresse de Kafka
# value_deserializer = fonction qui convertit les bytes en JSON puis en dictionnaire Python
consumer = KafkaConsumer(
    KAFKA_TOPIC,
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_deserializer=lambda m: json.loads(m.decode('utf-8'))
)

# boucle infinie : on écoute Kafka en continu
# pour chaque message qu'on reçoit de Kafka
for message in consumer:
    # message.value = le ticket (c'est un dictionnaire Python)
    ticket = message.value
    # on sauvegarde le ticket dans PostgreSQL
    save_ticket(ticket)
