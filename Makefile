# ════════════════════════════════════════════════════════════════
#  Pikgrow — Makefile
#  Raccourcis pour les commandes courantes
#  Usage : make <commande>
# ════════════════════════════════════════════════════════════════

.PHONY: help dev dev-build stop logs shell-api shell-db \
        import-excel migrate test clean prod prod-build

# ─── Aide ─────────────────────────────────────────────────────
help:
	@echo ""
	@echo "  🌿 Pikgrow — Commandes disponibles"
	@echo ""
	@echo "  Développement local:"
	@echo "    make dev          Démarrer l'environnement dev"
	@echo "    make dev-build    Build + démarrer (après modifs Dockerfile)"
	@echo "    make stop         Arrêter tous les containers"
	@echo "    make logs         Voir les logs en temps réel"
	@echo "    make logs-api     Logs du backend uniquement"
	@echo ""
	@echo "  Base de données:"
	@echo "    make shell-db     Shell psql dans PostgreSQL"
	@echo "    make shell-api    Shell bash dans le backend"
	@echo "    make import FILE=./Assistant_Jardinage.xlsx"
	@echo "    make backup       Backup PostgreSQL → backups/"
	@echo "    make restore FILE=./backups/backup.sql"
	@echo ""
	@echo "  Utilitaires:"
	@echo "    make test         Lancer les tests"
	@echo "    make clean        Supprimer containers + volumes dev"
	@echo ""

# ─── Développement ────────────────────────────────────────────
dev:
	@cp -n .env.example .env 2>/dev/null || true
	docker compose -f docker-compose.dev.yml up -d
	@echo ""
	@echo "  ✅ Pikgrow démarré !"
	@echo "  → API        : http://localhost:8000"
	@echo "  → API Docs   : http://localhost:8000/api/docs"
	@echo "  → Adminer DB : http://localhost:8080"
	@echo ""

dev-build:
	@cp -n .env.example .env 2>/dev/null || true
	docker compose -f docker-compose.dev.yml up -d --build

stop:
	docker compose -f docker-compose.dev.yml down

logs:
	docker compose -f docker-compose.dev.yml logs -f

logs-api:
	docker compose -f docker-compose.dev.yml logs -f backend

# ─── Shells ───────────────────────────────────────────────────
shell-api:
	docker compose -f docker-compose.dev.yml exec backend bash

shell-db:
	docker compose -f docker-compose.dev.yml exec db psql -U pikgrow pikgrow

# ─── Import Excel ─────────────────────────────────────────────
import:
	@if [ -z "$(FILE)" ]; then echo "Usage: make import FILE=./Assistant_Jardinage.xlsx"; exit 1; fi
	@read -p "Mot de passe admin : " pwd; \
	docker compose -f docker-compose.dev.yml exec -T backend \
		python /scripts/import_excel.py \
		--file /data/$(notdir $(FILE)) \
		--db-url postgresql+asyncpg://pikgrow:$${DB_PASSWORD:-devpassword}@db:5432/pikgrow \
		--password $$pwd

# ─── Backup / Restore ─────────────────────────────────────────
backup:
	@mkdir -p backups
	docker compose -f docker-compose.dev.yml exec db \
		pg_dump -U pikgrow pikgrow > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ Backup sauvegardé dans backups/"

restore:
	@if [ -z "$(FILE)" ]; then echo "Usage: make restore FILE=./backups/backup.sql"; exit 1; fi
	cat $(FILE) | docker compose -f docker-compose.dev.yml exec -T db psql -U pikgrow pikgrow

# ─── Tests ────────────────────────────────────────────────────
test:
	docker compose -f docker-compose.dev.yml exec backend \
		python -m pytest tests/ -v

# ─── Clean ────────────────────────────────────────────────────
clean:
	docker compose -f docker-compose.dev.yml down -v
	@echo "✅ Containers et volumes supprimés"

# ─── Production ───────────────────────────────────────────────
prod:
	docker compose up -d

prod-build:
	docker compose up -d --build

prod-logs:
	docker compose logs -f
