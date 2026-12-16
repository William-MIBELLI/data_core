from fastapi import APIRouter, Depends, HTTPException

from src.api.crud import clients as crud_client
from src.api.deps import SessionDep
from src.api.schemas import ClientDetails, ClientParams
from src.api.schemas.auth import RoleEnum
from src.api.security import require_roles

router = APIRouter(
    prefix="/clients",
    tags=["clients"],
    dependencies=[
        Depends(require_roles(RoleEnum.ADMIN, RoleEnum.ANALYSTE, RoleEnum.BI))
    ],
)


@router.get("/", response_model=list[ClientDetails], response_model_exclude_none=True)
def read_clients(params: ClientParams, session: SessionDep):
    return crud_client.get_multi(params, session)


@router.get(
    "/{client_id}", response_model=ClientDetails, response_model_exclude_none=True
)
def read_client(client_id: int, params: ClientParams, session: SessionDep):
    c = crud_client.get(client_id, params, session)
    if not c:
        raise HTTPException(404, "Aucun client n'a été trouvé")
    return c
