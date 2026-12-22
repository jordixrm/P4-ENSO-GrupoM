import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

from src import modelo_regresion, modelo_holtwinters
from src.data.preprocessing import count_missing, drop_missing, fill_missing, PreprocessingError
from src.persistencia import guardar_modelo
from src.ui.ventana_demanda import VentanaDemanda

MODELOS = {
    "Regresión lineal con retardos": modelo_regresion,
    "Holt-Winters": modelo_holtwinters,
}
TRATAMIENTOS_VACIOS = {
    "Eliminar filas": None,
    "Media (ventana de 6)": "mean",
    "Mediana (ventana de 6)": "median",
}


class Aplicacion:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Predicción de demanda eléctrica")
        self.ventana.geometry("750x730")
        self.datos = None
        self.info = None
        self.modulo = None
        self.nombre_modelo = None
        self.train = None
        self.test = None

        tk.Label(ventana, text="Predicción de demanda eléctrica", font=("Arial", 16, "bold")).pack(pady=10)

        marco_csv = tk.Frame(ventana)
        marco_csv.pack(pady=5)
        tk.Button(marco_csv, text="Cargar CSV", width=15, command=self.cargar_csv).pack(side="left", padx=5)
        self.etiqueta_archivo = tk.Label(marco_csv, text="Ningún archivo cargado")
        self.etiqueta_archivo.pack(side="left", padx=5)

        self.vista_previa = tk.Text(ventana, height=8, width=85)
        self.vista_previa.pack(pady=5)

        marco_columnas = tk.Frame(ventana)
        marco_columnas.pack(pady=5)
        tk.Label(marco_columnas, text="Columna de fecha:").grid(row=0, column=0, padx=5, pady=3, sticky="e")
        self.combo_fecha = ttk.Combobox(marco_columnas, state="readonly", width=20)
        self.combo_fecha.grid(row=0, column=1, padx=5, pady=3)
        tk.Label(marco_columnas, text="Columna a predecir:").grid(row=1, column=0, padx=5, pady=3, sticky="e")
        self.combo_objetivo = ttk.Combobox(marco_columnas, state="readonly", width=20)
        self.combo_objetivo.grid(row=1, column=1, padx=5, pady=3)
        tk.Label(marco_columnas, text="Días de test:").grid(row=2, column=0, padx=5, pady=3, sticky="e")
        self.entrada_dias = tk.Entry(marco_columnas, width=23)
        self.entrada_dias.insert(0, "30")
        self.entrada_dias.grid(row=2, column=1, padx=5, pady=3)
        tk.Label(marco_columnas, text="Número de retardos:").grid(row=3, column=0, padx=5, pady=3, sticky="e")
        self.entrada_retardos = tk.Entry(marco_columnas, width=23)
        self.entrada_retardos.insert(0, "12")
        self.entrada_retardos.grid(row=3, column=1, padx=5, pady=3)
        tk.Label(marco_columnas, text="Valores vacíos:").grid(row=4, column=0, padx=5, pady=3, sticky="e")
        self.combo_vacios = ttk.Combobox(marco_columnas, state="readonly", width=20,
                                         values=list(TRATAMIENTOS_VACIOS))
        self.combo_vacios.set("Eliminar filas")
        self.combo_vacios.grid(row=4, column=1, padx=5, pady=3)
        tk.Label(marco_columnas, text="Modelo:").grid(row=5, column=0, padx=5, pady=3, sticky="e")
        self.combo_modelo = ttk.Combobox(marco_columnas, state="readonly", width=28,
                                         values=list(MODELOS))
        self.combo_modelo.set("Regresión lineal con retardos")
        self.combo_modelo.grid(row=5, column=1, padx=5, pady=3)

        tk.Button(ventana, text="Crear modelo", width=20, command=self.crear_modelo).pack(pady=10)

        self.estado = tk.Label(ventana, text="", fg="green")
        self.estado.pack(pady=5)

        # Ventanas de información del modelo (se activan al crear el modelo)
        marco_info = tk.Frame(ventana)
        marco_info.pack(pady=5)
        self.botones_info = [
            tk.Button(marco_info, text="Ver descripción", width=16, command=self.ver_descripcion),
            tk.Button(marco_info, text="Ver métricas", width=16, command=self.ver_metricas),
            tk.Button(marco_info, text="Ver gráfica", width=16, command=self.ver_grafica),
        ]
        marco_acciones = tk.Frame(ventana)
        marco_acciones.pack(pady=5)
        self.botones_info.append(
            tk.Button(marco_acciones, text="Guardar modelo", width=16, command=self.guardar))
        for boton in self.botones_info:
            boton.pack(side="left", padx=5)
            boton.config(state="disabled")
        tk.Button(marco_acciones, text="Visualizar demanda", width=16,
                  command=self.abrir_demanda).pack(side="left", padx=5)

    def cargar_csv(self):
        ruta = filedialog.askopenfilename(title="Elegir archivo CSV", filetypes=[("Archivos CSV", "*.csv")])
        if ruta == "":
            return
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                muestra = f.readline() + f.readline()
            separador = csv.Sniffer().sniff(muestra, delimiters=",;\t|").delimiter
            datos = pd.read_csv(ruta, sep=separador)
        except Exception:
            messagebox.showerror("Error", "Formato de archivo inválido o archivo corrupto")
            return
        if datos.empty or len(datos.columns) < 2:
            messagebox.showerror("Error", "El archivo no tiene datos suficientes")
            return
        self.datos = datos
        self.etiqueta_archivo.config(text=ruta.split("/")[-1] + " (" + str(len(datos)) + " filas)")
        self.vista_previa.delete("1.0", tk.END)
        self.vista_previa.insert(tk.END, datos.head().to_string())
        columnas = list(datos.columns)
        self.combo_fecha["values"] = columnas
        self.combo_objetivo["values"] = columnas
        self.combo_fecha.set(columnas[0])
        self.combo_objetivo.set(columnas[1])
        self.estado.config(text="Archivo cargado correctamente", fg="green")
        messagebox.showinfo("Éxito", "Archivo cargado correctamente")

    def crear_modelo(self):
        if self.datos is None:
            messagebox.showerror("Error", "Primero tienes que cargar un archivo CSV")
            return
        fecha = self.combo_fecha.get()
        objetivo = self.combo_objetivo.get()
        if fecha == objetivo:
            messagebox.showerror("Error", "La columna de fecha y la columna a predecir no pueden ser la misma")
            return
        try:
            dias = int(self.entrada_dias.get())
            retardos = int(self.entrada_retardos.get())
        except ValueError:
            messagebox.showerror("Error", "Los días de test y los retardos tienen que ser números enteros")
            return
        if dias <= 0 or retardos <= 0:
            messagebox.showerror("Error", "Los días de test y los retardos tienen que ser mayores que 0")
            return

        df = pd.DataFrame()
        df["Hora"] = pd.to_datetime(self.datos[fecha], errors="coerce")
        df["demanda"] = pd.to_numeric(self.datos[objetivo], errors="coerce")
        df = df.dropna(subset=["Hora"]).sort_values("Hora").set_index("Hora")
        if df["demanda"].notna().sum() == 0:
            messagebox.showerror("Error", "Las columnas elegidas no tienen fechas o números válidos")
            return

        # Tratamiento de valores vacíos (funciones de preprocesado de Breogan)
        vacios = count_missing(df)
        metodo = TRATAMIENTOS_VACIOS[self.combo_vacios.get()]
        try:
            df = drop_missing(df) if metodo is None else fill_missing(df, metodo)
        except PreprocessingError as e:
            messagebox.showerror("Error", "No se han podido tratar los valores vacíos: " + str(e))
            return

        sin_datos = "No hay suficientes datos para separar " + str(dias) + " días de test"
        # Se comprueba antes de restar: con un número de días enorme, pandas no puede calcular la fecha
        if dias > (df.index.max() - df.index.min()).days:
            messagebox.showerror("Error", sin_datos)
            return
        corte = df.index.max() - pd.Timedelta(days=dias)
        train = df[df.index <= corte]
        test = df[df.index > corte]
        if len(train) <= retardos or len(test) == 0:
            messagebox.showerror("Error", sin_datos)
            return

        nombre = self.combo_modelo.get()
        modulo = MODELOS[nombre]
        self.estado.config(text="Entrenando el modelo...", fg="black")
        self.ventana.update_idletasks()
        try:
            if modulo is modelo_regresion:
                info = modulo.entrenar_regresion(train, retardos)
            else:
                info = modulo.entrenar_holtwinters(train)
            metricas = modulo.calcular_metricas(info, train, test)
            metricas_train = modulo.metricas_entrenamiento(info, train)
        except Exception as e:
            self.estado.config(text="Error al crear el modelo", fg="red")
            messagebox.showerror("Error", "No se ha podido crear el modelo: " + str(e))
            return
        self.info, self.modulo, self.nombre_modelo = info, modulo, nombre
        self.train = train
        self.test = test
        self.metricas = {"Entrenamiento": metricas_train, "Test": metricas}
        for boton in self.botones_info:
            boton.config(state="normal")
        texto = "Modelo creado. MAE: " + str(round(metricas["MAE"], 2)) + " MW, MAPE: " + str(round(metricas["MAPE"], 2)) + " %"
        self.estado.config(text=texto, fg="green")
        messagebox.showinfo("Éxito", "Modelo «" + nombre + "» creado correctamente\n\n"
                            "Valores vacíos tratados: " + str(vacios) + "\n"
                            "Entrenamiento: " + str(len(train)) + " filas\nTest: " + str(len(test)) + " filas")

    def guardar(self):
        """Guarda el modelo creado en un archivo .joblib que se puede cargar después."""
        ruta = filedialog.asksaveasfilename(title="Guardar modelo", defaultextension=".joblib",
                                            filetypes=[("Modelos", "*.joblib")])
        if ruta == "":
            return
        try:
            ruta = guardar_modelo(self.info, ruta, self.nombre_modelo, self.metricas)
        except Exception as e:
            messagebox.showerror("Error", "No se ha podido guardar el modelo: " + str(e))
            return
        messagebox.showinfo("Éxito", "Modelo guardado en " + ruta)

    def abrir_demanda(self):
        """Abre el visualizador de demanda con el modelo creado, si lo hay."""
        modelo = None
        if self.info is not None:
            modelo = {"nombre": self.nombre_modelo, "metricas": self.metricas, "info": self.info}
        return VentanaDemanda(tk.Toplevel(self.ventana), modelo)

    def ventana_texto(self, titulo, texto):
        nueva = tk.Toplevel(self.ventana)
        nueva.title(titulo)
        caja = tk.Text(nueva, width=70, height=25)
        caja.insert(tk.END, texto)
        caja.config(state="disabled")
        caja.pack(padx=10, pady=10, fill="both", expand=True)
        tk.Button(nueva, text="Cerrar", command=nueva.destroy).pack(pady=5)
        return nueva

    def ver_descripcion(self):
        """Descripción del modelo: paso temporal, variable observada, método e hiperparámetros."""
        return self.ventana_texto("Descripción del modelo", self.modulo.descripcion_texto(self.info))

    def ver_metricas(self):
        texto = "Modelo: " + self.nombre_modelo + "\n\n"
        for conjunto, m in self.metricas.items():
            texto += conjunto + ":\n"
            texto += "  MAE  = " + str(round(m["MAE"], 2)) + " MW\n"
            texto += "  MAPE = " + str(round(m["MAPE"], 2)) + " %\n"
            texto += "  RMSE = " + str(round(m["RMSE"], 2)) + " MW\n\n"
        texto += "El error de test mide cómo predice el modelo datos que no ha visto al entrenar."
        return self.ventana_texto("Métricas del modelo", texto)

    def ver_grafica(self):
        """Curva predicha (línea) frente a los valores reales (puntos) del conjunto de test."""
        figura = self.modulo.grafica_prediccion(self.info, self.train, self.test)
        nueva = tk.Toplevel(self.ventana)
        nueva.title("Gráfica de predicción - " + self.nombre_modelo)
        lienzo = FigureCanvasTkAgg(figura, master=nueva)
        lienzo.draw()
        NavigationToolbar2Tk(lienzo, nueva)
        lienzo.get_tk_widget().pack(fill="both", expand=True)
        return nueva


if __name__ == "__main__":
    ventana = tk.Tk()
    app = Aplicacion(ventana)
    ventana.mainloop()
