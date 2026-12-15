import pytest

pytestmark = pytest.mark.integration

BASE = "/api/v1"


@pytest.mark.parametrize(
    "endpoint",
    [
        "/usuarios",
        "/evaluaciones",
        "/preguntas",
        "/opciones",
    ],
)
def test_admin_acceso_permitido(
    client,
    admin_headers,
    endpoint,
):

    response = client.get(
        BASE + endpoint,
        headers=admin_headers,
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "endpoint",
    [
        "/usuarios",
        "/evaluaciones",
        "/preguntas",
        "/opciones",
    ],
)
def test_estudiante_acceso_admin_denegado(
    client,
    estudiante_headers,
    endpoint,
):

    response = client.get(
        BASE + endpoint,
        headers=estudiante_headers,
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "endpoint",
    [
        "/aprendizaje/evaluaciones",
        "/aprendizaje/intentos",
        "/aprendizaje/progreso",
        "/aprendizaje/progreso/rutas",
    ],
)
def test_estudiante_acceso_permitido(
    client,
    estudiante_headers,
    endpoint,
):

    response = client.get(
        BASE + endpoint,
        headers=estudiante_headers,
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "endpoint",
    [
        "/aprendizaje/evaluaciones",
        "/aprendizaje/intentos",
        "/aprendizaje/progreso",
        "/aprendizaje/progreso/rutas",
    ],
)
def test_admin_acceso_estudiante_denegado(
    client,
    admin_headers,
    endpoint,
):

    response = client.get(
        BASE + endpoint,
        headers=admin_headers,
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "endpoint",
    [
        "/rutas",
        "/habilidades",
        "/usuarios",
        "/evaluaciones",
        "/preguntas",
        "/opciones",
        "/aprendizaje/progreso",
    ],
)
def test_endpoint_protegido_sin_token(client, endpoint):

    response = client.get(BASE + endpoint)

    assert response.status_code == 401


def test_estudiante_no_puede_crear_ruta(
    client,
    estudiante_headers,
):

    response = client.post(
        f"{BASE}/rutas",
        headers=estudiante_headers,
        json={
            "nombre": "Ruta no autorizada",
            "descripcion": "Prueba RBAC",
            "activa": True,
        },
    )

    assert response.status_code == 403


def test_admin_no_puede_desactivarse(
    client,
    admin,
    admin_headers,
):

    response = client.put(
        f"{BASE}/usuarios/{admin.id}",
        headers=admin_headers,
        json={
            "rol": "administrador",
            "activo": False,
        },
    )

    assert response.status_code == 409
