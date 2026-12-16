from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import commande_client as crud_cc
from src.api.deps import SessionDep
from src.api.schemas import CommandeClientDetails, CommandeClientParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/commandes_clients",
    tags=["commandes_clients"],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.BI))],
)


@router.get(
    "/",
    response_model_exclude_none=True,
    response_model=list[CommandeClientDetails],
    description="Récupère les commandes clients",
)
def read_commandes_clients(params: CommandeClientParams, session: SessionDep):
    commandes_clients = crud_cc.get_multi(params=params, session=session)
    return commandes_clients


@router.get(
    "/{commande_client_id}",
    response_model_exclude_none=True,
    response_model=CommandeClientDetails,
    description="Récupère une commande client via son id",
)
def read_commandes_client(
    commande_client_id: int, params: CommandeClientParams, session: SessionDep
):
    commande_client = crud_cc.get(
        commande_client_id=commande_client_id, params=params, session=session
    )
    if not commande_client:
        raise HTTPException(404, "Aucune commande client trouvée")
    return commande_client
