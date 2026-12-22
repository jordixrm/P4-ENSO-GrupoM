import pandas as pd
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


def predecir_holtwinters(info, serie):
    modelo = info["modelo"]
    paso = pd.Timedelta(info["paso_temporal"])
    curva = modelo.fittedvalues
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
    pred.name = "Prevista"
    return pred