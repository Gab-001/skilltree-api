"""
Modelo de ProgresoHabilidad
Proposito: Representa el progreso de un usuario en una habilidad específica.
Actua como una tabla intermedia entre Usuario y Habilidad,
resolviendo la relación muchos a muchos entre ellos (N:M).
Relaciones:
- Usuario (N:1)
- Muchos progresos de habilidad pueden pertenecer a un usuario específico.
- Cada progreso de habilidad pertenece a un usuario específico.
ProgresoHabilidad.usuario permite acceder al usuario asociado a un progreso de habilidad específico.
- Habilidad (N:1)
- Muchos progresos de habilidad pueden pertenecer a una habilidad específica.
- Cada progreso de habilidad pertenece a una habilidad específica.
ProgresoHabilidad.habilidad permite acceder a la habilidad asociada a un progreso de habilidad específico
Habilidad.progresos permite acceder a todos los progresos asociados a una habilidad específica.

Reglas de negocio:
- El estado puede ser 'pendiente' o 'adquirida'.
-Cada progreso pertenece a un usuario y a una habilidad específica.
- Un usuario no puede tener múltiples progresos para la misma habilidad.
Conceptos de SQLAlchemy:
-UniqueConstraint: Se utiliza para garantizar que un usuario no tenga múltiples progresos para la misma habilidad.
-CheckConstraint: Se utiliza para garantizar que el valor del estado sea válido.
-relationship: Se utiliza para definir relaciones entre modelos y permite acceder a los objetos relacionados.
-DateTime: Se utiliza para almacenar la fecha y hora en que se registró el progreso de habilidad.

Ejemplo:
Ana comienza una habilidad llamada "HTML" y se registra un progreso con estado "pendiente".
usuario_id=1, habilidad_id=1, estado="pendiente", fecha=datetime.now()
Cuando Ana completa la habilidad "HTML", se actualiza el progreso a estado "adquirida
usuario_id=1, habilidad_id=1, estado="adquirida", fecha=datetime.now

Importante:
Las restricciones CHECK y UNIQUE se aplican a nivel de base de datos  en PostgreSQL
para garantizar la integridad de los datos, cuando creemos las tablas con Alembic..

Las reglas sobre permisos y aprobacion de evaluaciones deberían implementarse en
la logica de negocio de la aplicación, no en el modelo de datos.
"""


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