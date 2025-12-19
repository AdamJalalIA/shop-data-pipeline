from kafka import KafkaConsumer
import psycopg2
import json
import os
import time

# config kafka
kafka_server = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
topic = os.getenv("KAFKA_TOPIC", "shop-tickets")

# config postgres
db_host = os.getenv("POSTGRES_HOST", "localhost")
db_name = os.getenv("POSTGRES_DB", "shopdb")
db_user = os.getenv("POSTGRES_USER", "shopuser")
db_pass = os.getenv("POSTGRES_PASSWORD", "shoppass")


def get_connection():
    return psycopg2.connect(host=db_host, database=db_name, user=db_user, password=db_pass)


def create_tables():
    conn = get_connection()
    conn.autocommit = True
    cur = conn.cursor()
    
    # table pour stocker les tickets
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id SERIAL PRIMARY KEY,
            magasin VARCHAR(100),
            caisse VARCHAR(100),
            vendeur VARCHAR(100),
            prix_final DECIMAL(10,2)
        )
    """)
    
    # table pour les articles de chaque ticket
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ticket_items (
            id SERIAL PRIMARY KEY,
            ticket_id INTEGER,
            product_name VARCHAR(200),
            quantity INTEGER,
            price DECIMAL(10,2)
        )
    """)
    
    # table pour suivre le stock
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id SERIAL PRIMARY KEY,
            product_name VARCHAR(200),
            magasin VARCHAR(100),
            quantity_initial INTEGER DEFAULT 100,
            quantity_current INTEGER DEFAULT 100,
            UNIQUE(product_name, magasin)
        )
    """)
    
    # table pour les alertes de stock faible
    cur.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id SERIAL PRIMARY KEY,
            product_name VARCHAR(200),
            magasin VARCHAR(100),
            stock_percentage DECIMAL(5,2),
            quantity_remaining INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cur.close()
    conn.close()


def save_ticket(ticket):
    conn = get_connection()
    cur = conn.cursor()
    
    # inserer le ticket
    cur.execute(
        "INSERT INTO tickets (magasin, caisse, vendeur, prix_final) VALUES (%s, %s, %s, %s) RETURNING id",
        (ticket['magasin'], ticket['caisse'], ticket['vendeur'], ticket['prix_final'])
    )
    ticket_id = cur.fetchone()[0]
    
    # inserer chaque article et mettre a jour le stock
    for item in ticket['items']:
        cur.execute(
            "INSERT INTO ticket_items (ticket_id, product_name, quantity, price) VALUES (%s, %s, %s, %s)",
            (ticket_id, item['product_name'], item['quantity'], item['price'])
        )
        cur.execute(
            "INSERT INTO stock (product_name, magasin) VALUES (%s, %s) ON CONFLICT (product_name, magasin) DO UPDATE SET quantity_current = stock.quantity_current - %s",
            (item['product_name'], ticket['magasin'], item['quantity'])
        )
    
    conn.commit()
    cur.close()
    conn.close()


# attendre postgres
time.sleep(5)
create_tables()

# ecouter kafka et sauvegarder chaque ticket
consumer = KafkaConsumer(
    topic,
    bootstrap_servers=kafka_server,
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

for message in consumer:
    save_ticket(message.value)
    print(f"Ticket sauvegardé: {message.value['magasin']}, {message.value['prix_final']}€")
