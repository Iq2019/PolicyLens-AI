
import json
import re

from langchain_openai import ChatOpenAI


llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.1,
    max_retries=2,
    timeout=120
)


def parse_json_response(content):

    if isinstance(content, list):
        content = " ".join(
            str(item.get("text", item))
            if isinstance(item, dict)
            else str(item)
            for item in content
        )

    content = str(content).strip()

    content = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        content,
        flags=re.IGNORECASE
    )

    try:
        return json.loads(content)

    except json.JSONDecodeError:

        start = content.find("{")
        end = content.rfind("}")

        if start != -1 and end > start:
            return json.loads(content[start:end + 1])

        raise ValueError("Invalid JSON response from AI.")


def run_comparison_agent(system_prompt, user_prompt):

    response = llm.invoke([
        ("system", system_prompt),
        ("human", user_prompt)
    ])

    return parse_json_response(response.content)


# --------------------------------------------------
# AGENT 1: POLICY COMPARISON
# --------------------------------------------------

def policy_comparison_agent(state):

    policy_a = state.get("policy_a_text", "")
    policy_b = state.get("policy_b_text", "")

    prompt = f"""
    Compare the following two policy documents.

    POLICY A: {state.get("policy_a_name", "Policy A")}

    {policy_a[:18000]}

    POLICY B: {state.get("policy_b_name", "Policy B")}

    {policy_b[:18000]}

    Compare them using these dimensions:

    1. Policy objectives
    2. Scope and target population
    3. Key provisions
    4. Stakeholder responsibilities
    5. Funding and resource allocation
    6. Implementation strategy
    7. Monitoring and evaluation
    8. Risk management
    9. Accountability and governance
    10. Sustainability and inclusion

    Instructions:
    - Only use information available in the documents.
    - Never invent missing policy provisions.
    - Distinguish explicit statements from reasonable observations.
    - Identify when information is missing from either document.
    - Explain important differences rather than merely repeating text.
    - Use concise but meaningful comparisons.

    Return valid JSON only:

    {{
      "comparison_matrix": {{
        "objectives": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "scope": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "key_provisions": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "stakeholders": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "funding": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "implementation": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "monitoring": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "risk_management": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "governance": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }},
        "sustainability": {{
          "policy_a": "...",
          "policy_b": "...",
          "assessment": "..."
        }}
      }}
    }}
    """

    result = run_comparison_agent(
        "You are an expert comparative policy analyst.",
        prompt
    )

    return {
        "comparison_matrix": result.get("comparison_matrix", {})
    }


# --------------------------------------------------
# AGENT 2: SIMILARITY ANALYSIS
# --------------------------------------------------

def similarity_analysis_agent(state):

    prompt = f"""
    Identify the major similarities between these two policies.

    POLICY A:
    {state.get("policy_a_text", "")[:14000]}

    POLICY B:
    {state.get("policy_b_text", "")[:14000]}

    Identify similarities involving:
    - Objectives
    - Policy priorities
    - Target populations
    - Key provisions
    - Institutional responsibilities
    - Implementation approaches
    - Monitoring strategies

    Only report similarities supported by both documents.
    Do not invent information.

    Return valid JSON only:

    {{
      "similarities": [
        {{
          "area": "Policy objective",
          "policy_a_evidence": "Relevant information",
          "policy_b_evidence": "Relevant information",
          "similarity": "Explanation"
        }}
      ]
    }}
    """

    result = run_comparison_agent(
        "You are a comparative policy researcher.",
        prompt
    )

    return {
        "similarities": result.get("similarities", [])
    }


# --------------------------------------------------
# AGENT 3: DIFFERENCE ANALYSIS
# --------------------------------------------------

def difference_analysis_agent(state):

    prompt = f"""
    Identify the most important differences between these policies.

    POLICY A:
    {state.get("policy_a_text", "")[:14000]}

    POLICY B:
    {state.get("policy_b_text", "")[:14000]}

    Focus on:
    - Policy priorities
    - Regulatory approaches
    - Implementation models
    - Funding arrangements
    - Stakeholder responsibilities
    - Accountability
    - Monitoring and evaluation

    Distinguish actual contradictions from simple differences
    in emphasis or level of detail.

    Return valid JSON only:

    {{
      "differences": [
        {{
          "area": "Implementation approach",
          "policy_a_position": "...",
          "policy_b_position": "...",
          "difference": "...",
          "significance": "high/medium/low"
        }}
      ]
    }}
    """

    result = run_comparison_agent(
        "You are an expert in policy differences and institutional analysis.",
        prompt
    )

    return {
        "differences": result.get("differences", [])
    }


# --------------------------------------------------
# AGENT 4: POLICY GAP ANALYSIS
# --------------------------------------------------

def policy_gap_analysis_agent(state):

    prompt = f"""
    Identify important policy gaps and areas requiring improvement.

    POLICY A:
    {state.get("policy_a_text", "")[:14000]}

    POLICY B:
    {state.get("policy_b_text", "")[:14000]}

    Evaluate:
    - Missing provisions
    - Unclear responsibilities
    - Missing performance indicators
    - Weak accountability mechanisms
    - Insufficient implementation details
    - Resource and funding gaps
    - Inclusion and accessibility gaps
    - Risk management gaps

    Important:
    A topic not mentioned in the supplied text is a possible
    documentation gap, not automatically proof that the policy
    lacks that provision in practice.

    Return valid JSON only:

    {{
      "policy_gaps": [
        {{
          "area": "Monitoring and evaluation",
          "policy_a_gap": "...",
          "policy_b_gap": "...",
          "importance": "high/medium/low",
          "suggested_improvement": "..."
        }}
      ]
    }}
    """

    result = run_comparison_agent(
        "You are a policy evaluation and governance specialist.",
        prompt
    )

    return {
        "policy_gaps": result.get("policy_gaps", [])
    }


# --------------------------------------------------
# AGENT 5: COMPARATIVE ASSESSMENT
# --------------------------------------------------

def comparative_assessment_agent(state):

    comparison_data = {
        "comparison_matrix": state.get("comparison_matrix", {}),
        "similarities": state.get("similarities", []),
        "differences": state.get("differences", []),
        "policy_gaps": state.get("policy_gaps", [])
    }

    prompt = f"""
    Prepare a final comparative assessment of the two policy documents.

    Policy A: {state.get("policy_a_name", "Policy A")}
    Policy B: {state.get("policy_b_name", "Policy B")}

    Findings:
    {json.dumps(comparison_data, ensure_ascii=False)[:18000]}

    Include:
    1. Overall comparison
    2. Major similarities
    3. Most significant differences
    4. Key gaps
    5. Relative strengths of each document
    6. Opportunities for improvement
    7. Final conclusion

    Do not declare one policy universally better.
    Assess strengths only against the information and criteria available.
    Do not invent evidence.

    Return valid JSON only:

    {{
      "comparative_strengths": {{
        "policy_a": ["..."],
        "policy_b": ["..."]
      }},
      "overall_assessment": "Detailed comparative conclusion"
    }}
    """

    result = run_comparison_agent(
        "You are a senior policy evaluation expert.",
        prompt
    )

    return {
        "comparative_strengths": result.get(
            "comparative_strengths", {}
        ),
        "overall_assessment": result.get(
            "overall_assessment", ""
        )
    }
