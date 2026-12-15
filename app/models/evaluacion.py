"""

Modelo de Evaluacion
Proposito: Representa una evaluacion para una habilidad específica.
Actua como una tabla que almacena información sobre las evaluaciones de las habilidades.
Permite establecer el título de la evaluación, la nota mínima de aprobación y la relación con la habilidad correspondiente.
Relaciones:
- Habilidad (1:1)
- Una evaluación pertenece a una habilidad específica.
- Cada habilidad puede tener como máximo una evaluación asociada.
Evaluacion.habilidad permite acceder a la habilidad asociada a una evaluación específica.
Habilidad.evaluacion permite acceder a la evaluación asociada a una habilidad específica.
Preguntas (1:N):
Una evaluación puede tener muchas preguntas asociadas.
Cada pregunta pertenece a una evaluación específica.
Intento(1:N):
- Una evaluación puede tener muchos intentos asociados a diferentes usuarios.
- Cada intento de evaluación pertenece a una evaluación específica.

Reglas de negocio:
- Cada evaluacion pertenece a una habilidad específica.
- La nota mínima de aprobación debe estar entre 0 y 100.
- Título de la evaluación es obligatorio y debe ser único para cada habilidad.
- Solo los administradores pueden crear, modificar o eliminar evaluaciones.
- Los estudiantes pueden realizar intentos de evaluación, pero no pueden modificar la evaluación en sí.

Conceptos de SQLAlchemy:
- CheckConstraint: Se utiliza para garantizar que el valor de la nota mínima de aprobación sea válido.
- ForeignKey: Se utiliza para definir la relación con el modelo Habilidad.
- String: Se utiliza para almacenar el título de la evaluación.
- ForeignKey: Se utiliza para establecer la relación con la tabla habilidades.
- Back_populates: Se utiliza para establecer la relación bidireccional entre Evaluacion y Habilidad.

Ejemplo:
Una evaluación llamada "Examen Final de HTML" puede estar asociada
a la habilidad "HTML" y tener una nota mínima de aprobación de 70.
Los estudiantes pueden realizar intentos de esta evaluación,
y sus resultados se registrarán en la tabla de intentos.

Importante:
Este modelo no calcula calificaciones ni determina si un estudiante
aprueba o no la evaluación.
La correccion de respuestas y la actualizacion del progreso
se implementarán en la logica de negocio de la aplicación,
no en el modelo de datos.

"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.intento import Intento
from app.models.pregunta import Pregunta

if TYPE_CHECKING:
    from app.models.habilidad import Habilidad


class Evaluacion(Base):
    __tablename__ = "evaluaciones"

    __table_args__ = (
        CheckConstraint(
            "nota_minima_aprobacion BETWEEN 0 AND 100",
            name="ck_evaluaciones_nota_minima",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    titulo: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    nota_minima_aprobacion: Mapped[int] = mapped_column(
        nullable=False,
    )

    habilidad_id: Mapped[int] = mapped_column(
        ForeignKey("habilidades.id"),
        unique=True,
        nullable=False,
    )

    habilidad: Mapped["Habilidad"] = relationship(
        back_populates="evaluacion",
    )

    preguntas: Mapped[list["Pregunta"]] = relationship(
        back_populates="evaluacion",
    )

    intentos: Mapped[list["Intento"]] = relationship(
        back_populates="evaluacion",
    )
