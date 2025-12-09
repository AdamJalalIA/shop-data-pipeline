# Pipeline Visuel du Projet

## 🎯 Vue d'ensemble

Ce projet simule un système de gestion de tickets de caisse pour plusieurs magasins, avec suivi du stock et alertes automatiques.

---

## 📊 Architecture Complète

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        SYSTÈME DE GESTION DE TICKETS                     │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────┐
│  ticket-gen  │  ← Service 1 : Génère des tickets toutes les 5 secondes
│   (Python)   │     - Crée des tickets aléatoires
│              │     - Magasin, Caisse, Vendeur, Produits
└──────┬───────┘
       │ HTTP POST
       ↓
┌──────────────┐
│    server    │  ← Service 2 : API FastAPI
│   (Python)   │     - Reçoit les tickets
│              │     - Les envoie vers Kafka
└──────┬───────┘
       │
       ↓
┌─────────────────────────────────────────────────────────────┐
│                        KAFKA                                  │
│              (Broker de messages / File d'attente)           │
│                                                               │
│  Topic: shop-tickets  ← Messages de tickets                  │
│  Topic: stock-alerts  ← Messages d'alertes                  │
└──────┬───────────────────────────────────────────────────────┘
       │
       ├──────────────────────┬──────────────────────┐
       ↓                      ↓                      ↓
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│    saver     │    │   notifier   │    │  prometheus   │
│   (Python)   │    │   (Python)   │    │  (Monitoring) │
│              │    │              │    │              │
│ - Lit Kafka  │    │ - Lit Kafka  │    │ - Collecte   │
│ - Sauvegarde │    │ - Vérifie    │    │   métriques  │
│   tickets    │    │   stock      │    │              │
│ - Met à jour │    │ - Crée       │    │              │
│   stock      │    │   alertes    │    │              │
│              │    │   si < 10%   │    │              │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                    │
       │                   │                    ↓
       │                   │            ┌──────────────┐
       │                   │            │   grafana     │
       │                   │            │ (Visualisation)│
       │                   │            └──────────────┘
       │                   │
       ↓                   ↓
┌─────────────────────────────────────────────────────────────┐
│                    POSTGRESQL                                │
│                  (Base de données)                          │
│                                                              │
│  Table: tickets        → Tickets de caisse                   │
│  Table: ticket_items  → Articles des tickets                │
│  Table: stock         → Stock des produits par magasin      │
│  Table: alerts        → Alertes de stock faible             │
└──────┬───────────────────────────────────────────────────────┘
       │
       ↓
┌──────────────┐
│admin-server  │  ← Service 4 : API FastAPI
│   (Python)   │     - Consulte les données
│              │     - Statistiques (CA par magasin, etc.)
│              │     - Consulte le stock
│              │     - Consulte les alertes
└──────────────┘
```

---

## 🔄 Flux de Données Détaillé

### 1️⃣ Génération de Tickets
```
ticket-gen (toutes les 5 secondes)
    ↓
Crée un ticket aléatoire :
  - Magasin : "Magasin 1", "Magasin 2", etc.
  - Caisse : "Caisse A", "Caisse B", etc.
  - Vendeur : "Alice", "Bob", etc.
  - Produits : Pomme, Orange, Banane, etc.
  - Quantités et prix
    ↓
Envoie via HTTP POST
```

### 2️⃣ Réception et Envoi vers Kafka
```
server (API FastAPI)
    ↓
Reçoit le ticket HTTP POST
    ↓
Envoie le ticket dans Kafka (topic: shop-tickets)
    ↓
Retourne confirmation
```

### 3️⃣ Sauvegarde dans PostgreSQL
```
saver (écoute Kafka en continu)
    ↓
Récupère chaque ticket depuis Kafka
    ↓
Sauvegarde dans PostgreSQL :
  - Table tickets
  - Table ticket_items
    ↓
Met à jour le stock :
  - Table stock
  - Décrémente quantity_current
```

### 4️⃣ Surveillance du Stock
```
notifier (écoute Kafka en continu)
    ↓
Récupère chaque ticket depuis Kafka
    ↓
Pour chaque produit vendu :
  - Vérifie le stock actuel
  - Calcule le pourcentage : (current / initial) * 100
    ↓
Si stock < 10% :
  - Crée une alerte dans PostgreSQL (table alerts)
  - Envoie l'alerte dans Kafka (topic: stock-alerts)
```

### 5️⃣ Consultation des Données
```
admin-server (API FastAPI)
    ↓
Endpoints disponibles :
  - GET /tickets/ → Liste des tickets
  - GET /stats/magasin → CA par magasin
  - GET /stats/vendeur → CA par vendeur
  - GET /stock/ → État du stock
  - GET /alerts/ → Alertes de stock
```

---

## 📁 Structure des Dossiers

```
shop-data-pipeline/
│
├── ticket-gen/          ← Service 1
│   ├── main.py           → Code qui génère les tickets
│   ├── requirements.txt  → Dépendances Python
│   └── Dockerfile        → Image Docker
│
├── server/                ← Service 2
│   ├── main.py           → API qui reçoit et envoie vers Kafka
│   ├── requirements.txt
│   └── Dockerfile
│
├── saver/                 ← Service 3
│   ├── main.py           → Lit Kafka et sauvegarde en DB
│   ├── requirements.txt
│   └── Dockerfile
│
├── admin-server/          ← Service 4
│   ├── main.py           → API pour consulter les données
│   ├── requirements.txt
│   └── Dockerfile
│
├── notifier/              ← Service 5
│   ├── main.py           → Surveille le stock et crée des alertes
│   ├── requirements.txt
│   └── Dockerfile
│
├── init-stock/            ← Script d'initialisation
│   ├── init_stock.py     → Crée le stock initial
│   └── Dockerfile
│
├── monitoring/            ← Configuration monitoring
│   ├── prometheus.yml    → Config Prometheus
│   └── grafana/          → Config Grafana
│
├── docker-compose.yaml    ← Orchestration de tous les services
└── README.md
```

---

## 🗄️ Base de Données PostgreSQL

### Table `tickets`
| Colonne | Type | Description |
|---------|------|-------------|
| id | SERIAL | Identifiant unique |
| magasin | VARCHAR | Nom du magasin |
| caisse | VARCHAR | Numéro de caisse |
| vendeur | VARCHAR | Nom du vendeur |
| prix_final | DECIMAL | Prix total du ticket |
| timestamp | TIMESTAMP | Date/heure du ticket |

### Table `ticket_items`
| Colonne | Type | Description |
|---------|------|-------------|
| id | SERIAL | Identifiant unique |
| ticket_id | INTEGER | Référence au ticket |
| product_name | VARCHAR | Nom du produit |
| quantity | INTEGER | Quantité vendue |
| price | DECIMAL | Prix unitaire |

### Table `stock`
| Colonne | Type | Description |
|---------|------|-------------|
| id | SERIAL | Identifiant unique |
| product_name | VARCHAR | Nom du produit |
| magasin | VARCHAR | Nom du magasin |
| quantity_initial | INTEGER | Stock initial (100) |
| quantity_current | INTEGER | Stock actuel |

### Table `alerts`
| Colonne | Type | Description |
|---------|------|-------------|
| id | SERIAL | Identifiant unique |
| product_name | VARCHAR | Nom du produit |
| magasin | VARCHAR | Nom du magasin |
| stock_percentage | DECIMAL | Pourcentage de stock restant |
| quantity_remaining | INTEGER | Quantité restante |
| created_at | TIMESTAMP | Date de création |
| resolved | BOOLEAN | Alerte résolue ou non |

---

## 🔧 Technologies Utilisées

| Composant | Technologie | Rôle |
|-----------|------------|------|
| Services Python | FastAPI, Python 3.11 | APIs et services métier |
| Base de données | PostgreSQL 15 | Stockage des données |
| Message Broker | Kafka 7.5.0 | Communication asynchrone |
| Monitoring | Prometheus | Collecte de métriques |
| Visualisation | Grafana | Graphiques et dashboards |
| Conteneurisation | Docker | Isolation des services |
| Orchestration | Docker Compose | Gestion des conteneurs |

---

## 🚀 Démarrage du Pipeline

### Ordre de démarrage automatique :

1. **PostgreSQL** → Base de données
2. **Zookeeper** → Nécessaire pour Kafka
3. **Kafka** → Broker de messages
4. **Saver** → Crée les tables dans PostgreSQL
5. **Init-stock** → Initialise le stock (100 unités par produit)
6. **Server** → API pour recevoir les tickets
7. **Ticket-gen** → Génère les tickets
8. **Notifier** → Surveille le stock
9. **Admin-server** → API pour consulter
10. **Prometheus** → Monitoring
11. **Grafana** → Visualisation

---

## 📈 Exemple de Flux Complet

```
1. ticket-gen génère :
   {
     "magasin": "Magasin 1",
     "caisse": "Caisse A",
     "vendeur": "Alice",
     "items": [
       {"product_name": "Pomme", "quantity": 5, "price": 2.50}
     ],
     "prix_final": 12.50
   }

2. server reçoit et envoie vers Kafka

3. saver lit Kafka et sauvegarde :
   - Ticket dans table tickets
   - Items dans table ticket_items
   - Met à jour stock : Pomme dans Magasin 1 : 100 → 95

4. notifier lit Kafka et vérifie :
   - Stock Pomme Magasin 1 : 95/100 = 95% → OK (pas d'alerte)
   
   Plus tard, après plusieurs ventes :
   - Stock Pomme Magasin 1 : 8/100 = 8% → ALERTE !
   - Crée alerte dans table alerts
   - Envoie alerte dans Kafka (topic: stock-alerts)

5. admin-server permet de consulter :
   - GET /tickets/ → Voir tous les tickets
   - GET /stock/ → Voir que Pomme Magasin 1 = 8%
   - GET /alerts/ → Voir l'alerte créée
```

---

## 🎯 Points Clés du Projet

1. **Architecture microservices** : Chaque service fait une tâche précise
2. **Communication asynchrone** : Kafka permet de découpler les services
3. **Stock en temps réel** : Mis à jour à chaque vente
4. **Alertes automatiques** : Si stock < 10%, alerte créée automatiquement
5. **Monitoring** : Prometheus + Grafana pour surveiller le système
6. **API REST** : Endpoints pour consulter toutes les données

---

## 🔗 URLs d'Accès

- **Admin Server API** : http://localhost:8001/docs
- **Server API** : http://localhost:8000/docs
- **Grafana** : http://localhost:3000 (admin/admin)
- **Prometheus** : http://localhost:9090

---

## 💡 Pour le Prof

**Question** : "Comment fonctionne votre pipeline ?"

**Réponse** : 
"Notre pipeline simule un système de gestion de tickets de caisse. Le ticket-gen génère des tickets aléatoires toutes les 5 secondes. Le server les reçoit et les envoie dans Kafka. Le saver lit Kafka et sauvegarde tout dans PostgreSQL, en mettant à jour le stock. Le notifier surveille aussi Kafka et crée des alertes automatiques si le stock descend en dessous de 10%. L'admin-server permet de consulter toutes les données via une API REST. Tout est conteneurisé avec Docker et orchestré avec Docker Compose."

