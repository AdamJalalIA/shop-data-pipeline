# on importe FastAPI pour créer une API web
from fastapi import FastAPI, Query
# Optional signifie que le paramètre est optionnel (peut être None)
from typing import Optional
# psycopg2 pour se connecter à PostgreSQL
import psycopg2
# RealDictCursor permet de récupérer les résultats comme des dictionnaires (plus pratique)
from psycopg2.extras import RealDictCursor
import os

# on crée l'application FastAPI
app = FastAPI()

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


@app.get("/")
def root():
    """
    route de base pour vérifier que l'API fonctionne
    """
    return {"message": "Admin Server API"}


@app.get("/tickets/")
def get_tickets(magasin: Optional[str] = None):
    """
    route pour récupérer la liste des tickets
    magasin = paramètre optionnel pour filtrer par magasin
    """
    # on se connecte à la base
    conn = get_db()
    # RealDictCursor = les résultats sont des dictionnaires (plus facile à utiliser)
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # si un magasin est spécifié, on filtre
    if magasin:
        # on fait une requête SQL avec un JOIN pour récupérer les tickets et leurs articles
        # LEFT JOIN = on récupère les tickets même s'ils n'ont pas d'articles
        # json_agg = on regroupe les articles en un tableau JSON
        # GROUP BY = on groupe par ticket
        # ORDER BY = on trie par date (plus récent en premier)
        cur.execute("""
            SELECT t.*, json_agg(json_build_object('product_name', ti.product_name, 
                'quantity', ti.quantity, 'price', ti.price)) as items
            FROM tickets t
            LEFT JOIN ticket_items ti ON t.id = ti.ticket_id
            WHERE t.magasin = %s
            GROUP BY t.id ORDER BY t.timestamp DESC
        """, (magasin,))
    else:
        # si pas de filtre, on récupère tous les tickets
        cur.execute("""
            SELECT t.*, json_agg(json_build_object('product_name', ti.product_name, 
                'quantity', ti.quantity, 'price', ti.price)) as items
            FROM tickets t
            LEFT JOIN ticket_items ti ON t.id = ti.ticket_id
            GROUP BY t.id ORDER BY t.timestamp DESC
        """)
    
    # on récupère tous les résultats et on les convertit en liste de dictionnaires
    result = [dict(row) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return result


@app.get("/stats/magasin")
def stats_magasin():
    """
    route pour récupérer les statistiques par magasin
    retourne le nombre de tickets et le chiffre d'affaires par magasin
    """
    conn = get_db()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    # COUNT(*) = compte le nombre de lignes
    # SUM(prix_final) = fait la somme des prix
    # GROUP BY = groupe les résultats par magasin
    cur.execute("""
        SELECT magasin, COUNT(*) as nombre_tickets, 
               SUM(prix_final) as chiffre_affaires
        FROM tickets
        GROUP BY magasin
    """)
    result = [dict(row) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return result


@app.get("/stats/vendeur")
def stats_vendeur(magasin: Optional[str] = None):
    """
    route pour récupérer les statistiques par vendeur
    magasin = paramètre optionnel pour filtrer par magasin
    """
    conn = get_db()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # si un magasin est spécifié, on filtre
    if magasin:
        cur.execute("""
            SELECT vendeur, magasin, COUNT(*) as nombre_tickets, 
                   SUM(prix_final) as chiffre_affaires
            FROM tickets
            WHERE magasin = %s
            GROUP BY vendeur, magasin
        """, (magasin,))
    else:
        # sinon on récupère tous les vendeurs
        cur.execute("""
            SELECT vendeur, magasin, COUNT(*) as nombre_tickets, 
                   SUM(prix_final) as chiffre_affaires
            FROM tickets
            GROUP BY vendeur, magasin
        """)
    
    result = [dict(row) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return result


@app.get("/stock/")
def get_stock(magasin: Optional[str] = None):
    """
    route pour récupérer l'état du stock
    magasin = paramètre optionnel pour filtrer par magasin
    calcule aussi le pourcentage de stock restant
    """
    conn = get_db()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # si un magasin est spécifié, on filtre
    if magasin:
        # ROUND = arrondit le résultat
        # ::DECIMAL = convertit en décimal pour faire la division
        # NULLIF = évite la division par zéro (retourne NULL si quantity_initial = 0)
        cur.execute("""
            SELECT product_name, magasin, quantity_initial, quantity_current,
                   ROUND((quantity_current::DECIMAL / NULLIF(quantity_initial, 0) * 100), 2) as stock_percentage
            FROM stock WHERE magasin = %s
        """, (magasin,))
    else:
        # sinon on récupère tout le stock
        cur.execute("""
            SELECT product_name, magasin, quantity_initial, quantity_current,
                   ROUND((quantity_current::DECIMAL / NULLIF(quantity_initial, 0) * 100), 2) as stock_percentage
            FROM stock
        """)
    
    result = [dict(row) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return result


@app.get("/alerts/")
def get_alerts(magasin: Optional[str] = None, resolved: Optional[bool] = None):
    """
    route pour récupérer les alertes de stock faible
    magasin = paramètre optionnel pour filtrer par magasin
    resolved = paramètre optionnel pour filtrer les alertes résolues ou non
    """
    conn = get_db()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # on construit la requête SQL petit à petit
    # WHERE 1=1 = toujours vrai, permet d'ajouter facilement des conditions avec AND
    query = "SELECT * FROM alerts WHERE 1=1"
    params = []  # liste des paramètres pour éviter les injections SQL
    
    # si un magasin est spécifié, on ajoute la condition
    if magasin:
        query += " AND magasin = %s"
        params.append(magasin)
    # si resolved est spécifié (True ou False), on filtre
    if resolved is not None:
        query += " AND resolved = %s"
        params.append(resolved)
    
    # on trie par date de création (plus récent en premier)
    query += " ORDER BY created_at DESC"
    cur.execute(query, params)
    result = [dict(row) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return result
