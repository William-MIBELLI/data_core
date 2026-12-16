from datetime import UTC, datetime, timedelta
from secrets import compare_digest
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError

from src.api.schemas.auth import CurrentUser, RoleEnum, Token
from src.config import (
    API_PASSWORD_ADMIN,
    API_PASSWORD_ANALYSTE,
    API_PASSWORD_BI,
    JWT_ALGORITHM,
    JWT_EXPIRE_MINUTES,
    JWT_SECRET_KEY,
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

USERS = [
    ["admin@omega.com", RoleEnum.ADMIN, API_PASSWORD_ADMIN],
    ["analyste@omega.com", RoleEnum.ANALYSTE, API_PASSWORD_ANALYSTE],
    ["bi@omega.com", RoleEnum.BI, API_PASSWORD_BI],
]


def authenticate_user(username: str, password: str) -> CurrentUser | None:
    data_user = None
    for item in USERS:
        if item[0] == username:
            data_user = item

    if not data_user:
        return None

    if not compare_digest(password, data_user[2]):
        return None

    return CurrentUser(username=username, role=data_user[1])


def create_access_token(user: CurrentUser) -> Token:
    payload = {
        "sub": user.username,
        "role": user.role,
        "exp": datetime.now(UTC) + timedelta(minutes=int(JWT_EXPIRE_MINUTES)),
    }
    token = jwt.encode(payload=payload, key=JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return Token(access_token=token)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> CurrentUser:
    try:
        payload = jwt.decode(token, key=JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except InvalidTokenError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return CurrentUser(username=payload["sub"], role=RoleEnum(payload["role"]))


def require_roles(*allowed_roles: RoleEnum):
    def role_checker(
        current_user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> CurrentUser:
        if current_user.role not in allowed_roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed")

        return current_user

    return role_checker
