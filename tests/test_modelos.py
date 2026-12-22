import numpy as np
import pandas as pd
import pytest

from src.modelo_regresion import (
    entrenar_regresion,
    predecir_test,
    calcular_metricas,
    metricas_entrenamiento,
    metricas,
    descripcion_modelo,
)


@pytest.fixture
def datos():
    fechas = pd.date_range("2025-01-01", periods=2000, freq="5min")
    valores = 30000 + 5000 * np.sin(np.arange(2000) * 2 * np.pi / 288) + np.random.default_rng(0).normal(0, 50, 2000)
    df = pd.DataFrame({"demanda": valores}, index=fechas)
    return df.iloc[:1700], df.iloc[1700:]


def test_crear_modelo(datos):
    train, test = datos
    info = entrenar_regresion(train, retardos=12)
    assert info["retardos"] == 12
    assert info["columna"] == "demanda"
    assert len(info["columnas"]) == 12
    assert len(info["modelo"].coef_) == 12


def test_crear_modelo_otra_columna(datos):
    train, test = datos
    train = train.rename(columns={"demanda": "Real"})
    info = entrenar_regresion(train, retardos=6, columna="Real")
    assert info["columna"] == "Real"
    assert len(info["columnas"]) == 6


def test_crear_modelo_columna_que_no_existe(datos):
    train, test = datos
    with pytest.raises(ValueError):
        entrenar_regresion(train, columna="no_existe")


def test_crear_modelo_sin_datos_suficientes(datos):
    train, test = datos
    with pytest.raises(ValueError):
        entrenar_regresion(train.iloc[:5], retardos=12)


def test_predecir_test(datos):
    train, test = datos
    info = entrenar_regresion(train, retardos=12)
    pred, real = predecir_test(info, train, test)
    assert len(pred) == len(test)
    assert list(pred.index) == list(test.index)
    assert abs(pred - real).mean() < 200


def test_metricas_valores_conocidos():
    real = pd.Series([100.0, 200.0, 300.0])
    pred = pd.Series([110.0, 190.0, 300.0])
    m = metricas(real, pred)
    assert m["MAE"] == pytest.approx(20 / 3)
    assert m["RMSE"] == pytest.approx(np.sqrt(200 / 3))
    assert m["MAPE"] == pytest.approx((10 / 100 + 10 / 200) / 3 * 100)


def test_metricas_prediccion_perfecta():
    real = pd.Series([1.0, 2.0, 3.0])
    m = metricas(real, real)
    assert m["MAE"] == 0
    assert m["RMSE"] == 0
    assert m["MAPE"] == 0


def test_calcular_metricas_test_y_entrenamiento(datos):
    train, test = datos
    info = entrenar_regresion(train, retardos=12)
    m_test = calcular_metricas(info, train, test)
    m_train = metricas_entrenamiento(info, train)
    for m in [m_test, m_train]:
        assert set(m.keys()) == {"MAE", "MAPE", "RMSE"}
        assert m["MAE"] >= 0
        assert m["MAPE"] < 1


def test_descripcion_modelo(datos):
    train, test = datos
    info = entrenar_regresion(train, retardos=12)
    d = descripcion_modelo(info)
    assert d["retardos"] == 12
    assert d["variable_observada"] == "demanda"
    assert "fit_intercept" in d["hiperparametros"]
    assert len(d["coeficientes"]) == 12