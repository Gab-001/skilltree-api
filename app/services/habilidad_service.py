from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    Habilidad,
    RutaAprendizaje,
    Evaluacion,
    ProgresoHabilidad,
)
from app.schemas.habilidad import (
    HabilidadCreate,
    HabilidadUpdate,
)


def validar_ruta(db: Session, ruta_id: int):
    ruta = db.get(RutaAprendizaje, ruta_id)

    if ruta is None:
        raise HTTPException(
            status_code=404,
            detail="Ruta de aprendizaje no encontrada",
        )

    return ruta


def obtener_habilidad(
    db: Session,
    habilidad_id: int,
) -> Habilidad:

    habilidad = db.get(Habilidad, habilidad_id)

    if habilidad is None:
        raise HTTPException(
            status_code=404,
            detail="Habilidad no encontrada",
        )

    return habilidad


def listar_habilidades(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    ruta_id: int | None = None,
    tipo: str | None = None,
) -> list[Habilidad]:

    consulta = select(Habilidad)

    if ruta_id is not None:
        validar_ruta(db, ruta_id)
        consulta = consulta.where(
            Habilidad.ruta_id == ruta_id
        )

    if tipo is not None:
        consulta = consulta.where(
            Habilidad.tipo == tipo
        )

    consulta = (
        consulta
        .order_by(Habilidad.id)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(consulta).all())


def tiene_dependencias(
    db: Session,
    habilidad_id: int,
) -> bool:

    evaluacion = db.scalar(
        select(Evaluacion.id)
        .where(Evaluacion.habilidad_id == habilidad_id)
        .limit(1)
    )

    progreso = db.scalar(
        select(ProgresoHabilidad.id)
        .where(
            ProgresoHabilidad.habilidad_id == habilidad_id
        )
        .limit(1)
    )

    return evaluacion is not None or progreso is not None


def guardar_habilidad(
    db: Session,
    habilidad: Habilidad,
) -> Habilidad:

    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Conflicto de integridad de datos",
        ) from None

    db.refresh(habilidad)

    return habilidad


def crear_habilidad(
    db: Session,
    datos: HabilidadCreate,
) -> Habilidad:

    validar_ruta(db, datos.ruta_id)

    habilidad = Habilidad(**datos.model_dump())

    db.add(habilidad)

    return guardar_habilidad(db, habilidad)


def actualizar_habilidad(
    db: Session,
    habilidad_id: int,
    datos: HabilidadUpdate,
) -> Habilidad:

    habilidad = obtener_habilidad(db, habilidad_id)

    validar_ruta(db, datos.ruta_id)

    cambio_estructural = (
        habilidad.tipo != datos.tipo
        or habilidad.ruta_id != datos.ruta_id
    )

    if cambio_estructural and tiene_dependencias(
        db, habilidad_id
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "No se puede cambiar el tipo o la ruta "
                "de una habilidad con registros asociados"
            ),
        )

    for campo, valor in datos.model_dump().items():
        setattr(habilidad, campo, valor)

    return guardar_habilidad(db, habilidad)


def eliminar_habilidad(
    db: Session,
    habilidad_id: int,
) -> None:

    habilidad = obtener_habilidad(db, habilidad_id)

    if tiene_dependencias(db, habilidad_id):
        raise HTTPException(
            status_code=409,
            detail="La habilidad tiene registros asociados",
        )

    try:
        db.delete(habilidad)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="La habilidad tiene registros asociados",
        ) from None
