from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_admin
from app.db.session import get_db
from app.schemas.habilidad import (
    HabilidadCreate,
    HabilidadRead,
    HabilidadUpdate,
    TipoHabilidad,
)
from app.services import habilidad_service

router = APIRouter(
    prefix="/habilidades",
    tags=["Habilidades"],
)


@router.post(
    "",
    dependencies=[Depends(require_admin)],
    response_model=HabilidadRead,
    status_code=201,
)
def crear_habilidad(
    datos: HabilidadCreate,
    db: Session = Depends(get_db),
):
    return habilidad_service.crear_habilidad(db, datos)


@router.get(
    "",
    dependencies=[Depends(get_current_user)],
    response_model=list[HabilidadRead],
)
def listar_habilidades(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    ruta_id: int | None = Query(default=None, gt=0),
    tipo: TipoHabilidad | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return habilidad_service.listar_habilidades(
        db,
        skip=skip,
        limit=limit,
        ruta_id=ruta_id,
        tipo=tipo,
    )


@router.get(
    "/{habilidad_id}",
    dependencies=[Depends(get_current_user)],
    response_model=HabilidadRead,
)
def obtener_habilidad(
    habilidad_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return habilidad_service.obtener_habilidad(db, habilidad_id)


@router.put(
    "/{habilidad_id}",
    dependencies=[Depends(require_admin)],
    response_model=HabilidadRead,
)
def actualizar_habilidad(
    datos: HabilidadUpdate,
    habilidad_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return habilidad_service.actualizar_habilidad(db, habilidad_id, datos)


@router.delete(
    "/{habilidad_id}",
    dependencies=[Depends(require_admin)],
    status_code=204,
)
def eliminar_habilidad(
    habilidad_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    habilidad_service.eliminar_habilidad(db, habilidad_id)

    return Response(status_code=204)
