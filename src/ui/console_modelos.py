import pandas as pd
from src.modelo_regresion import entrenar_regresion, calcular_metricas, descripcion_texto
from src.persistencia import guardar_modelo, cargar_modelo


def mostrar_metricas(metricas):
    print("Métricas (test):")
    for k, v in metricas.items():
        print("  " + k + ": " + str(round(v, 4)))


def crear_modelo_consola(train, test):
    texto = input("Número de retardos (Enter = 12): ").strip()
    retardos = 12
    if texto != "":
        try:
            retardos = int(texto)
        except ValueError:
            print("ERROR: el número de retardos tiene que ser un entero")
            return None
    try:
        info = entrenar_regresion(train, retardos=retardos, columna=train.columns[0])
        metricas = calcular_metricas(info, train, test)
    except ValueError as e:
        print("ERROR: " + str(e))
        return None
    print("Modelo creado correctamente.")
    mostrar_metricas(metricas)
    return {"nombre": "Regresión lineal", "info": info, "metricas": metricas}


def guardar_modelo_consola(actual):
    if actual is None:
        print("ERROR: primero tienes que crear o cargar un modelo")
        return
    ruta = input("Ruta donde guardar el modelo (por ejemplo modelos/regresion): ").strip()
    if ruta == "":
        print("ERROR: la ruta no puede estar vacía")
        return
    nombre = input("Nombre del modelo (Enter = " + actual["nombre"] + "): ").strip()
    if nombre == "":
        nombre = actual["nombre"]
    try:
        ruta_final = guardar_modelo(actual["info"], ruta, nombre, actual["metricas"])
    except Exception as e:
        print("ERROR: no se ha podido guardar el modelo: " + str(e))
        return
    actual["nombre"] = nombre
    print("Modelo guardado correctamente en " + ruta_final)


def cargar_modelo_consola():
    while True:
        ruta = input("Ruta del modelo a cargar (Enter para volver): ").strip()
        if ruta == "":
            return None
        try:
            datos = cargar_modelo(ruta)
            break
        except (FileNotFoundError, ValueError) as e:
            print("ERROR: " + str(e))
            print("Prueba con otro archivo.")
    print("Modelo cargado correctamente: " + datos["nombre"])
    print()
    print(descripcion_texto(datos["info"]))
    mostrar_metricas(datos["metricas"])
    return datos


def obtener_train_test(resultado):
    if isinstance(resultado, dict):
        train = resultado.get("train", resultado.get("entrenamiento"))
        test = resultado.get("test")
        if isinstance(train, pd.DataFrame) and isinstance(test, pd.DataFrame):
            return train, test
    if isinstance(resultado, (tuple, list)):
        tablas = [x for x in resultado if isinstance(x, pd.DataFrame)]
        if len(tablas) >= 2:
            return tablas[0], tablas[1]
    if hasattr(resultado, "train") and hasattr(resultado, "test"):
        return resultado.train, resultado.test
    return None, None


def menu_modelos(resultado=None):
    train, test = obtener_train_test(resultado)
    actual = None
    while True:
        print()
        print("--- Menú de modelos ---")
        print("1) Crear modelo")
        print("2) Guardar modelo")
        print("3) Cargar modelo")
        print("0) Salir")
        op = input("Opción: ").strip()
        if op == "1":
            if train is None:
                print("ERROR: no hay datos separados en entrenamiento y test")
            else:
                nuevo = crear_modelo_consola(train, test)
                if nuevo is not None:
                    actual = nuevo
        elif op == "2":
            guardar_modelo_consola(actual)
        elif op == "3":
            cargado = cargar_modelo_consola()
            if cargado is not None:
                actual = cargado
        elif op == "0":
            break
        else:
            print("Opción no válida.")