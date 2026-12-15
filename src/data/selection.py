import pandas as pd


class SelectionError(Exception):
    pass


def select_columns(df: pd.DataFrame, target_col: str) -> pd.DataFrame:
    """Devolve DataFrame co índice temporal (entrada) e só a demanda real (saída)."""
    if not isinstance(df.index, pd.DatetimeIndex):
        raise SelectionError("Hai que preprocesar primeiro: falta o índice temporal.")
    if target_col not in df.columns:
        raise SelectionError(
            f"A columna '{target_col}' non existe. Dispoñibles: {list(df.columns)}")
    if not pd.api.types.is_numeric_dtype(df[target_col]):
        raise SelectionError(f"A columna '{target_col}' non é numérica.")
    return df[[target_col]].rename(columns={target_col: "demanda"})