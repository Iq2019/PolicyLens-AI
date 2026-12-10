
from langgraph.graph import StateGraph, START, END

from backend.agents.intelligence_state import PolicyIntelligenceState

from backend.agents.policy_intelligence import (
    executive_summary_agent,
    objectives_agent,
    provisions_agent,
    strengths_weaknesses_agent,
    risk_assessment_agent,
    bias_assessment_agent,
    sdg_alignment_agent,
    implementation_challenges_agent,
    monitoring_indicators_agent,
    priority_recommendations_agent
)
from backend.agents.policy_intelligence import policy_themes_agent, economic_impact_agent, social_impact_agent


def build_intelligence_workflow():

    workflow = StateGraph(PolicyIntelligenceState)

    workflow.add_node("executive_summary", executive_summary_agent)
    workflow.add_node("objectives", objectives_agent)
    workflow.add_node("provisions", provisions_agent)
    workflow.add_node("strengths_weaknesses", strengths_weaknesses_agent)
    workflow.add_node("risk_assessment", risk_assessment_agent)
    workflow.add_node("bias_assessment", bias_assessment_agent)
    workflow.add_node("sdg_alignment", sdg_alignment_agent)
    workflow.add_node("implementation_challenges", implementation_challenges_agent)
    workflow.add_node("monitoring_indicators", monitoring_indicators_agent)
    workflow.add_node("priority_recommendations", priority_recommendations_agent)

    workflow.add_node("policy_themes", policy_themes_agent)
    workflow.add_node("economic_impact", economic_impact_agent)
    workflow.add_node("social_impact", social_impact_agent)
    workflow.add_edge(START, "executive_summary")

    workflow.add_edge("executive_summary", "objectives")
    workflow.add_edge("objectives", "provisions")
    workflow.add_edge("provisions", "policy_themes")
    workflow.add_edge("policy_themes", "economic_impact")
    workflow.add_edge("economic_impact", "social_impact")
    workflow.add_edge("social_impact", "strengths_weaknesses")
    workflow.add_edge("strengths_weaknesses", "risk_assessment")
    workflow.add_edge("risk_assessment", "bias_assessment")
    workflow.add_edge("bias_assessment", "sdg_alignment")
    workflow.add_edge("sdg_alignment", "implementation_challenges")
    workflow.add_edge("implementation_challenges", "monitoring_indicators")
    workflow.add_edge("monitoring_indicators", "priority_recommendations")

    workflow.add_edge("priority_recommendations", END)

    return workflow.compile()
