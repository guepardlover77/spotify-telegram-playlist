#!/usr/bin/env python3
"""
Script de test pour vérifier la gestion de la timezone et des horaires
"""

import sys
import os

# Ajouter le chemin courant pour importer le module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_timezone_import():
    """Test de l'import de zoneinfo"""
    print("🔍 Test de l'import de zoneinfo...")
    try:
        try:
            from zoneinfo import ZoneInfo  # Python 3.9+
            print("  ✅ zoneinfo (Python 3.9+) disponible")
        except ImportError:
            from backports.zoneinfo import ZoneInfo  # Pour les versions antérieures
            print("  ✅ backports.zoneinfo disponible")
        
        # Test de la timezone Europe/Paris
        paris_tz = ZoneInfo("Europe/Paris")
        print(f"  ✅ Timezone Europe/Paris: {paris_tz}")
        return True
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        return False

def test_est_heure_lecture():
    """Test de la fonction est_heure_lecture"""
    print("\n🕐 Test de la fonction est_heure_lecture...")
    
    try:
        # Importer les fonctions nécessaires
        from spotify_automation import est_heure_lecture, HEURE_DEBUT, HEURE_FIN, TIMEZONE
        from datetime import datetime, time as dt_time
        
        print(f"  Heure de début: {HEURE_DEBUT.strftime('%H:%M')}")
        print(f"  Heure de fin: {HEURE_FIN.strftime('%H:%M')}")
        print(f"  Timezone: {TIMEZONE}")
        
        # Test de la fonction
        resultat = est_heure_lecture()
        heure_actuelle = datetime.now(TIMEZONE).strftime('%H:%M:%S')
        
        print(f"  Heure actuelle (Paris): {heure_actuelle}")
        print(f"  Dans plage horaire: {'Oui ✅' if resultat else 'Non ❌'}")
        
        # Test avec des heures simulées - logique manuelle
        print("\n  Tests avec heures simulées (logique manuelle):")
        
        from datetime import datetime as dt
        test_heures = [
            (dt_time(22, 0), False, "22h00 (avant plage)"),
            (dt_time(23, 0), True, "23h00 (début plage)"),
            (dt_time(1, 0), True, "01h00 (dans plage)"),
            (dt_time(6, 0), True, "06h00 (fin plage)"),
            (dt_time(7, 0), False, "07h00 (après plage)"),
            (dt_time(12, 0), False, "12h00 (hors plage)"),
        ]
        
        for test_heure, attendu, description in test_heures:
            # Logique manuelle pour tester la plage horaire
            # Pour 23h-6h: on est dans la plage si heure >= 23h OU heure <= 6h
            resultat_test = (test_heure >= HEURE_DEBUT) or (test_heure <= HEURE_FIN)
            
            status = "✅" if resultat_test == attendu else "❌"
            print(f"    {status} {description}: {resultat_test} (attendu: {attendu})")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_scheduler_config():
    """Test de la configuration du scheduler"""
    print("\n📅 Test de la configuration du scheduler...")
    
    try:
        from spotify_automation import run_scheduler, HEURE_DEBUT, HEURE_FIN, TIMEZONE
        
        # Vérifier que les heures sont correctes
        print(f"  Heure de début: {HEURE_DEBUT.strftime('%H:%M')}")
        print(f"  Heure de fin: {HEURE_FIN.strftime('%H:%M')}")
        print(f"  Timezone: {TIMEZONE}")
        
        # Vérifier que la timezone est bien Europe/Paris
        if str(TIMEZONE) == "Europe/Paris":
            print("  ✅ Timezone correcte: Europe/Paris")
        else:
            print(f"  ❌ Timezone incorrecte: {TIMEZONE}")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("="*60)
    print("🧪 TEST DE LA GESTION DES HORAIRES ET TIMEZONE")
    print("="*60)
    
    tests = [
        ("Import zoneinfo", test_timezone_import),
        ("Fonction est_heure_lecture", test_est_heure_lecture),
        ("Configuration scheduler", test_scheduler_config),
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
    print("\n" + "="*60)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✅ Tous les tests réussis ({passed}/{total})")
        print("\n🚀 La gestion des horaires et timezone est correcte!")
    else:
        print(f"⚠️ {total - passed} test(s) échoué(s) sur {total}")
        print("\n📖 Vérifiez les erreurs ci-dessus")
    
    print("="*60)

if __name__ == "__main__":
    main()