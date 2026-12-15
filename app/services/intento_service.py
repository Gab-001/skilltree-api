from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Intento
from app.schemas.intento import IntentoCreate

from app.services.evaluacion_service import (
    bloquear_evaluacion,
)

from app.services.aprendizaje_service import (
    obtener_evaluacion_disponible,
)

from app.services.progreso_service import (
    adquirir_habilidad,
)


def calcular_calificacion(
    aciertos: int,
    total_preguntas: int,
) -> int:

    if total_preguntas <= 0:
        raise ValueError(
            "La evaluacion debe tener preguntas"
        )

    if not 0 <= aciertos <= total_preguntas:
        raise ValueError(
            "Cantidad de aciertos invalida"
        )

    return (aciertos * 100) // total_preguntas


def corregir_respuestas(
    evaluacion,
    respuestas,
):

    preguntas = {
        pregunta.id: pregunta
        for pregunta in evaluacion.preguntas
    }

    respuestas_recibidas = {}

    for respuesta in respuestas:

        if respuesta.pregunta_id in respuestas_recibidas:
            raise HTTPException(
                status_code=422,
                detail="Hay preguntas respondidas mas de una vez",
            )

        respuestas_recibidas[
            respuesta.pregunta_id
        ] = respuesta.opcion_id

    if set(respuestas_recibidas) != set(preguntas):
        raise HTTPException(
            status_code=422,
            detail="Debe responder todas las preguntas de la evaluacion",
        )

    aciertos = 0

    for pregunta_id, opcion_id in respuestas_recibidas.items():

        pregunta = preguntas[pregunta_id]

        opciones = {
            opcion.id: opcion
            for opcion in pregunta.opciones
        }

        if opcion_id not in opciones:
            raise HTTPException(
                status_code=422,
                detail="Una opcion no pertenece a su pregunta",
            )

        if opciones[opcion_id].es_correcta:
            aciertos += 1

    return calcular_calificacion(
        aciertos,
        len(preguntas),
    )


def registrar_intento(
    db: Session,
    usuario_id: int,
    datos: IntentoCreate,
):

    bloquear_evaluacion(
        db,
        datos.evaluacion_id,
    )

    evaluacion = obtener_evaluacion_disponible(
        db,
        datos.evaluacion_id,
    )

    calificacion = corregir_respuestas(
        evaluacion,
        datos.respuestas,
    )

    aprobado = (
        calificacion >=
        evaluacion.nota_minima_aprobacion
    )

    intento = Intento(
        usuario_id=usuario_id,
        evaluacion_id=evaluacion.id,
        calificacion=calificacion,
        aprobado=aprobado,
    )

    try:

        db.add(intento)

        db.flush()

        if aprobado:

            adquirir_habilidad(
                db,
                usuario_id,
                evaluacion.habilidad_id,
            )

        db.commit()

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Conflicto al registrar el intento",
        ) from None

    db.refresh(intento)

    return intento


def listar_mis_intentos(
    db: Session,
    usuario_id: int,
    skip: int = 0,
    limit: int = 20,
    evaluacion_id: int | None = None,
):

    consulta = select(Intento).where(
        Intento.usuario_id == usuario_id
    )

    if evaluacion_id is not None:

        consulta = consulta.where(
            Intento.evaluacion_id == evaluacion_id
        )

    consulta = (
        consulta
        .order_by(Intento.id.desc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(consulta).all())
