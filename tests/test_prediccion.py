"""Pruebas de la curva prevista para una ventana temporal (src/prediccion.py)."""

import numpy as np
import pandas as pd
import pytest

from src.modelo_holtwinters import entrenar_holtwinters
from src.modelo_regresion import entrenar_regresion
from src.prediccion import predecir_ventana

DIA = 24


@pytest.fixture(scope="module")
def demanda():
    """Diez semanas de demanda horaria inventada."""
    horas = pd.date_range("2025-01-01", periods=DIA * 70, freq="h")
    ruido = np.random.default_rng(0).normal(0, 100, len(horas))
    valores = 25000 + 3000 * np.sin(2 * np.pi * horas.hour / 24) + ruido
    return pd.Series(valores, index=horas, name="Real")


@pytest.fixture(scope="module")
def holtwinters(demanda):
    # Entrena con 9 semanas, pero solo usa las 4 últimas
    return entrenar_holtwinters(demanda.iloc[:DIA * 63].to_frame("demanda"))


@pytest.fixture(scope="module")
def regresion(demanda):
    return entrenar_regresion(demanda.iloc[:DIA * 63].to_frame("demanda"), retardos=12)


def error_medio(prevista, real):
    return ((prevista - real).abs() / real).mean() * 100


def test_holtwinters_cubre_toda_la_ventana(holtwinters, demanda):
    prevista = predecir_ventana(holtwinters, demanda)
    assert prevista.index.equals(demanda.index)
    assert prevista.notna().all()
    assert error_medio(prevista, demanda) < 2


def test_regresion_cubre_la_ventana_menos_los_primeros_retardos(regresion, demanda):
    prevista = predecir_ventana(regresion, demanda)
    assert prevista.index.equals(demanda.index)
    assert prevista.iloc[:12].isna().all()
    assert prevista.iloc[12:].notna().all()
    assert error_medio(prevista, demanda) < 2


def test_ventana_posterior_al_entrenamiento(holtwinters, demanda):
    futura = demanda.iloc[DIA * 65:]
    assert predecir_ventana(holtwinters, futura).notna().all()


def test_ventana_que_el_modelo_no_puede_predecir(holtwinters, regresion, demanda):
    # Solo dos días anteriores al entrenamiento: no bastan para la estacionalidad semanal
    with pytest.raises(ValueError, match="no puede predecir"):
        predecir_ventana(holtwinters, demanda.iloc[:DIA * 2])
    with pytest.raises(ValueError, match="Hacen falta más de 12 datos"):
        predecir_ventana(regresion, demanda.iloc[:5])


def test_serie_vacia_o_modelo_desconocido(regresion, demanda):
    with pytest.raises(ValueError, match="vacía"):
        predecir_ventana(regresion, demanda.iloc[:0])
    with pytest.raises(ValueError, match="no reconocido"):
        predecir_ventana({"columna": "demanda"}, demanda)
