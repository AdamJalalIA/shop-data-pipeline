# Comment Démarrer le Projet

## Prérequis

1. **Docker Desktop** doit être installé et lancé sur votre ordinateur
2. Les ports suivants doivent être libres : 8000, 8001, 3000, 9090, 5432, 9092, 2181

## Étapes pour démarrer

### 1. Ouvrir un terminal dans le dossier du projet

```bash
cd shop-data-pipeline
```

### 2. Démarrer tous les services

```bash
docker-compose up -d
```

Le `-d` signifie "detached" : les services tournent en arrière-plan.

### 3. Attendre quelques secondes

Les services démarrent dans cet ordre :
- PostgreSQL (base de données)
- Zookeeper + Kafka (broker de messages)
- Les services Python (server, saver, admin-server, etc.)

**Attendez 30-60 secondes** pour que tout soit prêt.

### 4. Vérifier que tout fonctionne

```bash
docker-compose ps
```

Vous devriez voir tous les services avec le statut "Up".

### 5. Voir les logs (optionnel)

```bash
# Tous les services
docker-compose logs -f

# Un service spécifique
docker-compose logs -f server
docker-compose logs -f saver
docker-compose logs -f ticket-gen
```

## Accéder aux services

Une fois démarré, vous pouvez accéder à :

- **Server API** : http://localhost:8000/docs
- **Admin Server** : http://localhost:8001/docs
- **Grafana** : http://localhost:3000 (login: admin / password: admin)
- **Prometheus** : http://localhost:9090

## Tester que ça marche

1. Ouvrez http://localhost:8001/docs dans votre navigateur
2. Cliquez sur `GET /tickets/` puis "Try it out" puis "Execute"
3. Vous devriez voir la liste des tickets (vide au début, puis remplie au fur et à mesure)

## Arrêter le projet

```bash
docker-compose down
```

Pour supprimer aussi les données :
```bash
docker-compose down -v
```

## Problèmes courants

### "Port already in use"
Un port est déjà utilisé. Arrêtez l'application qui l'utilise ou changez le port dans `docker-compose.yaml`.

### "Cannot connect to Docker daemon"
Docker Desktop n'est pas lancé. Lancez Docker Desktop.

### Les services ne démarrent pas
```bash
# Voir les erreurs
docker-compose logs

# Redémarrer
docker-compose restart
```

