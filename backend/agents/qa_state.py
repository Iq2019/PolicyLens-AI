from typing import Any
from typing_extensions import TypedDict

class QAState(TypedDict, total=False):

    filename: str
    document_text: str
    semantic_index: Any

    question: str
    retrieved_chunks: list
    answer: str
    source_references: list
    confidence: str
    insufficient_evidence: bool
    retrieval_method: str
    qa_timestamp: str
    errors: list
