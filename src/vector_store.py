import hashlib
from functools import lru_cache

import chromadb
from sentence_transformers import SentenceTransformer

from src.chunking import chunk_records

BATCH = 500


@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


@lru_cache(maxsize=1)
def get_collection():
    client = chromadb.PersistentClient(path="data/chroma")
    return client.get_or_create_collection(
        "documents", metadata={"hnsw:space": "cosine"}
    )


def embed(texts):
    return get_model().encode(texts, normalize_embeddings=True).tolist()


def index_document(name, data, records):
    """Store a file's chunks and return how many it has."""
    collection = get_collection()
    doc_id = hashlib.sha256(name.encode() + data).hexdigest()

    existing = collection.get(where={"doc_id": doc_id})["ids"]
    chunks = chunk_records(records)
    if len(existing) == len(chunks):
        return len(chunks)  # already stored

    collection.delete(where={"source": name})  # remove old version
    for start in range(0, len(chunks), BATCH):
        batch = chunks[start:start + BATCH]
        texts = [c["text"] for c in batch]
        collection.upsert(
            ids=[f"{doc_id}-{start + i}" for i in range(len(batch))],
            documents=texts,
            embeddings=embed(texts),
            metadatas=[{"source": c["source"], "location": c["location"],
                        "doc_id": doc_id} for c in batch],
        )
    return len(chunks)