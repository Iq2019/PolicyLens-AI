import json
import re

from datetime import datetime, timezone
from langchain_openai import ChatOpenAI

from backend.services.policy_retrieval import (
    retrieve_relevant_chunks
)

from backend.services.semantic_retrieval import (
    retrieve_semantic_chunks
)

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

        raise ValueError("Invalid Q&A JSON response.")

def policy_qa_agent(state):

    question = state.get("question", "")
    document_text = state.get("document_text", "")
    semantic_index = state.get("semantic_index")

    if not question.strip():
        raise ValueError("Please provide a question.")

    if not document_text.strip():
        raise ValueError("Policy document is empty.")

    retrieval_method = "Lexical retrieval"

    # Prefer semantic retrieval when a prepared index is available.
    if semantic_index:
        try:
            retrieved_chunks = retrieve_semantic_chunks(
                question=question,
                semantic_index=semantic_index,
                top_k=5
            )
            retrieval_method = "FAISS semantic search"

        except Exception as error:
            print(
                "Semantic retrieval failed. "
                "Using lexical fallback:",
                str(error)
            )

            retrieved_chunks = retrieve_relevant_chunks(
                question=question,
                document_text=document_text,
                top_k=5
            )

    else:
        retrieved_chunks = retrieve_relevant_chunks(
            question=question,
            document_text=document_text,
            top_k=5
        )

    if not retrieved_chunks:

        return {
            "retrieved_chunks": [],
            "answer": (
                "The uploaded policy document does not contain "
                "enough relevant information to answer this question."
            ),
            "source_references": [],
            "confidence": "low",
            "insufficient_evidence": True,
            "retrieval_method": retrieval_method,
            "qa_timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

    context = []

    for chunk in retrieved_chunks:
        context.append({
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"]
        })

    prompt = f"""
Answer the user's question using only the supplied policy passages.

USER QUESTION:
{question}

POLICY DOCUMENT:
{state.get("filename", "Uploaded policy")}

RETRIEVED PASSAGES:
{json.dumps(context, ensure_ascii=False)}

Instructions:

- Use only the supplied passages.
- Do not invent policy provisions or external facts.
- If the document does not answer the question, clearly say so.
- Distinguish explicit policy statements from interpretations.
- Explain the answer in clear and professional language.
- Cite the relevant chunk IDs in the source references.
- Do not cite a chunk unless it supports the answer.
- If evidence is weak or incomplete, set insufficient_evidence to true.
- Confidence must be high, medium, or low.

Return valid JSON only:

{{
    "answer": "Grounded answer",
    "source_references": [
        {{
            "chunk_id": "CH1",
            "reason": "Why this passage supports the answer"
        }}
    ],
    "confidence": "high/medium/low",
    "insufficient_evidence": false
}}
"""

    response = llm.invoke(prompt)
    result = parse_json_response(response.content)

    valid_chunk_ids = {
        chunk["chunk_id"]
        for chunk in retrieved_chunks
    }

    source_references = [
        source
        for source in result.get("source_references", [])
        if isinstance(source, dict)
        and source.get("chunk_id") in valid_chunk_ids
    ]

    return {
        "retrieved_chunks": retrieved_chunks,
        "answer": result.get("answer", ""),
        "source_references": source_references,
        "confidence": result.get("confidence", "low"),
        "insufficient_evidence": result.get(
            "insufficient_evidence", True
        ),
        "retrieval_method": retrieval_method,
        "qa_timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }
