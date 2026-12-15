import pytest

pytestmark = pytest.mark.integration

BASE = "/api/v1"


def test_evaluacion_creada(contenido_educativo):
    evaluacion = contenido_educativo["evaluacion"]

    assert evaluacion["id"] > 0
    assert evaluacion["nota_minima_aprobacion"] == 60


def test_evaluacion_duplicada(client, admin_headers, contenido_educativo):
    response = client.post(
        f"{BASE}/evaluaciones",
        headers=admin_headers,
        json={
            "titulo": "Duplicada",
            "nota_minima_aprobacion": 60,
            "habilidad_id": contenido_educativo["evaluada"]["id"],
        },
    )

    assert response.status_code == 409


def test_evaluacion_habilidad_manual(client, admin_headers, contenido_educativo):
    response = client.post(
        f"{BASE}/evaluaciones",
        headers=admin_headers,
        json={
            "titulo": "Invalida",
            "nota_minima_aprobacion": 60,
            "habilidad_id": contenido_educativo["manual"]["id"],
        },
    )

    assert response.status_code == 409


def test_actualizar_evaluacion(client, admin_headers, contenido_educativo):
    evaluacion = contenido_educativo["evaluacion"]

    response = client.put(
        f"{BASE}/evaluaciones/{evaluacion['id']}",
        headers=admin_headers,
        json={
            "titulo": "Evaluacion actualizada",
            "nota_minima_aprobacion": 80,
            "habilidad_id": evaluacion["habilidad_id"],
        },
    )

    assert response.status_code == 200
    assert response.json()["nota_minima_aprobacion"] == 80


def test_evaluacion_con_preguntas_no_eliminable(
    client, admin_headers, contenido_educativo
):
    evaluacion = contenido_educativo["evaluacion"]

    response = client.delete(
        f"{BASE}/evaluaciones/{evaluacion['id']}",
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_pregunta_orden_duplicado(client, admin_headers, contenido_educativo):
    evaluacion = contenido_educativo["evaluacion"]

    response = client.post(
        f"{BASE}/preguntas",
        headers=admin_headers,
        json={
            "enunciado": "Duplicada",
            "orden": 1,
            "evaluacion_id": evaluacion["id"],
        },
    )

    assert response.status_code == 409


def test_actualizar_pregunta(client, admin_headers, contenido_educativo):
    pregunta = contenido_educativo["preguntas"][0]

    response = client.put(
        f"{BASE}/preguntas/{pregunta['id']}",
        headers=admin_headers,
        json={
            "enunciado": "Pregunta actualizada",
            "orden": pregunta["orden"],
            "evaluacion_id": pregunta["evaluacion_id"],
        },
    )

    assert response.status_code == 200
    assert response.json()["enunciado"] == "Pregunta actualizada"


def test_pregunta_con_opciones_no_eliminable(
    client, admin_headers, contenido_educativo
):
    pregunta = contenido_educativo["preguntas"][0]

    response = client.delete(
        f"{BASE}/preguntas/{pregunta['id']}",
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_segunda_opcion_correcta_rechazada(client, admin_headers, contenido_educativo):
    pregunta = contenido_educativo["preguntas"][0]

    response = client.post(
        f"{BASE}/opciones",
        headers=admin_headers,
        json={
            "texto": "Otra correcta",
            "es_correcta": True,
            "pregunta_id": pregunta["id"],
        },
    )

    assert response.status_code == 409


def test_actualizar_opcion(client, admin_headers, contenido_educativo):
    opcion = contenido_educativo["incorrectas"][0]

    response = client.put(
        f"{BASE}/opciones/{opcion['opcion_id']}",
        headers=admin_headers,
        json={
            "texto": "Distractor actualizado",
            "es_correcta": False,
            "pregunta_id": opcion["pregunta_id"],
        },
    )

    assert response.status_code == 200
    assert response.json()["texto"] == "Distractor actualizado"


def test_eliminar_estructura_en_orden(client, admin_headers, contenido_educativo):
    datos = contenido_educativo

    opciones = datos["correctas"] + datos["incorrectas"]

    for opcion in opciones:
        response = client.delete(
            f"{BASE}/opciones/{opcion['opcion_id']}",
            headers=admin_headers,
        )

        assert response.status_code == 204

    for pregunta in datos["preguntas"]:
        response = client.delete(
            f"{BASE}/preguntas/{pregunta['id']}",
            headers=admin_headers,
        )

        assert response.status_code == 204

    evaluacion_id = datos["evaluacion"]["id"]

    response = client.delete(
        f"{BASE}/evaluaciones/{evaluacion_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.get(
        f"{BASE}/evaluaciones/{evaluacion_id}",
        headers=admin_headers,
    )

    assert response.status_code == 404
