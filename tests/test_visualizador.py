import pandas as pd
import pytest

from src.visualizador import cargar_demanda, agrupar


@pytest.fixture
def csv_bueno(tmp_path):
    fechas = pd.date_range("2025-01-01", periods=288 * 3, freq="5min")
    df = pd.DataFrame({
        "Hora": fechas.strftime("%Y-%m-%d %H:%M"),
        "Real": range(len(fechas)),
        "Prevista": 0,
        "Programada": 100,
    })
    ruta = tmp_path / "demanda.csv"
    df.to_csv(ruta, index=False)
    return ruta


def test_carga_columnas(csv_bueno):
    df = cargar_demanda(csv_bueno)
    assert list(df.columns) == ["Real", "Programada"]
    assert len(df) == 288 * 3
    assert df.index.name == "Hora"


def test_carga_tipos(csv_bueno):
    df = cargar_demanda(csv_bueno)
    assert pd.api.types.is_datetime64_any_dtype(df.index)
    assert pd.api.types.is_numeric_dtype(df["Real"])
    assert df.index.is_monotonic_increasing


def test_carga_con_punto_y_coma(tmp_path):
    ruta = tmp_path / "pyc.csv"
    ruta.write_text("Hora;Real;Programada\n2025-01-01 00:00;10;20\n2025-01-01 00:05;11;21\n", encoding="utf-8")
    df = cargar_demanda(ruta)
    assert df["Real"].tolist() == [10, 11]
    assert df["Programada"].tolist() == [20, 21]


def test_carga_falta_columna(tmp_path):
    ruta = tmp_path / "malo.csv"
    ruta.write_text("Hora,Real\n2025-01-01 00:00,10\n2025-01-01 00:05,11\n", encoding="utf-8")
    with pytest.raises(ValueError):
        cargar_demanda(ruta)


def test_carga_archivo_que_no_existe(tmp_path):
    with pytest.raises(ValueError):
        cargar_demanda(tmp_path / "no_existe.csv")


def test_agrupar_5_minutos_no_cambia(csv_bueno):
    df = cargar_demanda(csv_bueno)
    assert agrupar(df, "5 minutos").equals(df)


def test_agrupar_por_hora(csv_bueno):
    df = cargar_demanda(csv_bueno)
    h = agrupar(df, "Hora")
    assert len(h) == 24 * 3
    assert h["Real"].iloc[0] == pytest.approx(sum(range(12)) / 12)
    assert h["Programada"].iloc[0] == 100


def test_agrupar_por_dia(csv_bueno):
    df = cargar_demanda(csv_bueno)
    d = agrupar(df, "Día")
    assert len(d) == 3
    assert d["Real"].iloc[1] == pytest.approx(sum(range(288, 576)) / 288)


def test_agrupar_granularidad_no_valida(csv_bueno):
    df = cargar_demanda(csv_bueno)
    with pytest.raises(ValueError):
        agrupar(df, "Siglo")