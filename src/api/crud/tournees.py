from sqlalchemy.orm import joinedload, noload, selectinload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.tournee import Tournee, TourneeParams


def get_tournee_options(params: TourneeParams):
    relations = [
        ("livraisons", params.with_livraisons, selectinload),
        ("transporteur", params.with_transporteur, joinedload),
    ]

    return [
        loader(getattr(Tournee, attr)) if active else noload(getattr(Tournee, attr))
        for attr, active, loader in relations
    ]


def get_multi(params: TourneeParams, session: Session):
    options = get_tournee_options(params)
    statement = select(Tournee).options(*options)

    if params.date_from:
        statement = statement.where(Tournee.date_tournee >= params.date_from)

    if params.date_to:
        statement = statement.where(Tournee.date_tournee <= params.date_to)

    return session.exec(paginate(statement, params)).all()


def get(tournee_id: int, params: TourneeParams, session: Session):
    options = get_tournee_options(params)
    statement = select(Tournee).options(*options).where(Tournee.id == tournee_id)

    return session.exec(statement).one_or_none()
