"""Punto de entrada de la aplicación de previsión de demanda eléctrica.

Ejecutar desde la raíz del repositorio con:
    python main.py            -> abre la interfaz gráfica
    python main.py --consola  -> usa los menús de consola
"""

import sys


def lanzar_interfaz():
    import tkinter as tk
    import matplotlib
    from src.interfaz import Aplicacion

    # Las gráficas se muestran dentro de nuestras ventanas. Sin esto, matplotlib abre otras
    # ocultas y el programa no termina al cerrar la principal.
    matplotlib.use("Agg")

    ventana = tk.Tk()
    Aplicacion(ventana)
    ventana.mainloop()


def lanzar_consola():
    from src.ui.console_menu import run_pipeline
    from src.ui.console_modelo import run_model_menu

    split = run_pipeline()
    run_model_menu(split)


if __name__ == "__main__":
    if "--consola" in sys.argv:
        lanzar_consola()
    else:
        lanzar_interfaz()
