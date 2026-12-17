from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models import Usuario
from app.schemas.usuario import UsuarioCreate

DUMMY_HASH = hash_password("dummy-password-not-for-login")


def obtener_usuario(
    db: Session,
    usuario_id: int,
) -> Usuario | None:
    return db.get(Usuario, usuario_id)


def obtener_por_email(
    db: Session,
    email: str,
) -> Usuario | None:

    consulta = select(Usuario).where(Usuario.email == email.strip().lower())

    return db.scalar(consulta)


def registrar_usuario(
    db: Session,
    datos: UsuarioCreate,
) -> Usuario:

    email = str(datos.email).strip().lower()

    if obtener_por_email(db, email) is not None:
        raise HTTPException(
            status_code=409,
            detail="El email ya esta registrado",
        )

    usuario = Usuario(
        email=email,
        password_hash=hash_password(datos.password),
        rol="estudiante",
        activo=True,
    )

    db.add(usuario)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Conflicto al registrar el usuario",
        ) from None

    db.refresh(usuario)

    return usuario


def autenticar_usuario(
    db: Session,
    email: str,
    password: str,
) -> Usuario:

    usuario = obtener_por_email(db, email)

    hashed = usuario.password_hash if usuario is not None else DUMMY_HASH

    password_valida = verify_password(password, hashed)

    if usuario is None or not password_valida or not usuario.activo:
        raise HTTPException(
            status_code=401,
            detail="Credenciales invalidas",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return usuario


def listar_usuarios(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> list[Usuario]:

    consulta = select(Usuario).order_by(Usuario.id).offset(skip).limit(limit)

    return list(db.scalars(consulta).all())


def obtener_usuario_o_error(
    db: Session,
    usuario_id: int,
) -> Usuario:

    usuario = obtener_usuario(db, usuario_id)

    if usuario is None:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado",
        )

    return usuario


def actualizar_usuario(
    db: Session,
    usuario_id: int,
    rol: str,
    activo: bool,
    administrador_id: int,
) -> Usuario:

    usuario = obtener_usuario_o_error(db, usuario_id)

    if usuario.id == administrador_id:
        if rol != "administrador" or not activo:
            raise HTTPException(
                status_code=409,
                detail="No puede quitarse sus propios permisos",
            )

    if usuario.rol != rol:
        raise HTTPException(
            status_code=409,
            detail="El cambio de rol no esta habilitado en este MVP",
        )

    usuario.activo = activo

    db.commit()
    db.refresh(usuario)

    return usuario


def obtener_estudiante_o_error(
    db: Session,
    usuario_id: int,
) -> Usuario:
    usuario = obtener_usuario_o_error(db, usuario_id)

    if usuario.rol != "estudiante":
        raise HTTPException(
            status_code=404,
            detail="Estudiante no encontrado",
        )

    return usuario
