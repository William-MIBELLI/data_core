from sqlalchemy.orm import joinedload, noload, selectinload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.commande import Commande, CommandeParams


def get_commande_params(params: CommandeParams):
    relations = [
        ("client", params.with_client, joinedload),
        ("entrepot", params.with_entrepot, joinedload),
        ("expeditions", params.with_expeditions, selectinload),
        ("ligne_commandes", params.with_ligne_commandes, selectinload),
    ]

    return [
        loader(getattr(Commande, attr)) if active else noload(getattr(Commande, attr))
        for attr, active, loader in relations
    ]


def get_multi(params: CommandeParams, session: Session):
    options = get_commande_params(params)
    commandes = session.exec(paginate(select(Commande).options(*options), params)).all()
    return commandes


def get(commande_id: int, params: CommandeParams, session: Session):
    options = get_commande_params(params)
    commande = session.exec(
        select(Commande).options(*options).where(Commande.id == commande_id)
    ).one_or_none()
    return commande