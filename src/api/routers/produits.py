from fastapi import APIRouter, Depends, HTTPException, status

from src.api.crud import produits as crud_produit
from src.api.deps import SessionDep
from src.api.schemas import ProduitDetails, ProduitParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/produits",
    tags=["produits"],
    dependencies=[
        Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE, RoleEnum.BI))
    ],
)


@router.get("/", response_model_exclude_none=True, response_model=list[ProduitDetails])
def read_produits(params: ProduitParams, session: SessionDep):
    produits = crud_produit.get_multi(params=params, session=session)
    return produits


@router.get("/{produit_id}", response_model=ProduitDetails)
def read_produit(produit_id: int, params: ProduitParams, session: SessionDep):
    produit = crud_produit.get(produit_id, params, session)
    if not produit:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aucun produit trouvé")
    return produit
