from src.llm import get_llm
from src.rag import SYSTEM


def build_context(hits):
    return "\n\n".join(
        f"[{i}] {h['source']}, {h['location']}\n{h['text']}"
        for i, h in enumerate(hits, start=1)
    )


def reasoner(state):
    response = get_llm().invoke([
        ("system", SYSTEM),
        ("human", f"Sources:\n{build_context(state['hits'])}\n\n"
                  f"Question: {state['question']}"),
    ])
    return {"answer": response.content, "trace": ["Reasoner: drafted answer"]}