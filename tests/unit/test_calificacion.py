import pytest

from app.services.intento_service import calcular_calificacion

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "aciertos,total,esperado",
    [
        (0, 3, 0),
        (1, 3, 33),
        (2, 3, 66),
        (3, 3, 100),
        (6, 10, 60),
        (1, 1, 100),
        (0, 1, 0),
        (2, 7, 28),
    ],
)
def test_calificacion_valida(aciertos, total, esperado):

    assert (
        calcular_calificacion(
            aciertos,
            total,
        )
        == esperado
    )


@pytest.mark.parametrize(
    "aciertos,total",
    [
        (0, 0),
        (-1, 3),
        (4, 3),
    ],
)
def test_calificacion_invalida(aciertos, total):

    with pytest.raises(ValueError):
        calcular_calificacion(aciertos, total)
