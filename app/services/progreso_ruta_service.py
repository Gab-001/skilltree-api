from fastapi import HTTPException
from sqlalchemy import select, func, and_, case
from sqlalchemy.orm import Session

from app.models import (
    RutaAprendizaje,
    Habilidad,
    ProgresoHabilidad,
)

from app.schemas.progreso_ruta import (
    HabilidadProgresoRead,
    RutaProgresoResumenRead,
    RutaProgresoRead,
)


def calcular_porcentaje(
    adquiridas: int,
    total: int,
) -> float:

    if total < 0 or not 0 <= adquiridas <= total:
        raise ValueError("Cantidad de habilidades invalida")

    if total == 0:
        return 0.0

    return round(adquiridas * 100 / total, 2)


def construir_resumen(
    ruta_id: int,
    nombre: str,
    total: int,
    adquiridas: int,
):

    return RutaProgresoResumenRead(
        ruta_id=ruta_id,
        nombre=nombre,
        total_habilidades=total,
        habilidades_adquiridas=adquiridas,
        habilidades_pendientes=total - adquiridas,
        porcentaje=calcular_porcentaje(
            adquiridas,
            total,
        ),
        completada=total > 0 and adquiridas == total,
    )


def obtener_progreso_ruta(
    db: Session,
    usuario_id: int,
    ruta_id: int,
):

    ruta = db.get(RutaAprendizaje, ruta_id)

    if ruta is None or not ruta.activa:
        raise HTTPException(
            status_code=404,
            detail="Ruta no disponible",
        )

    consulta = (
        select(Habilidad, ProgresoHabilidad)
        .outerjoin(
            ProgresoHabilidad,
            and_(
                ProgresoHabilidad.habilidad_id == Habilidad.id,
                ProgresoHabilidad.usuario_id == usuario_id,
            ),
        )
        .where(Habilidad.ruta_id == ruta_id)
        .order_by(Habilidad.id)
    )

    registros = db.execute(consulta).all()

    habilidades = []

    for habilidad, progreso in registros:

        habilidades.append(
            HabilidadProgresoRead(
                habilidad_id=habilidad.id,
                nombre=habilidad.nombre,
                descripcion=habilidad.descripcion,
                tipo=habilidad.tipo,
                estado=(
                    progreso.estado
                    if progreso is not None
                    else "pendiente"
                ),
                fecha=(
                    progreso.fecha
                    if progreso is not None
                    else None
                ),
            )
        )

    adquiridas = sum(
        h.estado == "adquirida"
        for h in habilidades
    )

    resumen = construir_resumen(
        ruta.id,
        ruta.nombre,
        len(habilidades),
        adquiridas,
    )

    return RutaProgresoRead(
        **resumen.model_dump(),
        habilidades=habilidades,
    )


def listar_progreso_rutas(
    db: Session,
    usuario_id: int,
    skip: int = 0,
    limit: int = 20,
):

    consulta = (
        select(
            RutaAprendizaje.id,
            RutaAprendizaje.nombre,
            func.count(Habilidad.id).label("total"),
            func.sum(
                case(
                    (
                        ProgresoHabilidad.estado == "adquirida",
                        1,
                    ),
                    else_=0,
                )
            ).label("adquiridas"),
        )
        .outerjoin(
            Habilidad,
            Habilidad.ruta_id == RutaAprendizaje.id,
        )
        .outerjoin(
            ProgresoHabilidad,
            and_(
                ProgresoHabilidad.habilidad_id == Habilidad.id,
                ProgresoHabilidad.usuario_id == usuario_id,
            ),
        )
        .where(RutaAprendizaje.activa.is_(True))
        .group_by(
            RutaAprendizaje.id,
            RutaAprendizaje.nombre,
        )
        .order_by(RutaAprendizaje.id)
        .offset(skip)
        .limit(limit)
    )

    registros = db.execute(consulta).all()

    return [
        construir_resumen(
            registro.id,
            registro.nombre,
            registro.total,
            registro.adquiridas,
        )
        for registro in registros
    ]
