from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import entrepots as crud_entrepots
from src.api.deps import SessionDep
from src.api.schemas import EntrepotDetails, EntrepotParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/entrepots",
    tags=["entrepots"],
    dependencies=[
        Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE, RoleEnum.BI))
    ],
)


@router.get(
    "/", response_model=list[EntrepotDetails], description="Récupère les entrepôts"
)
def read_entrepots(params: EntrepotParams, session: SessionDep):
    entrepots = crud_entrepots.get_multi(params, session)
    return entrepots


@router.get(
    "/{entrepot_id}",
    response_model=EntrepotDetails,
    description="Récupère un entrepot via son Id",
)
def read_entrepot(entrepot_id: int, params: EntrepotParams, session: SessionDep):
    entrepot = crud_entrepots.get(entrepot_id, params, session)
    if not entrepot:
        raise HTTPException(404, "Aucun entrepôt n'a été trouvé")
    return entrepot
