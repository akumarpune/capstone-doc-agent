from pydantic import BaseModel

from src.llm import get_llm


class Plan(BaseModel):
    queries: list[str]


def planner(state):
    prompt = (
        "Write 1 to 3 short search queries that would find the facts needed "
        f"to answer this question.\nQuestion: {state['question']}"
    )
    if state.get("feedback"):
        prompt += f"\nThe last attempt failed: {state['feedback']}"
    plan = get_llm().with_structured_output(Plan).invoke(prompt)
    queries = plan.queries[:3] or [state["question"]]
    return {"queries": queries, "trace": [f"Planner: {queries}"]}