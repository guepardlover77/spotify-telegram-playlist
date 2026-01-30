# 🎵 Spotify Retro Player - Interface Web

Une interface web ultra minimaliste avec un style rétro pour contrôler votre bot Spotify Telegram.

## 📋 Fonctionnalités

- **Gros bouton central** pour basculer entre lecture/pause
- **Cadre de pendule rétro** montrant le temps restant jusqu'à la fin de la plage horaire (23h-6h)
- **Compteur d'heures d'écoute** cumulées depuis le démarrage du bot
- **Style rétro** avec deux thèmes (clair/sombre)
- **Authentification Spotify** pour contrôler votre lecture
- **Responsive design** adapté à tous les écrans
- **Animations minimalistes** et son de clic

## 🚀 Installation

### Prérequis

- Python 3.7+
- Un compte développeur Spotify
- Un serveur avec accès à `spotify.cam137.org`

### Étapes d'installation

1. **Clonez le dépôt** (ou copiez les fichiers) :
   ```bash
   git clone https://votre-repo/spotify_web_interface.git
   cd spotify_web_interface
   ```

2. **Créez un environnement virtuel** :
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Installez les dépendances** :
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurez vos identifiants Spotify** :
   - Créez une application sur [Spotify Developer Dashboard](https://developer.spotify.com/dashboard/)
   - Copiez `config.example.py` vers `config.py`
   - Éditez `config.py` avec vos identifiants

5. **Lancez le serveur** :
   ```bash
   python3 main.py
   ```

6. **Accédez à l'interface** :
   - URL locale: http://localhost:8000
   - URL publique: https://spotify.cam137.org

## 🎨 Capture d'écran

![Spotify Retro Player](screenshot.png)

*(Capture d'écran à ajouter après déploiement)*

## 📁 Structure du projet

```
/spotify_web_interface
│
├── /static
│   ├── style.css          # Style rétro minimaliste
│   ├── script.js          # Logique frontend
│   └── /sounds
│       └── click.mp3      # Son de clic
│
├── /templates
│   └── index.html         # Page principale
│
├── main.py                # Serveur FastAPI
├── config.py              # Configuration
├── requirements.txt       # Dépendances
├── deploy.sh              # Script de déploiement
└── README.md              # Ce fichier
```

## 🔧 Configuration

### config.py

```python
# Spotify API
SPOTIFY_CLIENT_ID = "votre_client_id_spotify"
SPOTIFY_CLIENT_SECRET = "votre_client_secret_spotify"
SPOTIFY_REDIRECT_URI = "https://spotify.cam137.org/callback"

# Serveur
HOST = "0.0.0.0"
PORT = 8000

# Plage horaire (23h-6h)
START_HOUR = 23
END_HOUR = 6

# Style
DEFAULT_THEME = "retro-light"  # ou "retro-dark"
```

## 🎯 Utilisation

1. **Connectez-vous avec Spotify** en cliquant sur le bouton de connexion
2. **Appuyez sur le gros bouton central** pour démarrer ou mettre en pause la lecture
3. **Basculer entre les thèmes** avec le bouton en bas à droite
4. **Visualisez le temps restant** jusqu'à la fin de la plage horaire sur le cadran
5. **Voyez votre temps d'écoute cumulé** affiché sur le bouton

## 🌐 Déploiement sur serveur

Utilisez le script `deploy.sh` pour déployer automatiquement sur votre serveur :

```bash
chmod +x deploy.sh
./deploy.sh
```

Le script configure :
- Un environnement virtuel Python
- Un service systemd pour exécuter l'application en arrière-plan
- Nginx comme proxy inverse
- Certbot pour le certificat SSL (HTTPS)

## 🔧 Développement

### Lancement en mode développement

```bash
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Structure des routes API

- `GET /` - Page d'accueil
- `GET /api/state` - État actuel (lecture/pause, temps d'écoute)
- `POST /api/play-pause` - Basculer lecture/pause
- `GET /login` - Redirection vers l'authentification Spotify
- `GET /callback` - Callback après authentification Spotify
- `GET /api/check-auth` - Vérifier l'état d'authentification

## 🎨 Personnalisation

### Couleurs

Modifiez les variables CSS dans `static/style.css` :

```css
:root {
    --primary-color: #2D4A3E;
    --secondary-color: #F5E6B8;
    --accent-color: #D4A56F;
    --text-color: #2D4A3E;
    --background-color: #F5F5DC;
}
```

### Police

L'interface utilise :
- **Press Start 2P** pour le bouton (style rétro arcade)
- **Roboto Mono** pour le reste (style monospace)

Vous pouvez changer les polices dans `templates/index.html`.

## 📊 Intégration avec le Bot Telegram

Cette interface est conçue pour être un complément au bot Telegram existant. Elle :

- **Partage la même configuration Spotify** (mêmes identifiants)
- **Utilise la même playlist** par défaut
- **Peut fonctionner indépendamment** du bot Telegram
- **N'interfère pas** avec le fonctionnement du bot

## 💡 Dépannage

### Problème : L'interface ne se connecte pas à Spotify

1. Vérifiez que vos identifiants dans `config.py` sont corrects
2. Assurez-vous que `SPOTIFY_REDIRECT_URI` est bien `https://spotify.cam137.org/callback`
3. Vérifiez que cette URI est bien configurée dans votre application Spotify Developer

### Problème : Le bouton ne répond pas

1. Vérifiez que vous êtes bien connecté à Spotify
2. Assurez-vous qu'un appareil Spotify est disponible et connecté
3. Consultez les logs du serveur pour voir les erreurs

### Problème : Le temps d'écoute n'est pas sauvegardé

1. Vérifiez que le fichier `listening_time.json` est accessible en écriture
2. Assurez-vous que l'utilisateur qui exécute le service a les permissions

## 📖 Licence

Ce projet est sous licence MIT. Voir le fichier LICENCE pour plus de détails.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :
- Ouvrir une issue pour signaler un bug ou suggérer une amélioration
- Faire un fork et soumettre une pull request
- Partager vos idées pour améliorer l'interface

## 🎉 Remerciements

- À l'équipe Spotify pour leur API
- Aux créateurs des polices Press Start 2P et Roboto Mono
- À la communauté open-source pour les outils utilisés

---

🎵 **Profitez de votre musique avec style !** 🎵