from typing import Annotated

from fastapi import Depends
from pydantic import BaseModel, Field
from sqlmodel import Session
from sqlmodel.sql.expression import SelectOfScalar

from src.api.database import get_session


class PaginationParams(BaseModel):
    limit: int = Field(default=100, gt=0, le=100)
    offset: int = Field(default=0, ge=0)
    model_config = {"extra": "forbid"}


def paginate[T](
    statement: SelectOfScalar[T], params: PaginationParams
) -> SelectOfScalar[T]:
    return statement.offset(params.offset).limit(params.limit)


SessionDep = Annotated[Session, Depends(get_session)]
