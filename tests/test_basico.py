"""Pruebas mínimas: comprueban que las piezas principales de la aplicación funcionan juntas."""

import tkinter as tk
from pathlib import Path

import pandas as pd
import pytest

from src import modelo_regresion
from src.data.loader import CSVLoadError, load_csv

RAIZ = Path(__file__).resolve().parent.parent
DATASET = RAIZ / "data" / "Dataset_Prevision_Demanda.csv"


def test_cargar_el_dataset_del_proyecto():
    df = load_csv(DATASET)
    assert list(df.columns) == ["Hora", "Real", "Prevista", "Programada"]
    assert len(df) > 0


def test_cargar_un_archivo_que_no_existe_da_error():
    with pytest.raises(CSVLoadError):
        load_csv(RAIZ / "data" / "no_existe.csv")


def test_crear_un_modelo_y_predecir():
    df = load_csv(DATASET).head(2000)
    datos = pd.DataFrame({"demanda": df["Real"].to_numpy()}, index=pd.to_datetime(df["Hora"]))
    train, test = datos.iloc[:1700], datos.iloc[1700:]

    info = modelo_regresion.entrenar_regresion(train, retardos=12)
    pred, real = modelo_regresion.predecir_test(info, train, test)

    assert len(pred) == len(real) == len(test)
    # Un modelo que funciona predice el siguiente paso con un error pequeño
    assert modelo_regresion.calcular_metricas(info, train, test)["MAPE"] < 5


def test_la_ventana_principal_se_abre():
    from src.interfaz import Aplicacion

    ventana = tk.Tk()
    try:
        app = Aplicacion(ventana)
        ventana.update()
        assert ventana.title() == "Predicción de demanda eléctrica"
        # Sin modelo creado, los botones de información están desactivados
        assert all(boton["state"] == "disabled" for boton in app.botones_info)
    finally:
        ventana.destroy()
