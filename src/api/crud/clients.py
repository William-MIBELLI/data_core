from sqlalchemy.orm import noload, selectinload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.client import Client, ClientParams


def get_client_params(params: ClientParams):
    relations = [
        ("produits", params.with_produits, selectinload),
        ("commandes", params.with_commandes, selectinload),
        ("historiques", params.with_historiques, selectinload),
        ("commandes_client", params.with_commandes_client, selectinload),
    ]

    return [
        loader(getattr(Client, attr)) if active else noload(getattr(Client, attr))
        for attr, active, loader in relations
    ]


def get_multi(params: ClientParams, session: Session):
    options = get_client_params(params)
    clients = session.exec(paginate(select(Client).options(*options), params)).all()
    return clients


def get(client_id: int, params: ClientParams, session: Session):
    options = get_client_params(params)
    client = session.exec(
        select(Client).options(*options).where(Client.id == client_id)
    ).one_or_none()

    return client
