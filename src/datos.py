"""Carga, preprocesado y separación de los datos de demanda.

Responsable: Breogan (tareas 5 a 8 de la historia #2).

Los CSV de demanda tienen estas columnas:
    Hora        fecha y hora, una fila cada 5 minutos (ej. "2025-01-01 00:00")
    Real        demanda real medida (MW)
    Prevista    demanda prevista por REE (MW)
    Programada  demanda programada (MW)

Respetad los nombres y lo que devuelve cada función: la interfaz (gui.py)
y el modelo (modelo.py) cuentan con ello.
"""

import pandas as pd


def cargar_csv(ruta: str) -> pd.DataFrame:
    """Tarea 5: lee el CSV de la ruta indicada y lo devuelve como DataFrame.

    Si el archivo no existe o no se puede leer, lanza un ValueError con un
    mensaje claro (la interfaz lo enseñará al usuario).
    """
    # TODO (Breogan): leer el CSV con pd.read_csv
    raise NotImplementedError("cargar_csv: pendiente de implementar")


def preprocesar(df: pd.DataFrame) -> pd.DataFrame:
    """Tarea 6: limpia los datos y añade el paso temporal.

    Debe:
      - convertir la columna "Hora" a fecha (pd.to_datetime) y ordenar por ella,
      - quitar las filas con valores vacíos o no numéricos,
      - añadir una columna "paso" con el paso temporal: 0, 1, 2, ... n-1.

    Si los datos son inconsistentes (faltan columnas, no queda ninguna fila...),
    lanza un ValueError con un mensaje claro.
    """
    # TODO (Breogan)
    raise NotImplementedError("preprocesar: pendiente de implementar")


def seleccionar_columnas(df: pd.DataFrame, entrada: list[str], salida: str):
    """Tarea 7: separa las columnas de entrada (X) y la de salida (y).

    Ejemplo de uso: seleccionar_columnas(df, ["paso"], "Real")

    Devuelve una tupla (X, y): X es un DataFrame y y una Series.
    """
    # TODO (Breogan)
    raise NotImplementedError("seleccionar_columnas: pendiente de implementar")


def separar_train_test(X: pd.DataFrame, y: pd.Series, proporcion_test: float = 0.2):
    """Tarea 8: separa los datos en entrenamiento y test SIN barajar.

    En series temporales el test tiene que ser el final de la serie: las
    primeras filas son entrenamiento y el último `proporcion_test` es test.

    Devuelve una tupla (X_train, X_test, y_train, y_test).
    """
    # TODO (Breogan)
    raise NotImplementedError("separar_train_test: pendiente de implementar")
