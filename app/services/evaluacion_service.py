from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    Evaluacion,
    Habilidad,
    Pregunta,
    Opcion,
    Intento,
)


def obtener(db: Session, modelo, registro_id: int):

    registro = db.get(modelo, registro_id)

    if registro is None:
        raise HTTPException(
            status_code=404,
            detail="Registro no encontrado",
        )

    return registro


def listar(
    db: Session,
    modelo,
    skip: int = 0,
    limit: int = 20,
    filtro=None,
):

    consulta = select(modelo)

    if filtro is not None:
        consulta = consulta.where(filtro)

    consulta = (
        consulta
        .order_by(modelo.id)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(consulta).all())


def guardar(db: Session, registro):

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Conflicto de integridad de datos",
        ) from None

    db.refresh(registro)

    return registro


def eliminar(db: Session, registro):

    try:
        db.delete(registro)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="El registro tiene dependencias",
        ) from None


def bloquear_evaluacion(
    db: Session,
    evaluacion_id: int,
):

    evaluacion = db.scalar(
        select(Evaluacion)
        .where(Evaluacion.id == evaluacion_id)
        .with_for_update()
    )

    if evaluacion is None:
        raise HTTPException(
            status_code=404,
            detail="Evaluacion no encontrada",
        )

    return evaluacion


def validar_editable(
    db: Session,
    evaluacion_id: int,
):

    evaluacion = bloquear_evaluacion(
        db,
        evaluacion_id,
    )

    intento = db.scalar(
        select(Intento.id)
        .where(Intento.evaluacion_id == evaluacion_id)
        .limit(1)
    )

    if intento is not None:
        raise HTTPException(
            status_code=409,
            detail="La evaluacion ya tiene intentos registrados",
        )

    return evaluacion


def validar_padre(original_id, nuevo_id):

    if original_id != nuevo_id:
        raise HTTPException(
            status_code=409,
            detail="No se permite cambiar la entidad padre",
        )


# ==========================================
# EVALUACIONES
# ==========================================

def crear_evaluacion(db: Session, datos):

    habilidad = obtener(
        db,
        Habilidad,
        datos.habilidad_id,
    )

    if habilidad.tipo != "evaluada":
        raise HTTPException(
            status_code=409,
            detail="La habilidad debe ser de tipo evaluada",
        )

    existente = db.scalar(
        select(Evaluacion.id).where(
            Evaluacion.habilidad_id == habilidad.id
        )
    )

    if existente is not None:
        raise HTTPException(
            status_code=409,
            detail="La habilidad ya tiene una evaluacion",
        )

    evaluacion = Evaluacion(**datos.model_dump())

    db.add(evaluacion)

    return guardar(db, evaluacion)


def actualizar_evaluacion(
    db: Session,
    evaluacion_id: int,
    datos,
):

    evaluacion = validar_editable(
        db,
        evaluacion_id,
    )

    validar_padre(
        evaluacion.habilidad_id,
        datos.habilidad_id,
    )

    evaluacion.titulo = datos.titulo
    evaluacion.nota_minima_aprobacion = (
        datos.nota_minima_aprobacion
    )

    return guardar(db, evaluacion)


def eliminar_evaluacion(
    db: Session,
    evaluacion_id: int,
):

    evaluacion = validar_editable(
        db,
        evaluacion_id,
    )

    pregunta = db.scalar(
        select(Pregunta.id)
        .where(Pregunta.evaluacion_id == evaluacion_id)
        .limit(1)
    )

    if pregunta is not None:
        raise HTTPException(
            status_code=409,
            detail="La evaluacion tiene preguntas asociadas",
        )

    eliminar(db, evaluacion)


# ==========================================
# PREGUNTAS
# ==========================================

def crear_pregunta(db: Session, datos):

    validar_editable(
        db,
        datos.evaluacion_id,
    )

    pregunta = Pregunta(**datos.model_dump())

    db.add(pregunta)

    return guardar(db, pregunta)


def actualizar_pregunta(
    db: Session,
    pregunta_id: int,
    datos,
):

    pregunta = obtener(db, Pregunta, pregunta_id)

    validar_editable(
        db,
        pregunta.evaluacion_id,
    )

    db.refresh(pregunta)

    validar_padre(
        pregunta.evaluacion_id,
        datos.evaluacion_id,
    )

    pregunta.enunciado = datos.enunciado
    pregunta.orden = datos.orden

    return guardar(db, pregunta)


def eliminar_pregunta(
    db: Session,
    pregunta_id: int,
):

    pregunta = obtener(db, Pregunta, pregunta_id)

    validar_editable(
        db,
        pregunta.evaluacion_id,
    )

    opcion = db.scalar(
        select(Opcion.id)
        .where(Opcion.pregunta_id == pregunta_id)
        .limit(1)
    )

    if opcion is not None:
        raise HTTPException(
            status_code=409,
            detail="La pregunta tiene opciones asociadas",
        )

    eliminar(db, pregunta)


# ==========================================
# OPCIONES
# ==========================================

def validar_opcion_correcta(
    db: Session,
    pregunta_id: int,
    es_correcta: bool,
    excluir_id: int | None = None,
):

    if not es_correcta:
        return

    consulta = select(Opcion.id).where(
        Opcion.pregunta_id == pregunta_id,
        Opcion.es_correcta.is_(True),
    )

    if excluir_id is not None:
        consulta = consulta.where(
            Opcion.id != excluir_id
        )

    existente = db.scalar(consulta.limit(1))

    if existente is not None:
        raise HTTPException(
            status_code=409,
            detail="La pregunta ya tiene una opcion correcta",
        )


def crear_opcion(db: Session, datos):

    pregunta = obtener(
        db,
        Pregunta,
        datos.pregunta_id,
    )

    validar_editable(
        db,
        pregunta.evaluacion_id,
    )

    validar_opcion_correcta(
        db,
        pregunta.id,
        datos.es_correcta,
    )

    opcion = Opcion(**datos.model_dump())

    db.add(opcion)

    return guardar(db, opcion)


def actualizar_opcion(
    db: Session,
    opcion_id: int,
    datos,
):

    opcion = obtener(db, Opcion, opcion_id)

    pregunta = obtener(
        db,
        Pregunta,
        opcion.pregunta_id,
    )

    validar_editable(
        db,
        pregunta.evaluacion_id,
    )

    db.refresh(opcion)

    validar_padre(
        opcion.pregunta_id,
        datos.pregunta_id,
    )

    validar_opcion_correcta(
        db,
        opcion.pregunta_id,
        datos.es_correcta,
        excluir_id=opcion.id,
    )

    opcion.texto = datos.texto
    opcion.es_correcta = datos.es_correcta

    return guardar(db, opcion)


def eliminar_opcion(
    db: Session,
    opcion_id: int,
):

    opcion = obtener(db, Opcion, opcion_id)

    pregunta = obtener(
        db,
        Pregunta,
        opcion.pregunta_id,
    )

    validar_editable(
        db,
        pregunta.evaluacion_id,
    )

    eliminar(db, opcion)
