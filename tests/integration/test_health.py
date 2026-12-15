import pytest
from sqlalchemy.exc import SQLAlchemyError

pytestmark = pytest.mark.integration


def test_health_disponible(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "api": "online",
        "database": "connected",
    }


def test_health_base_no_disponible(client, db, monkeypatch):
    def conexion_fallida(*args, **kwargs):
        raise SQLAlchemyError("Fallo de conexion simulado")

    monkeypatch.setattr(db, "execute", conexion_fallida)

    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json()["detail"] == "Base de datos no disponible"


def test_health_exento_rate_limit(client):
    for _ in range(130):
        response = client.get("/api/v1/health")

        assert response.status_code == 200
