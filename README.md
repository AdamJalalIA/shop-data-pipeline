# Shop Data Pipeline

Système de gestion de tickets de caisse avec Kafka, PostgreSQL, Prometheus et Grafana.

## Architecture

5 services principaux :
1. **Ticket Generator** - Génère des tickets aléatoires
2. **Server** - Reçoit les tickets et les envoie vers Kafka
3. **Saver** - Sauvegarde les tickets dans PostgreSQL et met à jour le stock
4. **Admin Server** - API pour consulter les données
5. **Notifier** - Surveille le stock et génère des alertes si stock < 10%

## Installation

```bash
docker-compose up -d
```

## Accès aux services

- **Server API** : http://localhost:8000/docs
- **Admin Server** : http://localhost:8001/docs
- **Grafana** : http://localhost:3000 (admin/admin)
- **Prometheus** : http://localhost:9090

## Endpoints Admin Server

- `GET /tickets/` - Liste des tickets
- `GET /tickets/?magasin=Magasin%201` - Tickets d'un magasin
- `GET /stats/magasin` - CA par magasin
- `GET /stats/vendeur` - CA par vendeur
- `GET /stock/` - État du stock
- `GET /alerts/` - Alertes de stock

## Base de données

Tables PostgreSQL :
- `tickets` - Tickets de caisse
- `ticket_items` - Articles des tickets
- `stock` - Stock des produits par magasin
- `alerts` - Alertes de stock faible

## Commandes utiles

```bash
# Logs
docker-compose logs -f

# Arrêter
docker-compose down

# Vérifier PostgreSQL
docker exec -it shop-postgres psql -U shopuser -d shopdb
```
