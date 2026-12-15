from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.db.session import get_db
from app.models import Pregunta
from app.schemas.pregunta import (
    PreguntaCreate,
    PreguntaUpdate,
    PreguntaRead,
)
from app.services import evaluacion_service as service


router = APIRouter(
    prefix="/preguntas",
    tags=["Preguntas"],
    dependencies=[Depends(require_admin)],
)


@router.post(
    "",
    response_model=PreguntaRead,
    status_code=201,
)
def crear_pregunta(
    datos: PreguntaCreate,
    db: Session = Depends(get_db),
):
    return service.crear_pregunta(db, datos)


@router.get(
    "",
    response_model=list[PreguntaRead],
)
def listar_preguntas(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    evaluacion_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    filtro = (
        Pregunta.evaluacion_id == evaluacion_id
        if evaluacion_id is not None
        else None
    )

    return service.listar(
        db,
        Pregunta,
        skip,
        limit,
        filtro,
    )


@router.get(
    "/{pregunta_id}",
    response_model=PreguntaRead,
)
def obtener_pregunta(
    pregunta_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return service.obtener(
        db,
        Pregunta,
        pregunta_id,
    )


@router.put(
    "/{pregunta_id}",
    response_model=PreguntaRead,
)
def actualizar_pregunta(
    datos: PreguntaUpdate,
    pregunta_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return service.actualizar_pregunta(
        db,
        pregunta_id,
        datos,
    )


@router.delete(
    "/{pregunta_id}",
    status_code=204,
)
def eliminar_pregunta(
    pregunta_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    service.eliminar_pregunta(
        db,
        pregunta_id,
    )

    return Response(status_code=204)
