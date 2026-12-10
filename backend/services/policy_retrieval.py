
import re
from collections import Counter

def split_into_chunks(text, chunk_size=1800, overlap=250):

    if not text:
        return []

    chunks = []

    start = 0
    chunk_id = 1

    while start < len(text):

        end = min(start + chunk_size, len(text))

        chunk = text[start:end].strip()

        if chunk:
            chunks.append({
                "chunk_id": f"CH{chunk_id}",
                "text": chunk,
                "start_char": start,
                "end_char": end
            })

            chunk_id += 1

        if end >= len(text):
            break

        start = end - overlap

    return chunks

def tokenize(text):

    words = re.findall(
        r"\b[a-zA-Z0-9]+\b",
        text.lower()
    )

    stop_words = {
        "the", "and", "for", "that", "this",
        "with", "from", "what", "when", "where",
        "which", "who", "how", "are", "was",
        "were", "will", "would", "could", "should",
        "can", "has", "have", "had", "does",
        "did", "its", "into", "about", "their",
        "them", "they", "there", "then", "than",
        "you", "your", "our", "not", "but",
        "also", "all", "any", "more", "most"
    }

    return [
        word for word in words
        if word not in stop_words and len(word) > 2
    ]

def retrieve_relevant_chunks(
    question,
    document_text,
    top_k=5
):

    chunks = split_into_chunks(document_text)

    question_words = set(tokenize(question))

    if not question_words:
        return []

    scored_chunks = []

    for chunk in chunks:

        chunk_words = tokenize(chunk["text"])

        word_counts = Counter(chunk_words)

        overlap = sum(
            word_counts[word]
            for word in question_words
        )

        unique_overlap = len(
            question_words.intersection(set(chunk_words))
        )

        score = overlap + (unique_overlap * 2)

        if score > 0:

            scored_chunks.append({
                **chunk,
                "retrieval_score": score
            })

    scored_chunks.sort(
        key=lambda item: item["retrieval_score"],
        reverse=True
    )

    return scored_chunks[:top_k]
