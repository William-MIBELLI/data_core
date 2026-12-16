from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import commandes as crud_commandes
from src.api.deps import SessionDep
from src.api.schemas import CommandeDetails, CommandeParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/commandes",
    tags=["commandes"],
    dependencies=[
        Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE, RoleEnum.BI))
    ],
)


@router.get(
    "/",
    response_model_exclude_none=True,
    response_model=list[CommandeDetails],
    description="Récupère les commandes",
)
def read_commandes(params: CommandeParams, session: SessionDep):
    commandes = crud_commandes.get_multi(params, session)
    return commandes


@router.get(
    "/{commande_id}",
    response_model_exclude_none=True,
    response_model=CommandeDetails,
    description="Récupère une commande via son id",
)
def read_commande(commande_id: int, params: CommandeParams, session: SessionDep):
    commande = crud_commandes.get(commande_id, params, session)
    if not commande:
        raise HTTPException(404, "Aucune commande n'a été trouvée")
    return commande
