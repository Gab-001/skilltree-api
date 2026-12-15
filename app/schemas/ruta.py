"""Esquemas de rutas de aprendizaje."""

from pydantic import BaseModel, ConfigDict, Field


class RutaBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    nombre: str = Field(min_length=1, max_length=150)
    descripcion: str | None = None
    activa: bool = True


class RutaCreate(RutaBase):
    pass


class RutaUpdate(RutaBase):
    pass


class RutaRead(RutaBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
