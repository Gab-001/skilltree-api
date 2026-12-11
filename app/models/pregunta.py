"""
Modelo Pregunta.

Representa una pregunta perteneciente a una evaluación.

Relaciones:
- Una evaluación puede contener múltiples preguntas.
- Cada pregunta pertenece a una única evaluación.

Restricciones:
- evaluacion_id identifica la evaluación a la que pertenece.
- orden debe ser un número entero positivo.

Reglas de negocio:
- El orden permite organizar las preguntas dentro de una evaluación.
- La validación del contenido de las preguntas se realizará
  posteriormente en la lógica de negocio.

Ejemplo:
Una evaluación de HTML puede contener preguntas sobre
etiquetas, atributos y estructura de documentos.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.opcion import Opcion

if TYPE_CHECKING:
    from app.models.evaluacion import Evaluacion


class Pregunta(Base):
    __tablename__ = "preguntas"

    __table_args__ = (
        CheckConstraint("orden > 0", name="ck_preguntas_orden_positivo"),
        UniqueConstraint(
            "evaluacion_id",
            "orden",
            name="uq_preguntas_evaluacion_orden",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)

    enunciado: Mapped[str] = mapped_column(String(500), nullable=False)

    orden: Mapped[int] = mapped_column(Integer, nullable=False)

    evaluacion_id: Mapped[int] = mapped_column(
        ForeignKey("evaluaciones.id"),
        nullable=False,
    )

    evaluacion: Mapped["Evaluacion"] = relationship(
        back_populates="preguntas"
    )
    opciones: Mapped[list["Opcion"]] = relationship(
        back_populates="pregunta",
    )