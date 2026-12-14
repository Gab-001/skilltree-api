from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import Usuario
from app.services.usuario_service import obtener_usuario


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="api/v1/auth/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Usuario:

    credentials_exception = HTTPException(
        status_code=401,
        detail="Credenciales invalidas o expiradas",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        usuario_id = decode_access_token(token)
    except InvalidTokenError:
        raise credentials_exception from None

    usuario = obtener_usuario(db, usuario_id)

    if usuario is None or not usuario.activo:
        raise credentials_exception

    return usuario


def require_admin(
    usuario: Usuario = Depends(get_current_user),
) -> Usuario:

    if usuario.rol != "administrador":
        raise HTTPException(
            status_code=403,
            detail="Se requieren permisos de administrador",
        )

    return usuario


def require_student(
    usuario: Usuario = Depends(get_current_user),
) -> Usuario:

    if usuario.rol != "estudiante":
        raise HTTPException(
            status_code=403,
            detail="Se requieren permisos de estudiante",
        )

    return usuario
