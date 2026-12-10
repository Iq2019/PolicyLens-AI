
from langgraph.graph import StateGraph, START, END

from backend.agents.policy_agents import (
    PolicyState,
    document_processing_agent,
    policy_analysis_agent,
    stakeholder_impact_agent,
    evidence_verification_agent,
    comparative_policy_agent,
    recommendation_agent,
    report_generation_agent
)


def build_policy_workflow():

    workflow = StateGraph(PolicyState)

    # Register agents
    workflow.add_node(
        "document_processing",
        document_processing_agent
    )

    workflow.add_node(
        "policy_analysis",
        policy_analysis_agent
    )

    workflow.add_node(
        "stakeholder_impact",
        stakeholder_impact_agent
    )

    workflow.add_node(
        "evidence_verification",
        evidence_verification_agent
    )

    workflow.add_node(
        "comparative_policy",
        comparative_policy_agent
    )

    workflow.add_node(
        "recommendations",
        recommendation_agent
    )

    workflow.add_node(
        "report_generation",
        report_generation_agent
    )

    # Connect agents sequentially
    workflow.add_edge(
        START,
        "document_processing"
    )

    workflow.add_edge(
        "document_processing",
        "policy_analysis"
    )

    workflow.add_edge(
        "policy_analysis",
        "stakeholder_impact"
    )

    workflow.add_edge(
        "stakeholder_impact",
        "evidence_verification"
    )

    workflow.add_edge(
        "evidence_verification",
        "comparative_policy"
    )

    workflow.add_edge(
        "comparative_policy",
        "recommendations"
    )

    workflow.add_edge(
        "recommendations",
        "report_generation"
    )

    workflow.add_edge(
        "report_generation",
        END
    )

    return workflow.compile()
