from sqlalchemy.orm import joinedload, noload, selectinload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.produit import Produit, ProduitParams


def get_produit_params(params: ProduitParams):
    relations = [
        ("client", params.with_client, joinedload),
        ("stocks", params.with_stocks, selectinload),
        ("ligne_commandes", params.with_ligne_commandes, selectinload),
        ("commandes_client", params.with_commandes_client, selectinload),
    ]
    return [
        loader(getattr(Produit, attr)) if active else noload(getattr(Produit, attr))
        for attr, active, loader in relations
    ]


def get_multi(params: ProduitParams, session: Session):
    options = get_produit_params(params)
    statement = select(Produit).options(*options)
    statement = paginate(statement=statement, params=params)
    produits = session.exec(statement).all()
    return produits


def get(produit_id: int, params: ProduitParams, session: Session):
    options = get_produit_params(params)
    produit = session.exec(
        select(Produit).options(*options).where(Produit.id == produit_id)
    ).one_or_none()
    return produit
