
from datetime import datetime, timezone

from langgraph.graph import StateGraph, START, END

from backend.agents.comparison_state import ComparisonState

from backend.agents.comparative_agents import (
    policy_comparison_agent,
    similarity_analysis_agent,
    difference_analysis_agent,
    policy_gap_analysis_agent,
    comparative_assessment_agent
)


def timestamp_node(state):

    return {
        "comparison_timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }


def build_comparison_workflow():

    workflow = StateGraph(ComparisonState)

    workflow.add_node(
        "policy_comparison",
        policy_comparison_agent
    )

    workflow.add_node(
        "similarity_analysis",
        similarity_analysis_agent
    )

    workflow.add_node(
        "difference_analysis",
        difference_analysis_agent
    )

    workflow.add_node(
        "policy_gap_analysis",
        policy_gap_analysis_agent
    )

    workflow.add_node(
        "comparative_assessment",
        comparative_assessment_agent
    )

    workflow.add_node(
        "timestamp",
        timestamp_node
    )

    workflow.add_edge(START, "policy_comparison")

    workflow.add_edge(
        "policy_comparison",
        "similarity_analysis"
    )

    workflow.add_edge(
        "similarity_analysis",
        "difference_analysis"
    )

    workflow.add_edge(
        "difference_analysis",
        "policy_gap_analysis"
    )

    workflow.add_edge(
        "policy_gap_analysis",
        "comparative_assessment"
    )

    workflow.add_edge(
        "comparative_assessment",
        "timestamp"
    )

    workflow.add_edge("timestamp", END)

    return workflow.compile()
