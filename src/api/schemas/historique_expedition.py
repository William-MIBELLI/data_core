from datetime import date
from typing import TYPE_CHECKING, Annotated, Optional

import sqlalchemy as sa
from fastapi import Query
from pydantic import field_validator
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams
from src.api.schemas.statut import StatutEnum

if TYPE_CHECKING:
    from src.api.schemas.client import Client, ClientPublic
    from src.api.schemas.entrepot import Entrepot, EntrepotPublic


class HistoriqueExpeditionBase(SQLModel):
    categorie_produit: str = Field(max_length=50, nullable=False)
    date_expedition: date = Field(nullable=False)
    poids_kg: float = Field(nullable=False)
    delai_livraison_jour: int = Field(nullable=False)
    cout_transport_eur: float = Field(nullable=False)
    statut: StatutEnum = Field(
        nullable=False,
        sa_type=sa.Enum(
            StatutEnum,
            values_callable=lambda x: [e.value for e in x],
            native_enum=False,
        ),
    )
    annee: int = Field(nullable=False)
    client_id: int = Field(foreign_key="clients.id", nullable=False)
    entrepot_id: int = Field(foreign_key="entrepots.id", nullable=False)


class HistoriqueExpedition(HistoriqueExpeditionBase, table=True):
    __tablename__ = "historique"  # type: ignore

    id: int = Field(primary_key=True, nullable=False)
    client: "Client" = Relationship(back_populates="historiques")
    entrepot: "Entrepot" = Relationship(back_populates="historiques")


class HistoriqueExpeditionPublic(HistoriqueExpeditionBase):
    id: int


class HistoriqueExpeditionDetails(HistoriqueExpeditionPublic):
    client: Optional["ClientPublic"] = None
    entrepot: Optional["EntrepotPublic"] = None


class HistoriqueExpeditionQueryParams(PaginationParams):
    date_from: date | None = None
    date_to: date | None = None
    statut: StatutEnum | None = None
    with_client: bool = False
    with_entrepot: bool = False

    @field_validator("statut", mode="before")
    @staticmethod
    def parse_statut(v):
        if not v:
            return None
        key = str(v).strip().upper()
        if key in StatutEnum.__members__:
            return StatutEnum[key]
        return v


HistoriqueExpeditionParams = Annotated[HistoriqueExpeditionQueryParams, Query()]
