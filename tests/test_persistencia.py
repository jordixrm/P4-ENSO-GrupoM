"""Pruebas de guardar y cargar modelos (src/persistencia.py)."""

import joblib
import numpy as np
import pandas as pd
import pytest

from src import modelo_holtwinters, modelo_regresion
from src.persistencia import cargar_modelo, guardar_modelo


@pytest.fixture(scope="module")
def datos():
    """Cuatro semanas de demanda horaria inventada: tres para entrenar y una para test."""
    horas = pd.date_range("2025-01-01", periods=24 * 28, freq="h")
    ruido = np.random.default_rng(0).normal(0, 100, len(horas))
    demanda = 25000 + 3000 * np.sin(2 * np.pi * horas.hour / 24) + ruido
    df = pd.DataFrame({"demanda": demanda}, index=horas)
    return df.iloc[:24 * 21], df.iloc[24 * 21:]


@pytest.mark.parametrize("modulo, entrenar", [
    (modelo_regresion, modelo_regresion.entrenar_regresion),
    (modelo_holtwinters, modelo_holtwinters.entrenar_holtwinters),
], ids=["regresion", "holtwinters"])
def test_el_modelo_cargado_funciona_igual_que_el_guardado(datos, tmp_path, modulo, entrenar):
    train, test = datos
    info = entrenar(train)
    metricas = modulo.calcular_metricas(info, train, test)

    ruta = guardar_modelo(info, str(tmp_path / "modelo"), "Mi modelo", metricas)
    cargado = cargar_modelo(ruta)

    assert cargado["nombre"] == "Mi modelo"
    assert cargado["metricas"] == metricas
    original, _ = modulo.predecir_test(info, train, test)
    recuperado, _ = modulo.predecir_test(cargado["info"], train, test)
    pd.testing.assert_series_equal(original, recuperado)


def test_cargar_un_archivo_que_no_existe(tmp_path):
    with pytest.raises(FileNotFoundError):
        cargar_modelo(str(tmp_path / "no_existe.joblib"))


def test_cargar_un_archivo_corrupto(tmp_path):
    ruta = tmp_path / "corrupto.joblib"
    ruta.write_text("esto no es un modelo")
    with pytest.raises(ValueError, match="corrupto"):
        cargar_modelo(str(ruta))


@pytest.mark.parametrize("contenido", [
    [1, 2, 3],
    {"info": {}},
    {"nombre": "a", "metricas": {}, "info": 5},
    {"nombre": "a", "metricas": {}, "info": {"modelo": None}},
], ids=["lista", "sin_nombre", "info_no_valida", "info_incompleta"])
def test_cargar_un_archivo_que_no_es_un_modelo_de_la_aplicacion(tmp_path, contenido):
    ruta = str(tmp_path / "otro.joblib")
    joblib.dump(contenido, ruta)
    with pytest.raises(ValueError):
        cargar_modelo(ruta)
