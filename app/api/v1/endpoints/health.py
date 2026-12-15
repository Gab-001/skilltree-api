"""Endpoints de comprobacion del estado del sistema."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.rate_limit import limiter
from app.db.session import get_db

router = APIRouter(tags=["Sistema"])


@router.get("/health")
@limiter.exempt
def health_check(db: Session = Depends(get_db)):
    """Comprueba la disponibilidad de la API y PostgreSQL."""

    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Base de datos no disponible",
        ) from None

    return {
        "status": "ok",
        "api": "online",
        "database": "connected",
    }
