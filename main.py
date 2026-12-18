"""Punto de entrada de la aplicación de previsión de demanda eléctrica.

Ejecutar desde la raíz del repositorio con:
    python main.py

De momento abre el menú de consola (carga, preprocesado y separación de
datos). Cuando esté la interfaz gráfica, este archivo la lanzará en su lugar.
"""

from src.ui.console_menu import run_pipeline


if __name__ == "__main__":
    run_pipeline()
