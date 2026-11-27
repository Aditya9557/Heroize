import json
from typing import List, Dict


def precision_at_k(retrieved_ids: List[str], relevant_ids: List[str], k: int = 3) -> float:
    """Fraction of top-k retrieved docs that are relevant."""
    top_k = retrieved_ids[:k]
    if not top_k:
        return 0.0
    return len(set(top_k) & set(relevant_ids)) / k


def recall_at_k(retrieved_ids: List[str], relevant_ids: List[str], k: int = 3) -> float:
    """Fraction of relevant docs found in top-k retrieved."""
    top_k = retrieved_ids[:k]
    if not relevant_ids:
        return 0.0
    return len(set(top_k) & set(relevant_ids)) / len(relevant_ids)


def mean_reciprocal_rank(retrieved_ids: List[str], relevant_ids: List[str]) -> float:
    """Reciprocal rank of the first relevant doc in the retrieved list."""
    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in relevant_ids:
            return 1.0 / rank
    return 0.0


def preference_at_1(retrieved: List[Dict], expected_tradition: str, expected_themes: List[str]) -> float:
    """1.0 if the top-1 result matches the expected tradition AND at least one expected theme."""
    if not retrieved:
        return 0.0
    top = retrieved[0]
    record = top.get("record", {})
    trad_match = record.get("tradition", "").lower() == expected_tradition.lower()
    doc_themes = [t.lower() for t in record.get("themes", [])]
    theme_match = any(t.lower() in doc_themes for t in expected_themes)
    return 1.0 if (trad_match and theme_match) else 0.0
