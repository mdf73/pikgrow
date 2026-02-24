"""Pikgrow — Router graines (CRUD complet)"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import PackGraines, Breeder
from app.schemas.schemas import PackGrainesCreate, PackGrainesUpdate, PackGrainesOut, BreederCreate, BreederOut

router = APIRouter(prefix="/graines", tags=["Graines"])


# ─── BREEDERS ─────────────────────────────────────────────────────────────────

@router.get("/breeders", response_model=list[BreederOut])
async def list_breeders(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Breeder).order_by(Breeder.nom))
    return result.scalars().all()

@router.post("/breeders", response_model=BreederOut, status_code=201)
async def create_breeder(
    data: BreederCreate,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    breeder = Breeder(**data.model_dump())
    db.add(breeder)
    await db.flush()
    await db.refresh(breeder)
    return breeder


# ─── PACKS GRAINES ────────────────────────────────────────────────────────────

@router.get("", response_model=list[PackGrainesOut])
async def list_packs(
    breeder_id:  Optional[int]   = Query(None),
    sexe:        Optional[str]   = Query(None),
    flo_min:     Optional[int]   = Query(None),
    flo_max:     Optional[int]   = Query(None),
    prix_min:    Optional[float] = Query(None),
    prix_max:    Optional[float] = Query(None),
    stock_min:   Optional[int]   = Query(None),
    search:      Optional[str]   = Query(None),
    skip:        int = Query(0, ge=0),
    limit:       int = Query(100, le=500),
    db: AsyncSession = Depends(get_db),
):
    q = select(PackGraines).join(Breeder)

    if breeder_id:  q = q.where(PackGraines.breeder_id == breeder_id)
    if sexe:        q = q.where(PackGraines.sexe == sexe)
    if flo_min:     q = q.where(PackGraines.flo_min >= flo_min)
    if flo_max:     q = q.where(PackGraines.flo_max <= flo_max)
    if prix_min is not None: q = q.where(PackGraines.prix_graine >= prix_min)
    if prix_max is not None: q = q.where(PackGraines.prix_graine <= prix_max)
    if stock_min is not None: q = q.where(PackGraines.stock >= stock_min)
    if search:
        term = f"%{search}%"
        q = q.where(
            PackGraines.variete.ilike(term) |
            PackGraines.croisement.ilike(term) |
            Breeder.nom.ilike(term)
        )

    q = q.order_by(Breeder.nom, PackGraines.variete).offset(skip).limit(limit)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/{pack_id}", response_model=PackGrainesOut)
async def get_pack(pack_id: int, db: AsyncSession = Depends(get_db)):
    pack = await db.get(PackGraines, pack_id)
    if not pack:
        raise HTTPException(404, "Pack introuvable")
    return pack


@router.post("", response_model=PackGrainesOut, status_code=201)
async def create_pack(
    data: PackGrainesCreate,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    # Vérifier que le breeder existe
    breeder = await db.get(Breeder, data.breeder_id)
    if not breeder:
        raise HTTPException(404, "Breeder introuvable")

    payload = data.model_dump()
    # Calculer prix/graine
    if payload['nbr_pack'] > 0 and payload['prix_achat'] > 0:
        payload['prix_graine'] = round(payload['prix_achat'] / payload['nbr_pack'], 2)
    else:
        payload['prix_graine'] = 0.0

    pack = PackGraines(**payload)
    db.add(pack)
    await db.flush()
    await db.refresh(pack)
    return pack


@router.patch("/{pack_id}", response_model=PackGrainesOut)
async def update_pack(
    pack_id: int,
    data: PackGrainesUpdate,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    pack = await db.get(PackGraines, pack_id)
    if not pack:
        raise HTTPException(404, "Pack introuvable")

    for k, v in data.model_dump(exclude_none=True).items():
        setattr(pack, k, v)

    # Recalculer prix/graine si nécessaire
    if pack.nbr_pack > 0 and pack.prix_achat > 0:
        pack.prix_graine = round(pack.prix_achat / pack.nbr_pack, 2)

    await db.flush()
    await db.refresh(pack)
    return pack


@router.delete("/{pack_id}", status_code=204)
async def delete_pack(
    pack_id: int,
    db: AsyncSession = Depends(get_db),
    _: int = Depends(get_current_user)
):
    pack = await db.get(PackGraines, pack_id)
    if not pack:
        raise HTTPException(404, "Pack introuvable")
    await db.delete(pack)
