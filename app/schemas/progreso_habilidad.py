"""Esquemas de progreso de habilidades."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EstadoProgreso = Literal["pendiente", "adquirida"]


class ProgresoManualCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    habilidad_id: int = Field(gt=0)


class ProgresoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    habilidad_id: int
    estado: EstadoProgreso
    fecha: datetime | None