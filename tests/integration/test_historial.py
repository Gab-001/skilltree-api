import pytest

pytestmark = pytest.mark.integration

BASE = "/api/v1"


@pytest.mark.parametrize(
    "operacion",
    [
        "actualizar_evaluacion",
        "eliminar_evaluacion",
        "crear_pregunta",
        "actualizar_pregunta",
        "eliminar_pregunta",
        "crear_opcion",
        "actualizar_opcion",
        "eliminar_opcion",
    ],
)
def test_proteccion_historial(
    client,
    admin_headers,
    estudiante_headers,
    contenido_educativo,
    operacion,
):
    datos = contenido_educativo
    evaluacion = datos["evaluacion"]
    pregunta = datos["preguntas"][0]
    opcion = datos["correctas"][0]

    response = client.post(
        f"{BASE}/aprendizaje/intentos",
        headers=estudiante_headers,
        json={
            "evaluacion_id": evaluacion["id"],
            "respuestas": datos["incorrectas"],
        },
    )

    assert response.status_code == 201

    operaciones = {
        "actualizar_evaluacion": (
            "PUT",
            f"/evaluaciones/{evaluacion['id']}",
            {
                "titulo": "Modificada",
                "nota_minima_aprobacion": 80,
                "habilidad_id": evaluacion["habilidad_id"],
            },
        ),
        "eliminar_evaluacion": (
            "DELETE",
            f"/evaluaciones/{evaluacion['id']}",
            None,
        ),
        "crear_pregunta": (
            "POST",
            "/preguntas",
            {
                "enunciado": "Nueva pregunta",
                "orden": 4,
                "evaluacion_id": evaluacion["id"],
            },
        ),
        "actualizar_pregunta": (
            "PUT",
            f"/preguntas/{pregunta['id']}",
            {
                "enunciado": "Modificada",
                "orden": pregunta["orden"],
                "evaluacion_id": evaluacion["id"],
            },
        ),
        "eliminar_pregunta": (
            "DELETE",
            f"/preguntas/{pregunta['id']}",
            None,
        ),
        "crear_opcion": (
            "POST",
            "/opciones",
            {
                "texto": "Nueva opcion",
                "es_correcta": False,
                "pregunta_id": pregunta["id"],
            },
        ),
        "actualizar_opcion": (
            "PUT",
            f"/opciones/{opcion['opcion_id']}",
            {
                "texto": "Modificada",
                "es_correcta": True,
                "pregunta_id": pregunta["id"],
            },
        ),
        "eliminar_opcion": (
            "DELETE",
            f"/opciones/{opcion['opcion_id']}",
            None,
        ),
    }

    metodo, endpoint, cuerpo = operaciones[operacion]

    response = client.request(
        metodo,
        BASE + endpoint,
        headers=admin_headers,
        json=cuerpo,
    )

    assert response.status_code == 409
    assert "intentos" in response.json()["detail"]
