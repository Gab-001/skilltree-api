import pytest

pytestmark = pytest.mark.integration

BASE = "/api/v1/aprendizaje"


def enviar_intento(client, headers, contenido, respuestas):
    return client.post(
        f"{BASE}/intentos",
        headers=headers,
        json={
            "evaluacion_id": contenido["evaluacion"]["id"],
            "respuestas": respuestas,
        },
    )


def obtener_progreso(client, headers):
    response = client.get(
        f"{BASE}/progreso",
        headers=headers,
    )

    assert response.status_code == 200
    return response.json()


def test_listar_evaluaciones(client, estudiante_headers, contenido_educativo):
    response = client.get(
        f"{BASE}/evaluaciones",
        headers=estudiante_headers,
    )

    assert response.status_code == 200

    evaluaciones = response.json()

    assert len(evaluaciones) == 1
    assert evaluaciones[0]["cantidad_preguntas"] == 3
    assert evaluaciones[0]["id"] == (contenido_educativo["evaluacion"]["id"])


def test_evaluacion_no_revela_respuestas(
    client, estudiante_headers, contenido_educativo
):
    evaluacion_id = contenido_educativo["evaluacion"]["id"]

    response = client.get(
        f"{BASE}/evaluaciones/{evaluacion_id}",
        headers=estudiante_headers,
    )

    assert response.status_code == 200

    preguntas = response.json()["preguntas"]

    assert len(preguntas) == 3
    assert [p["orden"] for p in preguntas] == [1, 2, 3]

    for pregunta in preguntas:
        assert len(pregunta["opciones"]) == 2

        for opcion in pregunta["opciones"]:
            assert "es_correcta" not in opcion


def test_evaluacion_inexistente(client, estudiante_headers):
    response = client.get(
        f"{BASE}/evaluaciones/2147483647",
        headers=estudiante_headers,
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "aciertos,nota,aprobado",
    [
        (0, 0, False),
        (1, 33, False),
        (2, 66, True),
        (3, 100, True),
    ],
)
def test_calificacion_intento(
    client,
    estudiante_headers,
    contenido_educativo,
    aciertos,
    nota,
    aprobado,
):
    datos = contenido_educativo

    respuestas = datos["correctas"][:aciertos] + datos["incorrectas"][aciertos:]

    response = enviar_intento(
        client,
        estudiante_headers,
        datos,
        respuestas,
    )

    assert response.status_code == 201

    intento = response.json()

    assert intento["calificacion"] == nota
    assert intento["aprobado"] is aprobado

    progreso = obtener_progreso(client, estudiante_headers)

    if aprobado:
        assert len(progreso) == 1
        assert progreso[0]["estado"] == "adquirida"
        assert progreso[0]["habilidad_id"] == (datos["evaluada"]["id"])
    else:
        assert progreso == []


def test_respuestas_incompletas(client, estudiante_headers, contenido_educativo):
    response = enviar_intento(
        client,
        estudiante_headers,
        contenido_educativo,
        contenido_educativo["correctas"][:2],
    )

    assert response.status_code == 422


def test_pregunta_repetida(client, estudiante_headers, contenido_educativo):
    correctas = contenido_educativo["correctas"]

    response = enviar_intento(
        client,
        estudiante_headers,
        contenido_educativo,
        [correctas[0], correctas[0], correctas[2]],
    )

    assert response.status_code == 422


def test_opcion_de_otra_pregunta(client, estudiante_headers, contenido_educativo):
    correctas = contenido_educativo["correctas"]

    respuestas = [
        {
            "pregunta_id": correctas[0]["pregunta_id"],
            "opcion_id": correctas[1]["opcion_id"],
        },
        correctas[1],
        correctas[2],
    ]

    response = enviar_intento(
        client,
        estudiante_headers,
        contenido_educativo,
        respuestas,
    )

    assert response.status_code == 422


def test_pregunta_inexistente(client, estudiante_headers, contenido_educativo):
    respuestas = [dict(r) for r in contenido_educativo["correctas"]]

    respuestas[0]["pregunta_id"] = 2147483647

    response = enviar_intento(
        client,
        estudiante_headers,
        contenido_educativo,
        respuestas,
    )

    assert response.status_code == 422


def test_historial_intentos(client, estudiante_headers, contenido_educativo):
    datos = contenido_educativo

    for respuestas in [
        datos["incorrectas"],
        datos["correctas"],
    ]:
        response = enviar_intento(client, estudiante_headers, datos, respuestas)

        assert response.status_code == 201

    response = client.get(
        f"{BASE}/intentos",
        headers=estudiante_headers,
    )

    assert response.status_code == 200

    intentos = response.json()

    assert len(intentos) == 2
    assert intentos[0]["calificacion"] == 100
    assert intentos[1]["calificacion"] == 0


def test_aprobacion_repetida_no_duplica_progreso(
    client, estudiante_headers, contenido_educativo
):
    datos = contenido_educativo

    for _ in range(2):
        response = enviar_intento(
            client,
            estudiante_headers,
            datos,
            datos["correctas"],
        )

        assert response.status_code == 201

    progreso = obtener_progreso(client, estudiante_headers)

    assert len(progreso) == 1
    assert progreso[0]["estado"] == "adquirida"


def test_desaprobar_no_revoca_habilidad(
    client, estudiante_headers, contenido_educativo
):
    datos = contenido_educativo

    response = enviar_intento(
        client,
        estudiante_headers,
        datos,
        datos["correctas"],
    )

    assert response.status_code == 201

    progreso_anterior = obtener_progreso(client, estudiante_headers)

    assert len(progreso_anterior) == 1

    response = enviar_intento(
        client,
        estudiante_headers,
        datos,
        datos["incorrectas"],
    )

    assert response.status_code == 201
    assert response.json()["aprobado"] is False

    progreso_posterior = obtener_progreso(client, estudiante_headers)

    assert progreso_posterior == progreso_anterior
    assert progreso_posterior[0]["estado"] == "adquirida"


def test_intento_invalido_no_genera_registros(
    client, estudiante_headers, contenido_educativo
):
    response = enviar_intento(
        client,
        estudiante_headers,
        contenido_educativo,
        contenido_educativo["correctas"][:1],
    )

    assert response.status_code == 422

    response = client.get(
        f"{BASE}/intentos",
        headers=estudiante_headers,
    )

    assert response.status_code == 200
    assert response.json() == []

    assert obtener_progreso(client, estudiante_headers) == []
