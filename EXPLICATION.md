# Explication Simple du Projet

## Pourquoi plusieurs dossiers ?

**Chaque dossier = un service différent qui fait UNE tâche précise**

C'est comme une usine avec plusieurs machines :
- Machine 1 fait une chose
- Machine 2 fait autre chose
- Elles travaillent ensemble

## Les 5 services principaux

### 1. `ticket-gen/` - Générateur de tickets
**Rôle** : Crée des tickets de vente aléatoires toutes les 5 secondes
- `main.py` : Le code qui génère les tickets
- `requirements.txt` : Bibliothèques Python nécessaires (requests)
- `Dockerfile` : Instructions pour créer un conteneur Docker

### 2. `server/` - Serveur API
**Rôle** : Reçoit les tickets et les envoie vers Kafka
- `main.py` : API FastAPI qui reçoit les tickets
- `requirements.txt` : FastAPI + Kafka
- `Dockerfile` : Conteneur pour le serveur

### 3. `saver/` - Sauveur
**Rôle** : Écoute Kafka, récupère les tickets et les sauvegarde dans PostgreSQL
- `main.py` : Code qui écoute Kafka et sauvegarde en DB
- `requirements.txt` : Kafka + PostgreSQL
- `Dockerfile` : Conteneur pour le saver

### 4. `admin-server/` - Serveur Admin
**Rôle** : API pour consulter les données (tickets, stats, stock, alertes)
- `main.py` : API FastAPI avec les endpoints
- `requirements.txt` : FastAPI + PostgreSQL
- `Dockerfile` : Conteneur pour l'admin

### 5. `notifier/` - Notificateur
**Rôle** : Surveille le stock et crée des alertes si stock < 10%
- `main.py` : Code qui vérifie le stock et génère les alertes
- `requirements.txt` : Kafka + PostgreSQL
- `Dockerfile` : Conteneur pour le notifier

### 6. `init-stock/` - Initialisation
**Rôle** : Script qui s'exécute UNE FOIS au démarrage pour créer le stock initial
- `init_stock.py` : Code qui crée le stock de départ
- `Dockerfile` : Conteneur pour l'init

## Pourquoi chaque service a son propre Dockerfile ?

**Chaque service = un conteneur Docker séparé**

C'est comme avoir plusieurs applications différentes qui tournent en même temps :
- Chaque conteneur est isolé
- Chaque conteneur a ses propres dépendances
- C'est plus facile à gérer et déployer

## Pourquoi chaque service a son propre requirements.txt ?

**Chaque service utilise des bibliothèques différentes**

- `ticket-gen` : a besoin de `requests` (pour envoyer HTTP)
- `server` : a besoin de `fastapi` + `kafka-python`
- `saver` : a besoin de `kafka-python` + `psycopg2` (PostgreSQL)
- `admin-server` : a besoin de `fastapi` + `psycopg2`
- `notifier` : a besoin de `kafka-python` + `psycopg2`

## Le flux de données

```
ticket-gen → server → Kafka → saver → PostgreSQL
                              ↓
                         notifier → Kafka (alertes)
                              ↓
                         PostgreSQL (alerts)
```

1. **ticket-gen** génère un ticket
2. **server** le reçoit et l'envoie dans **Kafka**
3. **saver** lit Kafka et sauvegarde dans **PostgreSQL**
4. **notifier** lit aussi Kafka, vérifie le stock, crée des alertes
5. **admin-server** permet de consulter tout ça via une API

## docker-compose.yaml

**C'est le fichier qui orchestre tout**

Il dit à Docker :
- "Démarre PostgreSQL"
- "Démarre Kafka"
- "Démarre le server"
- "Démarre le saver"
- etc.

Tout démarre ensemble avec `docker-compose up -d`

## Résumé pour le prof

**Question** : "Pourquoi plusieurs dossiers ?"

**Réponse** : "C'est une architecture microservices. Chaque dossier est un service indépendant qui fait une tâche précise. Chaque service a son propre Dockerfile pour être isolé dans un conteneur, et son propre requirements.txt car il utilise des bibliothèques différentes. Ils communiquent via Kafka et partagent la même base PostgreSQL."

