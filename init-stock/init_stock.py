# on importe ce dont on a besoin
import os
# psycopg2 = pour se connecter à PostgreSQL
import psycopg2
import time

# configuration de PostgreSQL
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_DB = os.getenv("POSTGRES_DB", "shopdb")
POSTGRES_USER = os.getenv("POSTGRES_USER", "shopuser")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "shoppass")

# liste des magasins (on en a 4)
MAGASINS = ["Magasin 1", "Magasin 2", "Magasin 3", "Magasin 4"]
# liste des produits (on en a 10)
PRODUCTS = ["Pomme", "Orange", "Banane", "Lait", "Pain", "Fromage", "Yaourt", "Eau", "Jus", "Chocolat"]

# on essaie de se connecter à la base de données
# on fait une boucle pour réessayer si ça ne marche pas tout de suite
for i in range(20):  # on essaie max 20 fois
    try:
        # on essaie de se connecter
        conn = psycopg2.connect(
            host=POSTGRES_HOST,
            database=POSTGRES_DB,
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD
        )
        # si ça marche, on sort de la boucle
        break
    except:
        # si ça plante, on attend 2 secondes et on réessaie
        if i < 19:  # si on n'a pas atteint la limite
            time.sleep(2)
        else:
            # si on a tout essayé et que ça ne marche toujours pas, on arrête
            print("Failed to connect to database")
            exit(1)

# on attend encore 5 secondes pour être sûr que les tables sont créées
# (le service saver crée les tables, il faut qu'il ait fini)
time.sleep(5)

# on crée un cursor pour exécuter des requêtes SQL
cur = conn.cursor()

# pour chaque magasin
for magasin in MAGASINS:
    # pour chaque produit
    for product in PRODUCTS:
        # on insère le stock initial dans la base
        # quantity_initial = 100 (stock de départ)
        # quantity_current = 100 (stock actuel, qui va diminuer quand on vend)
        # ON CONFLICT DO NOTHING = si le produit existe déjà dans ce magasin, on ne fait rien
        # (ça évite les doublons si on relance le script)
        cur.execute("""
            INSERT INTO stock (product_name, magasin, quantity_initial, quantity_current)
            VALUES (%s, %s, 100, 100)
            ON CONFLICT (product_name, magasin) DO NOTHING
        """, (product, magasin))

# on sauvegarde tous les changements
conn.commit()
# on ferme le cursor et la connexion
cur.close()
conn.close()
# on affiche un message pour dire que c'est fini
print("Stock initialized!")
