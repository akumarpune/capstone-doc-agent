from src.retriever import retrieve
import os

def retriever(state):
    found = []
    for query in state["queries"]:
        found += retrieve(query, state["sources"])
    unique = {}
    for hit in found + state.get("hits", []):
        unique.setdefault((hit["source"], hit["location"], hit["text"]), hit)
    hits = list(unique.values())[:12]
    return {"hits": hits, "trace": [f"Retriever: {len(hits)} chunks"]}
