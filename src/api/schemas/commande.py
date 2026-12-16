from datetime import date
from typing import TYPE_CHECKING, Annotated, Optional

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.client import Client, ClientPublic
    from src.api.schemas.entrepot import Entrepot, EntrepotPublic
    from src.api.schemas.expedition import Expedition, ExpeditionPublic
    from src.api.schemas.ligne_commande import LigneCommande, LigneCommandePublic


class CommandeBase(SQLModel):
    client_id: int = Field(foreign_key="clients.id", nullable=False)
    entrepot_id: int = Field(foreign_key="entrepots.id", nullable=False)
    date_commande: date | None = Field(default=None)
    statut: str | None = Field(max_length=30, default=None)


class Commande(CommandeBase, table=True):
    __tablename__ = "commandes"  # type: ignore

    id: int = Field(primary_key=True)

    client: "Client" = Relationship(back_populates="commandes")
    entrepot: "Entrepot" = Relationship(back_populates="commandes")
    expeditions: list["Expedition"] = Relationship(back_populates="commande")
    ligne_commandes: list["LigneCommande"] = Relationship(back_populates="commande")


class CommandePublic(CommandeBase):
    id: int


class CommandeDetails(CommandePublic):
    client: Optional["ClientPublic"] = None
    entrepot: Optional["EntrepotPublic"] = None
    expeditions: list["ExpeditionPublic"] = []
    ligne_commandes: list["LigneCommandePublic"] = []


class CommandeQueryParams(PaginationParams):
    with_client: bool = False
    with_entrepot: bool = False
    with_expeditions: bool = False
    with_ligne_commandes: bool = False


CommandeParams = Annotated[CommandeQueryParams, Query()]
