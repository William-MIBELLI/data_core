from sqlalchemy.orm import joinedload, noload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.historique_expedition import (
    HistoriqueExpedition,
    HistoriqueExpeditionParams,
)


def get_historique_options(params: HistoriqueExpeditionParams):
    relations = [
        ("client", params.with_client, joinedload),
        ("entrepot", params.with_entrepot, joinedload),
    ]

    return [
        (
            loader(getattr(HistoriqueExpedition, attr))
            if active
            else noload(getattr(HistoriqueExpedition, attr))
        )
        for attr, active, loader in relations
    ]


def get_multi(params: HistoriqueExpeditionParams, session: Session):
    options = get_historique_options(params=params)
    statement = select(HistoriqueExpedition).options(*options)
    if params.date_from:
        statement = statement.where(
            HistoriqueExpedition.date_expedition >= params.date_from
        )

    if params.date_to:
        statement = statement.where(
            HistoriqueExpedition.date_expedition <= params.date_to
        )

    if params.statut:
        statement = statement.where(HistoriqueExpedition.statut == params.statut)

    statement = paginate(statement, params)
    historiques = session.exec(statement).all()
    return historiques


def get(historique_id: int, params: HistoriqueExpeditionParams, session: Session):
    options = get_historique_options(params=params)
    statement = (
        select(HistoriqueExpedition)
        .options(*options)
        .where(HistoriqueExpedition.id == historique_id)
    )

    return session.exec(statement).one_or_none()
