#!/bin/bash

# Script de déploiement pour l'interface web Spotify Retro Player
# À exécuter sur le serveur en tant qu'utilisateur carl

echo "🎵 Déploiement de l'interface web Spotify Retro Player"
echo "======================================================"

# 1. Mise à jour du système
echo "🔄 Mise à jour du système..."
sudo apt update && sudo apt upgrade -y

# 2. Installation des dépendances
echo "📦 Installation des dépendances..."
sudo apt install -y python3 python3-pip python3-venv git curl

# 3. Création du répertoire et environnement virtuel
echo "🏗️ Configuration de l'environnement..."
mkdir -p ~/spotify_web_interface && cd ~/spotify_web_interface

# 4. Cloner le dépôt (remplacez par vos fichiers réels)
echo "📁 Préparation des fichiers..."
# Si vous avez un dépôt Git :
# git clone https://votre-repo/spotify_web_interface.git .

# 5. Créer l'environnement virtuel
python3 -m venv venv
source venv/bin/activate

# 6. Installation des dépendances Python
echo "🐍 Installation des dépendances Python..."
pip install -r requirements.txt

# 7. Configuration
echo "⚙️  Configuration..."
if [ ! -f config.py ]; then
    cp config.example.py config.py
    echo "⚠️  Veuillez éditer config.py avec vos identifiants Spotify"
    nano config.py
fi

# 8. Création du service systemd
echo "🔧 Création du service systemd..."
sudo tee /etc/systemd/system/spotify_web_interface.service > /dev/null <<EOL
[Unit]
Description=Spotify Web Interface
After=network.target

[Service]
User=carl
WorkingDirectory=/home/carl/spotify_web_interface
Environment="PATH=/home/carl/spotify_web_interface/venv/bin"
ExecStart=/home/carl/spotify_web_interface/venv/bin/python3 /home/carl/spotify_web_interface/main.py

Restart=always
RestartSec=10s

[Install]
WantedBy=multi-user.target
EOL

# 9. Configuration de Nginx (si installé)
if command -v nginx &> /dev/null; then
    echo "🌐 Configuration de Nginx..."
    sudo tee /etc/nginx/sites-available/spotify.cam137.org > /dev/null <<EOL
server {
    listen 80;
    server_name spotify.cam137.org;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOL

    sudo ln -s /etc/nginx/sites-available/spotify.cam137.org /etc/nginx/sites-enabled/
    sudo nginx -t && sudo systemctl reload nginx
    
    echo "📋 Configuration SSL avec Certbot..."
    sudo apt install -y certbot python3-certbot-nginx
    sudo certbot --nginx -d spotify.cam137.org --non-interactive --agree-tos -m votre@email.com
else
    echo "⚠️  Nginx n'est pas installé. Vous devrez configurer manuellement le proxy inverse."
fi

# 10. Activation du service
echo "🚀 Activation du service..."
sudo systemctl daemon-reload
sudo systemctl enable spotify_web_interface.service
sudo systemctl start spotify_web_interface.service

# 11. Vérification
echo "✅ Déploiement terminé !"
echo ""
echo "📊 Statut du service :"
sudo systemctl status spotify_web_interface.service --no-pager

echo ""
echo "🌐 Accès à l'interface :"
echo "   - URL locale: http://localhost:8000"
echo "   - URL publique: https://spotify.cam137.org"
echo ""
echo "📝 Pour voir les logs :"
echo "   journalctl -u spotify_web_interface.service -f"
echo ""
echo "💡 Prochaines étapes :"
echo "   1. Configurez vos identifiants Spotify dans config.py"
echo "   2. Redémarrez le service: sudo systemctl restart spotify_web_interface.service"
echo "   3. Accédez à l'interface et connectez-vous avec Spotify"

echo "======================================================"
echo "🎉 Installation terminée !"

# Désactiver l'environnement virtuel
deactivate