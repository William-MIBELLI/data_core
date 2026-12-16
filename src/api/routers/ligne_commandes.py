from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import ligne_commandes as crud_ligne_commandes
from src.api.deps import SessionDep
from src.api.schemas import LigneCommandeDetails, LigneCommandeParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/ligne_commandes",
    tags=["ligne_commandes"],
    dependencies=[
        Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE, RoleEnum.BI))
    ],
)


@router.get(
    "/",
    response_model=list[LigneCommandeDetails],
    response_model_exclude_none=True,
    description="Récupère les lignes de commandes",
)
def read_ligne_commandes(params: LigneCommandeParams, session: SessionDep):
    return crud_ligne_commandes.get_multi(params, session)


@router.get(
    "/{ligne_commande_id}",
    response_model=LigneCommandeDetails,
    response_model_exclude_none=True,
    description="Récupère une ligne commande via son Id",
)
def read_ligne_commande(
    ligne_commande_id: int,
    params: LigneCommandeParams,
    session: SessionDep,
):
    ligne_commande = crud_ligne_commandes.get(ligne_commande_id, params, session)
    if not ligne_commande:
        raise HTTPException(404, "Aucune ligne commande n'a été trouvée")
    return ligne_commande
