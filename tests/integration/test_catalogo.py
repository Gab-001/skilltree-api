import pytest

pytestmark = pytest.mark.integration

BASE = "/api/v1"


@pytest.fixture
def ruta(client, admin_headers):
    response = client.post(
        f"{BASE}/rutas",
        headers=admin_headers,
        json={
            "nombre": "Ruta Python Testing",
            "descripcion": "Ruta temporal",
            "activa": True,
        },
    )

    assert response.status_code == 201
    return response.json()


@pytest.fixture
def habilidad(client, admin_headers, ruta):
    response = client.post(
        f"{BASE}/habilidades",
        headers=admin_headers,
        json={
            "nombre": "Variables",
            "descripcion": "Habilidad temporal",
            "tipo": "manual",
            "ruta_id": ruta["id"],
        },
    )

    assert response.status_code == 201
    return response.json()


def test_crear_ruta(ruta):
    assert ruta["id"] > 0
    assert ruta["nombre"] == "Ruta Python Testing"
    assert ruta["activa"] is True


def test_listar_rutas(client, estudiante_headers, ruta):
    response = client.get(
        f"{BASE}/rutas",
        headers=estudiante_headers,
    )

    assert response.status_code == 200
    assert ruta["id"] in [item["id"] for item in response.json()]


def test_obtener_ruta(client, estudiante_headers, ruta):
    response = client.get(
        f"{BASE}/rutas/{ruta['id']}",
        headers=estudiante_headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == ruta["id"]


def test_actualizar_ruta(client, admin_headers, ruta):
    response = client.put(
        f"{BASE}/rutas/{ruta['id']}",
        headers=admin_headers,
        json={
            "nombre": "Python actualizado",
            "descripcion": "Nueva descripcion",
            "activa": False,
        },
    )

    assert response.status_code == 200
    assert response.json()["nombre"] == "Python actualizado"
    assert response.json()["activa"] is False


def test_eliminar_ruta(client, admin_headers, ruta):
    endpoint = f"{BASE}/rutas/{ruta['id']}"

    response = client.delete(
        endpoint,
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.get(
        endpoint,
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_ruta_duplicada(client, admin_headers, ruta):
    response = client.post(
        f"{BASE}/rutas",
        headers=admin_headers,
        json={
            "nombre": ruta["nombre"],
            "activa": True,
        },
    )

    assert response.status_code == 409


def test_ruta_nombre_vacio(client, admin_headers):
    response = client.post(
        f"{BASE}/rutas",
        headers=admin_headers,
        json={"nombre": "   "},
    )

    assert response.status_code == 422


def test_ruta_con_habilidades_no_eliminable(client, admin_headers, ruta, habilidad):
    response = client.delete(
        f"{BASE}/rutas/{ruta['id']}",
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_crear_habilidad(habilidad, ruta):
    assert habilidad["id"] > 0
    assert habilidad["tipo"] == "manual"
    assert habilidad["ruta_id"] == ruta["id"]


def test_listar_habilidades(client, estudiante_headers, ruta, habilidad):
    response = client.get(
        f"{BASE}/habilidades",
        headers=estudiante_headers,
        params={"ruta_id": ruta["id"]},
    )

    assert response.status_code == 200
    assert habilidad["id"] in [item["id"] for item in response.json()]


def test_obtener_habilidad(client, estudiante_headers, habilidad):
    response = client.get(
        f"{BASE}/habilidades/{habilidad['id']}",
        headers=estudiante_headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == habilidad["id"]


def test_actualizar_habilidad(client, admin_headers, habilidad, ruta):
    response = client.put(
        f"{BASE}/habilidades/{habilidad['id']}",
        headers=admin_headers,
        json={
            "nombre": "Funciones",
            "descripcion": "Actualizada",
            "tipo": "evaluada",
            "ruta_id": ruta["id"],
        },
    )

    assert response.status_code == 200
    assert response.json()["nombre"] == "Funciones"
    assert response.json()["tipo"] == "evaluada"


def test_eliminar_habilidad(client, admin_headers, habilidad):
    endpoint = f"{BASE}/habilidades/{habilidad['id']}"

    response = client.delete(
        endpoint,
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.get(
        endpoint,
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_habilidad_ruta_inexistente(client, admin_headers):
    response = client.post(
        f"{BASE}/habilidades",
        headers=admin_headers,
        json={
            "nombre": "Habilidad invalida",
            "tipo": "manual",
            "ruta_id": 2147483647,
        },
    )

    assert response.status_code == 404


def test_habilidad_tipo_invalido(client, admin_headers, ruta):
    response = client.post(
        f"{BASE}/habilidades",
        headers=admin_headers,
        json={
            "nombre": "Habilidad invalida",
            "tipo": "desconocido",
            "ruta_id": ruta["id"],
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "endpoint",
    ["/rutas", "/habilidades"],
)
def test_id_invalido(client, estudiante_headers, endpoint):
    response = client.get(
        f"{BASE}{endpoint}/0",
        headers=estudiante_headers,
    )

    assert response.status_code == 422
