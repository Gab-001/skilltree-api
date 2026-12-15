import pytest

pytestmark = pytest.mark.integration

BASE = "/api/v1"


def test_limite_login(client, estudiante):

    for _ in range(10):
        response = client.post(
            f"{BASE}/auth/login",
            data={
                "username": estudiante.email,
                "password": "Incorrecta-2026",
            },
        )

        assert response.status_code == 401

    response = client.post(
        f"{BASE}/auth/login",
        data={
            "username": estudiante.email,
            "password": "Incorrecta-2026",
        },
    )

    assert response.status_code == 429


def test_limite_registro(client):

    for numero in range(5):
        response = client.post(
            f"{BASE}/auth/register",
            json={
                "email": f"registro{numero}@test.example.com",
                "password": "Registro-Test-2026",
            },
        )

        assert response.status_code == 201

    response = client.post(
        f"{BASE}/auth/register",
        json={
            "email": "registro6@test.example.com",
            "password": "Registro-Test-2026",
        },
    )

    assert response.status_code == 429


def test_limite_intentos(
    client,
    estudiante_headers,
    contenido_educativo,
):
    datos = contenido_educativo

    cuerpo = {
        "evaluacion_id": datos["evaluacion"]["id"],
        "respuestas": datos["correctas"],
    }

    for _ in range(30):
        response = client.post(
            f"{BASE}/aprendizaje/intentos",
            headers=estudiante_headers,
            json=cuerpo,
        )

        assert response.status_code == 201

    response = client.post(
        f"{BASE}/aprendizaje/intentos",
        headers=estudiante_headers,
        json=cuerpo,
    )

    assert response.status_code == 429


def test_limite_progreso_manual(
    client,
    estudiante_headers,
    contenido_educativo,
):
    cuerpo = {
        "habilidad_id": contenido_educativo["manual"]["id"],
    }

    for _ in range(30):
        response = client.post(
            f"{BASE}/aprendizaje/progreso/manual",
            headers=estudiante_headers,
            json=cuerpo,
        )

        assert response.status_code == 200

    response = client.post(
        f"{BASE}/aprendizaje/progreso/manual",
        headers=estudiante_headers,
        json=cuerpo,
    )

    assert response.status_code == 429


def test_limite_consultas_generales(client):

    for _ in range(120):
        response = client.get("/")
        assert response.status_code == 200

    response = client.get("/")

    assert response.status_code == 429


def test_contadores_independientes_por_endpoint(client):

    for _ in range(120):
        response = client.get("/")
        assert response.status_code == 200

    assert client.get("/").status_code == 429

    response = client.post(
        f"{BASE}/auth/register",
        json={
            "email": "independiente@test.example.com",
            "password": "Registro-Test-2026",
        },
    )

    assert response.status_code == 201
