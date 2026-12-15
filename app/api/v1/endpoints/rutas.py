from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_admin
from app.db.session import get_db
from app.schemas.ruta import RutaCreate, RutaRead, RutaUpdate
from app.services import ruta_service

router = APIRouter(
    prefix="/rutas",
    tags=["Rutas de aprendizaje"],
)


@router.post(
    "",
    dependencies=[Depends(require_admin)],
    response_model=RutaRead,
    status_code=201,
)
def crear_ruta(
    datos: RutaCreate,
    db: Session = Depends(get_db),
):
    return ruta_service.crear_ruta(db, datos)


@router.get(
    "",
    dependencies=[Depends(get_current_user)],
    response_model=list[RutaRead],
)
def listar_rutas(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return ruta_service.listar_rutas(db, skip, limit)


@router.get(
    "/{ruta_id}",
    dependencies=[Depends(get_current_user)],
    response_model=RutaRead,
)
def obtener_ruta(
    ruta_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return ruta_service.obtener_ruta(db, ruta_id)


@router.put(
    "/{ruta_id}",
    dependencies=[Depends(require_admin)],
    response_model=RutaRead,
)
def actualizar_ruta(
    datos: RutaUpdate,
    ruta_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    return ruta_service.actualizar_ruta(db, ruta_id, datos)


@router.delete(
    "/{ruta_id}",
    dependencies=[Depends(require_admin)],
    status_code=204,
)
def eliminar_ruta(
    ruta_id: int = Path(gt=0),
    db: Session = Depends(get_db),
):
    ruta_service.eliminar_ruta(db, ruta_id)

    return Response(status_code=204)
