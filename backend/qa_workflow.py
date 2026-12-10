
from langgraph.graph import StateGraph, START, END

from backend.agents.qa_state import QAState

from backend.agents.policy_qa import policy_qa_agent

def build_qa_workflow():

    workflow = StateGraph(QAState)

    workflow.add_node(
        "policy_qa",
        policy_qa_agent
    )

    workflow.add_edge(START, "policy_qa")

    workflow.add_edge("policy_qa", END)

    return workflow.compile()
