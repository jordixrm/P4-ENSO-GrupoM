"""Segundo modelo predictivo: suavizado exponencial triple (Holt-Winters).

Tiene las mismas funciones que modelo_regresion.py para poder usarlos igual
desde el menú o la interfaz gráfica:
    entrenar_holtwinters, calcular_metricas, metricas_entrenamiento,
    grafica_prediccion, descripcion_modelo, descripcion_texto

A diferencia de la regresión con retardos, Holt-Winters predice todo el
periodo de test de una vez a partir del entrenamiento, sin usar los valores
reales del test.
"""

import warnings

import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from src.modelo_regresion import metricas


def preparar_serie(train, columna):
    """Serie con frecuencia regular (necesaria para statsmodels)."""
    paso = train.index.to_series().diff().median()
    serie = train[columna].asfreq(paso)
    return serie.interpolate(limit_direction="both"), paso


def entrenar_holtwinters(train, columna="demanda", max_dias=28):
    """Entrena Holt-Winters con tendencia amortiguada y estacionalidad semanal.

    La tendencia es amortiguada para que no se dispare al predecir periodos
    de test largos (por ejemplo, un mes). Para que el entrenamiento sea
    rápido se usan como máximo los últimos `max_dias` días de entrenamiento.
    """
    if columna not in train.columns:
        raise ValueError("El conjunto de entrenamiento no tiene la columna '" + columna + "'")
    serie, paso = preparar_serie(train, columna)
    periodo = int(pd.Timedelta(weeks=1) / paso)
    inicio = serie.index.max() - pd.Timedelta(days=max_dias) + paso
    serie = serie[serie.index >= inicio]
    if len(serie) < 2 * periodo:
        raise ValueError("Holt-Winters necesita al menos 2 semanas de datos de entrenamiento "
                         "(hay " + str(len(serie)) + " filas y hacen falta " + str(2 * periodo) + ")")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # avisos de convergencia del optimizador
        ajuste = ExponentialSmoothing(serie, trend="add", damped_trend=True, seasonal="add",
                                      seasonal_periods=periodo).fit()
    return {
        "modelo": ajuste,
        "columna": columna,
        "paso_temporal": str(paso),
        "periodo_estacional": periodo,
        "datos_usados": len(serie),
        "desde": serie.index.min(),
        "hasta": serie.index.max(),
    }


def predecir_test(info, train, test):
    real = test[info["columna"]]
    pred = info["modelo"].forecast(len(real))
    return pd.Series(pred.values, index=real.index), real


def predecir_entrenamiento(info, train):
    pred = info["modelo"].fittedvalues
    real = train[info["columna"]].reindex(pred.index)
    validos = real.notna()
    return pred[validos], real[validos]


def calcular_metricas(info, train, test):
    pred, real = predecir_test(info, train, test)
    return metricas(real, pred)


def metricas_entrenamiento(info, train):
    pred, real = predecir_entrenamiento(info, train)
    return metricas(real, pred)


def grafica_prediccion(info, train, test):
    pred, real = predecir_test(info, train, test)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(pred.index, pred.values, color="red", label="Demanda predicha")
    ax.scatter(real.index, real.values, s=4, color="blue", label="Demanda real")
    ax.set_xlabel("Hora")
    ax.set_ylabel("Demanda (MW)")
    ax.set_title("Predicción de demanda - Holt-Winters")
    ax.legend()
    fig.autofmt_xdate()
    return fig


def descripcion_modelo(info):
    params = info["modelo"].params
    return {
        "tipo": "Suavizado exponencial triple (Holt-Winters) con tendencia amortiguada y estacionalidad semanal",
        "variable_observada": info["columna"],
        "paso_temporal": info["paso_temporal"],
        "periodo_estacional": info["periodo_estacional"],
        "datos_usados": str(info["datos_usados"]) + " filas, de " + str(info["desde"]) + " a " + str(info["hasta"]),
        "hiperparametros": {
            "alpha (nivel)": round(float(params["smoothing_level"]), 4),
            "beta (tendencia)": round(float(params["smoothing_trend"]), 4),
            "gamma (estacionalidad)": round(float(params["smoothing_seasonal"]), 4),
            "phi (amortiguación)": round(float(params["damping_trend"]), 4),
            "tendencia": "aditiva amortiguada",
            "estacionalidad": "aditiva",
        },
    }


def descripcion_texto(info):
    d = descripcion_modelo(info)
    texto = "Modelo: " + d["tipo"] + "\n"
    texto += "Variable observada: " + d["variable_observada"] + "\n"
    texto += "Paso temporal: " + d["paso_temporal"] + "\n"
    texto += "Periodo estacional: " + str(d["periodo_estacional"]) + " pasos (1 semana)\n"
    texto += "Datos de entrenamiento usados: " + d["datos_usados"] + "\n\n"
    texto += "Hiperparámetros:\n"
    for k, v in d["hiperparametros"].items():
        texto += "  " + k + ": " + str(v) + "\n"
    return texto
