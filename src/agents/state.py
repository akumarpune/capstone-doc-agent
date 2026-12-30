import operator
from typing import Annotated, TypedDict


class AgentState(TypedDict, total=False):
    question: str
    sources: list
    queries: list
    hits: list
    answer: str
    feedback: str
    passed: bool
    attempts: int
    tables: dict
    trace: Annotated[list, operator.add]  # log that keeps growing