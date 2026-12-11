"""
Modelo de la habilidad.
Proposito: Representa una habilidad que forma parte de una ruta de aprendizaje.
Relaciones:
- RutaAprendizaje (N:1)
- Muchas habilidades pueden pertenecer a una ruta de aprendizaje específica.
Habilidad.ruta permite acceder a la ruta de aprendizaje a la que pertenece una habilidad específica.

- ProgresoHabilidad (1:N)
- Una habilidad puede tener muchos progresos asociados a diferentes usuarios.
- Cada progreso de habilidad pertenece a una habilidad específica.
Habilidad.progresos permite acceder a todos los progresos asociados a una habilidad específica.

-Evaluacion (1:1)
- Una habilidad puede tener una evaluación asociada.
- Cada evaluación pertenece a una habilidad específica.
Habilidad.evaluacion permite acceder a la evaluación asociada a una habilidad específica.

Reglas de negocio:
El nombre es obligatorio.
La descripcion es opcional.
El tipo de habilidad puede ser 'manual' o 'evaluada'.
Una habilidad debe pertenecer a una ruta de aprendizaje específica.
Las habilidades manuales pueden marcarse como adquiridas
por los usuarios sin necesidad de una evaluación.
Las habilidades evaluadas requieren que los usuarios completen una evaluación
para ser marcadas como adquiridas.

Coceptos de sqlalchemy:
-foreign key: ruta_id es una clave foránea que referencia a la tabla rutas_aprendizaje.
-relationship: Se utiliza para definir relaciones entre modelos y permite acceder a los objetos relacionados.
-CheckConstraint: Se utiliza para garantizar que el valor del tipo de habilidad sea válido.
-uselist=False: Se utiliza para indicar que la relación con Evaluacion es uno a uno,
lo que significa que una habilidad puede tener como máximo una evaluación asociada.

Ejemplo:
Una habilidad llamada "HTML" puede pertenecer a la ruta de aprendizaje "Desarrollo Web"
Ana y Pedro pueden tener progresos asociados a la habilidad "HTML", indicando si la han adquirido o no.
Con estados distintos como "pendiente" o "adquirida".

Importante:
Las reglas sobre cómo se adquieren las habilidades y cómo se gestionan
los progresos de los usuarios se implementan en la lógica de negocio
de la aplicación, no en el modelo de datos.
El modelo por si solo no garantiza que los usuarios puedan adquirir habilidades
manuales sin una evaluación o que las habilidades evaluadas
requieran una evaluación para ser adquiridas.
"""


from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import  CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.evaluacion import Evaluacion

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

    evaluacion: Mapped["Evaluacion | None"] = relationship(
        back_populates="habilidad",
        uselist=False,
    )