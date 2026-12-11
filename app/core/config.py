"""
Configuracion centralizada de SkillTree.

Lee las variables de entorno y el archivo .env local.
No contiene credenciales reales.
"""

import os

from dotenv import load_dotenv


load_dotenv()


def get_database_url() -> str:
    """Obtiene la URL de PostgreSQL desde el entorno."""
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL no esta configurada. "
            "Definila como variable de entorno o en .env."
        )

    return database_url
