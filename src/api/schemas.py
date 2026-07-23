from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class VenteInput(BaseModel):
    """
    Schéma de validation des données de ventes entrantes.
    Les noms de champs sont en minuscules pour correspondre aux colonnes Spark.
    """

    id: str

    region: str

    prix_ht: float = Field(..., gt=0, description="Prix hors taxe de la vente")

    taux_tva: float = Field(..., ge=0, le=1, description="Taux de TVA (ex: 0.20)")

    date_vente: Optional[date] = None


class RegionOutput(BaseModel):
    """Schéma de la réponse agrégée par région."""

    region: str
    total_ventes_ttc: float = Field(
        ..., description="Total agrégé des ventes TTC pour cette région."
    )
