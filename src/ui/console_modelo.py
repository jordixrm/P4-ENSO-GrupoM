"""Menú de consola para crear, evaluar y describir los modelos predictivos.

Se usa después de la separación en entrenamiento y test (console_split).
"""

import matplotlib.pyplot as plt

from src import modelo_regresion, modelo_holtwinters
from src.data.splitter import SplitResult
from src.ui.console_split import ask_int

MODELOS = {
    "1": ("Regresión lineal con retardos", modelo_regresion, modelo_regresion.entrenar_regresion),
    "2": ("Holt-Winters", modelo_holtwinters, modelo_holtwinters.entrenar_holtwinters),
}


def ask_choice(prompt: str, options: set[str]) -> str:
    while True:
        v = input(prompt).strip()
        if v in options:
            return v
        print("Opción no válida.")


def imprimir_metricas(titulo: str, m: dict) -> None:
    print(f"  {titulo:<14} MAE = {m['MAE']:.2f} MW   MAPE = {m['MAPE']:.2f} %   RMSE = {m['RMSE']:.2f} MW")


def crear_y_evaluar(clave: str, split: SplitResult) -> dict | None:
    """Entrena un modelo, muestra sus métricas y su descripción."""
    nombre, modulo, entrenar = MODELOS[clave]
    opciones = {}
    if modulo is modelo_regresion:
        opciones["retardos"] = ask_int("Número de retardos de la regresión", 12, 1)
    print(f"\nEntrenando el modelo «{nombre}» con el conjunto de entrenamiento...")
    try:
        info = entrenar(split.train, **opciones)
        m_train = modulo.metricas_entrenamiento(info, split.train)
        m_test = modulo.calcular_metricas(info, split.train, split.test)
    except (ValueError, KeyError) as e:
        print(f"ERROR: no se pudo crear el modelo «{nombre}»: {e}")
        return None

    print(f"Modelo «{nombre}» creado correctamente.\n")
    print("Métricas:")
    imprimir_metricas("Entrenamiento:", m_train)
    imprimir_metricas("Test:", m_test)
    print("\n" + modulo.descripcion_texto(info))
    return {"nombre": nombre, "modulo": modulo, "info": info,
            "entrenamiento": m_train, "test": m_test}


def run_model_menu(split: SplitResult | None) -> list[dict]:
    """Pide qué modelos crear, los entrena con train y los evalúa con test."""
    if split is None:
        return []

    print("\n--- Creación de modelos predictivos ---")
    print("1) Regresión lineal con retardos   2) Holt-Winters   3) Los dos")
    op = ask_choice("Opción: ", {"1", "2", "3"})
    claves = ["1", "2"] if op == "3" else [op]

    resultados = [r for r in (crear_y_evaluar(c, split) for c in claves) if r]
    if not resultados:
        return []

    if len(resultados) > 1:
        mejor = min(resultados, key=lambda r: r["test"]["MAPE"])
        print(f"Modelo con menor error en test (MAPE): {mejor['nombre']} "
              f"({mejor['test']['MAPE']:.2f} %)")

    if input("\n¿Mostrar las gráficas de predicción? (s/n): ").strip().lower() == "s":
        for r in resultados:
            r["modulo"].grafica_prediccion(r["info"], split.train, split.test)
        plt.show()
    return resultados
