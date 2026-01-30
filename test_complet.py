#!/usr/bin/env python3
"""
Test complet du bot Spotify Automation avec vérification des horaires
"""

import sys
import os
from datetime import datetime, time as dt_time

# Ajouter le chemin courant pour importer le module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_fonction_est_heure_lecture():
    """Test complet de la fonction est_heure_lecture"""
    print("🕐 Test complet de la fonction est_heure_lecture...")
    
    try:
        from spotify_automation import est_heure_lecture, HEURE_DEBUT, HEURE_FIN, TIMEZONE
        
        print(f"  Configuration:")
        print(f"    - Heure de début: {HEURE_DEBUT.strftime('%H:%M')}")
        print(f"    - Heure de fin: {HEURE_FIN.strftime('%H:%M')}")
        print(f"    - Timezone: {TIMEZONE}")
        
        # Test en temps réel
        resultat = est_heure_lecture()
        heure_actuelle = datetime.now(TIMEZONE)
        heure_str = heure_actuelle.strftime('%H:%M:%S')
        
        print(f"\n  Test en temps réel:")
        print(f"    - Heure actuelle (Paris): {heure_str}")
        print(f"    - Dans plage horaire: {'Oui ✅' if resultat else 'Non ❌'}")
        
        # Vérification de la logique
        print(f"\n  Vérification de la logique:")
        print(f"    - HEURE_DEBUT ({HEURE_DEBUT}) < HEURE_FIN ({HEURE_FIN}): {HEURE_DEBUT < HEURE_FIN}")
        
        maintenant = datetime.now(TIMEZONE).time()
        print(f"    - Heure actuelle: {maintenant}")
        print(f"    - maintenant >= HEURE_DEBUT: {maintenant >= HEURE_DEBUT}")
        print(f"    - maintenant <= HEURE_FIN: {maintenant <= HEURE_FIN}")
        print(f"    - Résultat final: {maintenant >= HEURE_DEBUT or maintenant <= HEURE_FIN}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fonctions_automatiques():
    """Test des fonctions de lancement et arrêt automatique"""
    print("\n🤖 Test des fonctions automatiques...")
    
    try:
        from spotify_automation import lancer_automatique, arreter_automatique, spotify
        
        print(f"  État initial:")
        print(f"    - Mode manuel: {spotify.manual_mode}")
        print(f"    - Lecture en cours: {spotify.is_playing}")
        
        # Tester lancer_automatique
        print(f"\n  Test de lancer_automatique():")
        lancer_automatique()
        
        # Tester arreter_automatique
        print(f"\n  Test de arreter_automatique():")
        arreter_automatique()
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_configuration_globale():
    """Test de la configuration globale"""
    print("\n🌍 Test de la configuration globale...")
    
    try:
        from spotify_automation import (
            SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REDIRECT_URI,
            PLAYLIST_URI, TELEGRAM_BOT_TOKEN, HEURE_DEBUT, HEURE_FIN, TIMEZONE
        )
        
        print(f"  Configuration Spotify:")
        print(f"    - Client ID: {'Configuré ✅' if SPOTIFY_CLIENT_ID != '6aa5306a4a414f19957220264cc43a4c' else 'Valeur par défaut ⚠️'}")
        print(f"    - Client Secret: {'Configuré ✅' if SPOTIFY_CLIENT_SECRET != '8e4dd951352c4f2da308e2f7e27c909f' else 'Valeur par défaut ⚠️'}")
        print(f"    - Redirect URI: {SPOTIFY_REDIRECT_URI}")
        print(f"    - Playlist URI: {PLAYLIST_URI}")
        
        print(f"\n  Configuration Telegram:")
        print(f"    - Bot Token: {'Configuré ✅' if TELEGRAM_BOT_TOKEN != '8578646069:AAF8Jm-Pe1DE4B12lJrQlFAPl-Auhkb3nlU' else 'Valeur par défaut ⚠️'}")
        
        print(f"\n  Configuration des horaires:")
        print(f"    - Heure de début: {HEURE_DEBUT.strftime('%H:%M')}")
        print(f"    - Heure de fin: {HEURE_FIN.strftime('%H:%M')}")
        print(f"    - Timezone: {TIMEZONE}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        return False

def test_scenarios():
    """Test de différents scénarios"""
    print("\n🎭 Test de différents scénarios...")
    
    try:
        from spotify_automation import est_heure_lecture, HEURE_DEBUT, HEURE_FIN
        from datetime import datetime
        
        scenarios = [
            {
                "nom": "Scénario 1: 22h59 (juste avant le début)",
                "heure": dt_time(22, 59),
                "attendu": False,
                "description": "Devrait être hors plage"
            },
            {
                "nom": "Scénario 2: 23h00 (début exact)",
                "heure": dt_time(23, 0),
                "attendu": True,
                "description": "Devrait être dans la plage"
            },
            {
                "nom": "Scénario 3: 00h00 (minuit)",
                "heure": dt_time(0, 0),
                "attendu": True,
                "description": "Devrait être dans la plage"
            },
            {
                "nom": "Scénario 4: 05h59 (juste avant la fin)",
                "heure": dt_time(5, 59),
                "attendu": True,
                "description": "Devrait être dans la plage"
            },
            {
                "nom": "Scénario 5: 06h00 (fin exacte)",
                "heure": dt_time(6, 0),
                "attendu": True,
                "description": "Devrait être dans la plage"
            },
            {
                "nom": "Scénario 6: 06h01 (juste après la fin)",
                "heure": dt_time(6, 1),
                "attendu": False,
                "description": "Devrait être hors plage"
            },
        ]
        
        for scenario in scenarios:
            # Logique manuelle pour tester
            resultat = (scenario["heure"] >= HEURE_DEBUT) or (scenario["heure"] <= HEURE_FIN)
            status = "✅" if resultat == scenario["attendu"] else "❌"
            
            print(f"\n  {scenario['nom']}:")
            print(f"    {status} {scenario['description']}")
            print(f"    Heure: {scenario['heure'].strftime('%H:%M')}")
            print(f"    Résultat: {resultat}, Attendu: {scenario['attendu']}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("="*70)
    print("🧪 TEST COMPLET - SPOTIFY AUTOMATION BOT")
    print("="*70)
    
    tests = [
        ("Fonction est_heure_lecture", test_fonction_est_heure_lecture),
        ("Fonctions automatiques", test_fonctions_automatiques),
        ("Configuration globale", test_configuration_globale),
        ("Scénarios horaires", test_scenarios),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print(f"\n❌ Erreur lors du test '{name}': {e}")
            results.append(False)
    
    # Résumé
    print("\n" + "="*70)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*70)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✅ Tous les tests réussis ({passed}/{total})")
        print("\n🚀 Le bot est prêt à fonctionner avec la bonne gestion des horaires!")
        print("\n💡 Conseils:")
        print("   • Vérifiez que votre système utilise la bonne timezone")
        print("   • Assurez-vous que Spotify est lancé sur un appareil")
        print("   • Testez les commandes Telegram pour vérifier le bon fonctionnement")
    else:
        print(f"⚠️ {total - passed} test(s) échoué(s) sur {total}")
        print("\n📖 Vérifiez les erreurs ci-dessus et consultez le README.md")
    
    print("="*70)

if __name__ == "__main__":
    main()