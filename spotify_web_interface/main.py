from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import uvicorn
import json
import os
from datetime import datetime
from typing import Optional
import logging
from pathlib import Path

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Charger la configuration
try:
    from config import (
        SPOTIFY_CLIENT_ID,
        SPOTIFY_CLIENT_SECRET,
        SPOTIFY_REDIRECT_URI,
        HOST,
        PORT,
        START_HOUR,
        END_HOUR,
        DEFAULT_THEME,
        LISTENING_TIME_FILE,
        TOKEN_FILE
    )
except ImportError as e:
    logger.error(f"Erreur de configuration: {e}")
    raise

# Initialisation de l'application
app = FastAPI(title="Spotify Retro Player API")

# Configuration des templates
templates = Jinja2Templates(directory="templates")

# Montage des fichiers statiques
app.mount("/static", StaticFiles(directory="static"), name="static")

# Modèles Pydantic
class PlayPauseRequest(BaseModel):
    action: str  # 'play' ou 'pause'

class StateResponse(BaseModel):
    is_playing: bool
    listening_time: int  # en secondes
    current_track: Optional[str] = None

# Gestion de l'authentification Spotify
class SpotifyManager:
    def __init__(self):
        self.sp = None
        self._init_spotify()
        self.device_id = None
        self._get_active_device()

    def _init_spotify(self):
        """Initialise la connexion Spotify"""
        try:
            scope = "user-read-playback-state user-modify-playback-state user-read-currently-playing"
            auth_manager = SpotifyOAuth(
                client_id=SPOTIFY_CLIENT_ID,
                client_secret=SPOTIFY_CLIENT_SECRET,
                redirect_uri=SPOTIFY_REDIRECT_URI,
                scope=scope,
                cache_path=TOKEN_FILE
            )
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            logger.info("✅ Connexion Spotify établie")
        except Exception as e:
            logger.error(f"❌ Erreur connexion Spotify: {e}")
            raise

    def _get_active_device(self):
        """Récupère l'appareil actif"""
        try:
            devices = self.sp.devices()
            if devices['devices']:
                active = next((d for d in devices['devices'] if d['is_active']), None)
                self.device_id = active['id'] if active else devices['devices'][0]['id']
                logger.info(f"📱 Appareil Spotify: {self.device_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"❌ Erreur récupération appareil: {e}")
            return False

    def play_playlist(self, playlist_uri="spotify:playlist:1eKz2bY3P3yzpxfQrMCb2Q"):
        """Lance la lecture de la playlist"""
        try:
            if not self.device_id and not self._get_active_device():
                return False, "Aucun appareil disponible"

            self.sp.start_playback(device_id=self.device_id, context_uri=playlist_uri)
            self.sp.shuffle(True, device_id=self.device_id)
            logger.info("▶️ Lecture démarrée")
            return True, "Lecture démarrée"
        except Exception as e:
            logger.error(f"❌ Erreur lecture: {e}")
            return False, str(e)

    def pause_playback(self):
        """Met en pause la lecture"""
        try:
            self.sp.pause_playback(device_id=self.device_id)
            logger.info("⏸️ Lecture en pause")
            return True, "Lecture en pause"
        except Exception as e:
            logger.error(f"❌ Erreur pause: {e}")
            return False, str(e)

    def resume_playback(self):
        """Reprend la lecture"""
        try:
            self.sp.start_playback(device_id=self.device_id)
            logger.info("▶️ Lecture reprise")
            return True, "Lecture reprise"
        except Exception as e:
            logger.error(f"❌ Erreur reprise: {e}")
            return False, str(e)

    def get_current_playback(self):
        """Récupère l'état actuel de la lecture"""
        try:
            playback = self.sp.current_playback()
            if playback and playback['is_playing']:
                track = playback['item']
                artists = ", ".join([artist['name'] for artist in track['artists']])
                return True, f"{track['name']} - {artists}"
            return False, None
        except Exception as e:
            logger.error(f"❌ Erreur récupération état: {e}")
            return False, None

# Gestion du temps d'écoute
class ListeningTimeManager:
    def __init__(self, file_path):
        self.file_path = file_path
        self.listening_time = 0
        self._load()

    def _load(self):
        """Charge le temps d'écoute depuis le fichier"""
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r') as f:
                    data = json.load(f)
                    self.listening_time = data.get('listening_time', 0)
            else:
                self.listening_time = 0
        except Exception as e:
            logger.error(f"❌ Erreur chargement temps d'écoute: {e}")
            self.listening_time = 0

    def _save(self):
        """Sauvegarde le temps d'écoute dans le fichier"""
        try:
            with open(self.file_path, 'w') as f:
                json.dump({'listening_time': self.listening_time}, f)
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde temps d'écoute: {e}")

    def add_time(self, seconds):
        """Ajoute du temps d'écoute"""
        self.listening_time += seconds
        self._save()

    def get_time(self):
        """Retourne le temps d'écoute actuel"""
        return self.listening_time

# Initialisation des managers
spotify_manager = SpotifyManager()
listening_time_manager = ListeningTimeManager(LISTENING_TIME_FILE)

# Routes API
@app.get("/")
async def read_root(request: Request):
    """Page d'accueil"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/state")
async def get_state():
    """Retourne l'état actuel"""
    is_playing, current_track = spotify_manager.get_current_playback()
    return JSONResponse(content={
        "is_playing": is_playing,
        "listening_time": listening_time_manager.get_time(),
        "current_track": current_track
    })

@app.post("/api/play-pause")
async def play_pause(request: PlayPauseRequest):
    """Basculer lecture/pause"""
    if request.action == "play":
        success, msg = spotify_manager.play_playlist()
        if success:
            # Démarrer le suivi du temps
            listening_time_manager.add_time(0)  # Juste pour sauvegarder l'état
    else:
        success, msg = spotify_manager.pause_playback()

    if not success:
        raise HTTPException(status_code=500, detail=msg)

    is_playing, current_track = spotify_manager.get_current_playback()
    return JSONResponse(content={
        "is_playing": is_playing,
        "listening_time": listening_time_manager.get_time(),
        "current_track": current_track
    })

@app.get("/login")
async def login():
    """Redirige vers l'authentification Spotify"""
    auth_url = spotify_manager.sp.auth_manager.get_authorize_url()
    return RedirectResponse(auth_url)

@app.get("/callback")
async def callback(code: str):
    """Callback après authentification Spotify"""
    try:
        token_info = spotify_manager.sp.auth_manager.get_access_token(code)
        return RedirectResponse("/")
    except Exception as e:
        logger.error(f"❌ Erreur callback: {e}")
        raise HTTPException(status_code=500, detail="Erreur d'authentification")

# Route pour vérifier si l'utilisateur est connecté
@app.get("/api/check-auth")
async def check_auth():
    """Vérifie si l'utilisateur est authentifié"""
    try:
        # Vérifier si nous avons un token valide
        token_info = spotify_manager.sp.auth_manager.get_cached_token()
        if token_info and not spotify_manager.sp.auth_manager.is_token_expired(token_info):
            return JSONResponse(content={"authenticated": True})
        return JSONResponse(content={"authenticated": False})
    except Exception as e:
        logger.error(f"❌ Erreur vérification auth: {e}")
        return JSONResponse(content={"authenticated": False})

if __name__ == "__main__":
    logger.info("🚀 Démarrage du serveur FastAPI...")
    logger.info(f"📍 Adresse: http://{HOST}:{PORT}")
    logger.info(f"🌐 URL publique: https://spotify.cam137.org")
    
    # Créer le répertoire pour les fichiers de données si nécessaire
    Path(LISTENING_TIME_FILE).touch(exist_ok=True)
    
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=True,
        log_level="info"
    )