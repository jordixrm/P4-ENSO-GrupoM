from src.data.loader import load_csv, preview, CSVLoadError
from src.data import preprocessing as pp
from src.data.selection import select_columns, SelectionError
from src.ui.console_split import run_split_menu
from src.ui.console_modelos import menu_modelos


def ask_choice(prompt, options):
    while True:
        v = input(prompt).strip()
        if v in options:
            return v
        print("Opción non válida.")


def run_pipeline():
    # 22: cargar
    try:
        df = load_csv(input("Ruta do CSV: ").strip())
    except CSVLoadError as e:
        print(f"ERROR: {e}")
        return
    print(preview(df))

    # 23: preprocesar
    print("Columnas:", list(df.columns))
    date_col = input("Columna de data: ").strip()
    target = input("Columna de demanda real: ").strip()
    try:
        df = pp.parse_datetime_index(df, date_col)
        df = pp.convert_numeric(df, [target])
    except pp.PreprocessingError as e:
        print(f"ERROR: {e}")
        return

    # 24: seleccionar (antes de tratar vacíos, só interesa a demanda)
    try:
        df = select_columns(df, target)
    except SelectionError as e:
        print(f"ERROR: {e}")
        return

    n = pp.count_missing(df)
    print(f"Filas con valores inexistentes: {n}")
    if n:
        while True:
            print("1) Eliminar filas  2) Media  3) Mediana  4) Constante")
            op = ask_choice("Opción: ", {"1", "2", "3", "4"})
            if input("Aplicar cambios? (s/n): ").lower() != "s":
                continue
            try:
                if op == "1":
                    df = pp.drop_missing(df)
                elif op == "2":
                    df = pp.fill_missing(df, "mean")
                elif op == "3":
                    df = pp.fill_missing(df, "median")
                else:
                    df = pp.fill_missing(df, "constant",
                                         constant=float(input("Valor: ")))
                break
            except (pp.PreprocessingError, ValueError) as e:
                print(f"ERROR: {e}. Podes probar outra opción.")
    for issue in pp.check_consistency(df):
        print("AVISO:", issue)
    print("Preprocesado completado con éxito.")

    # 25: separar
    return run_split_menu(df, preprocessed=True)

if __name__ == "__main__":
    resultado = run_pipeline()
    menu_modelos(resultado)