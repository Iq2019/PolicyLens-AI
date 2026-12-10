
from typing import Any
from typing_extensions import TypedDict


class EvidenceState(TypedDict, total=False):

    filename: str
    document_text: str
    phase4_analysis: dict

    claims: list
    search_queries: list
    search_results: list

    verified_claims: list
    evidence_gaps: list

    evidence_summary: str
    verification_timestamp: str

    errors: list
