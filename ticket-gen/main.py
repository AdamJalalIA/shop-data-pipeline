# on importe les bibliothèques dont on a besoin
import requests  # pour envoyer des requêtes HTTP (comme envoyer un message)
import time      # pour attendre entre chaque ticket
import random    # pour choisir au hasard
import os        # pour lire les variables d'environnement
from datetime import datetime  # pour avoir la date et l'heure

# on récupère l'URL du serveur depuis les variables d'environnement
# si ça n'existe pas, on utilise localhost par défaut
SERVER_URL = os.getenv("SERVER_URL", "http://localhost:8000")
# on récupère l'intervalle entre chaque ticket (en secondes)
INTERVAL = int(os.getenv("GENERATION_INTERVAL", "5"))

# liste des magasins disponibles (on en a 4)
MAGASINS = ["Magasin 1", "Magasin 2", "Magasin 3", "Magasin 4"]
# liste des caisses disponibles
CAISSES = ["Caisse A", "Caisse B", "Caisse C"]
# liste des vendeurs
VENDEURS = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank"]
# liste des produits avec leurs prix (c'est un dictionnaire dans une liste)
PRODUCTS = [
    {"name": "Pomme", "price": 2.50}, {"name": "Orange", "price": 3.00},
    {"name": "Banane", "price": 2.00}, {"name": "Lait", "price": 1.50},
    {"name": "Pain", "price": 1.20}, {"name": "Fromage", "price": 4.50},
    {"name": "Yaourt", "price": 1.80}, {"name": "Eau", "price": 0.80},
    {"name": "Jus", "price": 2.20}, {"name": "Chocolat", "price": 3.50},
]


def generate_ticket():
    """
    fonction qui crée un ticket de vente aléatoire
    elle retourne un dictionnaire avec toutes les infos du ticket
    """
    # on crée une liste vide pour stocker les articles du ticket
    items = []
    # on commence le prix total à 0
    prix_final = 0.0
    
    # on choisit entre 1 et 5 produits au hasard pour le ticket
    # le _ signifie qu'on n'utilise pas la variable de la boucle
    for _ in range(random.randint(1, 5)):
        # on prend un produit au hasard dans la liste
        product = random.choice(PRODUCTS)
        # on choisit une quantité entre 1 et 5
        qty = random.randint(1, 5)
        # on ajoute l'article à la liste avec ses infos
        items.append({
            "product_name": product["name"],  # le nom du produit
            "quantity": qty,                   # la quantité
            "price": product["price"]          # le prix unitaire
        })
        # on calcule le prix total : prix unitaire × quantité
        prix_final += product["price"] * qty
    
    # on retourne le ticket complet avec toutes les infos
    return {
        "magasin": random.choice(MAGASINS),      # magasin choisi au hasard
        "caisse": random.choice(CAISSES),        # caisse choisie au hasard
        "vendeur": random.choice(VENDEURS),      # vendeur choisi au hasard
        "items": items,                          # la liste des articles
        "prix_final": round(prix_final, 2),      # prix total arrondi à 2 décimales
        "timestamp": datetime.now().isoformat()  # date et heure actuelle au format ISO
    }


# on attend 10 secondes que le serveur soit prêt
time.sleep(10)

# boucle pour vérifier que le serveur répond
# on continue jusqu'à ce qu'il réponde
while True:
    try:
        # on essaie de faire une requête GET au serveur
        requests.get(f"{SERVER_URL}/")
        # si ça marche, on sort de la boucle avec break
        break
    except:
        # si ça plante (le serveur n'est pas prêt), on attend 2 secondes et on réessaie
        time.sleep(2)

# boucle infinie : on génère des tickets en continu
while True:
    # on crée un nouveau ticket
    ticket = generate_ticket()
    try:
        # on envoie le ticket au serveur via HTTP POST
        # json=ticket signifie qu'on envoie les données en format JSON
        # timeout=5 signifie qu'on attend max 5 secondes pour la réponse
        requests.post(f"{SERVER_URL}/tickets/", json=ticket, timeout=5)
    except:
        # si ça plante (erreur réseau par exemple), on continue quand même
        # pass signifie "ne rien faire, continuer"
        pass
    # on attend INTERVAL secondes avant de générer le prochain ticket
    time.sleep(INTERVAL)
