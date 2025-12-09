# on importe ce dont on a besoin
import os
import json
# KafkaConsumer = pour lire les messages de Kafka
# KafkaProducer = pour envoyer des messages dans Kafka
from kafka import KafkaConsumer, KafkaProducer
# psycopg2 = pour se connecter à PostgreSQL
import psycopg2
import time

# configuration de Kafka
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
# le topic qu'on écoute (les tickets)
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "shop-tickets")
# le topic où on envoie les alertes
KAFKA_TOPIC_ALERTS = os.getenv("KAFKA_TOPIC_ALERTS", "stock-alerts")

# configuration de PostgreSQL
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_DB = os.getenv("POSTGRES_DB", "shopdb")
POSTGRES_USER = os.getenv("POSTGRES_USER", "shopuser")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "shoppass")


def get_db():
    """
    fonction pour se connecter à PostgreSQL
    """
    return psycopg2.connect(
        host=POSTGRES_HOST,
        database=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD
    )


def check_stock(product_name, magasin, producer):
    """
    fonction qui vérifie le stock d'un produit et crée une alerte si nécessaire
    product_name = nom du produit
    magasin = nom du magasin
    producer = le producteur Kafka pour envoyer les alertes
    """
    # on se connecte à la base
    conn = get_db()
    cur = conn.cursor()
    
    # on récupère le stock initial et actuel du produit dans ce magasin
    cur.execute("""
        SELECT quantity_initial, quantity_current FROM stock
        WHERE product_name = %s AND magasin = %s
    """, (product_name, magasin))
    row = cur.fetchone()  # on récupère la première ligne (ou None si pas de résultat)
    
    # si le produit n'existe pas dans ce magasin, on arrête
    if not row:
        cur.close()
        conn.close()
        return
    
    # on récupère les valeurs (initial = stock initial, current = stock actuel)
    initial, current = row
    
    # si le stock initial est 0, on évite la division par zéro
    if initial == 0:
        cur.close()
        conn.close()
        return
    
    # on calcule le pourcentage de stock restant
    # exemple : si initial = 100 et current = 5, alors percentage = 5%
    percentage = (current / initial) * 100
    
    # on vérifie si le stock est inférieur à 10%
    if percentage < 10:
        # on vérifie si une alerte existe déjà pour ce produit dans la dernière heure
        # ça évite de créer plein d'alertes en double
        cur.execute("""
            SELECT id FROM alerts
            WHERE product_name = %s AND magasin = %s AND resolved = FALSE
            AND created_at > NOW() - INTERVAL '1 hour'
        """, (product_name, magasin))
        
        # si pas d'alerte récente, on en crée une
        if not cur.fetchone():
            # on insère l'alerte dans la base de données
            cur.execute("""
                INSERT INTO alerts (product_name, magasin, stock_percentage, quantity_remaining)
                VALUES (%s, %s, %s, %s) RETURNING id
            """, (product_name, magasin, round(percentage, 2), current))
            # on récupère l'id de l'alerte créée
            alert_id = cur.fetchone()[0]
            conn.commit()  # on sauvegarde
            
            # on crée un dictionnaire avec les infos de l'alerte
            alert = {
                'id': alert_id,
                'product_name': product_name,
                'magasin': magasin,
                'stock_percentage': round(percentage, 2),
                'quantity_remaining': current
            }
            # on envoie l'alerte dans Kafka (dans le topic des alertes)
            producer.send(KAFKA_TOPIC_ALERTS, value=alert)
    
    # on ferme la connexion
    cur.close()
    conn.close()


# programme principal
# on attend 10 secondes que la base de données soit prête
time.sleep(10)

# on crée un consommateur Kafka pour écouter les tickets
consumer = KafkaConsumer(
    KAFKA_TOPIC,  # le topic qu'on écoute
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),  # convertit en JSON
    auto_offset_reset='latest'  # on commence à lire les nouveaux messages (pas les anciens)
)

# on crée un producteur Kafka pour envoyer les alertes
producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode('utf-8')  # convertit en JSON puis en bytes
)

# boucle infinie : on écoute Kafka en continu
for message in consumer:
    # on récupère le ticket
    ticket = message.value
    # pour chaque article du ticket
    # ticket.get('items', []) = on récupère la liste des articles, ou [] si ça n'existe pas
    for item in ticket.get('items', []):
        # on vérifie le stock de chaque produit et on crée une alerte si nécessaire
        check_stock(item['product_name'], ticket['magasin'], producer)
