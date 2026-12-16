from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import livraisons as crud_livraisons
from src.api.deps import SessionDep
from src.api.schemas.auth import RoleEnum
from src.api.schemas.livraison import LivraisonDetails, LivraisonParams
from src.api.security import require_roles

router = APIRouter(
    prefix="/livraisons",
    tags=["livraisons"],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE))],
)


@router.get(
    "/",
    response_model=list[LivraisonDetails],
    response_model_exclude_none=True,
    description="Récupère les livraison",
)
def read_livraisons(params: LivraisonParams, session: SessionDep):
    return crud_livraisons.get_multi(params, session)


@router.get(
    "/{tracking_number}",
    response_model=LivraisonDetails,
    response_model_exclude_none=True,
    description="Récupère une livraison via son Id",
)
def read_livraison(tracking_number: str, params: LivraisonParams, session: SessionDep):
    livraison = crud_livraisons.get(tracking_number, params, session)
    if not livraison:
        raise HTTPException(404, "Aucune livraison trouvée")
    return livraison
