from langgraph.graph import END, START, StateGraph

from src.agents.planner import planner
from src.agents.reasoner import reasoner
from src.agents.retriever_agent import retriever
from src.agents.state import AgentState
from src.agents.validator import NOT_FOUND, validator
from src.agents.table_agent import calculator



def route(state):
    if state["passed"] or state["attempts"] >= 2:
        return "finalize"
    return "planner"


def finalize(state):
    if state["passed"]:
        return {}
    if NOT_FOUND in state["answer"]:
        return {"answer": NOT_FOUND}
    return {"answer": "I couldn't verify an answer from the documents."}


builder = StateGraph(AgentState)
for name, node in [("planner", planner), ("retriever", retriever),
                   ("calculator", calculator),
                   ("reasoner", reasoner), ("validator", validator),
                   ("finalize", finalize)]:
    builder.add_node(name, node)

builder.add_edge(START, "planner")
builder.add_edge("planner", "retriever")
builder.add_edge("retriever", "calculator")
builder.add_edge("calculator", "reasoner")
builder.add_edge("reasoner", "validator")
builder.add_conditional_edges("validator", route, ["planner", "finalize"])
builder.add_edge("finalize", END)
graph = builder.compile()



def run_agents(question, sources, tables):
    return graph.invoke({"question": question, "sources": sources,
                         "tables": tables})