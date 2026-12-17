from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.db.session import get_db
from app.models import Usuario
from app.schemas.intento import IntentoRead
from app.schemas.progreso_ruta import (
    RutaProgresoRead,
    RutaProgresoResumenRead,
)
from app.schemas.usuario import (
    UsuarioAdminUpdate,
    UsuarioRead,
)
from app.services import (
    intento_service,
    progreso_ruta_service,
    usuario_service,
)

router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "",
    response_model=list[UsuarioRead],
)
def listar_usuarios(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return usuario_service.listar_usuarios(
        db,
        skip,
        limit,
    )


@router.get(
    "/{usuario_id}",
    response_model=UsuarioRead,
)
def obtener_usuario(
    usuario_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return usuario_service.obtener_usuario_o_error(
        db,
        usuario_id,
    )


@router.put(
    "/{usuario_id}",
    response_model=UsuarioRead,
)
def actualizar_usuario(
    datos: UsuarioAdminUpdate,
    usuario_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    administrador: Usuario = Depends(require_admin),
):
    return usuario_service.actualizar_usuario(
        db=db,
        usuario_id=usuario_id,
        rol=datos.rol,
        activo=datos.activo,
        administrador_id=administrador.id,
    )


@router.get(
    "/{usuario_id}/progreso/rutas",
    response_model=list[RutaProgresoResumenRead],
)
def consultar_progreso_estudiante(
    usuario_id: int = Path(gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    estudiante = usuario_service.obtener_estudiante_o_error(db, usuario_id)

    return progreso_ruta_service.listar_progreso_rutas(db, estudiante.id, skip, limit)


@router.get(
    "/{usuario_id}/progreso/rutas/{ruta_id}",
    response_model=RutaProgresoRead,
)
def consultar_progreso_ruta_estudiante(
    usuario_id: int = Path(gt=0),
    ruta_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    estudiante = usuario_service.obtener_estudiante_o_error(db, usuario_id)

    return progreso_ruta_service.obtener_progreso_ruta(db, estudiante.id, ruta_id)


@router.get(
    "/{usuario_id}/intentos",
    response_model=list[IntentoRead],
)
def consultar_intentos_estudiante(
    usuario_id: int = Path(gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    evaluacion_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    estudiante = usuario_service.obtener_estudiante_o_error(db, usuario_id)

    return intento_service.listar_mis_intentos(
        db, estudiante.id, skip, limit, evaluacion_id
    )
