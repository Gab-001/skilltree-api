from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.db.session import get_db
from app.models import Evaluacion
from app.schemas.evaluacion import (
    EvaluacionCreate,
    EvaluacionUpdate,
    EvaluacionRead,
)
from app.services import evaluacion_service as service


router = APIRouter(
    prefix="/evaluaciones",
    tags=["Evaluaciones"],
    dependencies=[Depends(require_admin)],
)


@router.post(
    "",
    response_model=EvaluacionRead,
    status_code=201,
)
def crear_evaluacion(
    datos: EvaluacionCreate,
    db: Session = Depends(get_db),
):
    return service.crear_evaluacion(db, datos)


@router.get(
    "",
    response_model=list[EvaluacionRead],
)
def listar_evaluaciones(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    habilidad_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    filtro = (
        Evaluacion.habilidad_id == habilidad_id
        if habilidad_id is not None
        else None
    )

    return service.listar(
        db,
        Evaluacion,
        skip,
        limit,
        filtro,
    )


@router.get(
    "/{evaluacion_id}",
    response_model=EvaluacionRead,
)
def obtener_evaluacion(
    evaluacion_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return service.obtener(
        db,
        Evaluacion,
        evaluacion_id,
    )


@router.put(
    "/{evaluacion_id}",
    response_model=EvaluacionRead,
)
def actualizar_evaluacion(
    datos: EvaluacionUpdate,
    evaluacion_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return service.actualizar_evaluacion(
        db,
        evaluacion_id,
        datos,
    )


@router.delete(
    "/{evaluacion_id}",
    status_code=204,
)
def eliminar_evaluacion(
    evaluacion_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    service.eliminar_evaluacion(
        db,
        evaluacion_id,
    )

    return Response(status_code=204)
