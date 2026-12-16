from enum import Enum

from sqlmodel import SQLModel


class RoleEnum(str, Enum):
    ADMIN = "ADMIN"
    ANALYSTE = "ANALYSTE"
    BI = "BI"


class Token(SQLModel, table=False):
    access_token: str
    token_type: str = "bearer"


class CurrentUser(SQLModel, table=False):
    username: str
    role: RoleEnum
