"""
Pikgrow — Modèles SQLAlchemy (PostgreSQL)
Toutes les tables de l'application
"""
from datetime import date, datetime
from typing import Optional
from sqlalchemy import (
    Integer, String, Float, Boolean, Date, DateTime, Text,
    ForeignKey, Enum as SAEnum, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
import enum


# ─── ENUMS ────────────────────────────────────────────────────────────────────

class SexeEnum(str, enum.Enum):
    reguliere = "Régulière"
    feminisee = "Féminisée"

class StatutCultureEnum(str, enum.Enum):
    en_cours     = "en_cours"
    terminee     = "terminee"
    abandonnee   = "abandonnee"

class TypeLampeEnum(str, enum.Enum):
    hps  = "HPS"
    led  = "LED"
    cmh  = "CMH"
    t5   = "T5"

class TypeExtractionEnum(str, enum.Enum):
    rosin     = "Rosin"
    bho       = "BHO"
    ice_water = "Ice Water Hash"
    sec       = "Hash sec"

class EtatMaterielEnum(str, enum.Enum):
    bon       = "Bon"
    moyen     = "Moyen"
    mauvais   = "Mauvais"
    hors_service = "Hors service"


# ─── UTILISATEURS ─────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id:            Mapped[int]  = mapped_column(Integer, primary_key=True)
    username:      Mapped[str]  = mapped_column(String(50), unique=True, nullable=False)
    email:         Mapped[str]  = mapped_column(String(200), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(200), nullable=False)
    is_active:     Mapped[bool] = mapped_column(Boolean, default=True)
    created_at:    Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# ─── GRAINES ──────────────────────────────────────────────────────────────────

class Breeder(Base):
    """Table des breeders (producteurs de graines)"""
    __tablename__ = "breeders"

    id:         Mapped[int] = mapped_column(Integer, primary_key=True)
    nom:        Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    is_custom:  Mapped[bool] = mapped_column(Boolean, default=False)  # [CW] homebred
    notes:      Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    packs: Mapped[list["PackGraines"]] = relationship(back_populates="breeder")


class PackGraines(Base):
    """
    Un pack = un achat précis d'un set de graines.
    La même variété peut avoir plusieurs packs (achats différents, prix différents).
    """
    __tablename__ = "packs_graines"

    id:             Mapped[int]   = mapped_column(Integer, primary_key=True)
    breeder_id:     Mapped[int]   = mapped_column(ForeignKey("breeders.id"), nullable=False)
    variete:        Mapped[str]   = mapped_column(String(200), nullable=False)
    croisement:     Mapped[Optional[str]] = mapped_column(Text)
    sexe:           Mapped[SexeEnum] = mapped_column(SAEnum(SexeEnum), nullable=False)
    flo_min:        Mapped[int]   = mapped_column(Integer)           # jours
    flo_max:        Mapped[int]   = mapped_column(Integer)           # jours
    prix_achat:     Mapped[float] = mapped_column(Float, default=0)  # €
    nbr_pack:       Mapped[int]   = mapped_column(Integer)           # graines dans le pack original
    prix_graine:    Mapped[float] = mapped_column(Float, default=0)  # € calculé
    stock:          Mapped[int]   = mapped_column(Integer, default=0) # graines restantes
    recu:           Mapped[bool]  = mapped_column(Boolean, default=True)
    date_achat:     Mapped[Optional[date]] = mapped_column(Date)
    notes:          Mapped[Optional[str]]  = mapped_column(Text)
    created_at:     Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at:     Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    breeder:    Mapped["Breeder"] = relationship(back_populates="packs")
    utilisations: Mapped[list["UtilisationGraine"]] = relationship(back_populates="pack")


class UtilisationGraine(Base):
    """Traçabilité : quelle graine a été germée pour quel cycle"""
    __tablename__ = "utilisations_graines"

    id:         Mapped[int] = mapped_column(Integer, primary_key=True)
    pack_id:    Mapped[int] = mapped_column(ForeignKey("packs_graines.id"), nullable=False)
    culture_id: Mapped[Optional[int]] = mapped_column(ForeignKey("cultures.id"))
    quantite:   Mapped[int] = mapped_column(Integer, default=1)
    date:       Mapped[date] = mapped_column(Date)
    notes:      Mapped[Optional[str]] = mapped_column(Text)

    pack:    Mapped["PackGraines"] = relationship(back_populates="utilisations")
    culture: Mapped[Optional["Culture"]] = relationship(back_populates="graines_utilisees")


# ─── CULTURES ─────────────────────────────────────────────────────────────────

class Culture(Base):
    """Un cycle de culture complet (germination → récolte)"""
    __tablename__ = "cultures"

    id:               Mapped[int]   = mapped_column(Integer, primary_key=True)
    numero_session:   Mapped[int]   = mapped_column(Integer, unique=True)  # #1 → #38
    nom:              Mapped[Optional[str]] = mapped_column(String(200))
    statut:           Mapped[StatutCultureEnum] = mapped_column(SAEnum(StatutCultureEnum), default=StatutCultureEnum.en_cours)

    # Dates clés
    date_germination: Mapped[Optional[date]] = mapped_column(Date)
    date_debut_flo:   Mapped[Optional[date]] = mapped_column(Date)
    date_recolte:     Mapped[Optional[date]] = mapped_column(Date)

    # Setup technique
    type_lampe:       Mapped[Optional[TypeLampeEnum]] = mapped_column(SAEnum(TypeLampeEnum))
    puissance_w:      Mapped[Optional[int]]   = mapped_column(Integer)        # Watts
    tente_m2:         Mapped[Optional[float]] = mapped_column(Float)          # m²
    nb_plantes:       Mapped[Optional[int]]   = mapped_column(Integer)

    # Résultats
    quantite_g:       Mapped[Optional[float]] = mapped_column(Float)          # grammes récoltés
    ratio_g_w:        Mapped[Optional[float]] = mapped_column(Float)          # g/W
    notes:            Mapped[Optional[str]]   = mapped_column(Text)
    created_at:       Mapped[datetime]        = mapped_column(DateTime, server_default=func.now())

    graines_utilisees: Mapped[list["UtilisationGraine"]] = relationship(back_populates="culture")
    stock_fleurs:      Mapped[list["StockFleurs"]]        = relationship(back_populates="culture")
    extractions:       Mapped[list["Extraction"]]          = relationship(back_populates="culture")
    journal:           Mapped[list["JournalEntree"]]       = relationship(back_populates="culture", order_by="JournalEntree.date")


class JournalEntree(Base):
    """Journal de bord quotidien d'une culture"""
    __tablename__ = "journal_entrees"

    id:         Mapped[int]  = mapped_column(Integer, primary_key=True)
    culture_id: Mapped[int]  = mapped_column(ForeignKey("cultures.id"), nullable=False)
    date:       Mapped[date] = mapped_column(Date, nullable=False)
    phase:      Mapped[Optional[str]] = mapped_column(String(50))   # veg, flo, flush, recolte
    contenu:    Mapped[str]  = mapped_column(Text, nullable=False)
    ph:         Mapped[Optional[float]] = mapped_column(Float)
    ec:         Mapped[Optional[float]] = mapped_column(Float)
    temp_air:   Mapped[Optional[float]] = mapped_column(Float)
    humidite:   Mapped[Optional[float]] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    culture: Mapped["Culture"] = relationship(back_populates="journal")


# ─── STOCK FLEURS & HASH ──────────────────────────────────────────────────────

class StockFleurs(Base):
    """Stock de fleurs séchées"""
    __tablename__ = "stock_fleurs"

    id:           Mapped[int]   = mapped_column(Integer, primary_key=True)
    culture_id:   Mapped[Optional[int]] = mapped_column(ForeignKey("cultures.id"))
    variete:      Mapped[str]   = mapped_column(String(200), nullable=False)
    date_recolte: Mapped[Optional[date]] = mapped_column(Date)
    quantite_g:   Mapped[float] = mapped_column(Float, nullable=False)
    conserve_jar: Mapped[bool]  = mapped_column(Boolean, default=True)
    notes:        Mapped[Optional[str]] = mapped_column(Text)
    created_at:   Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at:   Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    culture:     Mapped[Optional["Culture"]]    = relationship(back_populates="stock_fleurs")
    extractions: Mapped[list["Extraction"]]     = relationship(back_populates="source_fleurs")


class StockHash(Base):
    """Stock de hash / concentrés"""
    __tablename__ = "stock_hash"

    id:           Mapped[int]   = mapped_column(Integer, primary_key=True)
    nom:          Mapped[str]   = mapped_column(String(200))
    varietes:     Mapped[Optional[str]] = mapped_column(Text)         # variétés mélangées
    quantite_g:   Mapped[float] = mapped_column(Float, nullable=False)
    date_creation: Mapped[Optional[date]] = mapped_column(Date)
    notes:        Mapped[Optional[str]]   = mapped_column(Text)
    created_at:   Mapped[datetime]        = mapped_column(DateTime, server_default=func.now())


# ─── EXTRACTIONS ──────────────────────────────────────────────────────────────

class Extraction(Base):
    """Session de presse rosin ou extraction"""
    __tablename__ = "extractions"

    id:               Mapped[int]   = mapped_column(Integer, primary_key=True)
    culture_id:       Mapped[Optional[int]] = mapped_column(ForeignKey("cultures.id"))
    source_fleurs_id: Mapped[Optional[int]] = mapped_column(ForeignKey("stock_fleurs.id"))
    type_extraction:  Mapped[TypeExtractionEnum] = mapped_column(SAEnum(TypeExtractionEnum), default=TypeExtractionEnum.rosin)
    date:             Mapped[date]  = mapped_column(Date, nullable=False)
    variete:          Mapped[Optional[str]] = mapped_column(String(200))
    input_g:          Mapped[float] = mapped_column(Float)   # grammes pressés
    output_g:         Mapped[float] = mapped_column(Float)   # grammes extraits
    ratio_pct:        Mapped[Optional[float]] = mapped_column(Float)  # % calculé
    temperature_c:    Mapped[Optional[int]]   = mapped_column(Integer)
    pression_t:       Mapped[Optional[float]] = mapped_column(Float)
    duree_s:          Mapped[Optional[int]]   = mapped_column(Integer)  # secondes
    notes:            Mapped[Optional[str]]   = mapped_column(Text)
    created_at:       Mapped[datetime]        = mapped_column(DateTime, server_default=func.now())

    culture:       Mapped[Optional["Culture"]]     = relationship(back_populates="extractions")
    source_fleurs: Mapped[Optional["StockFleurs"]] = relationship(back_populates="extractions")


# ─── MATÉRIEL ─────────────────────────────────────────────────────────────────

class Materiel(Base):
    """Inventaire du matériel"""
    __tablename__ = "materiel"

    id:           Mapped[int]   = mapped_column(Integer, primary_key=True)
    categorie:    Mapped[str]   = mapped_column(String(100))   # Lampe, Tente, Ventilation...
    nom:          Mapped[str]   = mapped_column(String(200), nullable=False)
    marque:       Mapped[Optional[str]] = mapped_column(String(100))
    modele:       Mapped[Optional[str]] = mapped_column(String(100))
    prix_achat:   Mapped[Optional[float]] = mapped_column(Float)
    date_achat:   Mapped[Optional[date]]  = mapped_column(Date)
    etat:         Mapped[EtatMaterielEnum] = mapped_column(SAEnum(EtatMaterielEnum), default=EtatMaterielEnum.bon)
    puissance_w:  Mapped[Optional[int]]   = mapped_column(Integer)
    notes:        Mapped[Optional[str]]   = mapped_column(Text)
    actif:        Mapped[bool]  = mapped_column(Boolean, default=True)
    created_at:   Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# ─── BREEDING ─────────────────────────────────────────────────────────────────

class Croisement(Base):
    """Arbre généalogique / breeding maison"""
    __tablename__ = "croisements"

    id:           Mapped[int] = mapped_column(Integer, primary_key=True)
    nom:          Mapped[str] = mapped_column(String(200), nullable=False)
    parent_1:     Mapped[Optional[str]] = mapped_column(String(200))
    parent_2:     Mapped[Optional[str]] = mapped_column(String(200))
    generation:   Mapped[Optional[str]] = mapped_column(String(20))   # F1, F2, BX1...
    statut:       Mapped[str]  = mapped_column(String(50), default="planifié")
    date_realise: Mapped[Optional[date]] = mapped_column(Date)
    graines_obtenues: Mapped[Optional[int]] = mapped_column(Integer)
    notes:        Mapped[Optional[str]] = mapped_column(Text)
    created_at:   Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
