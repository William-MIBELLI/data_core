from datetime import date as dt_time
from typing import TYPE_CHECKING, Annotated, Optional

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.livraison import Livraison, LivraisonPublic
    from src.api.schemas.transporteur import Transporteur, TransporteurPublic


class TourneeBase(SQLModel):
    chauffeur_hash: str = Field(max_length=64, nullable=False)
    date_tournee: dt_time = Field(nullable=False)
    transporteur_id: int = Field(foreign_key="transporteurs.id", nullable=False)
    vehicule_id: str = Field(max_length=50, nullable=False)


class Tournee(TourneeBase, table=True):
    __tablename__ = "tournees"  # type: ignore

    id: int = Field(primary_key=True, nullable=False)

    livraisons: list["Livraison"] = Relationship(back_populates="tournee")
    transporteur: "Transporteur" = Relationship(back_populates="tournees")


class TourneePublic(TourneeBase):
    id: int


class TourneeDetails(TourneePublic):
    livraisons: list["LivraisonPublic"] = []
    transporteur: Optional["TransporteurPublic"] = None


class TourneeQueryParams(PaginationParams):
    with_livraisons: bool = False
    with_transporteur: bool = False
    date_from: dt_time | None = None
    date_to: dt_time | None = None


TourneeParams = Annotated[TourneeQueryParams, Query()]
