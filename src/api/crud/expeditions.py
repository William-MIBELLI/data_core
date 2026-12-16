from sqlalchemy.orm import joinedload, noload
from sqlmodel import Session, col, select

from src.api.deps import paginate
from src.api.schemas.expedition import Expedition, ExpeditionParams


def get_expedition_options(params: ExpeditionParams):
    relations = [
        ("commande", params.with_commande, joinedload),
        ("livraison", params.with_livraison, joinedload),
    ]

    return [
        (
            loader(getattr(Expedition, attr))
            if active
            else noload(getattr(Expedition, attr))
        )
        for attr, active, loader in relations
    ]


def get_multi(params: ExpeditionParams, session: Session):

    options = get_expedition_options(params)
    statement = select(Expedition).options(*options)

    if params.date_from:
        statement = statement.where(col(Expedition.date_expedition) >= params.date_from)

    if params.date_to:
        statement = statement.where(col(Expedition.date_expedition) <= params.date_to)

    expeditions = session.exec(paginate(statement, params)).all()
    return expeditions


def get(expedition_id: int, params: ExpeditionParams, session: Session):
    options = get_expedition_options(params)
    expedition = session.exec(
        select(Expedition).options(*options).where(Expedition.id == expedition_id)
    ).one_or_none()
    return expedition
