"""Pruebas de datos (#40): carga del CSV, valores vacíos y separación train/test."""

import pandas as pd
import pytest

from src.data import preprocessing as pp
from src.data.loader import CSVLoadError, load_csv
from src.data.selection import SelectionError, select_columns
from src.data.splitter import InsufficientDataError, split_temporal


def crear_csv(carpeta, contenido, nombre="datos.csv"):
    ruta = carpeta / nombre
    ruta.write_text(contenido, encoding="utf-8")
    return ruta


def serie(valores):
    """DataFrame con un dato por día a partir del 1 de enero de 2025."""
    indice = pd.date_range("2025-01-01", periods=len(valores), freq="D")
    return pd.DataFrame({"demanda": valores}, index=indice)


# --- Carga del CSV ---

@pytest.mark.parametrize("sep", [",", ";", "\t"])
def test_carga_con_distintos_separadores(tmp_path, sep):
    filas = [["Hora", "Real"], ["2025-01-01 00:00", "100"], ["2025-01-01 00:05", "110"]]
    ruta = crear_csv(tmp_path, "\n".join(sep.join(f) for f in filas) + "\n")

    df = load_csv(ruta)

    assert list(df.columns) == ["Hora", "Real"]
    assert df["Real"].tolist() == [100, 110]


@pytest.mark.parametrize("nombre, contenido", [
    ("vacio.csv", ""),
    ("solo_cabecera.csv", "Hora,Real\n"),
    ("una_columna.csv", "Real\n1\n2\n"),
    ("extension.txt", "Hora,Real\n2025-01-01,1\n"),
    ("filas_rotas.csv", "Hora,Real\n2025-01-01,1\n2025-01-02,2,3,4\n"),
])
def test_un_archivo_malo_da_error(tmp_path, nombre, contenido):
    ruta = crear_csv(tmp_path, contenido, nombre)

    with pytest.raises(CSVLoadError):
        load_csv(ruta)


def test_un_archivo_que_no_existe_da_error(tmp_path):
    with pytest.raises(CSVLoadError):
        load_csv(tmp_path / "no_existe.csv")


# --- Fechas, columnas y valores vacíos ---

def test_una_columna_de_fecha_que_no_existe_da_error():
    with pytest.raises(pp.PreprocessingError):
        pp.parse_datetime_index(pd.DataFrame({"Real": [1]}), "Hora")


def test_elegir_la_columna_de_demanda():
    df = serie([1, 2]).rename(columns={"demanda": "Real"})

    assert list(select_columns(df, "Real").columns) == ["demanda"]


def test_una_columna_que_no_existe_da_error():
    with pytest.raises(SelectionError):
        select_columns(serie([1, 2]), "Inventada")

def test_las_fechas_quedan_ordenadas():
    df = pd.DataFrame({"Hora": ["2025-01-02", "2025-01-01"], "Real": [2, 1]})

    assert pp.parse_datetime_index(df, "Hora")["Real"].tolist() == [1, 2]


def test_una_fecha_mala_da_error():
    df = pd.DataFrame({"Hora": ["2025-01-01", "no es fecha"], "Real": [1, 2]})

    with pytest.raises(pp.PreprocessingError):
        pp.parse_datetime_index(df, "Hora")


def test_el_texto_en_una_columna_numerica_cuenta_como_vacio():
    df = pp.convert_numeric(pd.DataFrame({"Real": ["1", "abc", None]}), ["Real"])

    assert pp.count_missing(df) == 2


def test_eliminar_filas_vacias():
    assert pp.drop_missing(serie([1, None, 3]))["demanda"].tolist() == [1, 3]


@pytest.mark.parametrize("metodo, constante, esperado", [
    ("mean", None, 4),
    ("median", None, 2),
    ("constant", 7, 7),
])
def test_rellenar_vacios(metodo, constante, esperado):
    df = serie([1, 2, None, 9])

    relleno = pp.fill_missing(df, metodo, constant=constante)

    assert relleno["demanda"].iloc[2] == esperado
    assert pp.count_missing(relleno) == 0


@pytest.mark.parametrize("valores, metodo", [
    ([1, None], "constant"),        # falta la constante
    ([1, None], "inventado"),       # método que no existe
    ([None, None], "mean"),         # no hay con qué rellenar
])
def test_rellenar_mal_da_error(valores, metodo):
    df = serie(pd.array(valores, dtype="float64"))

    with pytest.raises(pp.PreprocessingError):
        pp.fill_missing(df, metodo)


# --- Separación train/test ---

def test_separacion_train_test():
    df = serie(range(10))

    resultado = split_temporal(df, pd.DateOffset(days=5), pd.DateOffset(days=2))

    assert resultado.sizes == (5, 2)
    assert resultado.train.index.max() < resultado.test.index.min()
    assert resultado.train["demanda"].tolist() == [3, 4, 5, 6, 7]
    assert resultado.test["demanda"].tolist() == [8, 9]


@pytest.mark.parametrize("df, error", [
    (serie(range(5)), InsufficientDataError),                # pocos datos
    (serie(range(0)), InsufficientDataError),                # sin datos
    (pd.DataFrame({"demanda": [1, 2]}), ValueError),         # sin fechas
])
def test_separacion_imposible_da_error(df, error):
    with pytest.raises(error):
        split_temporal(df, pd.DateOffset(days=30), pd.DateOffset(days=2))
