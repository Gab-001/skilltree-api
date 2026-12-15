from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.habilidad import TipoHabilidad
from app.schemas.progreso_habilidad import EstadoProgreso


class HabilidadProgresoRead(BaseModel):

    habilidad_id: int
    nombre: str
    descripcion: str | None
    tipo: TipoHabilidad
    estado: EstadoProgreso
    fecha: datetime | None


class RutaProgresoResumenRead(BaseModel):

    ruta_id: int
    nombre: str
    total_habilidades: int = Field(ge=0)
    habilidades_adquiridas: int = Field(ge=0)
    habilidades_pendientes: int = Field(ge=0)
    porcentaje: float = Field(ge=0, le=100)
    completada: bool


class RutaProgresoRead(RutaProgresoResumenRead):

    habilidades: list[HabilidadProgresoRead]
