from sqlalchemy.orm import joinedload, noload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.livraison import Livraison, LivraisonParams


def get_livraison_options(params: LivraisonParams):
    relations = [
        ("tournee", params.with_tournee),
        ("expedition", params.with_expedition),
    ]

    return [
        (
            joinedload(getattr(Livraison, attr))
            if active
            else noload(getattr(Livraison, attr))
        )
        for attr, active in relations
    ]


def get_multi(params: LivraisonParams, session: Session):

    options = get_livraison_options(params)
    statement = select(Livraison).options(*options)

    if params.statut:
        statement = statement.where(Livraison.statut == params.statut)

    if params.source:
        statement = statement.where(Livraison.source == params.source)

    statement = paginate(statement, params)
    return session.exec(statement).all()


def get(tracking_number: str, params: LivraisonParams, session: Session):
    options = get_livraison_options(params)
    statement = (
        select(Livraison)
        .options(*options)
        .where(Livraison.tracking_number == tracking_number)
    )
    return session.exec(statement).one_or_none()
