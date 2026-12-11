"""
Modelo: Usuario.
Propósito: Representa a un usuario que usa skilltree,
que puede ser un administrador o un estudiante.

Relaciones:
- ProgresoHabilidad (1:N)
- Un usuario puede tener muchos progresos asociados a diferentes habilidades.
- Cada progreso de habilidad pertenece a un usuario específico.
Usuario.progresos permite acceder a todos los progresos asociados a un usuario específico.
Cada registro de ProgresoHabilidad indica si el usuario ha adquirido o no
una habilidad específica.
-Intento(1:N)
- Un usuario puede tener muchos intentos asociados a diferentes evaluaciones.
- Cada intento de evaluación pertenece a un usuario específico.
Usuario.intentos permite acceder a todos los intentos asociados a un usuario específico.

Reglas de negocio:
- El email es obligatorio y único.
- La contraseña se almacena como un hash, no en texto plano.
- El rol puede ser 'administrador' o 'estudiante'.
- El estado activo indica si el usuario puede iniciar sesión y usar la aplicación.
-El registro publico solo permitirá estudiantes.
-Los administradores no registran progresos ni intentos, solo gestionan la plataforma y los usuarios.

Conceptos de SQLAlchemy:
unique=True: Se utiliza para garantizar que el email sea único en la base de datos.
CheckConstraint: Se utiliza para garantizar que el valor del rol sea válido. Limita los roles permitidos.
default: Se utiliza para establecer valores predeterminados para el rol y el estado activo.
relationship: Se utiliza para definir relaciones entre modelos y permite acceder a los objetos relacionados.
Back_populates: Se utiliza para establecer la relación bidireccional entre Usuario y ProgresoHabilidad.

Ejuemplo:
Un usuario llamado "Ana" puede tener progresos asociados a habilidades como "HTML" y "CSS", indicando si las ha adquirido o no.
Con estados distintos como "pendiente" o "adquirida".
Ana tiene rol de estudiante y puede iniciar sesión en la aplicación para aprender y adquirir habilidades.
un administrador llamado "Pedro" puede gestionar la plataforma y los usuarios, pero no tiene progresos ni intentos asociados a habilidades o evaluaciones.

Importante:
Este modelo no implementa el login ni verifica contraseñas o permisos automaticamente.
La autenticacion con JWT, el hash de contraseñas y la verificación de permisos
se implementan en la lógica de negocio de la aplicación,
no en el modelo de datos.
"""

from __future__ import annotations
from typing import TYPE_CHECKING


from sqlalchemy import Boolean, CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.intento import Intento
if TYPE_CHECKING:
    from app.models.progreso_habilidad import ProgresoHabilidad

class Usuario(Base):
    __tablename__ = "usuarios"

    __table_args__ = (
        CheckConstraint(
            "rol IN ('administrador', 'estudiante')",
            name="ck_usuarios_rol",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    rol: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="estudiante",
    )

    activo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )
    progresos: Mapped[list["ProgresoHabilidad"]] = relationship(
        back_populates="usuario",
    )

    intentos: Mapped[list["Intento"]] = relationship(
        back_populates="usuario"
    )
