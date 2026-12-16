from typing import TYPE_CHECKING, Annotated, Optional

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.commande import Commande, CommandePublic
    from src.api.schemas.produit import Produit, ProduitPublic


class LigneCommandeBase(SQLModel):
    commande_id: int = Field(foreign_key="commandes.id", nullable=False)
    produit_id: int = Field(foreign_key="produits.id", nullable=False)
    quantite: int | None = Field(default=None)


class LigneCommande(LigneCommandeBase, table=True):
    __tablename__ = "lignes_commande"  # type: ignore

    id: int = Field(primary_key=True)
    commande: "Commande" = Relationship(back_populates="ligne_commandes")
    produit: "Produit" = Relationship(back_populates="ligne_commandes")


class LigneCommandePublic(LigneCommandeBase):
    id: int


class LigneCommandeDetails(LigneCommandePublic):
    commande: Optional["CommandePublic"] = None
    produit: Optional["ProduitPublic"] = None


class LigneCommandeQueryParams(PaginationParams):
    with_commande: bool = False
    with_produit: bool = False


LigneCommandeParams = Annotated[LigneCommandeQueryParams, Query()]
