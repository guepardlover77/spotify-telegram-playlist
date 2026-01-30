#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script d'installation automatique pour Spotify Automation Bot
Facilite la configuration initiale
Compatible Windows/Linux/Mac
"""

import os
import sys
import subprocess

def print_header(text):
    """Affiche un en-tete formate"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def install_dependencies():
    """Installe les dependances Python"""
    print_header("Installation des dependances")

    try:
        print("Installation en cours...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "--upgrade"])
        print("[OK] Dependances installees avec succes")
        return True
    except subprocess.CalledProcessError:
        print("[ERREUR] Erreur lors de l'installation des dependances")
        return False

def get_spotify_config():
    """Demande la configuration Spotify"""
    print_header("Configuration Spotify")

    print("Pour obtenir vos identifiants Spotify:")
    print("1. Allez sur https://developer.spotify.com/dashboard")
    print("2. Creez une nouvelle application")
    print("3. Notez le Client ID et Client Secret")
    print("4. Ajoutez http://127.0.0.1:8888/callback dans Redirect URIs")
    print("   (Utilisez 127.0.0.1 au lieu de localhost)\n")

    client_id = input("Client ID: ").strip()
    client_secret = input("Client Secret: ").strip()

    print("\nPour obtenir l'URI de votre playlist:")
    print("- Clic droit sur playlist -> Partager -> Copier le lien")
    print("- Ou utilisez: python playlist_finder.py\n")

    playlist_uri = input("URI de la playlist: ").strip()

    # Convertir URL en URI si necessaire
    if playlist_uri.startswith("https://open.spotify.com/playlist/"):
        playlist_id = playlist_uri.split("/")[-1].split("?")[0]
        playlist_uri = f"spotify:playlist:{playlist_id}"
        print(f"[OK] Converti en URI: {playlist_uri}")

    return {
        'client_id': client_id,
        'client_secret': client_secret,
        'playlist_uri': playlist_uri
    }

def get_telegram_config():
    """Demande la configuration Telegram"""
    print_header("Configuration Telegram")

    print("Pour creer un bot Telegram:")
    print("1. Cherchez @BotFather sur Telegram")
    print("2. Envoyez /newbot")
    print("3. Suivez les instructions")
    print("4. Notez le token fourni\n")

    bot_token = input("Token du bot Telegram: ").strip()

    print("\n(Optionnel) Pour restreindre l'acces au bot:")
    print("- Cherchez @userinfobot sur Telegram")
    print("- Il vous donnera votre Chat ID\n")

    chat_id = input("Chat ID (laissez vide pour aucune restriction): ").strip()

    return {
        'bot_token': bot_token,
        'chat_id': chat_id if chat_id else ""
    }

def get_schedule_config():
    """Demande la configuration des horaires"""
    print_header("Configuration des horaires")

    print("Definissez les horaires de lecture automatique (format 24h)")
    print("Par defaut: 23:00 - 06:00\n")

    use_default = input("Utiliser les horaires par defaut? (O/n): ").strip().lower()

    if use_default in ['n', 'non', 'no']:
        heure_debut = input("Heure de debut (ex: 23): ").strip()
        heure_fin = input("Heure de fin (ex: 6): ").strip()

        try:
            h_debut = int(heure_debut)
            h_fin = int(heure_fin)
        except:
            print("[ATTENTION] Format invalide, utilisation des horaires par defaut")
            h_debut, h_fin = 23, 6
    else:
        h_debut, h_fin = 23, 6

    return {
        'heure_debut': h_debut,
        'heure_fin': h_fin
    }

def create_env_file(spotify_config, telegram_config, schedule_config):
    """Cree le fichier .env avec la configuration"""
    print_header("Creation du fichier .env")

    env_content = f"""# Configuration Spotify Telegram Playlist Bot
# Genere par install.py

# Spotify API
SPOTIFY_CLIENT_ID={spotify_config['client_id']}
SPOTIFY_CLIENT_SECRET={spotify_config['client_secret']}
SPOTIFY_REDIRECT_URI=http://127.0.0.1:8888/callback
SPOTIFY_PLAYLIST_URI={spotify_config['playlist_uri']}

# Telegram Bot
TELEGRAM_BOT_TOKEN={telegram_config['bot_token']}
TELEGRAM_CHAT_ID={telegram_config['chat_id']}

# Horaires
HEURE_DEBUT={schedule_config['heure_debut']}
HEURE_FIN={schedule_config['heure_fin']}
"""

    try:
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(env_content)

        print("[OK] Fichier .env cree avec succes")
        print("[INFO] Ce fichier contient vos credentials - ne le commitez jamais!")
        return True

    except Exception as e:
        print(f"[ERREUR] Erreur lors de la creation: {e}")
        return False

def main():
    """Fonction principale"""
    print("""
======================================================================

         SPOTIFY AUTOMATION BOT - INSTALLATION

          Installation et configuration automatique

======================================================================
    """)

    print("Ce script va vous guider dans l'installation et la configuration.")
    print("Appuyez sur Ctrl+C a tout moment pour annuler.\n")

    try:
        # 1. Installer les dependances
        if not install_dependencies():
            print("\n[ERREUR] Installation echouee")
            return

        # 2. Configurer Spotify
        spotify_config = get_spotify_config()

        # 3. Configurer Telegram
        telegram_config = get_telegram_config()

        # 4. Configurer les horaires
        schedule_config = get_schedule_config()

        # 5. Creer le fichier .env
        if not create_env_file(spotify_config, telegram_config, schedule_config):
            print("\n[ERREUR] Configuration echouee")
            return

        # Resume final
        print_header("INSTALLATION TERMINEE")

        print("Configuration:")
        print(f"  Playlist: {spotify_config['playlist_uri']}")
        print(f"  Bot: configure")
        print(f"  Horaires: {schedule_config['heure_debut']}h -> {schedule_config['heure_fin']}h")

        print("\nProchaines etapes:")
        print("  1. Assurez-vous qu'un appareil Spotify est actif")
        print("  2. Lancez le bot avec: python spotify_automation.py")
        print("  3. Ou utilisez: start.sh (Linux/Mac) ou start.bat (Windows)")

        print("\nPour plus d'informations, consultez README.md")

        print("\nBonne automatisation musicale!")

    except KeyboardInterrupt:
        print("\n\nInstallation annulee par l'utilisateur")
    except Exception as e:
        print(f"\n[ERREUR] Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
