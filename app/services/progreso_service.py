from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import (
    Habilidad,
    RutaAprendizaje,
    ProgresoHabilidad,
)


def adquirir_habilidad(
    db: Session,
    usuario_id: int,
    habilidad_id: int,
):

    fecha = datetime.now(timezone.utc)

    consulta = insert(ProgresoHabilidad).values(
        usuario_id=usuario_id,
        habilidad_id=habilidad_id,
        estado="adquirida",
        fecha=fecha,
    )

    consulta = consulta.on_conflict_do_update(
        constraint="uq_progreso_usuario_habilidad",
        set_={
            "estado": "adquirida",
            "fecha": fecha,
        },
        where=(
            ProgresoHabilidad.estado != "adquirida"
        ),
    )

    db.execute(consulta)

    return db.scalar(
        select(ProgresoHabilidad)
        .where(
            ProgresoHabilidad.usuario_id == usuario_id,
            ProgresoHabilidad.habilidad_id == habilidad_id,
        )
        .execution_options(populate_existing=True)
    )


def adquirir_habilidad_manual(
    db: Session,
    usuario_id: int,
    habilidad_id: int,
):

    habilidad = db.scalar(
        select(Habilidad)
        .where(Habilidad.id == habilidad_id)
        .with_for_update()
    )

    if habilidad is None:
        raise HTTPException(
            status_code=404,
            detail="Habilidad no encontrada",
        )

    if habilidad.tipo != "manual":
        raise HTTPException(
            status_code=409,
            detail="La habilidad requiere aprobar una evaluacion",
        )

    ruta = db.get(
        RutaAprendizaje,
        habilidad.ruta_id,
    )

    if ruta is None or not ruta.activa:
        raise HTTPException(
            status_code=409,
            detail="La ruta no esta activa",
        )

    progreso = adquirir_habilidad(
        db,
        usuario_id,
        habilidad_id,
    )

    db.commit()
    db.refresh(progreso)

    return progreso


def listar_mi_progreso(
    db: Session,
    usuario_id: int,
    skip: int = 0,
    limit: int = 20,
):

    consulta = (
        select(ProgresoHabilidad)
        .where(
            ProgresoHabilidad.usuario_id == usuario_id
        )
        .order_by(ProgresoHabilidad.id)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(consulta).all())
