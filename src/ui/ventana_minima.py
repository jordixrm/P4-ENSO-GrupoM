import tkinter as tk
from tkinter import messagebox


def mostrar_mensaje():
    texto = cuadro.get()
    if texto == "":
        messagebox.showwarning("Aviso", "Escribe algo en el cuadro de texto")
    else:
        messagebox.showinfo("Mensaje", "Has escrito: " + texto)


ventana = tk.Tk()
ventana.title("Predicción de demanda eléctrica")
ventana.geometry("400x200")

titulo = tk.Label(ventana, text="Predicción de demanda eléctrica", font=("Arial", 14, "bold"))
titulo.pack(pady=10)

cuadro = tk.Entry(ventana, width=40)
cuadro.pack(pady=10)

boton = tk.Button(ventana, text="Mostrar mensaje", command=mostrar_mensaje)
boton.pack(pady=10)

ventana.mainloop()