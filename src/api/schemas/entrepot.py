from typing import TYPE_CHECKING, Annotated

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.commande import Commande, CommandePublic
    from src.api.schemas.commande_client import CommandeClient, CommandeClientPublic
    from src.api.schemas.historique_expedition import (
        HistoriqueExpedition,
        HistoriqueExpeditionPublic,
    )
    from src.api.schemas.stock import Stock, StockPublic


class EntrepotBase(SQLModel):
    code: str = Field(max_length=20, unique=True, nullable=False)
    nom: str = Field(max_length=100, nullable=False)
    ville: str = Field(max_length=100, nullable=False)
    capacite_palettes: int | None = Field(default=None)


class Entrepot(EntrepotBase, table=True):
    __tablename__ = "entrepots"  # type: ignore

    id: int = Field(primary_key=True)

    commandes: list["Commande"] = Relationship(back_populates="entrepot")
    stocks: list["Stock"] = Relationship(back_populates="entrepot")
    historiques: list["HistoriqueExpedition"] = Relationship(back_populates="entrepot")
    commandes_client: list["CommandeClient"] = Relationship(back_populates="entrepot")


class EntrepotPublic(EntrepotBase):
    id: int


class EntrepotDetails(EntrepotPublic):
    commandes: list["CommandePublic"] = []
    stocks: list["StockPublic"] = []
    historiques: list["HistoriqueExpeditionPublic"] = []
    commandes_client: list["CommandeClientPublic"] = []


class EntrepotQueryParams(PaginationParams):
    with_commandes: bool = False
    with_stocks: bool = False
    with_historiques: bool = False
    with_commandes_client: bool = False


EntrepotParams = Annotated[EntrepotQueryParams, Query()]
