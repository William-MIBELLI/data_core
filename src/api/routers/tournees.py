from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import tournees as crud_tournees
from src.api.deps import SessionDep
from src.api.schemas import TourneeDetails, TourneeParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/tournees",
    tags=["tournees"],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE))],
)


@router.get(
    "/",
    response_model=list[TourneeDetails],
    response_model_exclude_none=True,
    description="Récupère les tournées",
)
def read_tournees(params: TourneeParams, session: SessionDep):
    return crud_tournees.get_multi(params, session)


@router.get(
    "/{tournee_id}",
    response_model=TourneeDetails,
    response_model_exclude_none=True,
    description="Récupère une tournée via son Id",
)
def read_tournee(tournee_id: int, params: TourneeParams, session: SessionDep):
    tournee = crud_tournees.get(tournee_id, params, session)
    if not tournee:
        raise HTTPException(404, "Aucune tournée trouvée")
    return tournee
