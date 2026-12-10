
from typing_extensions import TypedDict
from langchain_openai import ChatOpenAI


class PolicyState(TypedDict, total=False):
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


llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.2
)


def ask_agent(system_prompt, user_prompt):
    response = llm.invoke([
        ("system", system_prompt),
        ("human", user_prompt)
    ])
    return response.content


def document_processing_agent(state):
    text = state.get("document_text", "")

    if not text.strip():
        raise ValueError("Document is empty.")

    return {
        "processing_summary": (
            f"Filename: {state.get('filename', 'Unknown')}\\n"
            f"Words: {len(text.split())}\\n"
            f"Characters: {len(text)}"
        )
    }


def policy_analysis_agent(state):
    prompt = f"""
    Analyze this policy. Identify:
    Executive summary, objectives, provisions,
    reforms, strengths, weaknesses and implementation issues.
    Do not invent facts.

    DOCUMENT:
    {state.get('document_text', '')[:25000]}
    """
    return {
        "policy_analysis": ask_agent(
            "You are an expert policy analyst.",
            prompt
        )
    }


def stakeholder_impact_agent(state):
    prompt = f"""
    Identify primary and secondary stakeholders,
    beneficiaries, disadvantaged groups, social,
    economic and institutional impacts.

    DOCUMENT:
    {state.get('document_text', '')[:18000]}

    POLICY ANALYSIS:
    {state.get('policy_analysis', '')[:10000]}
    """
    return {
        "stakeholder_impact": ask_agent(
            "You are a stakeholder impact specialist.",
            prompt
        )
    }


def evidence_verification_agent(state):
    prompt = f"""
    Identify claims requiring external verification,
    missing evidence, unsupported assumptions and
    suitable source types.

    Do not claim external verification has occurred.

    ANALYSIS:
    {state.get('policy_analysis', '')[:15000]}
    """
    return {
        "evidence_review": ask_agent(
            "You are an evidence verification specialist.",
            prompt
        )
    }


def comparative_policy_agent(state):
    second = state.get("second_policy_text", "")

    if not second.strip():
        return {
            "comparative_analysis":
            "Skipped: A second policy document was not provided."
        }

    prompt = f"""
    Compare the following policies. Identify similarities,
    differences, objectives, provisions, implementation
    approaches, strengths, weaknesses and policy gaps.

    FIRST POLICY:
    {state.get('document_text', '')[:14000]}

    SECOND POLICY:
    {second[:14000]}
    """
    return {
        "comparative_analysis": ask_agent(
            "You are a comparative policy researcher.",
            prompt
        )
    }


def recommendation_agent(state):
    prompt = f"""
    Provide practical policy recommendations, implementation
    strategies, institutional improvements and monitoring
    suggestions. Connect recommendations to identified gaps.

    POLICY ANALYSIS:
    {state.get('policy_analysis', '')[:10000]}

    STAKEHOLDER ANALYSIS:
    {state.get('stakeholder_impact', '')[:8000]}

    EVIDENCE REVIEW:
    {state.get('evidence_review', '')[:7000]}
    """
    return {
        "recommendations": ask_agent(
            "You are a senior policy strategy advisor.",
            prompt
        )
    }


def report_generation_agent(state):
    prompt = f"""
    Create a professional policy intelligence report with:
    Executive Summary, Document Overview, Policy Analysis,
    Stakeholder Impact, Evidence Assessment,
    Comparative Analysis, Recommendations and Conclusion.

    Do not invent facts or citations.

    DOCUMENT:
    {state.get('processing_summary', '')}

    POLICY ANALYSIS:
    {state.get('policy_analysis', '')[:10000]}

    STAKEHOLDER ANALYSIS:
    {state.get('stakeholder_impact', '')[:8000]}

    EVIDENCE:
    {state.get('evidence_review', '')[:7000]}

    COMPARISON:
    {state.get('comparative_analysis', '')[:7000]}

    RECOMMENDATIONS:
    {state.get('recommendations', '')[:9000]}
    """
    return {
        "report_draft": ask_agent(
            "You are a professional policy report writer.",
            prompt
        )
    }
