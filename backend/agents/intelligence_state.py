
from typing_extensions import TypedDict


class PolicyIntelligenceState(TypedDict, total=False):

    filename: str
    document_text: str
    second_policy_text: str

    processing_summary: str
    policy_analysis: str
    stakeholder_impact: str
    evidence_review: str
    comparative_analysis: str
    recommendations: str
    report_draft: str

    executive_summary: str
    policy_objectives: str
    key_provisions: str
    strengths_weaknesses: str
    risk_assessment: str
    bias_assessment: str
    sdg_alignment: str
    implementation_challenges: str
    monitoring_indicators: str
    priority_recommendations: str
    policy_themes: str
    economic_impact: str
    social_impact: str
