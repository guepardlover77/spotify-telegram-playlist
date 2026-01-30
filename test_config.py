#!/usr/bin/env python3
"""
Script de test pour vérifier la configuration
Utilisez ce script pour tester votre configuration avant de lancer le bot complet
"""

import sys

def test_imports():
    """Test des imports Python"""
    print("🔍 Test des imports...")
    try:
        import spotipy
        print("  ✅ spotipy installé")
    except ImportError:
        print("  ❌ spotipy manquant. Installez avec: pip install spotipy")
        return False
    
    try:
        import telegram
        print("  ✅ python-telegram-bot installé")
    except ImportError:
        print("  ❌ python-telegram-bot manquant. Installez avec: pip install python-telegram-bot")
        return False
    
    try:
        import schedule
        print("  ✅ schedule installé")
    except ImportError:
        print("  ❌ schedule manquant. Installez avec: pip install schedule")
        return False
    
    return True

def test_spotify():
    """Test de la connexion Spotify"""
    print("\n🎵 Test Spotify...")
    try:
        from spotify_automation import SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, PLAYLIST_URI
        
        if SPOTIFY_CLIENT_ID == "VOTRE_CLIENT_ID":
            print("  ❌ Client ID non configuré")
            print("     → Modifiez SPOTIFY_CLIENT_ID dans le script")
            return False
        
        if SPOTIFY_CLIENT_SECRET == "VOTRE_CLIENT_SECRET":
            print("  ❌ Client Secret non configuré")
            print("     → Modifiez SPOTIFY_CLIENT_SECRET dans le script")
            return False
        
        if "VOTRE_PLAYLIST_ID" in PLAYLIST_URI:
            print("  ❌ Playlist URI non configurée")
            print("     → Modifiez PLAYLIST_URI dans le script")
            return False
        
        print("  ✅ Configuration Spotify présente")
        
        # Test de connexion
        import spotipy
        from spotipy.oauth2 import SpotifyOAuth
        
        scope = "user-read-playback-state user-modify-playback-state"
        sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=SPOTIFY_CLIENT_ID,
            client_secret=SPOTIFY_CLIENT_SECRET,
            redirect_uri="http://127.0.0.1:8888/callback",
            scope=scope
        ))
        
        # Test de récupération des appareils
        devices = sp.devices()
        if devices['devices']:
            print(f"  ✅ Connexion réussie")
            print(f"  📱 Appareils trouvés:")
            for device in devices['devices']:
                status = "🟢 Actif" if device['is_active'] else "⚪ Inactif"
                print(f"     {status} {device['name']} ({device['type']})")
        else:
            print("  ⚠️ Connexion réussie mais aucun appareil actif")
            print("     → Lancez Spotify sur un appareil")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur Spotify: {e}")
        return False

def test_telegram():
    """Test du bot Telegram"""
    print("\n🤖 Test Telegram...")
    try:
        from spotify_automation import TELEGRAM_BOT_TOKEN
        
        if TELEGRAM_BOT_TOKEN == "VOTRE_TOKEN_BOT_TELEGRAM":
            print("  ❌ Token Telegram non configuré")
            print("     → Modifiez TELEGRAM_BOT_TOKEN dans le script")
            return False
        
        print("  ✅ Configuration Telegram présente")
        
        # Test de connexion
        import asyncio
        from telegram import Bot
        
        async def test_bot():
            bot = Bot(token=TELEGRAM_BOT_TOKEN)
            me = await bot.get_me()
            print(f"  ✅ Bot connecté: @{me.username}")
            print(f"     Nom: {me.first_name}")
            return True
        
        return asyncio.run(test_bot())
        
    except Exception as e:
        print(f"  ❌ Erreur Telegram: {e}")
        print("     → Vérifiez votre token avec @BotFather")
        return False

def test_playlist():
    """Test de lecture de la playlist"""
    print("\n🎼 Test de la playlist...")
    try:
        from spotify_automation import spotify
        
        success, msg = spotify.play_playlist()
        if success:
            print(f"  ✅ {msg}")
            print("  🎵 La playlist devrait maintenant jouer!")
            
            # Attendre un peu puis pause
            import time
            time.sleep(3)
            
            current = spotify.get_current_track()
            print(f"  🎵 Piste: {current}")
            
            spotify.pause_playback()
            print("  ⏸️ Lecture mise en pause")
            return True
        else:
            print(f"  ❌ {msg}")
            return False
            
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("="*60)
    print("🧪 TEST DE CONFIGURATION - SPOTIFY AUTOMATION")
    print("="*60)
    
    tests = [
        ("Imports Python", test_imports),
        ("Configuration Spotify", test_spotify),
        ("Configuration Telegram", test_telegram),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print(f"\n❌ Erreur lors du test '{name}': {e}")
            results.append(False)
    
    # Test de lecture (optionnel)
    print("\n" + "="*60)
    response = input("\n🎵 Voulez-vous tester la lecture de la playlist ? (o/N): ")
    if response.lower() in ['o', 'oui', 'y', 'yes']:
        results.append(test_playlist())
    
    # Résumé
    print("\n" + "="*60)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✅ Tous les tests réussis ({passed}/{total})")
        print("\n🚀 Vous pouvez lancer le bot avec:")
        print("   python spotify_automation.py")
    else:
        print(f"⚠️ {total - passed} test(s) échoué(s) sur {total}")
        print("\n📖 Consultez le README.md pour l'aide à la configuration")
    
    print("="*60)

if __name__ == "__main__":
    main()
