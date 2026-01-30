# Spotify Telegram Playlist Bot

Bot d'automatisation Spotify controlable via Telegram. Lance automatiquement une playlist pendant une plage horaire configurable (par defaut 23h-6h).

## Fonctionnalites

- **Automatisation nocturne** : Lance et arrete automatiquement une playlist Spotify selon un horaire configure
- **Controle Telegram** : Commandes pour play/pause, volume, piste suivante/precedente
- **Mode manuel** : Desactive l'automatisation pour un controle total
- **Interface web** (optionnel) : Dashboard retro pour controler la lecture

## Prerequis

- Python 3.8+
- Compte Spotify **Premium** (requis pour controler la lecture)
- Un bot Telegram (via @BotFather)

## Installation

### 1. Cloner le repository

```bash
git clone https://github.com/VOTRE_USERNAME/spotify-telegram-playlist.git
cd spotify-telegram-playlist
```

### 2. Creer l'environnement virtuel

```bash
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Installer les dependances

```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

```bash
cp .env.example .env
```

Editez le fichier `.env` avec vos identifiants (voir section Configuration).

## Configuration

### Creer une application Spotify

1. Allez sur [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Cliquez sur **Create App**
3. Remplissez les informations :
   - **App name** : Spotify Automation
   - **Redirect URI** : `http://127.0.0.1:8888/callback`
4. Notez le **Client ID** et **Client Secret**

### Creer un bot Telegram

1. Ouvrez Telegram et cherchez `@BotFather`
2. Envoyez `/newbot` et suivez les instructions
3. Notez le **token** fourni

### Trouver l'URI de votre playlist

Option 1 : Utilisez le script utilitaire
```bash
python playlist_finder.py
```

Option 2 : Dans Spotify, clic droit sur la playlist > Partager > Copier l'URI

### Configurer .env

```env
SPOTIFY_CLIENT_ID=votre_client_id
SPOTIFY_CLIENT_SECRET=votre_client_secret
SPOTIFY_REDIRECT_URI=http://127.0.0.1:8888/callback
SPOTIFY_PLAYLIST_URI=spotify:playlist:xxxxxxxxxxxxx

TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz

# Optionnel
TELEGRAM_CHAT_ID=votre_chat_id
HEURE_DEBUT=23
HEURE_FIN=6
```

## Utilisation

### Lancer le bot

```bash
python spotify_automation.py
```

Lors de la premiere execution, une fenetre s'ouvrira pour autoriser l'acces Spotify. Suivez les instructions.

**Important** : Un appareil Spotify doit etre actif (ouvrez l'app et lancez une chanson puis pause).

### Commandes Telegram

| Commande | Description |
|----------|-------------|
| `/start` | Affiche l'aide et le statut |
| `/play` | Lance la playlist |
| `/pause` | Met en pause |
| `/resume` | Reprend la lecture |
| `/next` | Piste suivante |
| `/prev` | Piste precedente |
| `/current` | Affiche la piste en cours |
| `/volume <0-100>` | Regle le volume |
| `/status` | Etat du systeme |
| `/manual` | Desactive l'automatisation |
| `/auto` | Active l'automatisation |

## Deploiement

### Avec systemd (Linux)

Creez `/etc/systemd/system/spotify-bot.service` :

```ini
[Unit]
Description=Spotify Telegram Bot
After=network.target

[Service]
Type=simple
User=votre_user
WorkingDirectory=/chemin/vers/spotify-telegram-playlist
ExecStart=/chemin/vers/venv/bin/python spotify_automation.py
Restart=always
RestartSec=10
EnvironmentFile=/chemin/vers/spotify-telegram-playlist/.env

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable spotify-bot
sudo systemctl start spotify-bot
```

### Avec Docker (optionnel)

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "spotify_automation.py"]
```

```bash
docker build -t spotify-bot .
docker run -d --env-file .env spotify-bot
```

### Avec tmux/screen

```bash
tmux new -s spotify-bot
python spotify_automation.py
# Ctrl+B puis D pour detacher
# tmux attach -t spotify-bot pour reattacher
```

## Interface Web (optionnel)

Une interface web retro est disponible dans `spotify_web_interface/`.

```bash
cd spotify_web_interface
pip install -r requirements.txt
python main.py
```

Accessible sur `http://localhost:8000`

## Depannage

### "No active device found"
- Ouvrez Spotify sur un appareil
- Lancez une chanson puis mettez en pause
- Reessayez

### "Invalid client"
- Verifiez Client ID et Client Secret dans `.env`
- Verifiez que le Redirect URI est configure dans le dashboard Spotify

### Token Spotify expire
- Supprimez le fichier `.cache`
- Relancez le script

### Le bot ne repond pas
- Verifiez que le script tourne
- Verifiez le token Telegram avec @BotFather

## Structure du projet

```
spotify-telegram-playlist/
├── spotify_automation.py    # Bot principal
├── requirements.txt         # Dependances Python
├── .env.example            # Template de configuration
├── .gitignore              # Fichiers ignores par Git
├── playlist_finder.py      # Utilitaire pour trouver les playlists
├── test_config.py          # Test de la configuration
├── start.sh                # Script de demarrage Linux/Mac
├── start.bat               # Script de demarrage Windows
└── spotify_web_interface/  # Interface web optionnelle
    ├── main.py
    ├── config.py
    └── ...
```

## Licence

MIT

## Securite

- Ne commitez **jamais** votre fichier `.env`
- Regenerez vos tokens si vous les avez exposes accidentellement
- Utilisez `TELEGRAM_CHAT_ID` pour restreindre l'acces au bot
