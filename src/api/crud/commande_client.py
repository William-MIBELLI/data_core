from sqlalchemy.orm import joinedload, noload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.commande_client import CommandeClient, CommandeClientParams


def get_commande_client_options(params: CommandeClientParams):
    relations = [
        ("produit", params.with_produit, joinedload),
        ("entrepot", params.with_entrepot, joinedload),
        ("client", params.with_client, joinedload),
    ]

    return [
        loader(getattr(CommandeClient, attr))
        if active
        else noload(getattr(CommandeClient, attr))
        for attr, active, loader in relations
    ]


def get_multi(params: CommandeClientParams, session: Session):
    options = get_commande_client_options(params=params)
    statement = select(CommandeClient).options(*options)
    commandes_clients = session.exec(paginate(statement=statement, params=params)).all()
    return commandes_clients


def get(commande_client_id: int, params: CommandeClientParams, session: Session):
    options = get_commande_client_options(params=params)
    statement = (
        select(CommandeClient)
        .options(*options)
        .where(CommandeClient.id == commande_client_id)
    )
    return session.exec(statement=statement).one_or_none()
