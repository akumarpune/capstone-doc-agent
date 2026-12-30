from typing import Literal

import pandas as pd
from pydantic import BaseModel

from src.llm import get_llm


class TableRequest(BaseModel):
    needed: bool
    table: str
    operation: Literal["sum", "mean", "min", "max", "count"]
    column: str
    filter_column: str
    filter_value: str


def calculate(df, req):
    if req.filter_column:
        values = df[req.filter_column].str.strip().str.lower()
        df = df[values == req.filter_value.strip().lower()]
    if req.operation == "count":
        return len(df), len(df)
    cleaned = df[req.column].str.replace(r"[$,]", "", regex=True)
    numbers = pd.to_numeric(cleaned, errors="coerce").dropna()
    if numbers.empty:
        raise ValueError("no numeric values found")
    return numbers.agg(req.operation), len(numbers)


def calculator(state):
    tables = state.get("tables", {})
    if not tables:
        return {"trace": ["Calculator: no tables"]}

    schema = "\n".join(f"{n}: {list(df.columns)}" for n, df in tables.items())
    req = get_llm().with_structured_output(TableRequest).invoke(
        "Decide if the question needs a sum, mean, min, max or count over a "
        "table. Use exact table and column names. Use empty strings for no "
        f"filter.\nTables:\n{schema}\nQuestion: {state['question']}"
    )
    if not req.needed:
        return {"trace": ["Calculator: not needed"]}

    try:
        value, rows = calculate(tables[req.table], req)
    except (KeyError, ValueError) as e:
        return {"trace": [f"Calculator: failed ({e})"]}

    where = (f" where {req.filter_column} = {req.filter_value}"
             if req.filter_column else "")
    text = (f"Computed over the whole table: {req.operation} of "
            f"{req.column}{where} = {value} ({rows} rows used)")
    hit = {"source": req.table, "location": "calculation", "text": text}
    others = [h for h in state["hits"] if h != hit]
    return {"hits": [hit] + others, "trace": [f"Calculator: {text}"]}