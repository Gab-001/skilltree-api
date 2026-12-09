from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


if TYPE_CHECKING:
    from app.models.habilidad import Habilidad


class RutaAprendizaje(Base):
    __tablename__ = "rutas_aprendizaje"

    id: Mapped[int] = mapped_column(primary_key=True)

    nombre: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    descripcion: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    activa: Mapped[bool] = mapped_column(
    Boolean,
    nullable=False,
    default=True,
    )

    habilidades: Mapped[list["Habilidad"]] = relationship(
        back_populates="ruta",
    )
