"""Esquemas de consulta educativa para estudiantes."""

from pydantic import BaseModel, ConfigDict

from app.schemas.evaluacion import EvaluacionRead
from app.schemas.pregunta import PreguntaRead
from app.schemas.opcion import OpcionRead


class PreguntaEstudianteRead(PreguntaRead):

    opciones: list[OpcionRead]


class EvaluacionEstudianteRead(EvaluacionRead):

    preguntas: list[PreguntaEstudianteRead]


class EvaluacionResumenRead(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    nota_minima_aprobacion: int
    habilidad_id: int
    cantidad_preguntas: int
