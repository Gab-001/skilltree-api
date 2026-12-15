from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.db.session import get_db
from app.models import Opcion
from app.schemas.opcion import (
    OpcionCreate,
    OpcionUpdate,
    OpcionAdminRead,
)
from app.services import evaluacion_service as service


router = APIRouter(
    prefix="/opciones",
    tags=["Opciones"],
    dependencies=[Depends(require_admin)],
)


@router.post(
    "",
    response_model=OpcionAdminRead,
    status_code=201,
)
def crear_opcion(
    datos: OpcionCreate,
    db: Session = Depends(get_db),
):
    return service.crear_opcion(db, datos)


@router.get(
    "",
    response_model=list[OpcionAdminRead],
)
def listar_opciones(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    pregunta_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    filtro = (
        Opcion.pregunta_id == pregunta_id
        if pregunta_id is not None
        else None
    )

    return service.listar(
        db,
        Opcion,
        skip,
        limit,
        filtro,
    )


@router.get(
    "/{opcion_id}",
    response_model=OpcionAdminRead,
)
def obtener_opcion(
    opcion_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return service.obtener(
        db,
        Opcion,
        opcion_id,
    )


@router.put(
    "/{opcion_id}",
    response_model=OpcionAdminRead,
)
def actualizar_opcion(
    datos: OpcionUpdate,
    opcion_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return service.actualizar_opcion(
        db,
        opcion_id,
        datos,
    )


@router.delete(
    "/{opcion_id}",
    status_code=204,
)
def eliminar_opcion(
    opcion_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    service.eliminar_opcion(
        db,
        opcion_id,
    )

    return Response(status_code=204)
