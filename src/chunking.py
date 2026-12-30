from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)


def chunk_records(records):
    chunks = []
    for record in records:
        for piece in splitter.split_text(record["text"]):
            chunks.append({**record, "text": piece})
    return chunks