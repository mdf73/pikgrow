"""
Pikgrow — Schemas Pydantic
Validation des entrées et sérialisation des sorties API
"""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field, computed_field


# ─── AUTH ─────────────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str
    password: str = Field(min_length=8)

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    model_config = {"from_attributes": True}


# ─── BREEDERS ─────────────────────────────────────────────────────────────────

class BreederCreate(BaseModel):
    nom: str
    is_custom: bool = False
    notes: Optional[str] = None

class BreederOut(BaseModel):
    id: int
    nom: str
    is_custom: bool
    model_config = {"from_attributes": True}


# ─── GRAINES ──────────────────────────────────────────────────────────────────

class PackGrainesCreate(BaseModel):
    breeder_id: int
    variete: str
    croisement: Optional[str] = None
    sexe: str
    flo_min: int = Field(ge=30, le=150)
    flo_max: int = Field(ge=30, le=150)
    prix_achat: float = Field(ge=0, default=0)
    nbr_pack: int = Field(ge=1)
    stock: Optional[int] = None           # si None → égal à nbr_pack
    recu: bool = True
    date_achat: Optional[date] = None
    notes: Optional[str] = None

    def model_post_init(self, __context):
        if self.stock is None:
            self.stock = self.nbr_pack

class PackGrainesUpdate(BaseModel):
    variete: Optional[str] = None
    croisement: Optional[str] = None
    sexe: Optional[str] = None
    flo_min: Optional[int] = None
    flo_max: Optional[int] = None
    prix_achat: Optional[float] = None
    nbr_pack: Optional[int] = None
    stock: Optional[int] = None
    recu: Optional[bool] = None
    date_achat: Optional[date] = None
    notes: Optional[str] = None

class PackGrainesOut(BaseModel):
    id: int
    breeder_id: int
    breeder: BreederOut
    variete: str
    croisement: Optional[str]
    sexe: str
    flo_min: int
    flo_max: int
    prix_achat: float
    nbr_pack: int
    prix_graine: float
    stock: int
    recu: bool
    date_achat: Optional[date]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def jours_stock(self) -> int:
        if not self.date_achat:
            return 0
        return (date.today() - self.date_achat).days

    model_config = {"from_attributes": True}


# ─── CULTURES ─────────────────────────────────────────────────────────────────

class CultureCreate(BaseModel):
    numero_session: int
    nom: Optional[str] = None
    date_germination: Optional[date] = None
    date_debut_flo: Optional[date] = None
    date_recolte: Optional[date] = None
    type_lampe: Optional[str] = None
    puissance_w: Optional[int] = None
    tente_m2: Optional[float] = None
    nb_plantes: Optional[int] = None
    quantite_g: Optional[float] = None
    notes: Optional[str] = None

class CultureUpdate(BaseModel):
    nom: Optional[str] = None
    statut: Optional[str] = None
    date_germination: Optional[date] = None
    date_debut_flo: Optional[date] = None
    date_recolte: Optional[date] = None
    type_lampe: Optional[str] = None
    puissance_w: Optional[int] = None
    tente_m2: Optional[float] = None
    nb_plantes: Optional[int] = None
    quantite_g: Optional[float] = None
    ratio_g_w: Optional[float] = None
    notes: Optional[str] = None

class CultureOut(BaseModel):
    id: int
    numero_session: int
    nom: Optional[str]
    statut: str
    date_germination: Optional[date]
    date_debut_flo: Optional[date]
    date_recolte: Optional[date]
    type_lampe: Optional[str]
    puissance_w: Optional[int]
    tente_m2: Optional[float]
    nb_plantes: Optional[int]
    quantite_g: Optional[float]
    ratio_g_w: Optional[float]
    notes: Optional[str]
    model_config = {"from_attributes": True}


# ─── JOURNAL ──────────────────────────────────────────────────────────────────

class JournalCreate(BaseModel):
    culture_id: int
    date: date
    phase: Optional[str] = None
    contenu: str
    ph: Optional[float] = None
    ec: Optional[float] = None
    temp_air: Optional[float] = None
    humidite: Optional[float] = None

class JournalOut(BaseModel):
    id: int
    culture_id: int
    date: date
    phase: Optional[str]
    contenu: str
    ph: Optional[float]
    ec: Optional[float]
    temp_air: Optional[float]
    humidite: Optional[float]
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── STOCK FLEURS ─────────────────────────────────────────────────────────────

class StockFleursCreate(BaseModel):
    culture_id: Optional[int] = None
    variete: str
    date_recolte: Optional[date] = None
    quantite_g: float = Field(gt=0)
    conserve_jar: bool = True
    notes: Optional[str] = None

class StockFleursUpdate(BaseModel):
    quantite_g: Optional[float] = None
    notes: Optional[str] = None

class StockFleursOut(BaseModel):
    id: int
    culture_id: Optional[int]
    variete: str
    date_recolte: Optional[date]
    quantite_g: float
    conserve_jar: bool
    notes: Optional[str]
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── EXTRACTIONS ──────────────────────────────────────────────────────────────

class ExtractionCreate(BaseModel):
    culture_id: Optional[int] = None
    source_fleurs_id: Optional[int] = None
    type_extraction: str = "Rosin"
    date: date
    variete: Optional[str] = None
    input_g: float = Field(gt=0)
    output_g: float = Field(gt=0)
    temperature_c: Optional[int] = None
    pression_t: Optional[float] = None
    duree_s: Optional[int] = None
    notes: Optional[str] = None

class ExtractionOut(BaseModel):
    id: int
    culture_id: Optional[int]
    type_extraction: str
    date: date
    variete: Optional[str]
    input_g: float
    output_g: float
    ratio_pct: Optional[float]
    temperature_c: Optional[int]
    pression_t: Optional[float]
    duree_s: Optional[int]
    notes: Optional[str]
    model_config = {"from_attributes": True}


# ─── MATÉRIEL ─────────────────────────────────────────────────────────────────

class MaterielCreate(BaseModel):
    categorie: str
    nom: str
    marque: Optional[str] = None
    modele: Optional[str] = None
    prix_achat: Optional[float] = None
    date_achat: Optional[date] = None
    etat: str = "Bon"
    puissance_w: Optional[int] = None
    notes: Optional[str] = None

class MaterielOut(BaseModel):
    id: int
    categorie: str
    nom: str
    marque: Optional[str]
    modele: Optional[str]
    prix_achat: Optional[float]
    date_achat: Optional[date]
    etat: str
    puissance_w: Optional[int]
    actif: bool
    notes: Optional[str]
    model_config = {"from_attributes": True}


# ─── DASHBOARD ────────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    stock_graines: int
    stock_fleurs_g: float
    rosin_annee_g: float
    rosin_annee_sessions: int
    production_totale_g: float
    ratio_led_g_w: float
    ratio_hps_g_w: float
    cultures_en_cours: int
