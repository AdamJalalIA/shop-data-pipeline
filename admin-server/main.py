from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
import psycopg2
import os

app = FastAPI()
Instrumentator().instrument(app).expose(app)  # pour prometheus

# config postgres
db_host = os.getenv("POSTGRES_HOST", "localhost")
db_name = os.getenv("POSTGRES_DB", "shopdb")
db_user = os.getenv("POSTGRES_USER", "shopuser")
db_pass = os.getenv("POSTGRES_PASSWORD", "shoppass")


def get_connection():
    return psycopg2.connect(host=db_host, database=db_name, user=db_user, password=db_pass)


@app.get("/")
def home():
    return {"message": "Admin Server"}


# recuperer tous les tickets
@app.get("/tickets/")
def get_tickets():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, magasin, caisse, vendeur, prix_final FROM tickets ORDER BY id DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "magasin": row[1],
            "caisse": row[2],
            "vendeur": row[3],
            "prix_final": float(row[4])
        })
    return result


# statistiques par magasin
@app.get("/stats/magasin")
def stats_magasin():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT magasin, COUNT(*), SUM(prix_final) FROM tickets GROUP BY magasin")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    
    result = []
    for row in rows:
        result.append({
            "magasin": row[0],
            "nombre_tickets": row[1],
            "chiffre_affaires": float(row[2]) if row[2] else 0
        })
    return result


# recuperer le stock
@app.get("/stock/")
def get_stock():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT product_name, magasin, quantity_current FROM stock")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    
    result = []
    for row in rows:
        result.append({
            "product_name": row[0],
            "magasin": row[1],
            "quantity": row[2]
        })
    return result


# recuperer les alertes
@app.get("/alerts/")
def get_alerts():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT product_name, magasin, stock_percentage FROM alerts ORDER BY id DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    
    result = []
    for row in rows:
        result.append({
            "product_name": row[0],
            "magasin": row[1],
            "percentage": float(row[2])
        })
    return result
