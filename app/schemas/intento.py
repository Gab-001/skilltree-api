"""Esquemas de intentos de evaluacion."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RespuestaIntento(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pregunta_id: int = Field(gt=0)
    opcion_id: int = Field(gt=0)


class IntentoCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evaluacion_id: int = Field(gt=0)
    respuestas: list[RespuestaIntento] = Field(min_length=1)


class IntentoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha: datetime
    calificacion: int = Field(ge=0, le=100)
    aprobado: bool
    usuario_id: int
    evaluacion_id: int
