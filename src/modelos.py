"""Modelos predictivos disponibles en la aplicación."""

from src import modelo_holtwinters, modelo_regresion


def modulo_del_modelo(info):
    """Devuelve el módulo (regresión o Holt-Winters) que sabe usar un modelo ya entrenado.

    Sirve para trabajar igual con un modelo recién creado y con uno cargado de un archivo.
    """
    if "retardos" in info:
        return modelo_regresion
    if "periodo_estacional" in info:
        return modelo_holtwinters
    raise ValueError("Tipo de modelo desconocido")
