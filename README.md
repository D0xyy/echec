# Jeu d'échecs web (Flask + Apache2) ft chat GPT

## Fonctions
- Échecs classiques et Chess960.
- Deux joueurs sur le même écran.
- Déplacements légaux validés par `python-chess`.
- Promotion normale automatique en dame.
- Bouton de triche : transforme en dame un pion aléatoire du joueur dont c'est le tour.

## Installation locale (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip apache2 libapache2-mod-wsgi-py3
sudo mkdir -p /var/www/echecs
sudo chown -R "$USER":www-data /var/www/echecs
```

Copier le contenu du projet dans `/var/www/echecs`, puis :

```bash
cd /var/www/echecs
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
sudo a2enmod wsgi
sudo cp apache/echecs.conf /etc/apache2/sites-available/echecs.conf
sudo nano /etc/apache2/sites-available/echecs.conf
```

Adapter le nom de domaine et les chemins dans la configuration, puis :

```bash
sudo a2ensite echecs.conf
sudo apache2ctl configtest
sudo systemctl reload apache2
```

Le site répondra sur le nom de domaine configuré, à condition que le DNS pointe vers le serveur et que le port 80 soit ouvert.

## HTTPS conseillé

Pour un site public, activer HTTPS avec un certificat TLS (par exemple Certbot/Let's Encrypt) et rediriger HTTP vers HTTPS.

## Important avant mise en production
- Configurer une clé `SECRET_KEY` persistante et secrète au lieu de générer une nouvelle clé à chaque redémarrage. Par exemple, modifier `app.py` pour lire `os.environ["SECRET_KEY"]`.
- Cette version est un jeu local à deux joueurs dans le même navigateur : elle ne fournit pas encore de comptes, de salons ni de parties multijoueurs à distance.
- Le bouton de triche est volontairement accessible à tous les joueurs.
