""" "
Modelo de la ruta de aprendizaje.
Proposito: Representa una ruta educativa que contiene habilidades y su progreso.
Relaciones:
-Habilidad (1:N)
- Una ruta de aprendizaje puede tener muchas habilidades asociadas.
- Cada habilidad pertenece a una ruta de aprendizaje específica.

RutaAprendizaje es una clase que hereda de Base,
la clase base declarativa de SQLAlchemy.
RutaAprendizaje.habilidades permite acceder a todas las habilidades
asociadas a una ruta de aprendizaje específica.
Habilidad.ruta permite acceder a la ruta de aprendizaje
a la que pertenece una habilidad específica.

Reglas de negocio:
- Una ruta de aprendizaje debe tener un nombre único, obligatorio.
-back_populates se utiliza para establecer la relación bidireccional entre
RutaAprendizaje y Habilidad.
-Mapped[list["Habilidad"]] indica que la relación es una lista de objetos Habilidad.

Ejemplo:
Una ruta llamada "Desarrollo Web" puede tener habilidades como "HTML", "CSS" y "JavaScript".

Importante:
la clave primaria de la tabla rutas_aprendizaje es id,
que es un entero autoincremental.
la clave foranea ruta_id se encuentra en la tabla Habilidad, porque es
el lado "muchos" de la relación 1:N entre RutaAprendizaje y Habilidad.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.habilidad import Habilidad


class RutaAprendizaje(Base):
    __tablename__ = "rutas_aprendizaje"

    __table_args__ = (
        UniqueConstraint(
            "nombre",
            name="uq_rutas_aprendizaje_nombre",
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

    activa: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    habilidades: Mapped[list["Habilidad"]] = relationship(
        back_populates="ruta",
    )
