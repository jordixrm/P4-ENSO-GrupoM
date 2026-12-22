"""Pruebas del menú de consola: se simulan las respuestas que escribiría el usuario."""

import numpy as np
import pandas as pd
import pytest

from src.data.splitter import SplitResult
from src.ui.console_modelos import menu_modelos
from src.ui.console_split import run_split_menu


@pytest.fixture(scope="module")
def split():
    """Tres semanas de demanda horaria inventada para entrenar y una para test."""
    horas = pd.date_range("2025-01-01", periods=24 * 28, freq="h")
    ruido = np.random.default_rng(0).normal(0, 100, len(horas))
    demanda = 25000 + 3000 * np.sin(2 * np.pi * horas.hour / 24) + ruido
    df = pd.DataFrame({"demanda": demanda}, index=horas)
    return SplitResult(df.iloc[:24 * 21], df.iloc[24 * 21:])


@pytest.fixture
def usar_menu(monkeypatch, capsys):
    """Abre el menú, responde lo indicado y devuelve todo lo que sale por pantalla."""
    def ejecutar(respuestas, split=None):
        pendientes = iter(respuestas)
        monkeypatch.setattr("builtins.input", lambda mensaje="": next(pendientes))
        menu_modelos(split)
        assert list(pendientes) == [], "el menú no ha pedido todas las respuestas"
        return capsys.readouterr().out
    return ejecutar


@pytest.mark.parametrize("crear, metodo, hiperparametro", [
    (["2", "1", "6", "n"], "Regresión lineal", "Número de retardos: 6"),
    (["2", "2", "n"], "Holt-Winters", "alpha (nivel)"),
], ids=["regresion", "holtwinters"])
def test_crear_guardar_y_cargar(usar_menu, split, tmp_path, crear, metodo, hiperparametro):
    ruta = str(tmp_path / "carpeta_nueva" / "modelo")
    salida = usar_menu(crear + ["3", ruta, "Mi modelo", "0"], split)
    assert "Modelo guardado correctamente" in salida

    # Se carga en otra sesión, sin haber cargado ningún CSV
    salida = usar_menu(["4", ruta + ".joblib", "0"])
    assert "Modelo cargado correctamente: Mi modelo" in salida
    assert metodo in salida
    assert "Variable observada: demanda" in salida
    assert "Paso temporal" in salida
    assert hiperparametro in salida
    assert "Entrenamiento:" in salida and "Test:" in salida and "MAPE" in salida


def test_un_archivo_malo_avisa_y_deja_probar_otro(usar_menu, tmp_path):
    malo = tmp_path / "malo.joblib"
    malo.write_text("esto no es un modelo")
    salida = usar_menu(["4", str(malo), str(tmp_path / "no_existe.joblib"), "", "0"])
    assert "corrupto" in salida
    assert "No existe el archivo" in salida
    assert salida.count("Prueba con otro archivo.") == 2


def test_no_se_puede_crear_ni_guardar_sin_datos_ni_modelo(usar_menu):
    salida = usar_menu(["2", "3", "9", "0"])
    assert "primero tienes que cargar los datos" in salida
    assert "primero tienes que crear o cargar un modelo" in salida
    assert "Opción no válida" in salida


@pytest.mark.parametrize("respuestas", [
    ["999999999", "d", "0"],           # test: más días de los que existen en el calendario
    ["5000", "a", "0"],                # test: antes del año 1
    ["99999999999999999999", "m", "0"],
    ["1", "d", "999999999", "d"],      # entrenamiento
    ["1", "d", "5000", "a"],
])
def test_una_ventana_enorme_avisa_y_no_cierra_el_programa(monkeypatch, capsys, split, respuestas):
    pendientes = iter(respuestas)
    monkeypatch.setattr("builtins.input", lambda mensaje="": next(pendientes))
    assert run_split_menu(split.train, preprocessed=True) is None
    assert "No hay datos suficientes" in capsys.readouterr().out
