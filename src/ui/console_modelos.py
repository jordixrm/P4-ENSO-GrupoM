"""Menú principal de la consola: cargar datos y crear, guardar y cargar modelos."""

import os

from src.modelos import modulo_del_modelo
from src.persistencia import cargar_modelo, guardar_modelo
from src.ui.console_menu import run_pipeline
from src.ui.console_modelo import imprimir_metricas, run_model_menu


def mostrar_modelo(datos):
    """Muestra la descripción, los hiperparámetros y las métricas de un modelo cargado."""
    texto = modulo_del_modelo(datos["info"]).descripcion_texto(datos["info"])
    print("\n" + texto)
    print("Métricas:")
    for conjunto, m in datos["metricas"].items():
        imprimir_metricas(conjunto + ":", m)


def crear_modelo_consola(split):
    """Crea los modelos que elija el usuario. Si crea varios, devuelve el de menor error."""
    resultados = run_model_menu(split)
    if not resultados:
        return None
    mejor = min(resultados, key=lambda r: r["test"]["MAPE"])
    return {
        "nombre": mejor["nombre"],
        "info": mejor["info"],
        "metricas": {"Entrenamiento": mejor["entrenamiento"], "Test": mejor["test"]},
    }


def guardar_modelo_consola(actual):
    if actual is None:
        print("ERROR: primero tienes que crear o cargar un modelo")
        return
    print("Se va a guardar el modelo «" + actual["nombre"] + "»")
    ruta = input("Ruta donde guardar el modelo (por ejemplo modelos/regresion): ").strip().strip('"')
    if ruta == "":
        print("ERROR: la ruta no puede estar vacía")
        return
    nombre = input("Nombre del modelo (Enter = " + actual["nombre"] + "): ").strip()
    if nombre == "":
        nombre = actual["nombre"]
    try:
        carpeta = os.path.dirname(ruta)
        if carpeta != "":
            os.makedirs(carpeta, exist_ok=True)
        ruta_final = guardar_modelo(actual["info"], ruta, nombre, actual["metricas"])
    except Exception as e:
        print("ERROR: no se ha podido guardar el modelo: " + str(e))
        return
    actual["nombre"] = nombre
    print("Modelo guardado correctamente en " + ruta_final)


def cargar_modelo_consola():
    while True:
        ruta = input("Ruta del modelo a cargar (Enter para volver): ").strip().strip('"')
        if ruta == "":
            return None
        try:
            datos = cargar_modelo(ruta)
            mostrar_modelo(datos)
        except FileNotFoundError as e:
            print("ERROR: " + str(e))
        except Exception as e:  # cualquier otro archivo que no sea un modelo válido
            print("ERROR: no se ha podido cargar el modelo: " + str(e))
        else:
            print("\nModelo cargado correctamente: " + datos["nombre"])
            return datos
        print("Prueba con otro archivo.")


def menu_modelos(split=None):
    actual = None
    while True:
        print()
        print("--- Menú principal ---")
        print("Datos: " + ("cargados" if split is not None else "sin cargar")
              + "   Modelo: " + (actual["nombre"] if actual is not None else "ninguno"))
        print("1) Cargar datos (CSV)")
        print("2) Crear modelo")
        print("3) Guardar modelo")
        print("4) Cargar modelo")
        print("0) Salir")
        op = input("Opción: ").strip()
        if op == "1":
            nuevo = run_pipeline()
            if nuevo is not None:
                split = nuevo
        elif op == "2":
            if split is None:
                print("ERROR: primero tienes que cargar los datos (opción 1)")
            else:
                nuevo = crear_modelo_consola(split)
                if nuevo is not None:
                    actual = nuevo
        elif op == "3":
            guardar_modelo_consola(actual)
        elif op == "4":
            cargado = cargar_modelo_consola()
            if cargado is not None:
                actual = cargado
        elif op == "0":
            break
        else:
            print("Opción no válida.")
