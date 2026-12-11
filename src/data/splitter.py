from dataclasses import dataclass
import pandas as pd


class InsufficientDataError(ValueError):
    """Non hai datos abondo para as ventás pedidas."""


@dataclass(frozen=True)
class SplitResult:
    train: pd.DataFrame
    test: pd.DataFrame

    @property
    def sizes(self) -> tuple[int, int]:
        return len(self.train), len(self.test)


def split_temporal(df: pd.DataFrame,
                   train_window: pd.DateOffset,
                   test_window: pd.DateOffset) -> SplitResult:
    """Test = última ventá; train = ventá inmediatamente anterior."""
    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError("O dataset debe ter un índice temporal (DatetimeIndex).")
    if df.empty:
        raise InsufficientDataError("O dataset está baleiro.")

    df = df.sort_index()
    step = df.index.to_series().diff().median()   # paso temporal (ex. 10 min)

    test_start = df.index.max() - test_window     # test: (test_start, fin]
    train_start = test_start - train_window       # train: (train_start, test_start]

    if df.index.min() > train_start + step:
        raise InsufficientDataError(
            f"Datos insuficientes: hai datos desde {df.index.min()} pero "
            f"necesítanse desde {train_start + step}.")

    train = df[(df.index > train_start) & (df.index <= test_start)]
    test = df[df.index > test_start]

    assert train.index.max() < test.index.min()   # disxuntos e ordenados
    return SplitResult(train, test)