from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import stocks as crud_stocks
from src.api.deps import SessionDep
from src.api.schemas import StockDetails, StockParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/stocks",
    tags=["stocks"],
    dependencies=[
        Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE, RoleEnum.BI))
    ],
)


@router.get(
    "/",
    response_model=list[StockDetails],
    response_model_exclude_none=True,
    description="Récupère les stocks",
)
def read_stocks(params: StockParams, session: SessionDep):
    return crud_stocks.get_multi(params, session)


@router.get(
    "/{stock_id}",
    response_model=StockDetails,
    response_model_exclude_none=True,
    description="Récupère un stock via son Id",
)
def read_stock(stock_id: int, params: StockParams, session: SessionDep):
    stock = crud_stocks.get(stock_id, params, session)
    if not stock:
        raise HTTPException(404, "Aucun stock trouvé")
    return stock
