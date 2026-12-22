import csv
import pandas as pd

GRANULARIDADES = {
    "5 minutos": None,
    "Hora": "h",
    "Día": "D",
    "Semana": "W",
    "Mes": "MS",
}


def cargar_demanda(ruta, columna_fecha="Hora", columnas=("Real", "Programada")):
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            muestra = f.readline() + f.readline()
        separador = csv.Sniffer().sniff(muestra, delimiters=",;\t|").delimiter
        datos = pd.read_csv(ruta, sep=separador)
    except FileNotFoundError:
        raise ValueError("No existe el archivo " + str(ruta))
    except Exception:
        raise ValueError("Formato de archivo inválido o archivo corrupto")
    necesarias = [columna_fecha] + list(columnas)
    for c in necesarias:
        if c not in datos.columns:
            raise ValueError("El archivo no tiene la columna '" + c + "'")
    df = pd.DataFrame()
    df[columna_fecha] = pd.to_datetime(datos[columna_fecha], errors="coerce")
    for c in columnas:
        df[c] = pd.to_numeric(datos[c], errors="coerce")
    df = df.dropna(subset=[columna_fecha]).sort_values(columna_fecha).set_index(columna_fecha)
    if len(df) == 0:
        raise ValueError("El archivo no tiene fechas válidas")
    return df


def agrupar(df, granularidad):
    if granularidad not in GRANULARIDADES:
        raise ValueError("Granularidad no válida: " + str(granularidad))
    regla = GRANULARIDADES[granularidad]
    if regla is None:
        return df
    return df.resample(regla).mean().dropna(how="all")