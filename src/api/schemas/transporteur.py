from typing import TYPE_CHECKING, Annotated

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.tournee import Tournee, TourneePublic


class TransporteurBase(SQLModel):
    nom: str = Field(max_length=100, nullable=False)
    contact_hash: str = Field(max_length=64, nullable=False)


class Transporteur(TransporteurBase, table=True):
    __tablename__ = "transporteurs"  # type: ignore

    id: int | None = Field(primary_key=True, default=None)

    tournees: list["Tournee"] = Relationship(back_populates="transporteur")


class TransporteurPublic(TransporteurBase):
    id: int


class TransporteurDetails(TransporteurPublic):
    tournees: list["TourneePublic"] = []


class TransporteurQueryParams(PaginationParams):
    with_tournees: bool = False


TransporteurParams = Annotated[TransporteurQueryParams, Query()]
