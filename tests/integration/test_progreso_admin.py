import pytest

from app.core.security import hash_password
from app.models import Usuario

pytestmark = pytest.mark.integration

BASE = "/api/v1"


def test_admin_consulta_progreso(
    client, admin_headers, estudiante, contenido_educativo
):
    response = client.get(
        f"{BASE}/usuarios/{estudiante.id}/progreso/rutas",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0


def test_admin_consulta_detalle(client, admin_headers, estudiante, contenido_educativo):
    ruta_id = contenido_educativo["ruta"]["id"]

    response = client.get(
        f"{BASE}/usuarios/{estudiante.id}/progreso/rutas/{ruta_id}",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["ruta_id"] == ruta_id


def test_admin_consulta_historial(client, admin_headers, estudiante):
    response = client.get(
        f"{BASE}/usuarios/{estudiante.id}/intentos",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(
    "endpoint",
    [
        "progreso/rutas",
        "progreso/rutas/1",
        "intentos",
    ],
)
def test_estudiante_no_accede_consultas_admin(
    client, estudiante_headers, estudiante, endpoint
):
    response = client.get(
        f"{BASE}/usuarios/{estudiante.id}/{endpoint}",
        headers=estudiante_headers,
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "endpoint",
    [
        "progreso/rutas",
        "progreso/rutas/1",
        "intentos",
    ],
)
def test_consulta_admin_sin_token(client, estudiante, endpoint):
    response = client.get(f"{BASE}/usuarios/{estudiante.id}/{endpoint}")

    assert response.status_code == 401


def test_admin_consulta_estudiante_inexistente(client, admin_headers):
    response = client.get(
        f"{BASE}/usuarios/2147483647/progreso/rutas",
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_admin_no_es_estudiante(client, admin_headers, admin):
    response = client.get(
        f"{BASE}/usuarios/{admin.id}/intentos",
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_admin_consulta_estudiante_desactivado(client, admin_headers, estudiante, db):
    estudiante.activo = False
    db.commit()

    response = client.get(
        f"{BASE}/usuarios/{estudiante.id}/intentos",
        headers=admin_headers,
    )

    assert response.status_code == 200


def test_progreso_admin_equivale_progreso_personal(
    client,
    admin_headers,
    estudiante_headers,
    estudiante,
    contenido_educativo,
):
    habilidad_id = contenido_educativo["manual"]["id"]
    ruta_id = contenido_educativo["ruta"]["id"]

    completar = client.post(
        f"{BASE}/aprendizaje/progreso/manual",
        json={"habilidad_id": habilidad_id},
        headers=estudiante_headers,
    )

    assert completar.status_code == 200

    personal = client.get(
        f"{BASE}/aprendizaje/progreso/rutas/{ruta_id}",
        headers=estudiante_headers,
    )

    administrativo = client.get(
        f"{BASE}/usuarios/{estudiante.id}/progreso/rutas/{ruta_id}",
        headers=admin_headers,
    )

    assert personal.status_code == 200
    assert administrativo.status_code == 200
    assert personal.json() == administrativo.json()
    assert administrativo.json()["habilidades_adquiridas"] == 1


def test_historial_admin_equivale_historial_personal(
    client,
    admin_headers,
    estudiante_headers,
    estudiante,
    contenido_educativo,
):
    intento = client.post(
        f"{BASE}/aprendizaje/intentos",
        json={
            "evaluacion_id": contenido_educativo["evaluacion"]["id"],
            "respuestas": contenido_educativo["correctas"],
        },
        headers=estudiante_headers,
    )

    assert intento.status_code == 201

    personal = client.get(
        f"{BASE}/aprendizaje/intentos",
        headers=estudiante_headers,
    )

    administrativo = client.get(
        f"{BASE}/usuarios/{estudiante.id}/intentos",
        headers=admin_headers,
    )

    assert personal.status_code == 200
    assert administrativo.status_code == 200
    assert personal.json() == administrativo.json()
    assert len(administrativo.json()) == 1
    assert administrativo.json()[0]["usuario_id"] == estudiante.id


def test_aislamiento_entre_estudiantes(
    client,
    admin_headers,
    estudiante_headers,
    estudiante,
    contenido_educativo,
    db,
):
    otro = Usuario(
        email="otro-estudiante@test.example.com",
        password_hash=hash_password("Student-Test-2026"),
        rol="estudiante",
        activo=True,
    )

    db.add(otro)
    db.commit()
    db.refresh(otro)

    ruta_id = contenido_educativo["ruta"]["id"]

    intento = client.post(
        f"{BASE}/aprendizaje/intentos",
        json={
            "evaluacion_id": contenido_educativo["evaluacion"]["id"],
            "respuestas": contenido_educativo["correctas"],
        },
        headers=estudiante_headers,
    )

    assert intento.status_code == 201

    progreso_primero = client.get(
        f"{BASE}/usuarios/{estudiante.id}/progreso/rutas/{ruta_id}",
        headers=admin_headers,
    )

    progreso_otro = client.get(
        f"{BASE}/usuarios/{otro.id}/progreso/rutas/{ruta_id}",
        headers=admin_headers,
    )

    historial_primero = client.get(
        f"{BASE}/usuarios/{estudiante.id}/intentos",
        headers=admin_headers,
    )

    historial_otro = client.get(
        f"{BASE}/usuarios/{otro.id}/intentos",
        headers=admin_headers,
    )

    assert progreso_primero.status_code == 200
    assert progreso_otro.status_code == 200
    assert historial_primero.status_code == 200
    assert historial_otro.status_code == 200

    assert progreso_primero.json()["habilidades_adquiridas"] == 1
    assert progreso_otro.json()["habilidades_adquiridas"] == 0

    assert len(historial_primero.json()) == 1
    assert historial_otro.json() == []
