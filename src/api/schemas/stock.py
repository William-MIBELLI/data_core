from datetime import date
from typing import TYPE_CHECKING, Annotated, Optional

from fastapi import Query
from sqlmodel import Field, Relationship, SQLModel

from src.api.deps import PaginationParams

if TYPE_CHECKING:
    from src.api.schemas.entrepot import Entrepot, EntrepotPublic
    from src.api.schemas.produit import Produit, ProduitPublic


class StockBase(SQLModel):
    entrepot_id: int = Field(foreign_key="entrepots.id", nullable=False)
    produit_id: int = Field(foreign_key="produits.id", nullable=False)
    quantite: int | None = Field(default=None)
    date_maj: date | None = Field(default=None)


class Stock(StockBase, table=True):
    __tablename__ = "stocks"  # type: ignore

    id: int = Field(primary_key=True, nullable=False)
    entrepot: "Entrepot" = Relationship(back_populates="stocks")
    produit: "Produit" = Relationship(back_populates="stocks")


class StockPublic(StockBase):
    id: int


class StockDetails(StockPublic):
    entrepot: Optional["EntrepotPublic"] = None
    produit: Optional["ProduitPublic"] = None


class StockQueryParams(PaginationParams):
    with_entrepot: bool = False
    with_produit: bool = False


StockParams = Annotated[StockQueryParams, Query()]
