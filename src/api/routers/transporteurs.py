from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import transporteurs as crud_transporteurs
from src.api.deps import SessionDep
from src.api.schemas import TransporteurDetails, TransporteurParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/transporteurs",
    tags=["transporteurs"],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE))],
)


@router.get(
    "/",
    response_model=list[TransporteurDetails],
    description="Récupère les tranporteurs",
)
def read_transporteurs(params: TransporteurParams, session: SessionDep):
    return crud_transporteurs.get_multi(params, session)


@router.get(
    "/{transporteur_id}",
    response_model=TransporteurDetails,
    description="Récupère un transporteur via son Id",
)
def read_transporteur(
    transporteur_id: int,
    params: TransporteurParams,
    session: SessionDep,
):
    transporteur = crud_transporteurs.get(transporteur_id, params, session)
    if not transporteur:
        raise HTTPException(404, "Aucun transporteur trouvé")
    return transporteur
