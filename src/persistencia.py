import os
import joblib


def guardar_modelo(info, ruta, nombre, metricas):
    if not ruta.endswith(".joblib"):
        ruta = ruta + ".joblib"
    datos = {"nombre": nombre, "metricas": metricas, "info": info}
    joblib.dump(datos, ruta)
    return ruta


def cargar_modelo(ruta):
    if not os.path.exists(ruta):
        raise FileNotFoundError("No existe el archivo " + ruta)
    try:
        datos = joblib.load(ruta)
    except Exception:
        raise ValueError("El archivo " + ruta + " está corrupto o no es un modelo guardado por la aplicación")
    if not isinstance(datos, dict):
        raise ValueError("El archivo " + ruta + " no tiene el formato de un modelo de la aplicación")
    for clave in ["nombre", "metricas", "info"]:
        if clave not in datos:
            raise ValueError("Al archivo " + ruta + " le falta el campo '" + clave + "'")
    if not isinstance(datos["info"], dict):
        raise ValueError("El archivo " + ruta + " no tiene el formato de un modelo de la aplicación")
    # Campos comunes a todos los modelos (los retardos, por ejemplo, solo los tiene la regresión)
    for clave in ["modelo", "columna", "paso_temporal"]:
        if clave not in datos["info"]:
            raise ValueError("Al modelo guardado en " + ruta + " le falta el campo '" + clave + "'")
    return datos