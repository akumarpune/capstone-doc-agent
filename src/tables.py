import io

import pandas as pd

from src.loaders import decode_text


def load_tables(name, data):
    """Return {table name: DataFrame} for CSV and Excel files."""
    ext = name.lower().rsplit(".", 1)[-1]
    options = {"dtype": str, "keep_default_na": False}
    if ext == "csv":
        tables = {name: pd.read_csv(io.StringIO(decode_text(data)), **options)}
    elif ext == "xlsx":
        sheets = pd.read_excel(io.BytesIO(data), sheet_name=None, **options)
        tables = {f"{name}:{sheet}": df for sheet, df in sheets.items()}
    else:
        return {}
    for df in tables.values():
        df.columns = df.columns.astype(str)
    return tables