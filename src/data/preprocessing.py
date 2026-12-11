import pandas as pd


class PreprocessingError(Exception):
    pass


def parse_datetime_index(df: pd.DataFrame, date_col: str) -> pd.DataFrame:
    if date_col not in df.columns:
        raise PreprocessingError(f"A columna '{date_col}' non existe.")
    out = df.copy()
    out[date_col] = pd.to_datetime(out[date_col], errors="coerce")
    n_bad = out[date_col].isna().sum()
    if n_bad:
        raise PreprocessingError(f"{n_bad} datas non se puideron converter.")
    return out.set_index(date_col).sort_index()


def convert_numeric(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    out = df.copy()
    for c in cols:
        out[c] = pd.to_numeric(out[c], errors="coerce")  # o inválido pasa a NaN
    return out


def count_missing(df: pd.DataFrame) -> int:
    return int(df.isna().any(axis=1).sum())


def drop_missing(df: pd.DataFrame) -> pd.DataFrame:
    return df.dropna()


def fill_missing(df: pd.DataFrame, method: str, window: int = 6,
                 constant: float | None = None) -> pd.DataFrame:
    """method: 'mean' | 'median' (ventá móbil) | 'constant'."""
    out = df.copy()
    if method == "constant":
        if constant is None:
            raise PreprocessingError("Falta o valor constante.")
        return out.fillna(constant)
    if method not in ("mean", "median"):
        raise PreprocessingError(f"Método descoñecido: {method}")
    roll = out.rolling(window, min_periods=1, center=True)
    stat = roll.mean() if method == "mean" else roll.median()
    out = out.fillna(stat)
    if out.isna().any().any():
        raise PreprocessingError("Quedan valores sen rellenar; aumenta o tamaño da ventá.")
    return out


def check_consistency(df: pd.DataFrame) -> list[str]:
    """Devolve avisos: índice duplicado, saltos temporais, valores negativos."""
    issues = []
    if df.index.duplicated().any():
        issues.append(f"{int(df.index.duplicated().sum())} marcas temporais duplicadas.")
    step = df.index.to_series().diff().median()
    gaps = (df.index.to_series().diff() > step * 1.5).sum()
    if gaps:
        issues.append(f"{int(gaps)} saltos temporais irregulares.")
    if (df.select_dtypes("number") < 0).any().any():
        issues.append("Hai valores negativos nunha columna numérica.")
    return issues