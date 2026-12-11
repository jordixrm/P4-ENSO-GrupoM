import csv
from pathlib import Path
import pandas as pd


class CSVLoadError(Exception):
    """Erro ao cargar o ficheiro CSV."""


def detect_dialect(path: Path, sample_size: int = 8192) -> csv.Dialect:
    """Detecta separador e carácter de comiñas."""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        sample = f.read(sample_size)
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        raise CSVLoadError("Formato de arquivo inválido: non se puido detectar o separador.")


def load_csv(path: str | Path, chunksize: int | None = None) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise CSVLoadError(f"O arquivo non existe: {path}")
    if path.suffix.lower() != ".csv":
        raise CSVLoadError("Formato de arquivo inválido: debe ser .csv")
    if path.stat().st_size == 0:
        raise CSVLoadError("O arquivo está baleiro.")

    dialect = detect_dialect(path)
    try:
        if chunksize:  # ficheiros grandes: lectura por bloques
            chunks = pd.read_csv(path, sep=dialect.delimiter,
                                 quotechar=dialect.quotechar, chunksize=chunksize)
            df = pd.concat(chunks, ignore_index=True)
        else:
            df = pd.read_csv(path, sep=dialect.delimiter, quotechar=dialect.quotechar)
    except (pd.errors.ParserError, UnicodeDecodeError) as e:
        raise CSVLoadError(f"Arquivo corrupto: {e}")
    except pd.errors.EmptyDataError:
        raise CSVLoadError("O arquivo está baleiro.")

    if df.empty or df.shape[1] < 2:
        raise CSVLoadError("O arquivo non contén datos suficientes.")
    return df


def preview(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    return df.head(n)