"""Pikgrow — Extractions router"""
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import Extraction, PackGraines, StockFleurs, Culture
from app.schemas.schemas import ExtractionCreate, ExtractionOut, DashboardStats

router = APIRouter(prefix="/extractions", tags=["Extractions"])

@router.get("", response_model=list[ExtractionOut])
async def list_extractions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Extraction).order_by(Extraction.date.desc()))
    return result.scalars().all()

@router.post("", response_model=ExtractionOut, status_code=201)
async def create_extraction(
    data: ExtractionCreate,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    payload = data.model_dump()
    # Calculer ratio
    if payload['input_g'] > 0:
        payload['ratio_pct'] = round((payload['output_g'] / payload['input_g']) * 100, 2)
    extraction = Extraction(**payload)
    db.add(extraction)
    await db.flush()
    await db.refresh(extraction)
    return extraction

@router.patch("/{extraction_id}", response_model=ExtractionOut)
async def update_extraction(
    extraction_id: int,
    data: ExtractionCreate,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    ext = await db.get(Extraction, extraction_id)
    if not ext:
        raise HTTPException(404, "Extraction introuvable")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(ext, k, v)
    if ext.input_g > 0:
        ext.ratio_pct = round((ext.output_g / ext.input_g) * 100, 2)
    await db.flush()
    await db.refresh(ext)
    return ext

@router.delete("/{extraction_id}", status_code=204)
async def delete_extraction(
    extraction_id: int,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    ext = await db.get(Extraction, extraction_id)
    if not ext:
        raise HTTPException(404, "Extraction introuvable")
    await db.delete(ext)


# ─── DASHBOARD STATS ──────────────────────────────────────────────────────────

dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@dashboard_router.get("/stats", response_model=DashboardStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    # Stock graines total
    r = await db.execute(select(func.sum(PackGraines.stock)))
    stock_graines = r.scalar() or 0

    # Stock fleurs total
    r = await db.execute(select(func.sum(StockFleurs.quantite_g)))
    stock_fleurs_g = r.scalar() or 0.0

    # Rosin année en cours
    annee = date.today().year
    r = await db.execute(
        select(func.sum(Extraction.output_g), func.count(Extraction.id))
        .where(func.extract('year', Extraction.date) == annee)
    )
    row = r.one()
    rosin_annee_g = row[0] or 0.0
    rosin_annee_sessions = row[1] or 0

    # Production totale
    r = await db.execute(select(func.sum(Culture.quantite_g)))
    production_totale_g = r.scalar() or 0.0

    # Ratio LED vs HPS
    r = await db.execute(
        select(func.avg(Culture.ratio_g_w)).where(Culture.type_lampe == 'LED')
    )
    ratio_led = r.scalar() or 0.0

    r = await db.execute(
        select(func.avg(Culture.ratio_g_w)).where(Culture.type_lampe == 'HPS')
    )
    ratio_hps = r.scalar() or 0.0

    # Cultures en cours
    r = await db.execute(
        select(func.count(Culture.id)).where(Culture.statut == 'en_cours')
    )
    cultures_en_cours = r.scalar() or 0

    return DashboardStats(
        stock_graines=int(stock_graines),
        stock_fleurs_g=round(float(stock_fleurs_g), 1),
        rosin_annee_g=round(float(rosin_annee_g), 2),
        rosin_annee_sessions=int(rosin_annee_sessions),
        production_totale_g=round(float(production_totale_g), 1),
        ratio_led_g_w=round(float(ratio_led), 3),
        ratio_hps_g_w=round(float(ratio_hps), 3),
        cultures_en_cours=int(cultures_en_cours),
    )
