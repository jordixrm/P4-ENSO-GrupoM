"""Pruebas de las ventanas: se simulan los clics y los cuadros de diálogo del usuario."""

import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
import pandas as pd
import pytest

from src.interfaz import Aplicacion
from src.persistencia import cargar_modelo


@pytest.fixture
def ventana():
    raiz = tk.Tk()
    yield raiz
    raiz.destroy()


@pytest.fixture
def avisos(monkeypatch):
    """Guarda los avisos que saldrían por pantalla en lugar de mostrarlos."""
    lista = []
    monkeypatch.setattr(messagebox, "showinfo", lambda titulo, texto: lista.append((titulo, texto)))
    monkeypatch.setattr(messagebox, "showerror", lambda titulo, texto: lista.append((titulo, texto)))
    return lista


@pytest.fixture
def csv_demanda(tmp_path):
    """Cuatro semanas de demanda horaria inventada."""
    horas = pd.date_range("2025-01-01", periods=24 * 28, freq="h")
    real = 25000 + 3000 * np.sin(2 * np.pi * horas.hour / 24)
    ruta = tmp_path / "demanda.csv"
    pd.DataFrame({"Hora": horas, "Real": real, "Programada": real + 100}).to_csv(ruta, index=False)
    return str(ruta)


def elegir(monkeypatch, funcion, ruta):
    monkeypatch.setattr(filedialog, funcion, lambda **opciones: ruta)


def test_crear_y_guardar_un_modelo(ventana, avisos, csv_demanda, tmp_path, monkeypatch):
    app = Aplicacion(ventana)
    elegir(monkeypatch, "askopenfilename", csv_demanda)
    app.cargar_csv()
    app.entrada_dias.delete(0, tk.END)
    app.entrada_dias.insert(0, "7")
    app.crear_modelo()
    assert all(boton["state"] == "normal" for boton in app.botones_info)

    ruta = str(tmp_path / "modelo.joblib")
    elegir(monkeypatch, "asksaveasfilename", ruta)
    app.guardar()
    guardado = cargar_modelo(ruta)
    assert guardado["nombre"] == "Regresión lineal con retardos"
    assert set(guardado["metricas"]) == {"Entrenamiento", "Test"}
    assert [titulo for titulo, _ in avisos] == ["Éxito"] * 3

    # El visualizador se abre con el modelo recién creado ya elegido
    assert app.abrir_demanda().etiqueta_modelo["text"] == "Regresión lineal con retardos"


def test_visualizador_sin_modelo(ventana, avisos, csv_demanda, monkeypatch):
    demanda = Aplicacion(ventana).abrir_demanda()
    assert list(demanda.pestanas) == ["Real", "Programada", "Prevista", "Las tres"]

    elegir(monkeypatch, "askopenfilename", csv_demanda)
    demanda.cargar_csv()
    lineas = {nombre: len(p["ax"].lines) for nombre, p in demanda.pestanas.items()}
    assert lineas == {"Real": 1, "Programada": 1, "Prevista": 0, "Las tres": 2}

    # Cada gráfica tiene su propia granularidad
    demanda.pestanas["Real"]["combo"].set("Día")
    demanda.dibujar("Real")
    assert len(demanda.pestanas["Real"]["ax"].lines[0].get_xdata()) == 28
    assert len(demanda.pestanas["Programada"]["ax"].lines[0].get_xdata()) == 24 * 28


def test_visualizador_con_archivos_malos(ventana, avisos, tmp_path, monkeypatch):
    malo = tmp_path / "malo.csv"
    malo.write_text("a,b\n1,2\n")
    demanda = Aplicacion(ventana).abrir_demanda()
    elegir(monkeypatch, "askopenfilename", str(malo))
    demanda.cargar_csv()
    demanda.elegir_modelo()
    assert [titulo for titulo, _ in avisos] == ["Error", "Error"]
    assert demanda.datos is None and demanda.modelo is None


@pytest.mark.parametrize("dias", ["10000", "999999999"])
def test_demasiados_dias_de_test_da_un_aviso(ventana, avisos, csv_demanda, monkeypatch, dias):
    app = Aplicacion(ventana)
    elegir(monkeypatch, "askopenfilename", csv_demanda)
    app.cargar_csv()
    app.entrada_dias.delete(0, tk.END)
    app.entrada_dias.insert(0, dias)
    app.crear_modelo()
    assert avisos[-1] == ("Error", "No hay suficientes datos para separar " + dias + " días de test")
    assert app.info is None


def test_la_prevista_no_tapa_la_real_en_la_grafica_conjunta(ventana, avisos, csv_demanda, monkeypatch):
    demanda = Aplicacion(ventana).abrir_demanda()
    elegir(monkeypatch, "askopenfilename", csv_demanda)
    demanda.cargar_csv()
    demanda.datos["Prevista"] = demanda.datos["Real"]
    demanda.dibujar_todas()
    estilos = [linea.get_linestyle() for linea in demanda.pestanas["Las tres"]["ax"].lines]
    assert estilos == ["-", "-", "--"]
    assert demanda.pestanas["Prevista"]["ax"].lines[0].get_linestyle() == "-"
