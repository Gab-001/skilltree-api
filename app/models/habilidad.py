from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import  CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.ruta import RutaAprendizaje
    from app.models.progreso_habilidad import ProgresoHabilidad

class Habilidad(Base):
    __tablename__ = "habilidades"
    __table_args__ = (
        CheckConstraint(
            "tipo IN ('manual', 'evaluada')",
            name="ck_habilidades_tipo",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)

    nombre: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
    descripcion: Mapped[str | None] = mapped_column(
            Text,
            nullable=True,
    )

    tipo: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    ruta_id: Mapped[int] = mapped_column(
        ForeignKey("rutas_aprendizaje.id"),
        nullable=False,
    )

    ruta: Mapped["RutaAprendizaje"] = relationship(
        back_populates="habilidades",
    )
    progresos: Mapped[list["ProgresoHabilidad"]] = relationship(
        back_populates="habilidad",
    )
