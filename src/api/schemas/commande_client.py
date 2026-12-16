from datetime import date
from typing import TYPE_CHECKING, Annotated, Optional

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.client import Client, ClientPublic
    from src.api.schemas.entrepot import Entrepot, EntrepotPublic
    from src.api.schemas.produit import Produit, ProduitPublic


class CommandeClientBase(SQLModel):
    ref_commande: str = Field(max_length=50, nullable=False)
    date_commande: date = Field(nullable=False)
    produit_id: int = Field(foreign_key="produits.id", nullable=False)
    libelle: str = Field(max_length=100, nullable=False)
    quantite: int = Field(gt=0, nullable=False)
    entrepot_id: int = Field(foreign_key="entrepots.id", nullable=False)
    client_id: int = Field(nullable=False, foreign_key="clients.id")
    poids_kg: float | None = Field(default=None)
    chaine_froid_requise: bool | None = Field(default=None)


class CommandeClient(CommandeClientBase, table=True):
    __tablename__ = "commandes_clients"  # type: ignore

    id: int = Field(primary_key=True, nullable=False)
    produit: "Produit" = Relationship(back_populates="commandes_client")
    entrepot: "Entrepot" = Relationship(back_populates="commandes_client")
    client: "Client" = Relationship(back_populates="commandes_client")


class CommandeClientPublic(CommandeClientBase):
    id: int


class CommandeClientDetails(CommandeClientPublic):
    produit: Optional["ProduitPublic"] = None
    entrepot: Optional["EntrepotPublic"] = None
    client: Optional["ClientPublic"] = None


class CommandeClientQueryParams(PaginationParams):
    with_client: bool = False
    with_produit: bool = False
    with_entrepot: bool = False


CommandeClientParams = Annotated[CommandeClientQueryParams, Query()]
