import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from src.visualizador import cargar_demanda, agrupar, GRANULARIDADES
from src.persistencia import cargar_modelo

GRAFICAS = [
    ("Real", ["Real"], ["blue"]),
    ("Programada", ["Programada"], ["green"]),
    ("Prevista", ["Prevista"], ["red"]),
    ("Las tres", ["Real", "Programada", "Prevista"], ["blue", "green", "red"]),
]


class VentanaDemanda:
    def __init__(self, ventana, modelo=None):
        """modelo: el creado en la ventana principal, si lo hay (con nombre, métricas e info)."""
        self.ventana = ventana
        self.ventana.title("Visualizador de demanda")
        self.ventana.geometry("1000x700")
        self.datos = None
        self.modelo = modelo
        self.pestanas = {}

        tk.Label(ventana, text="Visualizador de demanda", font=("Arial", 16, "bold")).pack(pady=8)

        marco = tk.Frame(ventana)
        marco.pack(pady=5)
        tk.Button(marco, text="Cargar CSV", width=15, command=self.cargar_csv).grid(row=0, column=0, padx=5, pady=3)
        self.etiqueta_csv = tk.Label(marco, text="Ningún archivo cargado", width=45, anchor="w")
        self.etiqueta_csv.grid(row=0, column=1, padx=5)
        tk.Button(marco, text="Elegir modelo", width=15, command=self.elegir_modelo).grid(row=1, column=0, padx=5, pady=3)
        self.etiqueta_modelo = tk.Label(marco, text="Ningún modelo cargado" if modelo is None else modelo["nombre"], width=45, anchor="w")
        self.etiqueta_modelo.grid(row=1, column=1, padx=5)

        self.cuaderno = ttk.Notebook(ventana)
        self.cuaderno.pack(fill="both", expand=True, padx=10, pady=10)
        for nombre, columnas, colores in GRAFICAS:
            self.crear_pestana(nombre, columnas, colores)

    def crear_pestana(self, nombre, columnas, colores):
        marco = tk.Frame(self.cuaderno)
        self.cuaderno.add(marco, text=nombre)
        arriba = tk.Frame(marco)
        arriba.pack(pady=5)
        tk.Label(arriba, text="Granularidad:").pack(side="left", padx=5)
        combo = ttk.Combobox(arriba, values=list(GRANULARIDADES.keys()), state="readonly", width=12)
        combo.set("Hora")
        combo.pack(side="left", padx=5)
        combo.bind("<<ComboboxSelected>>", lambda e: self.dibujar(nombre))
        # Con plt.subplots quedarían ventanas ocultas abiertas y el programa no terminaría al cerrar
        fig = Figure(figsize=(9, 4.5))
        ax = fig.add_subplot()
        lienzo = FigureCanvasTkAgg(fig, master=marco)
        lienzo.get_tk_widget().pack(fill="both", expand=True)
        self.pestanas[nombre] = {"combo": combo, "fig": fig, "ax": ax, "lienzo": lienzo, "columnas": columnas, "colores": colores}
        self.mensaje(nombre, "Carga un archivo CSV para ver la gráfica")

    def mensaje(self, nombre, texto):
        p = self.pestanas[nombre]
        p["ax"].clear()
        p["ax"].text(0.5, 0.5, texto, ha="center", va="center", transform=p["ax"].transAxes)
        p["ax"].set_axis_off()
        p["lienzo"].draw()

    def cargar_csv(self):
        ruta = filedialog.askopenfilename(title="Elegir archivo CSV", filetypes=[("Archivos CSV", "*.csv")])
        if ruta == "":
            return
        try:
            self.datos = cargar_demanda(ruta)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        self.etiqueta_csv.config(text=ruta.split("/")[-1] + " (" + str(len(self.datos)) + " filas)")
        self.calcular_prevista()
        self.dibujar_todas()
        messagebox.showinfo("Éxito", "Archivo cargado correctamente")

    def elegir_modelo(self):
        ruta = filedialog.askopenfilename(title="Elegir modelo", filetypes=[("Modelos", "*.joblib")])
        if ruta == "":
            return
        try:
            self.modelo = cargar_modelo(ruta)
        except (FileNotFoundError, ValueError) as e:
            messagebox.showerror("Error", str(e))
            return
        self.etiqueta_modelo.config(text=self.modelo["nombre"])
        self.calcular_prevista()
        self.dibujar_todas()
        messagebox.showinfo("Éxito", "Modelo cargado: " + self.modelo["nombre"])

    def calcular_prevista(self):
        if self.datos is None:
            return
        # Se borra la curva anterior para no dejar la de otro modelo si este falla
        self.datos = self.datos.drop(columns=["Prevista"], errors="ignore")
        if self.modelo is None:
            return
        try:
            from src.prediccion import predecir_ventana
            self.datos["Prevista"] = predecir_ventana(self.modelo["info"], self.datos["Real"])
        except Exception as e:
            messagebox.showerror("Error", "No se ha podido calcular la demanda prevista: " + str(e))

    def dibujar_todas(self):
        for nombre in self.pestanas:
            self.dibujar(nombre)

    def dibujar(self, nombre):
        p = self.pestanas[nombre]
        if self.datos is None:
            self.mensaje(nombre, "Carga un archivo CSV para ver la gráfica")
            return
        columnas = [c for c in p["columnas"] if c in self.datos.columns]
        if len(columnas) == 0:
            self.mensaje(nombre, "Elige un modelo para ver la demanda prevista")
            return
        datos = agrupar(self.datos[columnas], p["combo"].get())
        ax = p["ax"]
        ax.clear()
        ax.set_axis_on()
        for c in columnas:
            ax.plot(datos.index, datos[c], label="Demanda " + c.lower(), color=p["colores"][p["columnas"].index(c)], linewidth=1,
                    # Discontinua si va con las otras, para que no tape la demanda real
                    linestyle="--" if c == "Prevista" and len(columnas) > 1 else "-")
        ax.set_xlabel("Fecha")
        ax.set_ylabel("Demanda (MW)")
        ax.set_title("Demanda " + nombre.lower() + " - " + p["combo"].get())
        ax.legend()
        p["fig"].autofmt_xdate()
        p["lienzo"].draw()


if __name__ == "__main__":
    ventana = tk.Tk()
    app = VentanaDemanda(ventana)
    ventana.mainloop()
