# Guide de Partage du Projet

Ce guide explique comment mettre ce projet en ligne pour le partager avec un ami, et comment votre ami peut le lancer sur son ordinateur.

## Partie 1 : Mettre le projet sur GitHub (Pour vous)

Comme le code est déjà prêt localement, voici comment le mettre en ligne :

1.  **Créer un compte GitHub** (si ce n'est pas déjà fait) sur [github.com](https://github.com/).
2.  **Créer un nouveau dépôt** :
    *   Allez sur [github.com/new](https://github.com/new).
    *   Donnez un nom au dépôt (ex: `shop-data-pipeline`).
    *   Choisissez **Private** (Privé) si vous voulez que seul votre ami y ait accès.
    *   **Ne cochez rien** dans la section "Initialize this repository with" (pas de README, pas de .gitignore, car on les a déjà).
    *   Cliquez sur **Create repository**.

3.  **Pousser le code** :
    Une fois le dépôt créé, GitHub vous montrera des commandes. Copiez et exécutez celles sous le titre **"…or push an existing repository from the command line"** dans votre terminal (PowerShell ou CMD) à la racine de ce dossier. Elles ressembleront à ceci :

    ```powershell
    git remote add origin https://github.com/VOTRE_NOM_UTILISATEUR/shop-data-pipeline.git
    git branch -M main
    git push -u origin main
    ```

4.  **Inviter votre ami** :
    *   Allez dans l'onglet **Settings** de votre dépôt GitHub.
    *   Cliquez sur **Collaborators** dans le menu de gauche.
    *   Cliquez sur **Add people**.
    *   Entrez l'email ou le nom d'utilisateur GitHub de votre ami.
    *   Il recevra une invitation par email qu'il devra accepter.

---

## Partie 2 : Lancer le projet (Pour votre ami)

Une fois que votre ami a accepté l'invitation, voici ce qu'il doit faire sur son ordinateur :

### Pré-requis
Il doit avoir installé :
*   **Git** : [git-scm.com](https://git-scm.com/)
*   **Docker Desktop** : [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop)

### Installation et Lancement

1.  **Récupérer le code** :
    Ouvrir un terminal et lancer :
    ```powershell
    git clone https://github.com/VOTRE_NOM_UTILISATEUR/shop-data-pipeline.git
    cd shop-data-pipeline
    ```

2.  **Lancer l'application** :
    Ce projet utilise Docker, donc c'est très simple. Dans le dossier du projet :
    ```powershell
    docker-compose up --build
    ```
    *(Cette commande va télécharger et installer tout le nécessaire automatiquement).*

3.  **Tester** :
    Le projet devrait être accessible (voir `EXPLICATION.md` ou `README.md` pour les URLs spécifiques, souvent `localhost:8000` etc.).

### Problèmes courants
*   Si Docker n'est pas lancé, la commande échouera. Assurez-vous que Docker Desktop tourne.
*   Si des erreurs de port apparaissent, vérifiez que rien d'autre ne tourne sur les ports utilisés.
