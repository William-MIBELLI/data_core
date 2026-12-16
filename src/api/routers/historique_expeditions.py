from fastapi import APIRouter, Depends, HTTPException, status

from src.api.crud import historique_expeditions as crud_historique_expedition
from src.api.deps import SessionDep
from src.api.schemas import HistoriqueExpeditionDetails, HistoriqueExpeditionParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/historique_expedition",
    tags=["historique_expedition"],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.BI))],
)


@router.get(
    path="/",
    response_model=list[HistoriqueExpeditionDetails],
    description="Récupère l'historique des expéditions",
    response_model_exclude_none=True,
)
def read_historique_expeditions(
    params: HistoriqueExpeditionParams, session: SessionDep
):
    return crud_historique_expedition.get_multi(params, session)


@router.get(
    path="/{historique_id}",
    response_model=HistoriqueExpeditionDetails,
    description="récupère un historique via son Id",
    response_model_exclude_none=True,
)
def read_historique_expedition(
    historique_id: int,
    params: HistoriqueExpeditionParams,
    session: SessionDep,
):
    historique =  crud_historique_expedition.get(historique_id, params, session)
    if not historique:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aucun historique trouvé")
    return historique