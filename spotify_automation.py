#!/usr/bin/env python3
"""
Script d'automatisation Spotify avec contrôle Telegram
Lance automatiquement une playlist de 23h à 6h (heure française)
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import schedule
import time
import asyncio
from datetime import datetime, time as dt_time
import logging
import os
import sys
from dotenv import load_dotenv
try:
    from zoneinfo import ZoneInfo  # Python 3.9+
except ImportError:
    from backports.zoneinfo import ZoneInfo  # Pour les versions antérieures

# Charger les variables d'environnement depuis .env
load_dotenv()

# Configuration du logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ==================== CONFIGURATION ====================
# Les identifiants sont chargés depuis les variables d'environnement
# Créez un fichier .env à partir de .env.example

# Spotify API
SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
SPOTIFY_REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI", "http://127.0.0.1:8888/callback")
PLAYLIST_URI = os.getenv("SPOTIFY_PLAYLIST_URI")

# Telegram Bot
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")  # Optionnel : pour restreindre l'accès

# Horaires
HEURE_DEBUT = dt_time(int(os.getenv("HEURE_DEBUT", "23")), 0)  # 23h00 (heure française)
HEURE_FIN = dt_time(int(os.getenv("HEURE_FIN", "6")), 0)       # 6h00 (heure française)
TIMEZONE = ZoneInfo("Europe/Paris")  # Timezone française

# Vérification des variables obligatoires
def check_config():
    """Vérifie que toutes les variables obligatoires sont définies"""
    missing = []
    if not SPOTIFY_CLIENT_ID:
        missing.append("SPOTIFY_CLIENT_ID")
    if not SPOTIFY_CLIENT_SECRET:
        missing.append("SPOTIFY_CLIENT_SECRET")
    if not PLAYLIST_URI:
        missing.append("SPOTIFY_PLAYLIST_URI")
    if not TELEGRAM_BOT_TOKEN:
        missing.append("TELEGRAM_BOT_TOKEN")

    if missing:
        logger.error("❌ Variables d'environnement manquantes:")
        for var in missing:
            logger.error(f"   - {var}")
        logger.error("Créez un fichier .env à partir de .env.example")
        sys.exit(1)

check_config()
# ======================================================

class SpotifyAutomation:
    def __init__(self):
        """Initialise le gestionnaire Spotify"""
        self.sp = None
        self.device_id = None
        self.is_playing = False
        self.manual_mode = False
        self._init_spotify()
        
    def _init_spotify(self):
        """Initialise la connexion Spotify"""
        try:
            scope = "user-read-playback-state user-modify-playback-state user-read-currently-playing"
            self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
                client_id=SPOTIFY_CLIENT_ID,
                client_secret=SPOTIFY_CLIENT_SECRET,
                redirect_uri=SPOTIFY_REDIRECT_URI,
                scope=scope
            ))
            logger.info("✅ Connexion Spotify établie")
            self._get_active_device()
        except Exception as e:
            logger.error(f"❌ Erreur connexion Spotify: {e}")
    
    def _get_active_device(self):
        """Récupère l'appareil actif ou le premier disponible"""
        try:
            devices = self.sp.devices()
            if devices['devices']:
                # Prendre l'appareil actif ou le premier disponible
                active = next((d for d in devices['devices'] if d['is_active']), None)
                device = active or devices['devices'][0]
                self.device_id = device['id']
                logger.info(f"📱 Appareil: {device['name']}")
                return True
            else:
                logger.warning("⚠️ Aucun appareil Spotify actif")
                return False
        except Exception as e:
            logger.error(f"❌ Erreur récupération appareil: {e}")
            return False
    
    def play_playlist(self):
        """Lance la lecture de la playlist"""
        try:
            if not self.device_id:
                if not self._get_active_device():
                    return False, "Aucun appareil Spotify disponible"
            
            self.sp.start_playback(
                device_id=self.device_id,
                context_uri=PLAYLIST_URI
            )
            self.sp.shuffle(True, device_id=self.device_id)
            self.is_playing = True
            logger.info("▶️ Playlist lancée")
            return True, "Playlist lancée avec succès"
        except Exception as e:
            logger.error(f"❌ Erreur lecture: {e}")
            return False, f"Erreur: {str(e)}"
    
    def pause_playback(self):
        """Met en pause la lecture"""
        try:
            self.sp.pause_playback(device_id=self.device_id)
            self.is_playing = False
            logger.info("⏸️ Lecture en pause")
            return True, "Lecture mise en pause"
        except Exception as e:
            logger.error(f"❌ Erreur pause: {e}")
            return False, f"Erreur: {str(e)}"
    
    def resume_playback(self):
        """Reprend la lecture"""
        try:
            self.sp.start_playback(device_id=self.device_id)
            self.is_playing = True
            logger.info("▶️ Lecture reprise")
            return True, "Lecture reprise"
        except Exception as e:
            logger.error(f"❌ Erreur reprise: {e}")
            return False, f"Erreur: {str(e)}"
    
    def next_track(self):
        """Passe à la piste suivante"""
        try:
            self.sp.next_track(device_id=self.device_id)
            logger.info("⏭️ Piste suivante")
            return True, "Piste suivante"
        except Exception as e:
            return False, f"Erreur: {str(e)}"
    
    def previous_track(self):
        """Revient à la piste précédente"""
        try:
            self.sp.previous_track(device_id=self.device_id)
            logger.info("⏮️ Piste précédente")
            return True, "Piste précédente"
        except Exception as e:
            return False, f"Erreur: {str(e)}"
    
    def get_current_track(self):
        """Récupère les infos de la piste en cours"""
        try:
            current = self.sp.current_playback()
            if current and current['item']:
                track = current['item']
                artists = ", ".join([artist['name'] for artist in track['artists']])
                return f"🎵 {track['name']} - {artists}"
            return "Aucune lecture en cours"
        except Exception as e:
            return f"Erreur: {str(e)}"
    
    def set_volume(self, volume):
        """Définit le volume (0-100)"""
        try:
            self.sp.volume(volume, device_id=self.device_id)
            return True, f"Volume réglé à {volume}%"
        except Exception as e:
            return False, f"Erreur: {str(e)}"


# Instance globale
spotify = SpotifyAutomation()

# ==================== PLANIFICATION AUTOMATIQUE ====================

def est_heure_lecture():
    """Vérifie si on est dans la plage horaire de lecture (heure française)"""
    maintenant = datetime.now(TIMEZONE).time()
    
    if HEURE_DEBUT < HEURE_FIN:
        # Cas normal (ex: 10h à 18h)
        return HEURE_DEBUT <= maintenant <= HEURE_FIN
    else:
        # Cas qui traverse minuit (ex: 23h à 6h)
        # On est dans la plage si : maintenant >= 23h OU maintenant <= 6h
        return maintenant >= HEURE_DEBUT or maintenant <= HEURE_FIN

def lancer_automatique():
    """Lance automatiquement la playlist si pas en mode manuel"""
    heure_actuelle = datetime.now(TIMEZONE).strftime('%H:%M')
    logger.info(f"🕐 Vérification lancement automatique à {heure_actuelle} (Europe/Paris)")
    
    if spotify.manual_mode:
        logger.info("🔧 Mode manuel activé - lancement automatique annulé")
        return
    
    if not est_heure_lecture():
        logger.info("⏰ Hors plage horaire - pas de lancement")
        return
    
    logger.info("🕐 Lancement automatique programmé")
    success, msg = spotify.play_playlist()
    if success:
        logger.info("✅ Lancement automatique réussi")
    else:
        logger.error(f"❌ Échec lancement auto: {msg}")

def arreter_automatique():
    """Arrête automatiquement la playlist"""
    heure_actuelle = datetime.now(TIMEZONE).strftime('%H:%M')
    logger.info(f"🕐 Vérification arrêt automatique à {heure_actuelle} (Europe/Paris)")
    
    if spotify.manual_mode:
        logger.info("🔧 Mode manuel activé - arrêt automatique annulé")
        return
    
    if not spotify.is_playing:
        logger.info("⏸️ Aucune lecture en cours - pas d'arrêt nécessaire")
        return
    
    logger.info("🕐 Arrêt automatique programmé")
    success, msg = spotify.pause_playback()
    if success:
        logger.info("✅ Arrêt automatique réussi")
    else:
        logger.error(f"❌ Échec arrêt auto: {msg}")

# ==================== BOT TELEGRAM ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /start"""
    message = """
🎵 *Bot Spotify Automation*

*Commandes disponibles :*
/play - Lance la playlist
/pause - Met en pause
/resume - Reprend la lecture
/next - Piste suivante
/prev - Piste précédente
/current - Piste en cours
/volume <0-100> - Régler le volume
/status - État actuel
/manual - Active le mode manuel
/auto - Désactive le mode manuel
/help - Affiche cette aide

*Programmation :*
• Lecture automatique : 23h00 - 6h00 (heure française)
• Mode actuel : {}
• Timezone : Europe/Paris
    """.format("Manuel" if spotify.manual_mode else "Automatique")
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def play_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lance la playlist"""
    success, msg = spotify.play_playlist()
    emoji = "✅" if success else "❌"
    await update.message.reply_text(f"{emoji} {msg}")

async def pause_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Met en pause"""
    success, msg = spotify.pause_playback()
    emoji = "✅" if success else "❌"
    await update.message.reply_text(f"{emoji} {msg}")

async def resume_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reprend la lecture"""
    success, msg = spotify.resume_playback()
    emoji = "✅" if success else "❌"
    await update.message.reply_text(f"{emoji} {msg}")

async def next_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Piste suivante"""
    success, msg = spotify.next_track()
    emoji = "✅" if success else "❌"
    await update.message.reply_text(f"{emoji} {msg}")

async def prev_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Piste précédente"""
    success, msg = spotify.previous_track()
    emoji = "✅" if success else "❌"
    await update.message.reply_text(f"{emoji} {msg}")

async def current_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Affiche la piste en cours"""
    info = spotify.get_current_track()
    await update.message.reply_text(info)

async def volume_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Règle le volume"""
    try:
        if not context.args:
            await update.message.reply_text("Usage: /volume <0-100>")
            return
        
        volume = int(context.args[0])
        if not 0 <= volume <= 100:
            await update.message.reply_text("Le volume doit être entre 0 et 100")
            return
        
        success, msg = spotify.set_volume(volume)
        emoji = "✅" if success else "❌"
        await update.message.reply_text(f"{emoji} {msg}")
    except ValueError:
        await update.message.reply_text("Valeur invalide. Usage: /volume <0-100>")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Affiche le statut"""
    status = f"""
📊 *État du système*

Mode: {"Manuel 🔧" if spotify.manual_mode else "Automatique ⏰"}
Lecture: {"En cours ▶️" if spotify.is_playing else "En pause ⏸️"}
Appareil: {spotify.device_id or "Aucun"}
Heure (Paris): {datetime.now(TIMEZONE).strftime('%H:%M:%S')}
Plage horaire: {HEURE_DEBUT.strftime('%H:%M')} - {HEURE_FIN.strftime('%H:%M')} (Europe/Paris)
Dans plage: {"Oui ✅" if est_heure_lecture() else "Non ❌"}

Piste: {spotify.get_current_track()}
    """
    await update.message.reply_text(status, parse_mode='Markdown')

async def manual_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Active le mode manuel"""
    spotify.manual_mode = True
    await update.message.reply_text("🔧 Mode manuel activé. L'automatisation est désactivée.")

async def auto_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Désactive le mode manuel"""
    spotify.manual_mode = False
    await update.message.reply_text("⏰ Mode automatique activé. La planification reprend.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Affiche l'aide"""
    await start(update, context)

# ==================== FONCTION PRINCIPALE ====================

def run_scheduler():
    """Lance le planificateur dans un thread séparé"""
    # Programme le démarrage automatique à 23h (heure française)
    schedule.every().day.at("23:00").do(lancer_automatique)
    
    # Programme l'arrêt automatique à 6h (heure française)
    schedule.every().day.at("06:00").do(arreter_automatique)
    
    logger.info("📅 Planification configurée (heure française):")
    logger.info(f"  • Démarrage: {HEURE_DEBUT.strftime('%H:%M')} (Europe/Paris)")
    logger.info(f"  • Arrêt: {HEURE_FIN.strftime('%H:%M')} (Europe/Paris)")
    logger.info(f"  • Timezone: {TIMEZONE}")
    
    while True:
        schedule.run_pending()
        time.sleep(60)  # Vérifie toutes les minutes

def main():
    """Fonction principale"""
    logger.info("🚀 Démarrage du bot Spotify Automation")

    # Créer l'application Telegram
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Ajouter les gestionnaires de commandes
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("play", play_command))
    application.add_handler(CommandHandler("pause", pause_command))
    application.add_handler(CommandHandler("resume", resume_command))
    application.add_handler(CommandHandler("next", next_command))
    application.add_handler(CommandHandler("prev", prev_command))
    application.add_handler(CommandHandler("current", current_command))
    application.add_handler(CommandHandler("volume", volume_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("manual", manual_command))
    application.add_handler(CommandHandler("auto", auto_command))

    # Lancer le planificateur dans un thread séparé
    import threading
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()

    # Si on est dans la plage horaire au démarrage et pas en mode manuel, lancer la playlist
    if est_heure_lecture() and not spotify.manual_mode:
        logger.info("⏰ Dans la plage horaire, lancement initial...")
        spotify.play_playlist()
    elif est_heure_lecture() and spotify.manual_mode:
        logger.info("⏰ Dans la plage horaire mais en mode manuel - pas de lancement automatique")
    else:
        logger.info("⏰ Hors plage horaire - pas de lancement")

    # Démarrer le bot
    logger.info("🤖 Bot Telegram démarré")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
