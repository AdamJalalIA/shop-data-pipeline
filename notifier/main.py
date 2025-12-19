from kafka import KafkaConsumer, KafkaProducer
import psycopg2
import json
import os
import time

# config kafka
kafka_server = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
topic = os.getenv("KAFKA_TOPIC", "shop-tickets")
topic_alerts = os.getenv("KAFKA_TOPIC_ALERTS", "stock-alerts")

# config postgres
db_host = os.getenv("POSTGRES_HOST", "localhost")
db_name = os.getenv("POSTGRES_DB", "shopdb")
db_user = os.getenv("POSTGRES_USER", "shopuser")
db_pass = os.getenv("POSTGRES_PASSWORD", "shoppass")


def get_connection():
    return psycopg2.connect(host=db_host, database=db_name, user=db_user, password=db_pass)


def check_stock(product_name, magasin, producer):
    conn = get_connection()
    cur = conn.cursor()
    
    # recuperer le stock actuel
    cur.execute("SELECT quantity_initial, quantity_current FROM stock WHERE product_name = %s AND magasin = %s", (product_name, magasin))
    row = cur.fetchone()
    
    if row is None or row[0] == 0:
        cur.close()
        conn.close()
        return
    
    # calculer le pourcentage
    percentage = (row[1] / row[0]) * 100
    
    # si moins de 10%, creer une alerte
    if percentage < 10:
        cur.execute(
            "INSERT INTO alerts (product_name, magasin, stock_percentage, quantity_remaining) VALUES (%s, %s, %s, %s)",
            (product_name, magasin, round(percentage, 2), row[1])
        )
        conn.commit()
        
        # envoyer alerte a kafka
        producer.send(topic_alerts, value={"product_name": product_name, "magasin": magasin, "percentage": round(percentage, 2)})
    
    cur.close()
    conn.close()


# attendre que tout soit pret
time.sleep(10)

# consumer pour lire les tickets
consumer = KafkaConsumer(
    topic,
    bootstrap_servers=kafka_server,
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

# producer pour envoyer les alertes
producer = KafkaProducer(
    bootstrap_servers=kafka_server,
    value_serializer=lambda x: json.dumps(x).encode('utf-8')
)

# verifier le stock pour chaque article vendu
for message in consumer:
    ticket = message.value
    print(f"Vérification stock: {ticket['magasin']}")
    for item in ticket.get('items', []):
        check_stock(item['product_name'], ticket['magasin'], producer)
