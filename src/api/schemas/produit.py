from decimal import Decimal
from typing import TYPE_CHECKING, Annotated, Optional

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.client import Client, ClientPublic
    from src.api.schemas.commande_client import CommandeClient, CommandeClientPublic
    from src.api.schemas.ligne_commande import LigneCommande, LigneCommandePublic
    from src.api.schemas.stock import Stock, StockPublic


class ProduitBase(SQLModel):
    sku: str = Field(max_length=20, unique=True, nullable=False)
    libelle: str = Field(max_length=150, nullable=False)
    client_id: int = Field(foreign_key="clients.id", nullable=False)
    categorie: str | None = Field(max_length=50, default=None)
    poids_kg: Decimal | None = Field(default=None, max_digits=6, decimal_places=2)
    temperature_dirigee: bool | None = Field(default=None)


class Produit(ProduitBase, table=True):
    __tablename__ = "produits"  # type: ignore

    id: int = Field(primary_key=True)

    client: "Client" = Relationship(back_populates="produits")
    ligne_commandes: list["LigneCommande"] = Relationship(back_populates="produit")
    stocks: list["Stock"] = Relationship(back_populates="produit")
    commandes_client: list["CommandeClient"] = Relationship(back_populates="produit")


class ProduitPublic(ProduitBase):
    id: int


class ProduitDetails(ProduitPublic):
    client: Optional["ClientPublic"] = None
    ligne_commandes: list["LigneCommandePublic"] | None = None
    stocks: list["StockPublic"] | None = None
    commandes_client: list["CommandeClientPublic"] | None = None


class ProduitQueryParams(PaginationParams):
    with_client: bool = False
    with_ligne_commandes: bool = False
    with_stocks: bool = False
    with_commandes_client : bool = False


ProduitParams = Annotated[ProduitQueryParams, Query()]
