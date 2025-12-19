![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Kafka](https://img.shields.io/badge/Apache%20Kafka-000000?style=for-the-badge&logo=apachekafka&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-F46800?style=for-the-badge&logo=grafana&logoColor=white)

# Shop Data Pipeline

## C'est quoi ?

Un pipeline qui simule des ventes en temps réel :
- Des tickets sont générés automatiquement
- Ils passent par Kafka
- Ils sont stockés dans PostgreSQL
- On peut voir les stats via une API

## Qui a fait quoi

**Adam** : docker-compose, kafka, postgres, prometheus, grafana, server, admin-server

**Kelyan** : ticket-gen, saver, notifier

## Comment lancer

```bash
docker-compose up --build
```

## Les URLs

- http://localhost:8000 → API principale
- http://localhost:8001 → API admin (stats, stock, alertes)
- http://localhost:3000 → Grafana (admin/admin)
- http://localhost:9090 → Prometheus

## Les services

| Service | Rôle |
|---------|------|
| server | reçoit les tickets et les envoie sur Kafka |
| saver | écoute Kafka et sauvegarde en base |
| ticket-gen | génère des faux tickets en boucle |
| notifier | surveille le stock, alerte si le stock < 10% |
| admin-server | API pour lire les données |

## API admin-server

- GET /tickets/ → liste des tickets
- GET /stats/magasin → ventes par magasin  
- GET /stock/ → stock actuel
- GET /alerts/ → alertes stock faible

## Logs des services

### Infrastructure

#### PostgreSQL
![Logs PostgreSQL](logs_screenshots/postgres_logs_screenshot.png)

#### Zookeeper
![Logs Zookeeper](logs_screenshots/zookeeper_logs_screenshot.png)

#### Kafka
![Logs Kafka](logs_screenshots/kafka_logs_screenshot.png)

---

### Application

#### Server
![Logs Server](logs_screenshots/server_logs_screenshot.png)

#### Saver
![Logs Saver](logs_screenshots/saver_logs_screenshot.png)

#### Ticket-gen
![Logs Ticket-gen](logs_screenshots/ticket-gen_logs_screenshot.png)

#### Notifier
![Logs Notifier](logs_screenshots/notifier_logs_screenshot.png)

#### Admin-server
![Logs Admin-server](logs_screenshots/admin_server_logs_screenshot.png)

---

### Monitoring

#### Prometheus
![Logs Prometheus](logs_screenshots/prometheus_logs_screenshot.png)

#### Grafana
![Logs Grafana](logs_screenshots/grafana_logs_screenshot.png)