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


def entrenar_regresion(train, retardos=12):
    if len(train) <= retardos:
        raise ValueError("No hay suficientes datos de entrenamiento para " + str(retardos) + " retardos")
    X, y = crear_caracteristicas(train["Real"], retardos)
    modelo = LinearRegression()
    modelo.fit(X, y)
    return {"modelo": modelo, "retardos": retardos, "columnas": list(X.columns)}