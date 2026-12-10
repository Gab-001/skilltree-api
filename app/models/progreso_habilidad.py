from __future__ import annotations
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.usuario import Usuario
    from app.models.habilidad import Habilidad

class ProgresoHabilidad(Base):
    __tablename__ = "progresos_habilidad"

    __table_args__ = (
        CheckConstraint(
            "estado IN ('pendiente', 'adquirida')",
            name="ck_progresos_estado",
        ),
        UniqueConstraint(
            "usuario_id",
            "habilidad_id",
            name="uq_progreso_usuario_habilidad",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id"),
        nullable=False,
    )

    habilidad_id: Mapped[int] = mapped_column(
        ForeignKey("habilidades.id"),
        nullable=False,
    )

    estado: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pendiente",
    )

    fecha: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    usuario: Mapped["Usuario"] = relationship(
        back_populates="progresos",
    )
    habilidad: Mapped["Habilidad"] = relationship(
        back_populates="progresos",
    )