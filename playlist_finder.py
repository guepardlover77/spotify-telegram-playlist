#!/usr/bin/env python3
"""
Utilitaire pour lister vos playlists Spotify
Aide à trouver l'URI de la playlist que vous voulez automatiser
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth

def main():
    print("="*70)
    print("🎵 SPOTIFY PLAYLIST FINDER")
    print("="*70)
    print("\nCet outil vous aide à trouver l'URI de vos playlists Spotify\n")
    
    # Demander les identifiants
    print("📝 Configuration:")
    client_id = input("Client ID: ").strip()
    client_secret = input("Client Secret: ").strip()
    
    if not client_id or not client_secret:
        print("\n❌ Client ID et Client Secret requis")
        return
    
    print("\n🔄 Connexion à Spotify...")
    
    try:
        # Créer la connexion Spotify
        scope = "playlist-read-private playlist-read-collaborative"
        sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri="http://127.0.0.1:8888/callback",
            scope=scope
        ))
        
        print("✅ Connecté avec succès!\n")
        
        # Récupérer les playlists
        print("📚 Récupération de vos playlists...\n")
        
        playlists = []
        results = sp.current_user_playlists(limit=50)
        
        while results:
            playlists.extend(results['items'])
            if results['next']:
                results = sp.next(results)
            else:
                break
        
        if not playlists:
            print("❌ Aucune playlist trouvée")
            return
        
        print(f"✅ {len(playlists)} playlist(s) trouvée(s)\n")
        print("="*70)
        
        # Afficher les playlists
        for i, playlist in enumerate(playlists, 1):
            name = playlist['name']
            uri = playlist['uri']
            tracks = playlist['tracks']['total']
            owner = playlist['owner']['display_name']
            
            print(f"\n{i}. {name}")
            print(f"   👤 Propriétaire: {owner}")
            print(f"   🎵 Pistes: {tracks}")
            print(f"   🔗 URI: {uri}")
            print(f"   📋 À copier dans config: PLAYLIST_URI = \"{uri}\"")
        
        print("\n" + "="*70)
        print("\n💡 Conseil: Copiez l'URI de la playlist désirée dans votre fichier de config")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        print("\nVérifiez vos identifiants et réessayez")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Annulé par l'utilisateur")
