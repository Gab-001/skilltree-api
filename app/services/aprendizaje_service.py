from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import (
    Evaluacion,
    Habilidad,
    RutaAprendizaje,
    Pregunta,
)

from app.schemas.aprendizaje import (
    EvaluacionResumenRead,
    EvaluacionEstudianteRead,
    PreguntaEstudianteRead,
)

from app.schemas.opcion import OpcionRead


def evaluacion_completa(evaluacion: Evaluacion) -> bool:

    if not evaluacion.preguntas:
        return False

    for pregunta in evaluacion.preguntas:

        if len(pregunta.opciones) < 2:
            return False

        correctas = sum(
            opcion.es_correcta
            for opcion in pregunta.opciones
        )

        if correctas != 1:
            return False

    return True


def consulta_evaluaciones():

    return (
        select(Evaluacion)
        .join(
            Habilidad,
            Evaluacion.habilidad_id == Habilidad.id,
        )
        .join(
            RutaAprendizaje,
            Habilidad.ruta_id == RutaAprendizaje.id,
        )
        .where(
            RutaAprendizaje.activa.is_(True),
            Habilidad.tipo == "evaluada",
        )
        .options(
            selectinload(Evaluacion.preguntas)
            .selectinload(Pregunta.opciones)
        )
    )


def listar_evaluaciones_disponibles(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    ruta_id: int | None = None,
):

    consulta = consulta_evaluaciones()

    if ruta_id is not None:
        consulta = consulta.where(
            Habilidad.ruta_id == ruta_id
        )

    consulta = consulta.order_by(Evaluacion.id)

    evaluaciones = db.scalars(consulta).all()

    disponibles = [
        evaluacion
        for evaluacion in evaluaciones
        if evaluacion_completa(evaluacion)
    ]

    return [
        EvaluacionResumenRead(
            id=evaluacion.id,
            titulo=evaluacion.titulo,
            nota_minima_aprobacion=(
                evaluacion.nota_minima_aprobacion
            ),
            habilidad_id=evaluacion.habilidad_id,
            cantidad_preguntas=len(
                evaluacion.preguntas
            ),
        )
        for evaluacion in disponibles[skip:skip + limit]
    ]


def obtener_evaluacion_disponible(
    db: Session,
    evaluacion_id: int,
):

    consulta = consulta_evaluaciones().where(
        Evaluacion.id == evaluacion_id
    )

    evaluacion = db.scalar(consulta)

    if evaluacion is None:
        raise HTTPException(
            status_code=404,
            detail="Evaluacion no disponible",
        )

    if not evaluacion_completa(evaluacion):
        raise HTTPException(
            status_code=409,
            detail="La evaluacion esta incompleta",
        )

    return evaluacion


def obtener_contenido_evaluacion(
    db: Session,
    evaluacion_id: int,
):

    evaluacion = obtener_evaluacion_disponible(
        db,
        evaluacion_id,
    )

    preguntas = []

    for pregunta in sorted(
        evaluacion.preguntas,
        key=lambda p: p.orden,
    ):

        opciones = [
            OpcionRead.model_validate(opcion)
            for opcion in sorted(
                pregunta.opciones,
                key=lambda o: o.id,
            )
        ]

        preguntas.append(
            PreguntaEstudianteRead(
                id=pregunta.id,
                enunciado=pregunta.enunciado,
                orden=pregunta.orden,
                evaluacion_id=evaluacion.id,
                opciones=opciones,
            )
        )

    return EvaluacionEstudianteRead(
        id=evaluacion.id,
        titulo=evaluacion.titulo,
        nota_minima_aprobacion=(
            evaluacion.nota_minima_aprobacion
        ),
        habilidad_id=evaluacion.habilidad_id,
        preguntas=preguntas,
    )
