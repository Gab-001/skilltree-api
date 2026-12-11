"""
Modelo de Intento
Proposito: Representa un intento de realizar una evaluacion por parte de un usuario.
Actua como una tabla que almacena informacion sobre los intentos de evaluacion de los usuarios.
Permite registrar la fecha del intento, la calificacion obtenida y si el intento fue aprobado.
Relaciones:
- Usuario (1:N)
- Un intento pertenece a un usuario específico.
- Cada usuario puede tener muchos intentos asociados.
Intento.usuario permite acceder al usuario asociado a un intento específico.
Usuario.intentos permite acceder a los intentos asociados a un usuario específico.
- Evaluacion (1:N)
- Un intento pertenece a una evaluacion específica.
- Cada evaluacion puede tener muchos intentos asociados.
Intento.evaluacion permite acceder a la evaluacion asociada a un intento específico.
Evaluacion.intentos permite acceder a los intentos asociados a una evaluacion específica.

Reglas de negocio:
- Cada intento pertenece a un usuario y una evaluacion específicos.
- La calificacion debe estar entre 0 y 100.
- La fecha del intento debe ser válida.
- Solo los administradores pueden crear, modificar o eliminar intentos.
- Los estudiantes pueden realizar intentos de evaluacion, pero no pueden modificar los intentos en sí.

Conceptos de SQLAlchemy:
- CheckConstraint: Se utiliza para garantizar que el valor de la calificacion sea válido.
- ForeignKey: Se utiliza para definir la relacion con los modelos Usuario y Evaluacion.
- DateTime: Se utiliza para almacenar la fecha del intento.
- Boolean: Se utiliza para indicar si el intento fue aprobado.

Ejemplo:
Un intento realizado por un estudiante puede tener una calificacion de 85 y ser marcado como aprobado
si supera la nota mínima requerida por la evaluacion asociada.

Importante:
Este modelo no calcula calificaciones ni determina si un estudiante
aprueba o no la evaluacion.
La correccion de respuestas y la actualizacion del progreso
se implementarán en la logica de negocio de la aplicación,
no en el modelo de datos.

"""

from __future__ import annotations
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.usuario import Usuario
    from app.models.evaluacion import Evaluacion

class Intento(Base):
    __tablename__ = "intentos"

    __table_args__ = (
        CheckConstraint(
            "calificacion BETWEEN 0 AND 100",
            name="ck_intentos_calificacion",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    calificacion: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    aprobado: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id"),
        nullable=False,
    )

    evaluacion_id: Mapped[int] = mapped_column(
        ForeignKey("evaluaciones.id"),
        nullable=False,
    )

    usuario: Mapped["Usuario"] = relationship(
        back_populates="intentos"
    )

    evaluacion: Mapped["Evaluacion"] = relationship(
        back_populates="intentos"
    )