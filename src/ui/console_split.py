"""Menú de consola para separar el dataset en entrenamiento y test.

Lo llama console_menu.run_pipeline() al terminar el preprocesado.
La separación en sí la hace src.data.splitter.split_temporal.
"""

import pandas as pd

from src.data.splitter import split_temporal, SplitResult, InsufficientDataError

UNIDADES = {
    "d": ("días", "days"),
    "s": ("semanas", "weeks"),
    "m": ("meses", "months"),
    "a": ("años", "years"),
}
SINGULAR = {"días": "día", "semanas": "semana", "meses": "mes", "años": "año"}


def ask_int(prompt: str, default: int, minimum: int) -> int:
    """Pide un número entero; con Enter se usa el valor por defecto."""
    while True:
        v = input(f"{prompt} [{default}]: ").strip()
        if v == "":
            return default
        if v.isdigit() and int(v) >= minimum:
            return int(v)
        print(f"Valor no válido: escribe un número entero mayor o igual que {minimum}.")


def ask_unit(default: str = "m") -> str:
    """Pide la unidad de tiempo de la ventana."""
    opciones = ", ".join(f"{k}={nombre}" for k, (nombre, _) in UNIDADES.items())
    while True:
        v = input(f"Unidad ({opciones}) [{default}]: ").strip().lower() or default
        if v in UNIDADES:
            return v
        print("Unidad no válida.")


def ask_window(nombre: str, cantidad_defecto: int, permite_todo: bool):
    """Pide el tamaño de una ventana temporal.

    Devuelve (DateOffset, texto) o (None, texto) si el usuario elige usar
    todos los datos disponibles (solo cuando permite_todo es True).
    """
    print(f"\nVentana de {nombre}:")
    minimo = 0 if permite_todo else 1
    prompt = "Cantidad (0 = todos los datos anteriores al test)" if permite_todo else "Cantidad"
    cantidad = ask_int(prompt, cantidad_defecto, minimo)
    if cantidad == 0:
        return None, "todos los datos anteriores al test"
    unidad = ask_unit()
    nombre_unidad, clave = UNIDADES[unidad]
    if cantidad == 1:
        nombre_unidad = SINGULAR[nombre_unidad]
    return pd.DateOffset(**{clave: cantidad}), f"{cantidad} {nombre_unidad}"


def run_split_menu(df: pd.DataFrame, preprocessed: bool = False) -> SplitResult | None:
    """Pide al usuario las ventanas de entrenamiento y test y separa el dataset.

    Devuelve el SplitResult, o None si la separación no se puede hacer.
    """
    if not preprocessed:
        print("ERROR: primero hay que completar el preprocesado de los datos.")
        return None
    if not isinstance(df.index, pd.DatetimeIndex) or df.empty:
        print("ERROR: el dataset debe tener datos y un índice temporal.")
        return None

    print("\n--- Separación en entrenamiento y test ---")
    print(f"Datos disponibles: {len(df)} filas, "
          f"desde {df.index.min()} hasta {df.index.max()}.")

    test_window, test_txt = ask_window("TEST (últimos datos)", 1, permite_todo=False)
    train_window, train_txt = ask_window("ENTRENAMIENTO (datos anteriores al test)", 0,
                                         permite_todo=True)

    error_txt = (f"No hay datos suficientes para {train_txt} de entrenamiento "
                 f"y {test_txt} de test. Proceso cancelado.")

    try:
        test_start = df.index.max() - test_window
    except (OverflowError, ValueError):  # ventana tan grande que la fecha no existe
        test_start = df.index.min()
    if test_start <= df.index.min():
        print("ERROR: la ventana de test ocupa todos los datos y no queda nada para entrenar.")
        print(error_txt)
        return None

    if train_window is None:
        # Todo lo anterior al test: desde el primer dato (incluido).
        step = df.index.to_series().diff().median()
        span = test_start - df.index.min() + step
        train_window = pd.DateOffset(seconds=span.total_seconds())

    try:
        result = split_temporal(df, train_window, test_window)
    except (InsufficientDataError, ValueError, OverflowError) as e:
        print(f"ERROR: {e}")
        print(error_txt)
        return None

    n_train, n_test = result.sizes
    print("\nSeparación realizada correctamente.")
    print(f"  Entrenamiento ({train_txt}): {n_train} filas, "
          f"de {result.train.index.min()} a {result.train.index.max()}")
    print(f"  Test ({test_txt}): {n_test} filas, "
          f"de {result.test.index.min()} a {result.test.index.max()}")
    return result
