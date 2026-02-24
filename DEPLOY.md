# 🚀 Pikgrow — Déploiement en production (VPS)

## 1. Choisir un serveur

**Recommandé : Hetzner CX22** — 2 vCPU, 4 GB RAM, ~4€/mois
- https://www.hetzner.com/cloud
- OS : Ubuntu 24.04 LTS

## 2. Connexion et installation Docker

```bash
ssh root@VOTRE_IP

apt update && apt upgrade -y
curl -fsSL https://get.docker.com | sh
apt install -y docker-compose-plugin make git

# Vérifier
docker --version && docker compose version
```

## 3. Cloner le projet

```bash
cd /opt
git clone https://github.com/VOTRE_USERNAME/pikgrow.git
cd pikgrow
cp .env.example .env
nano .env
```

Remplir `.env` :
```env
DB_PASSWORD=MotDePasseTresSecurise123!
SECRET_KEY=$(openssl rand -hex 32)
ENVIRONMENT=production
DOMAIN=pikgrow.votredomaine.com
```

## 4. Configurer le domaine

Dans votre registrar DNS :
```
A  pikgrow.votredomaine.com  →  VOTRE_IP
```
Attendre 5-10 min la propagation.

## 5. Obtenir le SSL

Modifier `docker/nginx.conf` : remplacer `pikgrow.votredomaine.com` par votre vrai domaine.

```bash
# Démarrer Nginx seul pour le challenge ACME
docker compose up -d nginx certbot

# Obtenir le certificat
docker compose run --rm certbot certonly \
  --webroot --webroot-path=/var/www/certbot \
  --email votre@email.com --agree-tos --no-eff-email \
  -d pikgrow.votredomaine.com
```

## 6. Lancer en production

```bash
make prod
# OU : docker compose up -d

# Vérifier
curl https://pikgrow.votredomaine.com/api/health
```

## 7. Importer les données

```bash
scp Assistant_Jardinage.xlsx root@VOTRE_IP:/opt/pikgrow/scripts/
make import FILE=./scripts/Assistant_Jardinage.xlsx
```

## 8. Backup automatique (cron)

```bash
crontab -e
# Ajouter :
0 3 * * * cd /opt/pikgrow && make backup
```
