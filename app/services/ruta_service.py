from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import RutaAprendizaje, Habilidad
from app.schemas.ruta import RutaCreate, RutaUpdate


def obtener_ruta(db: Session, ruta_id: int) -> RutaAprendizaje:
    ruta = db.get(RutaAprendizaje, ruta_id)

    if ruta is None:
        raise HTTPException(
            status_code=404,
            detail="Ruta de aprendizaje no encontrada",
        )

    return ruta


def listar_rutas(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> list[RutaAprendizaje]:

    consulta = (
        select(RutaAprendizaje)
        .order_by(RutaAprendizaje.id)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(consulta).all())


def guardar_ruta(db: Session, ruta: RutaAprendizaje):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(
                getattr(exc.orig, "diag", None),
                "constraint_name",
                None,
            ) == "uq_rutas_aprendizaje_nombre"
        ):
            raise HTTPException(
                status_code=409,
                detail="Ya existe una ruta con ese nombre",
            ) from None

        raise

    db.refresh(ruta)
    return ruta


def crear_ruta(
    db: Session,
    datos: RutaCreate,
) -> RutaAprendizaje:

    ruta = RutaAprendizaje(**datos.model_dump())

    db.add(ruta)

    return guardar_ruta(db, ruta)


def actualizar_ruta(
    db: Session,
    ruta_id: int,
    datos: RutaUpdate,
) -> RutaAprendizaje:

    ruta = obtener_ruta(db, ruta_id)

    for campo, valor in datos.model_dump().items():
        setattr(ruta, campo, valor)

    return guardar_ruta(db, ruta)


def eliminar_ruta(db: Session, ruta_id: int) -> None:
    ruta = obtener_ruta(db, ruta_id)

    habilidad = db.scalar(
        select(Habilidad.id)
        .where(Habilidad.ruta_id == ruta_id)
        .limit(1)
    )

    if habilidad is not None:
        raise HTTPException(
            status_code=409,
            detail="La ruta tiene habilidades asociadas",
        )

    try:
        db.delete(ruta)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="La ruta tiene registros asociados",
        ) from None
