
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.2,
    max_retries=2,
    timeout=120
)


def run_intelligence_agent(system_prompt, user_prompt=None):


    if user_prompt is None:


        user_prompt = system_prompt


        system_prompt = "You are an expert policy intelligence analyst. Provide accurate, structured, evidence-conscious analysis."

    response = llm.invoke([
        ("system", system_prompt),
        ("human", user_prompt)
    ])
    return response.content


def executive_summary_agent(state):
    prompt = f"""
    Prepare an executive summary covering policy background,
    purpose, objectives, key interventions and major findings.
    Do not invent facts.

    DOCUMENT:
    {state.get('document_text', '')[:22000]}
    """
    return {"executive_summary": run_intelligence_agent(
        "You are a senior policy research analyst.", prompt
    )}


def objectives_agent(state):
    prompt = f"""
    Identify policy objectives, intended outcomes, target
    populations and measurable indicators. Distinguish explicit
    objectives from inferred objectives.

    DOCUMENT:
    {state.get('document_text', '')[:20000]}
    """
    return {"policy_objectives": run_intelligence_agent(
        "You are a policy objectives analyst.", prompt
    )}


def provisions_agent(state):
    prompt = f"""
    Extract regulatory, administrative, financial and institutional
    provisions, implementation mechanisms and proposed reforms.

    DOCUMENT:
    {state.get('document_text', '')[:22000]}
    """
    return {"key_provisions": run_intelligence_agent(
        "You are a legislative policy specialist.", prompt
    )}


def strengths_weaknesses_agent(state):
    prompt = f"""
    Evaluate policy clarity, coherence, resources, stakeholder
    participation, accountability and implementation feasibility.
    Explain the reasoning behind each finding.

    DOCUMENT:
    {state.get('document_text', '')[:16000]}

    ANALYSIS:
    {state.get('policy_analysis', '')[:10000]}
    """
    return {"strengths_weaknesses": run_intelligence_agent(
        "You are a policy evaluation expert.", prompt
    )}


def risk_assessment_agent(state):
    prompt = f"""
    Assess financial, operational, legal, institutional, social,
    political, environmental and technology risks.

    For each risk identify its description, potential cause,
    consequence, qualitative likelihood, impact, priority and
    possible mitigation.

    Do not present qualitative ratings as measured statistics.

    DOCUMENT:
    {state.get('document_text', '')[:15000]}

    POLICY ANALYSIS:
    {state.get('policy_analysis', '')[:9000]}

    STAKEHOLDERS:
    {state.get('stakeholder_impact', '')[:8000]}
    """
    return {"risk_assessment": run_intelligence_agent(
        "You are a public policy risk assessment specialist.", prompt
    )}


def bias_assessment_agent(state):
    prompt = f"""
    Examine gender representation, socioeconomic fairness,
    geographic inclusion, accessibility, vulnerable groups,
    unequal access, potential discriminatory effects and
    accountability.

    Distinguish documented evidence from potential concerns.
    Do not assume discrimination without evidence.

    DOCUMENT:
    {state.get('document_text', '')[:18000]}

    STAKEHOLDERS:
    {state.get('stakeholder_impact', '')[:9000]}
    """
    return {"bias_assessment": run_intelligence_agent(
        "You are a policy fairness and inclusion expert.", prompt
    )}


def sdg_alignment_agent(state):
    prompt = f"""
    Evaluate potential alignment with relevant UN Sustainable
    Development Goals (SDGs 1 through 17).

    For each relevant goal identify its number, name, related
    policy provision, explanation, alignment level and evidence.
    Distinguish direct alignment from indirect contributions.
    Do not force unrelated SDG connections.

    DOCUMENT:
    {state.get('document_text', '')[:20000]}
    """
    return {"sdg_alignment": run_intelligence_agent(
        "You are a sustainable development policy analyst.", prompt
    )}


def implementation_challenges_agent(state):
    prompt = f"""
    Identify potential implementation challenges involving
    funding, institutional capacity, human resources,
    interagency coordination, regulations, infrastructure,
    stakeholder resistance and accountability.

    Explain consequences and possible mitigation strategies.

    DOCUMENT:
    {state.get('document_text', '')[:15000]}

    ANALYSIS:
    {state.get('policy_analysis', '')[:9000]}

    STAKEHOLDERS:
    {state.get('stakeholder_impact', '')[:8000]}
    """
    return {"implementation_challenges": run_intelligence_agent(
        "You are a policy implementation specialist.", prompt
    )}


def monitoring_indicators_agent(state):
    prompt = f"""
    Develop a proposed monitoring and evaluation framework.

    For each objective suggest performance indicators, what they
    measure, possible data sources and measurement frequency.

    Separate indicators already in the document from proposed
    indicators. Do not invent baseline values or targets.

    DOCUMENT:
    {state.get('document_text', '')[:15000]}

    OBJECTIVES:
    {state.get('policy_objectives', '')[:9000]}
    """
    return {"monitoring_indicators": run_intelligence_agent(
        "You are a monitoring and evaluation specialist.", prompt
    )}


def priority_recommendations_agent(state):
    prompt = f"""
    Develop immediate, short-term and long-term policy
    recommendations.

    For each recommendation identify the problem, proposed
    action, expected benefit, priority, responsible stakeholder
    and suggested monitoring indicator.

    STRENGTHS AND WEAKNESSES:
    {state.get('strengths_weaknesses', '')[:8000]}

    RISKS:
    {state.get('risk_assessment', '')[:8000]}

    BIAS:
    {state.get('bias_assessment', '')[:7000]}

    SDG ALIGNMENT:
    {state.get('sdg_alignment', '')[:7000]}

    IMPLEMENTATION:
    {state.get('implementation_challenges', '')[:7000]}

    MONITORING:
    {state.get('monitoring_indicators', '')[:7000]}
    """
    return {"priority_recommendations": run_intelligence_agent(
        "You are a senior public policy improvement advisor.", prompt
    )}


# ---------------------------------------------------------
# PHASE 12 — ADDITIONAL POLICY IMPACT AGENTS
# ---------------------------------------------------------

def policy_themes_agent(state):
    """Identify the central themes and cross-cutting policy areas."""
    prompt = f"""
    Identify and analyze the major policy themes in this document.

    For each theme provide:
    - Theme name
    - Relevant policy provisions
    - Intended objective
    - Affected policy areas
    - Supporting evidence from the document

    Distinguish explicit themes from reasonable interpretations.
    Do not invent provisions or evidence.

    DOCUMENT:
    {state.get('document_text', '')[:14000]}
    """
    return {
        "policy_themes": run_intelligence_agent("You are a senior policy research analyst specializing in policy themes.", prompt)
    }


def economic_impact_agent(state):
    """Assess economic consequences and financial implications."""
    prompt = f"""
    Conduct a structured economic impact assessment of this policy.

    Examine:
    - Government expenditure and funding requirements
    - Potential revenue implications
    - Employment and economic activity
    - Effects on businesses, households, and relevant sectors
    - Distribution of economic benefits and costs
    - Affordability and financial sustainability
    - Economic implementation risks

    Clearly distinguish documented facts from projections.
    Do not invent numerical estimates. Identify missing economic
    data and explain where conclusions remain uncertain.

    DOCUMENT:
    {state.get('document_text', '')[:12000]}

    STAKEHOLDER ANALYSIS:
    {state.get('stakeholder_impact', '')[:5000]}
    """
    return {
        "economic_impact": run_intelligence_agent("You are a senior policy research analyst specializing in policy themes.", prompt)
    }


def social_impact_agent(state):
    """Assess social consequences across affected population groups."""
    prompt = f"""
    Conduct a structured social impact assessment of this policy.

    Examine:
    - Effects on different population groups
    - Access, inclusion, and equality
    - Gender and socioeconomic considerations
    - Rural and urban differences where relevant
    - Effects on vulnerable or underserved communities
    - Potential unintended social consequences
    - Social implementation challenges

    Identify who may benefit, who may be disadvantaged, and why.
    Distinguish evidence in the document from reasonable predictions.
    Do not make unsupported claims.

    DOCUMENT:
    {state.get('document_text', '')[:12000]}

    STAKEHOLDER ANALYSIS:
    {state.get('stakeholder_impact', '')[:5000]}

    BIAS ASSESSMENT:
    {state.get('bias_assessment', '')[:4000]}
    """
    return {
        "social_impact": run_intelligence_agent("You are a senior policy research analyst specializing in policy themes.", prompt)
    }

