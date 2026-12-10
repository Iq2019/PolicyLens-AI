
import os
import json
import re
import requests

from datetime import datetime, timezone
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

        start = content.find("[")
        end = content.rfind("]")

        if start != -1 and end > start:
            return json.loads(content[start:end + 1])

        raise ValueError("The AI response did not contain valid JSON.")


def call_json_agent(system_prompt, user_prompt):

    response = llm.invoke([
        ("system", system_prompt),
        ("human", user_prompt)
    ])

    return parse_json_response(response.content)


# --------------------------------------------------
# AGENT 1: CLAIM EXTRACTION
# --------------------------------------------------

def claim_extraction_agent(state):

    analysis = state.get("phase4_analysis", {})

    prompt = f"""
    Extract factual and verifiable claims from this policy analysis.

    Policy filename:
    {state.get("filename", "Unknown")}

    Policy analysis:
    {json.dumps(analysis, ensure_ascii=False)[:18000]}

    Original document context:
    {state.get("document_text", "")[:10000]}

    Instructions:
    - Extract specific factual claims that can be checked externally.
    - Prioritize statistics, legal references, funding claims,
      historical statements, implementation claims and policy outcomes.
    - Avoid generic recommendations and opinions.
    - Do not invent facts.
    - Keep each claim focused on one verifiable statement.
    - Extract a maximum of 8 claims.
    - If a claim comes from the policy analysis, identify its source field.
    - Distinguish claims stated in the policy from claims made by the AI analysis.

    Return valid JSON only:

    {{
      "claims": [
        {{
          "claim_id": "C1",
          "claim": "Specific factual statement",
          "claim_type": "statistical/legal/historical/implementation/other",
          "origin": "policy_document or AI_analysis",
          "source_field": "Relevant analysis section",
          "verification_priority": "high/medium/low"
        }}
      ]
    }}
    """

    result = call_json_agent(
        "You are a policy research analyst specializing in factual claim extraction.",
        prompt
    )

    claims = result.get("claims", [])

    for index, claim in enumerate(claims, start=1):
        claim["claim_id"] = f"C{index}"

    return {"claims": claims}


# --------------------------------------------------
# AGENT 2: SEARCH QUERY GENERATION
# --------------------------------------------------

def search_query_agent(state):

    claims = state.get("claims", [])

    prompt = f"""
    Generate one precise external research query for each claim.

    Claims:
    {json.dumps(claims, ensure_ascii=False)}

    Instructions:
    - Preserve the meaning of each claim.
    - Include relevant country, institution, policy or year
      when that information is available.
    - Prefer queries that can locate official government,
      institutional, academic or reputable research sources.
    - Do not assume that a claim is true.
    - Generate one query per claim.

    Return valid JSON only:

    {{
      "queries": [
        {{
          "claim_id": "C1",
          "query": "Focused search query"
        }}
      ]
    }}
    """

    result = call_json_agent(
        "You are an expert research librarian who creates precise evidence search queries.",
        prompt
    )

    return {"search_queries": result.get("queries", [])}


# --------------------------------------------------
# TAVILY SEARCH SERVICE
# --------------------------------------------------

def tavily_search(query, max_results=5):

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing.")

    url = "https://api.tavily.com/search"

    payload = {
        "query": query,
        "search_depth": "basic",
        "topic": "general",
        "max_results": max_results,
        "include_answer": False,
        "include_raw_content": False
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    response = requests.post(
        url,
        json=payload,
        headers=headers,
        timeout=60
    )

    response.raise_for_status()

    return response.json()


# --------------------------------------------------
# AGENT 3: EXTERNAL RESEARCH
# --------------------------------------------------

def external_research_agent(state):

    from backend.services.crossref_research import crossref_search

    queries = state.get("search_queries", [])

    all_results = []
    errors = []

    for item in queries:

        claim_id = item.get("claim_id")
        query = item.get("query")

        if not query:
            continue

        # SOURCE 1: TAVILY
        try:

            search_data = tavily_search(
                query=query,
                max_results=5
            )

            for result in search_data.get("results", []):

                result_url = result.get("url", "")

                all_results.append({
                    "claim_id": claim_id,
                    "search_query": query,
                    "title": result.get("title", ""),
                    "url": result_url,
                    "content": result.get("content", ""),
                    "published_date": result.get("published_date"),
                    "relevance_score": result.get("score"),
                    "source_domain": (
                        result_url.split("/")[2]
                        if result_url.startswith("http")
                        else ""
                    ),
                    "provider": "Tavily"
                })

        except Exception as error:

            errors.append({
                "claim_id": claim_id,
                "query": query,
                "provider": "Tavily",
                "error": str(error)
            })

        # SOURCE 2: CROSSREF
        try:

            scholarly_results = crossref_search(
                query=query,
                rows=3
            )

            for result in scholarly_results:

                all_results.append({
                    "claim_id": claim_id,
                    "search_query": query,
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "content": result.get("content", ""),
                    "published_date": result.get("published_date"),
                    "relevance_score": result.get("relevance_score"),
                    "source_domain": result.get(
                        "source_domain",
                        "api.crossref.org"
                    ),
                    "provider": "Crossref",
                    "doi": result.get("doi", ""),
                    "publisher": result.get("publisher", ""),
                    "publication_type": result.get(
                        "publication_type", ""
                    )
                })

        except Exception as error:

            errors.append({
                "claim_id": claim_id,
                "query": query,
                "provider": "Crossref",
                "error": str(error)
            })

    return {
        "search_results": all_results,
        "errors": errors
    }



# --------------------------------------------------
# AGENT 4: EVIDENCE VERIFICATION
# --------------------------------------------------

def evidence_verification_agent(state):

    claims = state.get("claims", [])
    search_results = state.get("search_results", [])

    verified_claims = []

    for claim in claims:

        claim_id = claim.get("claim_id")

        relevant_results = [
            result for result in search_results
            if result.get("claim_id") == claim_id
        ]

        evidence_context = []

        for result in relevant_results:

            evidence_context.append({
                "title": result.get("title"),
                "url": result.get("url"),
                "content": result.get("content", "")[:2500],
                "published_date": result.get("published_date"),
                "relevance_score": result.get("relevance_score"),
                "source_domain": result.get("source_domain")
            })

        prompt = f"""
        Verify the following policy-related factual claim
        using only the supplied external evidence.

        CLAIM:
        {json.dumps(claim, ensure_ascii=False)}

        EXTERNAL EVIDENCE:
        {json.dumps(evidence_context, ensure_ascii=False)}

        Classify the claim using exactly one status:

        supported:
        The evidence directly supports the claim.

        partially_supported:
        Some parts are supported, but important details are
        missing, unclear or inconsistent.

        contradicted:
        Reliable evidence directly conflicts with the claim.

        unverified:
        Available evidence is insufficient to reach a conclusion.

        Instructions:
        - Never invent supporting evidence.
        - Do not treat search relevance scores as credibility scores.
        - Consider the date, publisher, source type and content.
        - Distinguish an official source from commentary or opinion.
        - A source's domain alone does not prove reliability.
        - Explain conflicting or outdated evidence.
        - If no evidence is available, use unverified.
        - Cite supporting source URLs from the supplied evidence only.
        - Do not create URLs.

        Return valid JSON only:

        {{
          "claim_id": "{claim_id}",
          "status": "supported/partially_supported/contradicted/unverified",
          "verification_explanation": "Reason for classification",
          "supporting_evidence": [
            {{
              "source_title": "Title",
              "source_url": "Exact supplied URL",
              "evidence_excerpt": "Relevant supplied evidence"
            }}
          ],
          "limitations": "Evidence limitations",
          "requires_human_review": true
        }}
        """

        try:

            result = call_json_agent(
                "You are an independent evidence verification analyst. Be cautious and evidence-driven.",
                prompt
            )

            result["claim"] = claim.get("claim")
            result["claim_type"] = claim.get("claim_type")
            result["origin"] = claim.get("origin")

            verified_claims.append(result)

        except Exception as error:

            verified_claims.append({
                "claim_id": claim_id,
                "claim": claim.get("claim"),
                "status": "unverified",
                "verification_explanation": (
                    "Verification could not be completed: " + str(error)
                ),
                "supporting_evidence": [],
                "limitations": "Automated verification error.",
                "requires_human_review": True
            })

    return {"verified_claims": verified_claims}


# --------------------------------------------------
# AGENT 5: EVIDENCE GAP ANALYSIS
# --------------------------------------------------

def evidence_gap_agent(state):

    verified_claims = state.get("verified_claims", [])

    gaps = []

    for item in verified_claims:

        status = item.get("status", "unverified")

        if status != "supported" or item.get("requires_human_review"):

            gaps.append({
                "claim_id": item.get("claim_id"),
                "claim": item.get("claim"),
                "verification_status": status,
                "gap": item.get("verification_explanation"),
                "limitations": item.get("limitations"),
                "recommended_action": (
                    "Locate additional authoritative evidence "
                    "and review the claim manually."
                )
            })

    return {"evidence_gaps": gaps}


# --------------------------------------------------
# AGENT 6: EVIDENCE SUMMARY
# --------------------------------------------------

def evidence_summary_agent(state):

    verified_claims = state.get("verified_claims", [])
    gaps = state.get("evidence_gaps", [])

    prompt = f"""
    Prepare a concise external evidence verification report.

    Verification results:
    {json.dumps(verified_claims, ensure_ascii=False)[:18000]}

    Evidence gaps:
    {json.dumps(gaps, ensure_ascii=False)[:10000]}

    Include:
    1. Overall verification findings.
    2. Supported claims.
    3. Partially supported claims.
    4. Contradicted claims.
    5. Unverified claims.
    6. Major evidence limitations.
    7. Recommendations for further research.

    Important:
    - Do not describe unverified claims as false.
    - Do not describe search results as definitive proof.
    - Highlight the need for human review where appropriate.
    - Do not invent findings.

    Return a clear, structured report.
    """

    response = llm.invoke(prompt)

    summary = response.content

    if isinstance(summary, list):
        summary = " ".join(str(item) for item in summary)

    return {
        "evidence_summary": str(summary),
        "verification_timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }
