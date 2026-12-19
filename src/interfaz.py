import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
from modelo_regresion import entrenar_regresion, calcular_metricas


class Aplicacion:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Predicción de demanda eléctrica")
        self.ventana.geometry("750x550")
        self.datos = None
        self.info = None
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

        tk.Button(ventana, text="Crear modelo", width=20, command=self.crear_modelo).pack(pady=10)

        self.estado = tk.Label(ventana, text="", fg="green")
        self.estado.pack(pady=5)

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
        df["Real"] = pd.to_numeric(self.datos[objetivo], errors="coerce")
        df = df.dropna().sort_values("Hora").set_index("Hora")
        if len(df) == 0:
            messagebox.showerror("Error", "Las columnas elegidas no tienen fechas o números válidos")
            return

        corte = df.index.max() - pd.Timedelta(days=dias)
        train = df[df.index <= corte]
        test = df[df.index > corte]
        if len(train) <= retardos or len(test) == 0:
            messagebox.showerror("Error", "No hay suficientes datos para separar " + str(dias) + " días de test")
            return

        try:
            self.info = entrenar_regresion(train, retardos)
            metricas = calcular_metricas(self.info, train, test)
        except Exception as e:
            messagebox.showerror("Error", "No se ha podido crear el modelo: " + str(e))
            return
        self.train = train
        self.test = test
        texto = "Modelo creado. MAE: " + str(round(metricas["MAE"], 2)) + " MW, MAPE: " + str(round(metricas["MAPE"], 2)) + " %"
        self.estado.config(text=texto, fg="green")
        messagebox.showinfo("Éxito", "Modelo creado correctamente\n\nEntrenamiento: " + str(len(train)) + " filas\nTest: " + str(len(test)) + " filas")


if __name__ == "__main__":
    ventana = tk.Tk()
    app = Aplicacion(ventana)
    ventana.mainloop()