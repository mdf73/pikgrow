"""Pikgrow — Cultures router"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import Culture, JournalEntree
from app.schemas.schemas import CultureCreate, CultureUpdate, CultureOut, JournalCreate, JournalOut

router = APIRouter(prefix="/cultures", tags=["Cultures"])

@router.get("", response_model=list[CultureOut])
async def list_cultures(
    statut: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    q = select(Culture).order_by(Culture.numero_session.desc())
    if statut:
        q = q.where(Culture.statut == statut)
    result = await db.execute(q)
    return result.scalars().all()

@router.get("/{culture_id}", response_model=CultureOut)
async def get_culture(culture_id: int, db: AsyncSession = Depends(get_db)):
    c = await db.get(Culture, culture_id)
    if not c:
        raise HTTPException(404, "Culture introuvable")
    return c

@router.post("", response_model=CultureOut, status_code=201)
async def create_culture(
    data: CultureCreate,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    culture = Culture(**data.model_dump())
    db.add(culture)
    await db.flush()
    await db.refresh(culture)
    return culture

@router.patch("/{culture_id}", response_model=CultureOut)
async def update_culture(
    culture_id: int,
    data: CultureUpdate,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    culture = await db.get(Culture, culture_id)
    if not culture:
        raise HTTPException(404, "Culture introuvable")
    # Calculer ratio g/W si on a les données
    updates = data.model_dump(exclude_none=True)
    for k, v in updates.items():
        setattr(culture, k, v)
    if culture.quantite_g and culture.puissance_w:
        culture.ratio_g_w = round(culture.quantite_g / culture.puissance_w, 3)
    await db.flush()
    await db.refresh(culture)
    return culture

# ─── JOURNAL ──────────────────────────────────────────────────────────────────

@router.get("/{culture_id}/journal", response_model=list[JournalOut])
async def get_journal(culture_id: int, db: AsyncSession = Depends(get_db)):
    q = select(JournalEntree).where(JournalEntree.culture_id == culture_id).order_by(JournalEntree.date.desc())
    result = await db.execute(q)
    return result.scalars().all()

@router.post("/{culture_id}/journal", response_model=JournalOut, status_code=201)
async def add_journal_entry(
    culture_id: int,
    data: JournalCreate,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    data.culture_id = culture_id
    entry = JournalEntree(**data.model_dump())
    db.add(entry)
    await db.flush()
    await db.refresh(entry)
    return entry
