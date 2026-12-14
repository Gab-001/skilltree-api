from app.api.dependencies import get_current_user
from app.models import Usuario

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import Token
from app.schemas.usuario import UsuarioCreate, UsuarioRead
from app.services import usuario_service
from app.core.security import create_access_token


router = APIRouter(
    prefix="/auth",
    tags=["Autenticacion"],
)


@router.post(
    "/register",
    response_model=UsuarioRead,
    status_code=201,
)
def registrar(
    datos: UsuarioCreate,
    db: Session = Depends(get_db),
):
    return usuario_service.registrar_usuario(db, datos)


@router.post(
    "/login",
    response_model=Token,
)
def login(
    formulario: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    usuario = usuario_service.autenticar_usuario(
        db,
        formulario.username,
        formulario.password,
    )

    return Token(
        access_token=create_access_token(usuario.id)
    )



@router.get(
    "/me",
    response_model=UsuarioRead,
)
def obtener_perfil(
    usuario: Usuario = Depends(get_current_user),
):
    return usuario
