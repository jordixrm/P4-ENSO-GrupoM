"""Interfaz gráfica de la aplicación.

Responsable: Xabi (tareas 1 a 4 de la historia #2).

Librería propuesta: Tkinter (viene incluida con Python). Si tras la
investigación (tarea 1) elegís otra, cambiadla aquí y en requirements.txt.

Flujo que tiene que permitir la ventana (historia #2):
  1. Cargar un CSV               -> datos.cargar_csv + datos.preprocesar
  2. Elegir columnas de entrada y salida -> datos.seleccionar_columnas
  3. Separar en train/test       -> datos.separar_train_test
  4. Crear el modelo             -> modelo.crear_modelo (mensaje de éxito o de error)
  5. Ver la métrica              -> modelo.evaluar_modelo
  6. Ver la gráfica              -> modelo.grafica_prediccion
  7. Ver la información          -> modelo.describir_modelo

Para mostrar una Figure de matplotlib dentro de Tkinter:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
"""

import tkinter as tk

TITULO = "Previsión de demanda eléctrica - Grupo M"


def iniciar_app() -> None:
    """Crea la ventana principal y arranca la aplicación."""
    ventana = tk.Tk()
    ventana.title(TITULO)
    ventana.geometry("900x600")

    # TODO (Xabi): sustituir este texto por la interfaz real
    # (tareas 2, 3 y 4 de la historia #2).
    tk.Label(ventana, text="Aplicación en construcción", font=("Arial", 16)).pack(expand=True)

    ventana.mainloop()
