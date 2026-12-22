import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from src.modelo_regresion import crear_caracteristicas


def obtener_serie(info, datos):
    if isinstance(datos, pd.DataFrame):
        if info["columna"] in datos.columns:
            datos = datos[info["columna"]]
        else:
            datos = datos.iloc[:, 0]
    serie = pd.to_numeric(datos, errors="coerce").sort_index()
    if len(serie) == 0:
        raise ValueError("La serie de demanda está vacía")
    return serie


def predecir_regresion(info, serie):
    retardos = info["retardos"]
    if len(serie) <= retardos:
        raise ValueError("Hacen falta más de " + str(retardos) + " datos para predecir con la regresión")
    X, y = crear_caracteristicas(serie, retardos)
    pred = pd.Series(info["modelo"].predict(X), index=X.index)
    return pred.reindex(serie.index)


def predecir_antes_del_entrenamiento(info, serie, paso):
    """Curva de Holt-Winters para las fechas anteriores a las que usó al entrenar.

    Se recorre la demanda real con los parámetros ya entrenados, sin volver a ajustarlos:
    cada valor se predice a partir de los anteriores, igual que hace la regresión.
    """
    periodo = info["periodo_estacional"]
    previa = serie[serie.index < info["desde"]]
    if previa.notna().sum() < 2 or len(previa) < 2 * periodo:
        return None  # hacen falta al menos dos semanas para calcular la estacionalidad
    previa = previa.asfreq(paso).interpolate(limit_direction="both")
    params = info["modelo"].params
    return ExponentialSmoothing(
        previa, trend="add", damped_trend=True, seasonal="add", seasonal_periods=periodo,
    ).fit(
        smoothing_level=params["smoothing_level"],
        smoothing_trend=params["smoothing_trend"],
        smoothing_seasonal=params["smoothing_seasonal"],
        damping_trend=params["damping_trend"],
        optimized=False,
    ).fittedvalues


def predecir_holtwinters(info, serie):
    modelo = info["modelo"]
    paso = pd.Timedelta(info["paso_temporal"])
    curva = modelo.fittedvalues
    previa = predecir_antes_del_entrenamiento(info, serie, paso)
    if previa is not None:
        curva = pd.concat([previa, curva])
    if serie.index.max() > info["hasta"]:
        pasos = int((serie.index.max() - info["hasta"]) / paso)
        curva = pd.concat([curva, modelo.forecast(pasos)])
    return curva.reindex(serie.index)


def predecir_ventana(info, datos):
    serie = obtener_serie(info, datos)
    if "retardos" in info:
        pred = predecir_regresion(info, serie)
    elif "periodo_estacional" in info:
        pred = predecir_holtwinters(info, serie)
    else:
        raise ValueError("Tipo de modelo no reconocido")
    if pred.notna().sum() == 0:
        raise ValueError("El modelo no puede predecir las fechas del archivo (paso del modelo: "
                         + info["paso_temporal"] + ")")
    pred.name = "Prevista"
    return pred
