from fastapi import APIRouter

from app.api.v1.endpoints import (
    health,
    rutas,
    habilidades,
    auth,
    usuarios,
    evaluaciones,
    preguntas,
    opciones,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(rutas.router)
api_router.include_router(habilidades.router)
api_router.include_router(auth.router)
api_router.include_router(usuarios.router)
api_router.include_router(evaluaciones.router)
api_router.include_router(preguntas.router)
api_router.include_router(opciones.router)

from app.api.v1.endpoints import aprendizaje

api_router.include_router(aprendizaje.router)
