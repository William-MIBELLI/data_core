from sqlalchemy.orm import noload, selectinload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.transporteur import Transporteur, TransporteurParams


def get_transporteur_options(params: TransporteurParams):
    relations = [("tournees", params.with_tournees, selectinload)]

    return [
        (
            loader(getattr(Transporteur, attr))
            if active
            else noload(getattr(Transporteur, attr))
        )
        for attr, active, loader in relations
    ]


def get_multi(params: TransporteurParams, session: Session):
    options = get_transporteur_options(params)
    statement = select(Transporteur).options(*options)

    return session.exec(paginate(statement, params)).all()


def get(transporteur_id: int, params: TransporteurParams, session: Session):
    options = get_transporteur_options(params)
    statement = (
        select(Transporteur).options(*options).where(Transporteur.id == transporteur_id)
    )
    return session.exec(statement).one_or_none()
