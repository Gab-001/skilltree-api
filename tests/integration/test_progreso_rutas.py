import pytest

pytestmark = pytest.mark.integration

BASE = "/api/v1/aprendizaje"


def adquirir_manual(client, headers, habilidad_id):
    return client.post(
        f"{BASE}/progreso/manual",
        headers=headers,
        json={"habilidad_id": habilidad_id},
    )


def progreso_ruta(client, headers, ruta_id):
    response = client.get(
        f"{BASE}/progreso/rutas/{ruta_id}",
        headers=headers,
    )

    assert response.status_code == 200
    return response.json()


def aprobar_evaluacion(client, headers, datos):
    response = client.post(
        f"{BASE}/intentos",
        headers=headers,
        json={
            "evaluacion_id": datos["evaluacion"]["id"],
            "respuestas": datos["correctas"],
        },
    )

    assert response.status_code == 201
    assert response.json()["aprobado"] is True


def test_adquirir_habilidad_manual(client, estudiante_headers, contenido_educativo):
    habilidad_id = contenido_educativo["manual"]["id"]

    response = adquirir_manual(client, estudiante_headers, habilidad_id)

    assert response.status_code == 200

    progreso = response.json()

    assert progreso["habilidad_id"] == habilidad_id
    assert progreso["estado"] == "adquirida"
    assert progreso["fecha"] is not None


def test_adquisicion_manual_idempotente(
    client, estudiante_headers, contenido_educativo
):
    habilidad_id = contenido_educativo["manual"]["id"]

    primera = adquirir_manual(client, estudiante_headers, habilidad_id)

    segunda = adquirir_manual(client, estudiante_headers, habilidad_id)

    assert primera.status_code == 200
    assert segunda.status_code == 200
    assert primera.json() == segunda.json()


def test_habilidad_evaluada_no_adquirible_manualmente(
    client, estudiante_headers, contenido_educativo
):
    response = adquirir_manual(
        client,
        estudiante_headers,
        contenido_educativo["evaluada"]["id"],
    )

    assert response.status_code == 409


def test_habilidad_manual_inexistente(client, estudiante_headers):
    response = adquirir_manual(client, estudiante_headers, 2147483647)

    assert response.status_code == 404


def test_progreso_inicial(client, estudiante_headers, contenido_educativo):
    progreso = progreso_ruta(
        client,
        estudiante_headers,
        contenido_educativo["ruta"]["id"],
    )

    assert progreso["total_habilidades"] == 2
    assert progreso["habilidades_adquiridas"] == 0
    assert progreso["habilidades_pendientes"] == 2
    assert progreso["porcentaje"] == 0.0
    assert progreso["completada"] is False

    for habilidad in progreso["habilidades"]:
        assert habilidad["estado"] == "pendiente"
        assert habilidad["fecha"] is None


def test_progreso_parcial(client, estudiante_headers, contenido_educativo):
    datos = contenido_educativo

    response = adquirir_manual(client, estudiante_headers, datos["manual"]["id"])

    assert response.status_code == 200

    progreso = progreso_ruta(client, estudiante_headers, datos["ruta"]["id"])

    assert progreso["habilidades_adquiridas"] == 1
    assert progreso["habilidades_pendientes"] == 1
    assert progreso["porcentaje"] == 50.0
    assert progreso["completada"] is False


def test_ruta_completada(client, estudiante_headers, contenido_educativo):
    datos = contenido_educativo

    aprobar_evaluacion(client, estudiante_headers, datos)

    response = adquirir_manual(client, estudiante_headers, datos["manual"]["id"])

    assert response.status_code == 200

    progreso = progreso_ruta(client, estudiante_headers, datos["ruta"]["id"])

    assert progreso["total_habilidades"] == 2
    assert progreso["habilidades_adquiridas"] == 2
    assert progreso["habilidades_pendientes"] == 0
    assert progreso["porcentaje"] == 100.0
    assert progreso["completada"] is True

    for habilidad in progreso["habilidades"]:
        assert habilidad["estado"] == "adquirida"
        assert habilidad["fecha"] is not None


def test_resumen_coincide_con_detalle(client, estudiante_headers, contenido_educativo):
    datos = contenido_educativo

    aprobar_evaluacion(client, estudiante_headers, datos)

    detalle = progreso_ruta(client, estudiante_headers, datos["ruta"]["id"])

    response = client.get(
        f"{BASE}/progreso/rutas",
        headers=estudiante_headers,
    )

    assert response.status_code == 200

    resumen = next(
        ruta for ruta in response.json() if ruta["ruta_id"] == datos["ruta"]["id"]
    )

    assert resumen == {
        clave: valor for clave, valor in detalle.items() if clave != "habilidades"
    }


def test_aislamiento_entre_estudiantes(client, estudiante_headers, contenido_educativo):
    datos = contenido_educativo

    aprobar_evaluacion(client, estudiante_headers, datos)

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "segundo@test.example.com",
            "password": "Segundo-Test-2026",
        },
    )

    assert response.status_code == 201

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "segundo@test.example.com",
            "password": "Segundo-Test-2026",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    segundo_headers = {"Authorization": f"Bearer {token}"}

    progreso = progreso_ruta(client, segundo_headers, datos["ruta"]["id"])

    assert progreso["porcentaje"] == 0.0
    assert progreso["habilidades_adquiridas"] == 0

    for endpoint in ["intentos", "progreso"]:
        response = client.get(
            f"{BASE}/{endpoint}",
            headers=segundo_headers,
        )

        assert response.status_code == 200
        assert response.json() == []


def test_ruta_vacia(client, admin_headers, estudiante_headers):
    response = client.post(
        "/api/v1/rutas",
        headers=admin_headers,
        json={
            "nombre": "Ruta vacia",
            "activa": True,
        },
    )

    assert response.status_code == 201

    progreso = progreso_ruta(client, estudiante_headers, response.json()["id"])

    assert progreso["total_habilidades"] == 0
    assert progreso["porcentaje"] == 0.0
    assert progreso["completada"] is False


def test_ruta_inactiva(
    client,
    admin_headers,
    estudiante_headers,
    contenido_educativo,
):
    datos = contenido_educativo
    ruta = datos["ruta"]

    response = client.put(
        f"/api/v1/rutas/{ruta['id']}",
        headers=admin_headers,
        json={
            "nombre": ruta["nombre"],
            "descripcion": ruta["descripcion"],
            "activa": False,
        },
    )

    assert response.status_code == 200

    response = client.get(
        f"{BASE}/progreso/rutas/{ruta['id']}",
        headers=estudiante_headers,
    )

    assert response.status_code == 404

    response = adquirir_manual(client, estudiante_headers, datos["manual"]["id"])

    assert response.status_code == 409

    response = client.get(
        f"{BASE}/evaluaciones",
        headers=estudiante_headers,
    )

    assert response.status_code == 200
    assert response.json() == []

    response = client.get(
        f"{BASE}/progreso/rutas",
        headers=estudiante_headers,
    )

    assert response.status_code == 200
    assert response.json() == []
