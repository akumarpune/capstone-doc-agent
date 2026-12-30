import io

import pandas as pd
from pypdf import PdfReader

ROWS_PER_BLOCK = 10


def decode_text(data):
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")  # common on Windows


def table_to_records(df, source, label):
    records = []
    for start in range(0, len(df), ROWS_PER_BLOCK):
        block = df.iloc[start:start + ROWS_PER_BLOCK]
        lines = [
            ", ".join(f"{col}: {val}" for col, val in row.items())
            for _, row in block.iterrows()
        ]
        records.append({
            "text": "\n".join(lines),
            "source": source,
            "location": f"{label}rows {start + 2}-{start + len(block) + 1}",
        })
    return records


def load_document(name, data):
    """Return a list of {text, source, location} records."""
    ext = name.lower().rsplit(".", 1)[-1]
    records = []

    if ext == "pdf":
        reader = PdfReader(io.BytesIO(data))
        for number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                records.append({"text": text, "source": name,
                                "location": f"page {number}"})
    elif ext == "txt":
        text = decode_text(data).strip()
        if text:
            records.append({"text": text, "source": name,
                            "location": "full file"})
    elif ext == "csv":
        df = pd.read_csv(io.StringIO(decode_text(data)),
                         dtype=str, keep_default_na=False)
        records = table_to_records(df, name, "")
    elif ext == "xlsx":
        sheets = pd.read_excel(io.BytesIO(data), sheet_name=None,
                               dtype=str, keep_default_na=False)
        for sheet, df in sheets.items():
            records += table_to_records(df, name, f"sheet {sheet}, ")
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    if not records:
        raise ValueError("No readable text found (a scanned PDF needs OCR).")
    return records