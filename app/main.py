"""Punto de entrada de SkillTree API."""

from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api.v1.router import api_router
from app.core.rate_limit import limiter

API_VERSION = "1.0.0"

app = FastAPI(
    title="SkillTree API",
    description="API para gestionar rutas de aprendizaje y habilidades",
    version=API_VERSION,
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

app.add_middleware(SlowAPIMiddleware)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Sistema"])
def inicio():
    return {
        "mensaje": "Bienvenido a SkillTree API",
        "version": API_VERSION,
    }
