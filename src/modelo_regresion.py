import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error


def crear_caracteristicas(serie, retardos):
    df = pd.DataFrame({"Real": serie})
    for i in range(1, retardos + 1):
        df["retardo_" + str(i)] = df["Real"].shift(i)
    df = df.dropna()
    X = df.drop(columns=["Real"])
    y = df["Real"]
    return X, y


def entrenar_regresion(train, retardos=12, columna="demanda"):
    if columna not in train.columns:
        raise ValueError("El conjunto de entrenamiento no tiene la columna '" + columna + "'")
    if len(train) <= retardos:
        raise ValueError("No hay suficientes datos de entrenamiento para " + str(retardos) + " retardos")
    X, y = crear_caracteristicas(train[columna], retardos)
    modelo = LinearRegression()
    modelo.fit(X, y)
    return {
        "modelo": modelo,
        "retardos": retardos,
        "columnas": list(X.columns),
        "columna": columna,
        "paso_temporal": str(train.index.to_series().diff().median()),
    }


def predecir_test(info, train, test):
    retardos = info["retardos"]
    columna = info["columna"]
    serie = pd.concat([train[columna].iloc[-retardos:], test[columna]])
    X, y = crear_caracteristicas(serie, retardos)
    pred = info["modelo"].predict(X)
    return pd.Series(pred, index=y.index), y


def predecir_entrenamiento(info, train):
    X, y = crear_caracteristicas(train[info["columna"]], info["retardos"])
    pred = info["modelo"].predict(X)
    return pd.Series(pred, index=y.index), y


def metricas(real, pred):
    mae = float(mean_absolute_error(real, pred))
    mape = float(mean_absolute_percentage_error(real, pred) * 100)
    rmse = float(np.sqrt(np.mean((real - pred) ** 2)))
    return {"MAE": mae, "MAPE": mape, "RMSE": rmse}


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
    ax.set_title("Predicción de demanda - Regresión lineal")
    ax.legend()
    fig.autofmt_xdate()
    return fig



def descripcion_modelo(info):
    modelo = info["modelo"]
    coeficientes = {}
    for nombre, valor in zip(info["columnas"], modelo.coef_):
        coeficientes[nombre] = round(float(valor), 4)
    return {
        "tipo": "Regresión lineal con características de retardo",
        "variable_observada": info["columna"],
        "paso_temporal": info["paso_temporal"],
        "retardos": info["retardos"],
        "hiperparametros": modelo.get_params(),
        "coeficientes": coeficientes,
        "termino_independiente": round(float(modelo.intercept_), 4),
    }


def descripcion_texto(info):
    d = descripcion_modelo(info)
    texto = "Modelo: " + d["tipo"] + "\n"
    texto += "Variable observada: " + d["variable_observada"] + "\n"
    texto += "Paso temporal: " + d["paso_temporal"] + "\n"
    texto += "Número de retardos: " + str(d["retardos"]) + "\n\n"
    texto += "Hiperparámetros:\n"
    for k, v in d["hiperparametros"].items():
        texto += "  " + k + ": " + str(v) + "\n"
    texto += "\nCoeficientes:\n"
    for k, v in d["coeficientes"].items():
        texto += "  " + k + ": " + str(v) + "\n"
    texto += "  término independiente: " + str(d["termino_independiente"]) + "\n"
    return texto


if __name__ == "__main__":
    datos = pd.read_csv("data/Dataset_Prevision_Demanda.csv", parse_dates=["Hora"], index_col="Hora")
    datos = datos[["Real"]].rename(columns={"Real": "demanda"})
    corte = datos.index.max() - pd.DateOffset(months=1)
    train = datos[datos.index <= corte]
    test = datos[datos.index > corte]
    info = entrenar_regresion(train, retardos=12)
    print("Entrenamiento:", metricas_entrenamiento(info, train))
    print("Test:", calcular_metricas(info, train, test))
    print(descripcion_texto(info))
    fig = grafica_prediccion(info, train, test)
    plt.show()