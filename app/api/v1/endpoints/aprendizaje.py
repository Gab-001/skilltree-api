from fastapi import APIRouter, Depends, Path, Query, Request
from sqlalchemy.orm import Session

from app.api.dependencies import require_student
from app.core.rate_limit import INTENTO_LIMIT, PROGRESO_LIMIT, limiter
from app.db.session import get_db
from app.models import Usuario
from app.schemas.aprendizaje import (
    EvaluacionEstudianteRead,
    EvaluacionResumenRead,
)
from app.schemas.intento import (
    IntentoCreate,
    IntentoRead,
)
from app.schemas.progreso_habilidad import (
    ProgresoManualCreate,
    ProgresoRead,
)
from app.schemas.progreso_ruta import (
    RutaProgresoRead,
    RutaProgresoResumenRead,
)
from app.services import (
    aprendizaje_service,
    intento_service,
    progreso_ruta_service,
    progreso_service,
)

router = APIRouter(
    prefix="/aprendizaje",
    tags=["Aprendizaje"],
    dependencies=[Depends(require_student)],
)


@router.get(
    "/evaluaciones",
    response_model=list[EvaluacionResumenRead],
)
def listar_evaluaciones(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    ruta_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):

    return aprendizaje_service.listar_evaluaciones_disponibles(
        db,
        skip,
        limit,
        ruta_id,
    )


@router.get(
    "/evaluaciones/{evaluacion_id}",
    response_model=EvaluacionEstudianteRead,
)
def obtener_evaluacion(
    evaluacion_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):

    return aprendizaje_service.obtener_contenido_evaluacion(
        db,
        evaluacion_id,
    )


@router.post(
    "/intentos",
    response_model=IntentoRead,
    status_code=201,
)
@limiter.limit(INTENTO_LIMIT)
def realizar_evaluacion(
    request: Request,
    datos: IntentoCreate,
    usuario: Usuario = Depends(require_student),
    db: Session = Depends(get_db),
):

    return intento_service.registrar_intento(
        db,
        usuario.id,
        datos,
    )


@router.get(
    "/intentos",
    response_model=list[IntentoRead],
)
def consultar_mis_intentos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    evaluacion_id: int | None = Query(default=None, gt=0),
    usuario: Usuario = Depends(require_student),
    db: Session = Depends(get_db),
):

    return intento_service.listar_mis_intentos(
        db,
        usuario.id,
        skip,
        limit,
        evaluacion_id,
    )


@router.post(
    "/progreso/manual",
    response_model=ProgresoRead,
)
@limiter.limit(PROGRESO_LIMIT)
def completar_habilidad_manual(
    request: Request,
    datos: ProgresoManualCreate,
    usuario: Usuario = Depends(require_student),
    db: Session = Depends(get_db),
):

    return progreso_service.adquirir_habilidad_manual(
        db,
        usuario.id,
        datos.habilidad_id,
    )


@router.get(
    "/progreso",
    response_model=list[ProgresoRead],
)
def consultar_mi_progreso(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    usuario: Usuario = Depends(require_student),
    db: Session = Depends(get_db),
):

    return progreso_service.listar_mi_progreso(
        db,
        usuario.id,
        skip,
        limit,
    )


@router.get(
    "/progreso/rutas",
    response_model=list[RutaProgresoResumenRead],
)
def consultar_progreso_rutas(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    usuario: Usuario = Depends(require_student),
    db: Session = Depends(get_db),
):

    return progreso_ruta_service.listar_progreso_rutas(
        db,
        usuario.id,
        skip,
        limit,
    )


@router.get(
    "/progreso/rutas/{ruta_id}",
    response_model=RutaProgresoRead,
)
def consultar_progreso_ruta(
    ruta_id: int = Path(gt=0),
    usuario: Usuario = Depends(require_student),
    db: Session = Depends(get_db),
):

    return progreso_ruta_service.obtener_progreso_ruta(
        db,
        usuario.id,
        ruta_id,
    )
