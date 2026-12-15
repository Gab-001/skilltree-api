import pytest

from app.services.progreso_ruta_service import (
    calcular_porcentaje,
    construir_resumen,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "adquiridas,total,esperado",
    [
        (0, 0, 0.0),
        (0, 2, 0.0),
        (1, 2, 50.0),
        (2, 2, 100.0),
        (1, 3, 33.33),
        (2, 3, 66.67),
        (3, 4, 75.0),
        (10, 10, 100.0),
    ],
)
def test_porcentaje_valido(adquiridas, total, esperado):

    assert (
        calcular_porcentaje(
            adquiridas,
            total,
        )
        == esperado
    )


@pytest.mark.parametrize(
    "adquiridas,total",
    [
        (-1, 2),
        (3, 2),
        (0, -1),
    ],
)
def test_porcentaje_invalido(adquiridas, total):

    with pytest.raises(ValueError):
        calcular_porcentaje(adquiridas, total)


def test_ruta_completada():

    resumen = construir_resumen(1, "Python", 3, 3)

    assert resumen.completada is True
    assert resumen.porcentaje == 100.0
    assert resumen.habilidades_pendientes == 0


def test_ruta_vacia():

    resumen = construir_resumen(1, "Python", 0, 0)

    assert resumen.completada is False
    assert resumen.porcentaje == 0.0


def test_ruta_parcial():

    resumen = construir_resumen(1, "Python", 4, 3)

    assert resumen.completada is False
    assert resumen.porcentaje == 75.0
    assert resumen.habilidades_pendientes == 1
