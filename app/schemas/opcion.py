"""Esquemas de opciones de respuesta."""

from pydantic import BaseModel, ConfigDict, Field


class OpcionBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    texto: str = Field(min_length=1, max_length=500)
    pregunta_id: int = Field(gt=0)


class OpcionCreate(OpcionBase):
    es_correcta: bool = False


class OpcionUpdate(OpcionCreate):
    pass


class OpcionRead(OpcionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class OpcionAdminRead(OpcionRead):
    es_correcta: bool
