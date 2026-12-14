# Investigación de librerías gráficas de Python

## Librerías analizadas

| Librería | Ventajas | Desventajas |
|---|---|---|
| *Tkinter* | Viene incluida con Python, no hay que instalar nada. Es sencilla y tiene mucha documentación y ejemplos. Se integra con matplotlib mediante FigureCanvasTkAgg. Funciona en Windows, Linux y macOS. | Aspecto visual algo anticuado. Menos widgets avanzados que otras opciones. |
| *PyQt / PySide* | Interfaces con aspecto profesional y muchos widgets (tablas, pestañas, gráficos). Tiene Qt Designer para diseñar ventanas arrastrando elementos. | Hay que instalarla aparte y ocupa bastante. Curva de aprendizaje mayor. PyQt tiene licencia GPL (PySide es LGPL). |
| *Kivy* | Pensada para interfaces táctiles y móviles. Multiplataforma. | Su estilo no es el típico de una aplicación de escritorio. Menos ejemplos para aplicaciones de análisis de datos. |
| *CustomTkinter* | Se basa en Tkinter pero con un aspecto moderno (modo claro y oscuro). | Es una librería de terceros que hay que instalar y tiene menos documentación que Tkinter. |

## Librería elegida: Tkinter

Elegimos *Tkinter* porque:

- No requiere instalación, así que cualquier miembro del equipo y el cliente pueden ejecutar la aplicación sin problemas.
- Es la más sencilla de aprender en el tiempo que dura el sprint.
- Permite mostrar las gráficas de matplotlib dentro de la ventana.
- Incluye filedialog para elegir archivos CSV y messagebox para mostrar mensajes de éxito y error, que es lo que piden las historias de usuario.

## Referencias

- Documentación oficial de Tkinter: https://docs.python.org/3/library/tkinter.html
- Integración de matplotlib en Tkinter: https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html
- PySide6: https://doc.qt.io/qtforpython-6/
- Kivy: https://kivy.org/doc/stable/