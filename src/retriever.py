import os

from src.vector_store import embed, get_collection


def retrieve(question, sources, k=4):
    """Return the closest chunks from the given files, dropping weak matches."""
    result = get_collection().query(
        query_embeddings=embed([question]),
        n_results=k,
        where={"source": {"$in": sources}},
    )
    hits = [                                   # changed: was "return ["
        {"text": text, "source": meta["source"],
         "location": meta["location"], "distance": distance}
        for text, meta, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        )
    ]
    limit = float(os.getenv("MAX_DISTANCE", "0.8"))       # new
    return [h for h in hits if h["distance"] <= limit]    # new