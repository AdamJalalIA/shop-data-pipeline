import requests
import time
import random
import os

SERVER_URL = os.getenv("SERVER_URL", "http://localhost:8000")

# produits disponibles
produits = ["Pomme", "Banane", "Lait", "Pain"]
prix = [2.50, 2.00, 1.50, 1.20]

# attendre le serveur
time.sleep(10)
while True:
    try:
        requests.get(SERVER_URL)
        break
    except:
        time.sleep(2)

# generer et envoyer des tickets en boucle
while True:
    items = []
    total = 0
    
    # ajouter 1 a 3 produits
    for i in range(random.randint(1, 3)):
        idx = random.randint(0, 3)
        q = random.randint(1, 3)
        items.append({"product_name": produits[idx], "quantity": q, "price": prix[idx]})
        total = total + prix[idx] * q
    
    ticket = {
        "magasin": "Magasin " + str(random.randint(1, 4)),
        "caisse": "Caisse A",
        "vendeur": "Alice",
        "items": items,
        "prix_final": round(total, 2)
    }
    
    try:
        requests.post(SERVER_URL + "/tickets/", json=ticket)
        print(f"Ticket envoyé: {ticket['magasin']}, {len(items)} articles, {ticket['prix_final']}€")
    except:
        pass
    
    time.sleep(5)
