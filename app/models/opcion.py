"""
Modelo Opcion.

Representa una posible respuesta a una pregunta de evaluación.

Relaciones:
- Una pregunta puede contener múltiples opciones.
- Cada opción pertenece a una única pregunta.

Atributos:
- id: identificador de la opción.
- texto: contenido de la respuesta.
- es_correcta: indica si la opción es correcta.
- pregunta_id: clave foránea hacia Pregunta.

Reglas de negocio:
- Cada pregunta debe tener exactamente una opción correcta
  antes de poder utilizarse en una evaluación.
- Esta regla se validará en la capa de servicios.
- Las respuestas correctas no deben exponerse a estudiantes
  antes de finalizar la evaluación.

Ejemplo:
Pregunta: ¿Qué significa HTML?

Opción A: HyperText Markup Language (correcta).
Opción B: High Transfer Machine Language (incorrecta).
Opción C: HyperTool Markdown Language (incorrecta).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.pregunta import Pregunta


class Opcion(Base):
    __tablename__ = "opciones"

    id: Mapped[int] = mapped_column(primary_key=True)

    texto: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    es_correcta: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    pregunta_id: Mapped[int] = mapped_column(
        ForeignKey("preguntas.id"),
        nullable=False,
    )

    pregunta: Mapped["Pregunta"] = relationship(
        back_populates="opciones"
    )
