from sqlalchemy.orm import joinedload, noload
from sqlmodel import Session, select

from src.api.deps import paginate
from src.api.schemas.stock import Stock, StockParams


def get_stock_options(params: StockParams):
    relations = [("produit", params.with_produit), ("entrepot", params.with_entrepot)]

    return [
        (joinedload(getattr(Stock, attr)) if active else noload(getattr(Stock, attr)))
        for attr, active in relations
    ]


def get_multi(params: StockParams, session: Session):
    options = get_stock_options(params)
    statement = paginate(select(Stock).options(*options), params)

    return session.exec(statement).all()


def get(stock_id: int, params: StockParams, session: Session):
    options = get_stock_options(params)
    statement = select(Stock).options(*options).where(Stock.id == stock_id)
    return session.exec(statement).one_or_none()
