"""Esquemas de evaluaciones."""

from pydantic import BaseModel, ConfigDict, Field


class EvaluacionBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    titulo: str = Field(min_length=1, max_length=150)
    nota_minima_aprobacion: int = Field(ge=0, le=100)
    habilidad_id: int = Field(gt=0)


class EvaluacionCreate(EvaluacionBase):
    pass


class EvaluacionUpdate(EvaluacionBase):
    pass


class EvaluacionRead(EvaluacionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
