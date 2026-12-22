"""Elementos comunes a todas las pruebas."""

import tkinter as tk

import pytest


@pytest.fixture(scope="session")
def raiz_tk():
    """Una sola raíz de Tkinter: en Windows, crear muchas seguidas falla de vez en cuando."""
    raiz = tk.Tk()
    raiz.withdraw()
    yield raiz
    raiz.destroy()


@pytest.fixture
def ventana(raiz_tk):
    """Una ventana nueva y vacía para cada prueba."""
    nueva = tk.Toplevel(raiz_tk)
    yield nueva
    nueva.destroy()
