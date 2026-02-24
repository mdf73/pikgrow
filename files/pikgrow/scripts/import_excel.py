#!/usr/bin/env python3
"""
Pikgrow — Script d'import initial des données depuis Assistant_Jardinage.xlsx
À exécuter UNE SEULE FOIS après le premier déploiement.

Usage:
    python scripts/import_excel.py --file Assistant_Jardinage.xlsx --db-url postgresql://pikgrow:PASSWORD@localhost:5432/pikgrow
"""
import asyncio
import argparse
from datetime import datetime, date as dt_date
import openpyxl
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select

# Importer les modèles
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
from app.models.models import Base, Breeder, PackGraines, Culture, Extraction, Materiel
from app.core.security import hash_password
from app.models.models import User


TODAY = datetime(2026, 2, 23)


async def import_all(excel_path: str, db_url: str, admin_password: str):
    engine = create_async_engine(db_url.replace("postgresql://", "postgresql+asyncpg://"))
    SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    wb = openpyxl.load_workbook(excel_path, data_only=True)

    async with SessionLocal() as db:
        # ─── 1. Créer l'utilisateur admin ─────────────────────────────────────
        print("→ Création de l'utilisateur admin...")
        admin = User(
            username="admin",
            email="admin@pikgrow.local",
            hashed_password=hash_password(admin_password),
        )
        db.add(admin)
        await db.flush()

        # ─── 2. Import breeders + packs graines ───────────────────────────────
        print("→ Import du catalogue de graines...")
        ws = wb['Catalogue de graines']
        rows = list(ws.iter_rows(values_only=True))

        breeder_cache = {}

        for row in rows[1:]:
            breeder_nom = row[0]
            variete = row[1]
            if not breeder_nom or not isinstance(breeder_nom, str) or not variete:
                continue

            breeder_nom = breeder_nom.strip().replace('\n', ' ')
            is_cw = breeder_nom.startswith('[CW]')

            # Créer ou récupérer le breeder
            if breeder_nom not in breeder_cache:
                b = Breeder(nom=breeder_nom, is_custom=is_cw)
                db.add(b)
                await db.flush()
                breeder_cache[breeder_nom] = b.id
            breeder_id = breeder_cache[breeder_nom]

            # Stock
            stock_raw = row[9]
            if isinstance(stock_raw, str) and 'Reçu' in stock_raw:
                stock = 0
                recu = False
            else:
                stock = int(stock_raw) if stock_raw else 0
                recu = True

            # Prix
            prix_achat = float(row[6]) if row[6] else 0.0
            nbr_pack   = int(row[7]) if row[7] else 0
            prix_graine = round(prix_achat / nbr_pack, 2) if nbr_pack > 0 and prix_achat > 0 else 0.0

            # Date
            date_achat = row[11] if hasattr(row[11], 'date') else None
            if hasattr(date_achat, 'date'):
                date_achat = date_achat.date()

            pack = PackGraines(
                breeder_id  = breeder_id,
                variete     = str(variete).strip(),
                croisement  = str(row[2]).strip() if row[2] else None,
                sexe        = str(row[10]).strip() if row[10] else "Régulière",
                flo_min     = int(row[4]) if row[4] else 0,
                flo_max     = int(row[5]) if row[5] else 0,
                prix_achat  = prix_achat,
                nbr_pack    = nbr_pack,
                prix_graine = prix_graine,
                stock       = stock,
                recu        = recu,
                date_achat  = date_achat,
            )
            db.add(pack)

        await db.flush()
        print(f"  ✓ {len(breeder_cache)} breeders, packs importés")

        # ─── 3. Import historique cultures ────────────────────────────────────
        print("→ Import de l'historique des sessions...")
        if 'Historique' in wb.sheetnames:
            ws_hist = wb['Historique']
            hist_rows = list(ws_hist.iter_rows(values_only=True))
            session_num = 0
            for row in hist_rows[1:]:
                if not row[0]:
                    continue
                session_num += 1
                culture = Culture(
                    numero_session = session_num,
                    nom            = str(row[0]) if row[0] else f"Session #{session_num}",
                    statut         = "terminee",
                    date_recolte   = row[1].date() if hasattr(row[1], 'date') else None,
                    type_lampe     = str(row[2]).upper() if row[2] else None,
                    puissance_w    = int(row[3]) if row[3] else None,
                    quantite_g     = float(row[4]) if row[4] else None,
                )
                if culture.quantite_g and culture.puissance_w:
                    culture.ratio_g_w = round(culture.quantite_g / culture.puissance_w, 3)
                db.add(culture)
            await db.flush()
            print(f"  ✓ {session_num} sessions importées")

        await db.commit()
        print("\n✅ Import terminé avec succès !")
        print("   Connectez-vous avec : admin / [votre mot de passe]")

    await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file",     required=True,  help="Chemin vers Assistant_Jardinage.xlsx")
    parser.add_argument("--db-url",   required=True,  help="URL PostgreSQL")
    parser.add_argument("--password", required=True,  help="Mot de passe admin")
    args = parser.parse_args()

    asyncio.run(import_all(args.file, args.db_url, args.password))
