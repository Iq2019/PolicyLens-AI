
import re
from typing import Dict, Any, List

import numpy as np
import faiss

from openai import OpenAI

EMBEDDING_MODEL = "text-embedding-3-small"

def get_embedding_client():
    return OpenAI()

def normalize_vectors(vectors):
    vectors = np.asarray(vectors, dtype=np.float32)
    faiss.normalize_L2(vectors)
    return vectors

def create_semantic_chunks(
    text: str,
    chunk_size: int = 500,
    overlap: int = 75
) -> List[Dict[str, Any]]:

    if not text or not text.strip():
        return []

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk size or overlap.")

    # Preserve original character positions.
    paragraphs = []

    # Strip outer whitespace so the final paragraph is detected.
    working_text = text.strip()
    base_offset = text.find(working_text)

    for match in re.finditer(
        r'\S.*?(?=\n\s*\n|\Z)',
        working_text,
        re.DOTALL
    ):
        paragraph_text = match.group().strip()

        if paragraph_text:
            start = base_offset + match.start()
            paragraphs.append({
                "text": paragraph_text,
                "start": start,
                "end": start + len(paragraph_text)
            })

    if not paragraphs:
        return []

    units = []

    for paragraph in paragraphs:
        paragraph_text = paragraph["text"]

        if len(paragraph_text) <= chunk_size:
            units.append(paragraph)
            continue

        # Split long paragraphs at sentence boundaries.
        sentences = re.split(r'(?<=[.!?])\s+', paragraph_text)

        current_text = ""
        current_start = paragraph["start"]

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            if len(sentence) > chunk_size:
                if current_text:
                    units.append({
                        "text": current_text,
                        "start": current_start,
                        "end": current_start + len(current_text)
                    })
                    current_text = ""

                words = sentence.split()
                word_chunk = []
                word_start = paragraph["start"] + paragraph_text.find(sentence)

                for word in words:
                    candidate = " ".join(word_chunk + [word])

                    if len(candidate) > chunk_size and word_chunk:
                        chunk_text = " ".join(word_chunk)

                        units.append({
                            "text": chunk_text,
                            "start": word_start,
                            "end": word_start + len(chunk_text)
                        })

                        word_start += len(chunk_text) + 1
                        word_chunk = [word]
                    else:
                        word_chunk.append(word)

                if word_chunk:
                    chunk_text = " ".join(word_chunk)
                    units.append({
                        "text": chunk_text,
                        "start": word_start,
                        "end": word_start + len(chunk_text)
                    })

            else:
                candidate = (
                    current_text + " " + sentence
                    if current_text else sentence
                )

                if len(candidate) > chunk_size and current_text:
                    units.append({
                        "text": current_text,
                        "start": current_start,
                        "end": current_start + len(current_text)
                    })

                    current_start = (
                        paragraph["start"]
                        + paragraph_text.find(sentence)
                    )
                    current_text = sentence
                else:
                    if not current_text:
                        current_start = (
                            paragraph["start"]
                            + paragraph_text.find(sentence)
                        )
                    current_text = candidate

        if current_text:
            units.append({
                "text": current_text,
                "start": current_start,
                "end": current_start + len(current_text)
            })

    # Pack adjacent short paragraphs without cutting words.
    packed = []
    current = None

    for unit in units:
        if current is None:
            current = dict(unit)
            continue

        separator = "\n\n"
        candidate = current["text"] + separator + unit["text"]

        if len(candidate) <= chunk_size:
            current["text"] = candidate
            current["end"] = unit["end"]
        else:
            packed.append(current)
            current = dict(unit)

    if current:
        packed.append(current)

    chunks = []

    for i, item in enumerate(packed, 1):
        chunks.append({
            "chunk_id": f"CH{i}",
            "text": item["text"],
            "start_char": item["start"],
            "end_char": item["end"]
        })

    return chunks

def build_semantic_index(
    document_text: str,
    filename: str = "Uploaded policy",
    chunk_size: int = 500,
    overlap: int = 75
) -> Dict[str, Any]:

    if not document_text or not document_text.strip():
        raise ValueError("Document text cannot be empty.")

    chunks = create_semantic_chunks(
        document_text,
        chunk_size=chunk_size,
        overlap=overlap
    )

    if not chunks:
        raise ValueError("No document chunks were generated.")

    client = get_embedding_client()

    texts = [chunk["text"] for chunk in chunks]

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts
    )

    embeddings = [
        item.embedding
        for item in sorted(
            response.data,
            key=lambda item: item.index
        )
    ]

    vectors = normalize_vectors(embeddings)

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    return {
        "index": index,
        "chunks": chunks,
        "filename": filename,
        "embedding_model": EMBEDDING_MODEL,
        "vector_count": index.ntotal,
        "dimension": vectors.shape[1]
    }

def retrieve_semantic_chunks(
    question: str,
    semantic_index: Dict[str, Any],
    top_k: int = 5
) -> List[Dict[str, Any]]:

    if not question or not question.strip():
        raise ValueError("Please provide a question.")

    if not semantic_index or "index" not in semantic_index:
        raise ValueError("A valid semantic index is required.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    client = get_embedding_client()

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=[question]
    )

    query_vector = normalize_vectors([
        response.data[0].embedding
    ])

    index = semantic_index["index"]
    chunks = semantic_index["chunks"]

    result_count = min(top_k, index.ntotal)

    scores, indices = index.search(
        query_vector,
        result_count
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx < 0:
            continue

        chunk = chunks[int(idx)]

        results.append({
            **chunk,
            "retrieval_score": float(score),
            "retrieval_method": "FAISS semantic search",
            "filename": semantic_index["filename"]
        })

    return results
