from datetime import date
from typing import TYPE_CHECKING, Annotated, Optional

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.commande import Commande, CommandePublic
    from src.api.schemas.livraison import Livraison, LivraisonPublic


class ExpeditionBase(SQLModel):
    commande_id: int = Field(foreign_key="commandes.id", nullable=False)
    tracking_number: str = Field(
        max_length=20,
        nullable=False,
        unique=True,
        foreign_key="livraisons.tracking_number",
    )
    transporteur: str | None = Field(max_length=100, nullable=True, default=None)
    date_expedition: date | None = Field(default=None)
    date_livraison_prevue: date | None = Field(default=None)
    date_livraison_reelle: date | None = Field(default=None)
    statut: str | None = Field(max_length=30, default=None)


class Expedition(ExpeditionBase, table=True):
    __tablename__ = "expeditions"  # type: ignore

    id: int = Field(primary_key=True, nullable=False)
    commande: "Commande" = Relationship(back_populates="expeditions")
    livraison: Optional["Livraison"] = Relationship(back_populates="expedition")


class ExpeditionPublic(ExpeditionBase):
    id: int


class ExpeditionDetails(ExpeditionPublic):
    commande: Optional["CommandePublic"] = None
    livraison: Optional["LivraisonPublic"] = None


class ExpeditionQueryParams(PaginationParams):
    with_commande: bool = False
    with_livraison: bool = False
    date_from: date | None = None
    date_to: date | None = None


ExpeditionParams = Annotated[ExpeditionQueryParams, Query()]
