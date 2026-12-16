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
    from src.api.schemas.produit import Produit, ProduitPublic


class ClientBase(SQLModel):
    code: str = Field(max_length=30, unique=True, nullable=False)
    nom: str = Field(max_length=100, nullable=False)
    secteur: str | None = Field(max_length=100, default=None)


class Client(ClientBase, table=True):
    __tablename__ = "clients"  # type: ignore

    id: int = Field(primary_key=True)
    produits: list["Produit"] = Relationship(back_populates="client")
    commandes: list["Commande"] = Relationship(back_populates="client")
    historiques: list["HistoriqueExpedition"] = Relationship(back_populates="client")
    commandes_client: list["CommandeClient"] = Relationship(back_populates="client")


class ClientPublic(ClientBase):
    id: int


class ClientDetails(ClientPublic):
    produits: list["ProduitPublic"] = []
    commandes: list["CommandePublic"] = []
    historiques: list["HistoriqueExpeditionPublic"] = []
    commandes_client: list["CommandeClientPublic"] = []


class ClientQueryParams(PaginationParams):
    with_produits: bool = False
    with_commandes: bool = False
    with_historiques: bool = False
    with_commandes_client: bool = False


ClientParams = Annotated[ClientQueryParams, Query()]
