from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import expeditions as crud_expeditions
from src.api.deps import SessionDep
from src.api.schemas import ExpeditionDetails, ExpeditionParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/expeditions",
    tags=["expeditions"],
    dependencies=[
        Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE, RoleEnum.BI))
    ],
)


@router.get(
    "/",
    response_model=list[ExpeditionDetails],
    description="Récupère les expéditions",
    response_model_exclude_none=True,
)
def read_expeditions(params: ExpeditionParams, session: SessionDep):
    return crud_expeditions.get_multi(params, session)


@router.get(
    "/{expedition_id}",
    response_model=ExpeditionDetails,
    description="Récupère une expédition via son Id",
    response_model_exclude_none=True,
)
def read_expedition(
    expedition_id: int,
    params: ExpeditionParams,
    session: SessionDep,
):
    expedition = crud_expeditions.get(expedition_id, params, session)

    if not expedition:
        raise HTTPException(404, "Aucune expédition trouvée")
    return expedition
