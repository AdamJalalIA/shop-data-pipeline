# 🚀 Comment Lancer le Projet

## Étape 1 : Vérifier Docker Desktop

1. Ouvrez **Docker Desktop** (depuis le menu Démarrer)
2. Attendez que l'icône Docker soit **verte** dans la barre des tâches (en bas à droite)
3. Si Docker Desktop n'est pas installé : https://www.docker.com/products/docker-desktop

## Étape 2 : Ouvrir un Terminal

1. Ouvrez PowerShell ou Terminal
2. Naviguez vers le dossier du projet :
   ```bash
   cd "C:\Users\adam2\OneDrive\Bureau\Cloud & Data Engineering\shop-data-pipeline"
   ```

## Étape 3 : Lancer le Projet

```bash
docker-compose up -d
```

Le `-d` signifie que les services tournent en arrière-plan.

**Attendez 30-60 secondes** pour que tous les services démarrent.

## Étape 4 : Vérifier que Tout Fonctionne

```bash
docker-compose ps
```

Vous devriez voir tous les services avec le statut "Up" ou "Running".

## Étape 5 : Tester le Projet

Ouvrez votre navigateur et allez sur :

**http://localhost:8001/docs**

C'est l'API Admin Server. Vous pouvez :
- Cliquer sur `GET /tickets/` → "Try it out" → "Execute" pour voir les tickets
- Cliquer sur `GET /stock/` pour voir le stock
- Cliquer sur `GET /alerts/` pour voir les alertes

## Voir les Logs (Optionnel)

```bash
# Tous les services
docker-compose logs -f

# Un service spécifique
docker-compose logs -f ticket-gen
docker-compose logs -f saver
```

## Arrêter le Projet

```bash
docker-compose down
```

Pour supprimer aussi les données :
```bash
docker-compose down -v
```

## Problèmes ?

### Erreur "Docker not running"
→ Lancez Docker Desktop et attendez qu'il soit prêt

### Erreur "Port already in use"
→ Fermez l'application qui utilise le port, ou changez les ports dans `docker-compose.yaml`

### Les services ne démarrent pas
```bash
# Voir les erreurs
docker-compose logs

# Redémarrer
docker-compose restart
```

