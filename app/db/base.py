"""
Base declarativa para SQLAlchemy.
Propósito: Definir la clase base para los modelos de la base de datos.
Esta clase base se utiliza para crear modelos de SQLAlchemy que representan tablas en la base de datos
No define ninguna columna ni relación por sí misma, pero proporciona la funcionalidad necesaria para que los modelos hereden de ella.

Ejemplo:
class Usuario(Base):
    __tablename__ = "usuarios"

Importante: No se deben agregar columnas ni relaciones directamente
a esta clase base.
Los modelos específicos deben heredar de esta clase y definir sus propias
columnas y relaciones.
Base.metadata contiene la información de metadatos de la base de datos,
como nombres de tablas y columnas, que se utiliza para crear
y manipular la base de datos.
(Definiciones de tablas cuyos modelos fueron importados en este archivo)
No crea tablas automaticamente en la base de datos en PostgreSQL.
Para eso se utiliza Alembic, que es una herramienta de migración
de bases de datos para SQLAlchemy.
Alembic permite crear y aplicar cambios en la estructura de la base de datos
de manera controlada y versionada.

"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
