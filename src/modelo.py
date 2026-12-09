"""Creación, evaluación y descripción del modelo predictivo.

Responsable: Sergio (tareas 9 a 12 de la historia #2).

Modelo propuesto: regresión lineal sobre el paso temporal (anexo 04):
    demanda = a * paso + b

Respetad los nombres y lo que devuelve cada función: la interfaz (gui.py)
cuenta con ello.
"""

import pandas as pd
from matplotlib.figure import Figure


def crear_modelo(X_train: pd.DataFrame, y_train: pd.Series):
    """Tarea 9: crea y entrena el modelo SOLO con los datos de entrenamiento.

    Usad sklearn.linear_model.LinearRegression. Devuelve el modelo entrenado.
    Si los datos no sirven (vacíos, distinto número de filas...), lanza un
    ValueError con un mensaje claro.
    """
    # TODO (Sergio)
    raise NotImplementedError("crear_modelo: pendiente de implementar")


def evaluar_modelo(modelo, X_test: pd.DataFrame, y_test: pd.Series) -> dict:
    """Tarea 10: calcula la métrica general del modelo con el conjunto de TEST.

    Devuelve un diccionario, por ejemplo:
        {"MAE": 412.5, "MAPE (%)": 1.6}
    """
    # TODO (Sergio): sklearn.metrics tiene mean_absolute_error y
    # mean_absolute_percentage_error
    raise NotImplementedError("evaluar_modelo: pendiente de implementar")


def describir_modelo(modelo, entrada: list[str], salida: str) -> dict:
    """Tarea 12: información del modelo para las ventanas de la interfaz.

    Devuelve un diccionario con estas tres claves:
        "descripcion":      texto con el paso temporal usado y la variable observada
        "metodo":           texto con las características del método predictivo
        "hiperparametros":  diccionario, ej. {"a (pendiente)": 0.01, "b (ordenada)": 28000}
    """
    # TODO (Sergio): en LinearRegression, a = modelo.coef_ y b = modelo.intercept_
    raise NotImplementedError("describir_modelo: pendiente de implementar")


def grafica_prediccion(modelo, X: pd.DataFrame, y: pd.Series) -> Figure:
    """Tarea 11: gráfica de la demanda predicha frente a la observada.

    Debe dibujar:
      - la curva de demanda predicha por el modelo según el paso temporal,
      - los puntos con los valores observados en cada paso temporal.

    Devuelve una matplotlib.figure.Figure (NO uses plt.show(): la interfaz
    se encarga de mostrarla dentro de la ventana).
    """
    # TODO (Sergio)
    raise NotImplementedError("grafica_prediccion: pendiente de implementar")
