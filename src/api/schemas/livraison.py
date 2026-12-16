from datetime import time
from typing import TYPE_CHECKING, Annotated, Literal, Optional

import sqlalchemy as sa
from fastapi import Query
from pydantic import field_validator
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams
from src.api.schemas.statut import StatutEnum

if TYPE_CHECKING:
    from src.api.schemas.expedition import Expedition, ExpeditionPublic
    from src.api.schemas.tournee import Tournee, TourneePublic


class LivraisonBase(SQLModel):
    ville_livraison: str = Field(max_length=100, nullable=False)
    heure_estimee: time = Field(nullable=False)
    heure_reelle: time | None = Field(default=None, nullable=True)
    statut: StatutEnum = Field(
        nullable=False,
        sa_type=sa.Enum(
            StatutEnum,
            values_callable=lambda x: [e.value for e in x],
            native_enum=False,
        ),
    )
    tournee_id: int = Field(nullable=False, foreign_key="tournees.id")
    source: str = Field(nullable=False)


class Livraison(LivraisonBase, table=True):
    __tablename__ = "livraisons"  # type: ignore

    id: int | None = Field(default=None)
    tracking_number: str = Field(max_length=100, nullable=False, primary_key=True)
    tournee: "Tournee" = Relationship(back_populates="livraisons")
    expedition: Optional["Expedition"] = Relationship(
        back_populates="livraison", sa_relationship_kwargs={"uselist": False}
    )


class LivraisonPublic(LivraisonBase):
    id: int | None = Field(default=None)
    tracking_number: str


class LivraisonDetails(LivraisonPublic):
    tournee: Optional["TourneePublic"] = None
    expedition: Optional["ExpeditionPublic"] = None


class LivraisonQueryParams(PaginationParams):
    with_tournee: bool = False
    with_expedition: bool = False
    statut: StatutEnum | None = None
    source: Literal["api", "scraping"] | None = None

    @field_validator("statut", mode="before")
    @staticmethod
    def parse_statut(v):
        if not v:
            return None
        key = str(v).strip().upper()
        if key in StatutEnum.__members__:
            return StatutEnum[key]
        return v


LivraisonParams = Annotated[LivraisonQueryParams, Query()]
