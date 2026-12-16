from sqlalchemy.orm import noload, selectinload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.entrepot import Entrepot, EntrepotParams


def get_entrepot_options(params: EntrepotParams):
    relations = [
        ("commandes", params.with_commandes, selectinload),
        ("stocks", params.with_stocks, selectinload),
        ("historiques", params.with_historiques, selectinload),
        ("commandes_client", params.with_commandes_client, selectinload),
    ]

    return [
        loader(getattr(Entrepot, attr)) if active else noload(getattr(Entrepot, attr))
        for attr, active, loader in relations
    ]


def get_multi(params: EntrepotParams, session: Session):
    options = get_entrepot_options(params)
    entrepots = session.exec(paginate(select(Entrepot).options(*options), params)).all()
    return entrepots


def get(entrepot_id: int, params: EntrepotParams, session: Session):
    options = get_entrepot_options(params)
    entrepot = session.exec(
        select(Entrepot).options(*options).where(Entrepot.id == entrepot_id)
    ).one_or_none()
    return entrepot
