
from langgraph.graph import StateGraph, START, END

from backend.agents.evidence_state import EvidenceState

from backend.agents.policy_evidence import (
    claim_extraction_agent,
    search_query_agent,
    external_research_agent,
    evidence_verification_agent,
    evidence_gap_agent,
    evidence_summary_agent
)


def build_evidence_workflow():

    workflow = StateGraph(EvidenceState)

    workflow.add_node(
        "claim_extraction",
        claim_extraction_agent
    )

    workflow.add_node(
        "search_query_generation",
        search_query_agent
    )

    workflow.add_node(
        "external_research",
        external_research_agent
    )

    workflow.add_node(
        "evidence_verification",
        evidence_verification_agent
    )

    workflow.add_node(
        "evidence_gap_analysis",
        evidence_gap_agent
    )

    workflow.add_node(
        "evidence_summary",
        evidence_summary_agent
    )

    workflow.add_edge(START, "claim_extraction")

    workflow.add_edge(
        "claim_extraction",
        "search_query_generation"
    )

    workflow.add_edge(
        "search_query_generation",
        "external_research"
    )

    workflow.add_edge(
        "external_research",
        "evidence_verification"
    )

    workflow.add_edge(
        "evidence_verification",
        "evidence_gap_analysis"
    )

    workflow.add_edge(
        "evidence_gap_analysis",
        "evidence_summary"
    )

    workflow.add_edge("evidence_summary", END)

    return workflow.compile()
