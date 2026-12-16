from sqlalchemy.orm import joinedload, noload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.ligne_commande import LigneCommande, LigneCommandeParams


def get_lc_options(params: LigneCommandeParams):
    relations = [
        ("commande", params.with_commande, joinedload),
        ("produit", params.with_produit, joinedload),
    ]

    return [
        (
            loader(getattr(LigneCommande, attr))
            if active
            else noload(getattr(LigneCommande, attr))
        )
        for attr, active, loader in relations
    ]


def get_multi(params: LigneCommandeParams, session: Session):
    options = get_lc_options(params)
    statement = paginate(select(LigneCommande).options(*options), params)
    ligne_commandes = session.exec(statement).all()
    return ligne_commandes


def get(ligne_commande_id: int, params: LigneCommandeParams, session: Session):
    options = get_lc_options(params)
    ligne_commande = session.exec(
        select(LigneCommande)
        .options(*options)
        .where(LigneCommande.id == ligne_commande_id)
    ).one_or_none()
    return ligne_commande
