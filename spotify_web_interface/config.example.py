# Configuration pour l'interface web Spotify
# Copiez ce fichier vers config.py et remplissez avec vos vraies valeurs

# ==================== SPOTIFY API ====================
# Obtenez vos identifiants sur : https://developer.spotify.com/dashboard

SPOTIFY_CLIENT_ID = "votre_client_id_spotify"
SPOTIFY_CLIENT_SECRET = "votre_client_secret_spotify"
SPOTIFY_REDIRECT_URI = "https://spotify.cam137.org/callback"

# URI de votre playlist (optionnel - utilise la playlist par défaut si non spécifié)
# Format : spotify:playlist:37i9dQZF1DXcBWIGoYBM5M
PLAYLIST_URI = "spotify:playlist:VOTRE_PLAYLIST_ID"

# ==================== SERVEUR ====================

# Adresse et port du serveur
HOST = "0.0.0.0"  # Écoute sur toutes les interfaces
PORT = 8000       # Port du serveur

# URL publique (pour le callback Spotify)
PUBLIC_URL = "https://spotify.cam137.org"

# ==================== HORAIRES ====================

# Définissez vos heures de lecture automatique (format 24h)
START_HOUR = 23  # 23h00 (11 PM)
END_HOUR = 6     # 6h00 (6 AM)

# ==================== STYLE ====================

# Thème par défaut : "retro-light" ou "retro-dark"
DEFAULT_THEME = "retro-light"

# ==================== FICHIERS DE DONNÉES ====================

# Fichier pour stocker le temps d'écoute cumulé
LISTENING_TIME_FILE = "listening_time.json"

# Fichier pour stocker le token Spotify
TOKEN_FILE = ".spotify_token"

# ==================== OPTIONS AVANCÉES ====================

# Volume par défaut au démarrage (0-100, None pour garder le volume actuel)
DEFAULT_VOLUME = None

# Activer le mode aléatoire (shuffle) au démarrage
SHUFFLE_MODE = True

# Nom de l'appareil préféré (None pour utiliser le premier disponible)
PREFERRED_DEVICE = None  # ou "Mon ordinateur"

# ==================== LOGGING ====================

# Niveau de logging : DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = "INFO"