# 🌿 Pikgrow

Application de gestion de cultivation — accessible sur PC, mobile et tablette.

## Stack technique

| Composant | Technologie |
|-----------|-------------|
| Backend API | Python 3.12 + FastAPI |
| Base de données | PostgreSQL 16 |
| Frontend | HTML/CSS/JS (SPA) |
| Reverse proxy | Nginx (prod) |
| Orchestration | Docker + Docker Compose |

---

## Démarrage rapide (développement local)

### Prérequis
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Git](https://git-scm.com/)

```bash
# 1. Cloner le repo
git clone https://github.com/VOTRE_USERNAME/pikgrow.git
cd pikgrow

# 2. Copier le fichier d'environnement
cp .env.example .env

# 3. Démarrer
make dev
# OU sans Make :
# docker compose -f docker-compose.dev.yml up -d --build
```

| Service | URL |
|---------|-----|
| API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/api/docs |
| Adminer (DB viewer) | http://localhost:8080 |

---

## Importer les données Excel

```bash
cp /chemin/vers/Assistant_Jardinage.xlsx ./scripts/
make import FILE=./scripts/Assistant_Jardinage.xlsx
```

---

## Structure du projet

```
pikgrow/
├── .github/workflows/ci.yml   ← CI GitHub Actions
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/  ← auth, graines, cultures, extractions
│   │   ├── core/              ← config, database, security (JWT)
│   │   ├── models/models.py   ← 8 tables PostgreSQL
│   │   ├── schemas/schemas.py ← Validation Pydantic
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                  ← SPA HTML/CSS/JS
├── scripts/import_excel.py    ← Import initial Excel
├── docker/nginx.conf          ← Prod Nginx
├── docker-compose.yml         ← Production
├── docker-compose.dev.yml     ← Dev local
├── Makefile
└── .env.example
```

---

## Commandes Make

```bash
make dev          # Démarrer le dev
make stop         # Arrêter
make logs         # Logs temps réel
make shell-api    # Shell backend
make shell-db     # Shell psql
make backup       # Backup DB
make test         # Tests
make clean        # Supprimer containers + volumes
```

---

## API Endpoints

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/v1/auth/token` | Login JWT |
| GET | `/api/v1/graines` | Liste graines (filtrable) |
| POST | `/api/v1/graines` | Ajouter pack |
| GET | `/api/v1/cultures` | Sessions de culture |
| GET | `/api/v1/extractions` | Extractions rosin |
| GET | `/api/v1/dashboard/stats` | KPIs globaux |

Docs complètes : http://localhost:8000/api/docs
