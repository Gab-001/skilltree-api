"""Esquemas de habilidades."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TipoHabilidad = Literal["manual", "evaluada"]


class HabilidadBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    nombre: str = Field(min_length=1, max_length=150)
    descripcion: str | None = None
    tipo: TipoHabilidad
    ruta_id: int = Field(gt=0)


class HabilidadCreate(HabilidadBase):
    pass


class HabilidadUpdate(HabilidadBase):
    pass


class HabilidadRead(HabilidadBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
