"""Esquemas de preguntas."""

from pydantic import BaseModel, ConfigDict, Field


class PreguntaBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    enunciado: str = Field(min_length=1, max_length=500)
    orden: int = Field(gt=0)
    evaluacion_id: int = Field(gt=0)


class PreguntaCreate(PreguntaBase):
    pass


class PreguntaUpdate(PreguntaBase):
    pass


class PreguntaRead(PreguntaBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
