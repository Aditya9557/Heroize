import json
import os
from pathlib import Path
from typing import List, Dict
from rank_bm25 import BM25Okapi
import re

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "philosophical_knowledge.json"

class PreferenceRanker:
    def __init__(self, tradition_bonus: float = 2.0, theme_bonus: float = 0.5):
        self.tradition_bonus = tradition_bonus
        self.theme_bonus = theme_bonus

    def rank(self, retrieved: List[Dict], tradition: str = None, themes: List[str] = None) -> List[Dict]:
        """Apply preference bonuses to BM25 results.
        Each retrieved entry is a dict with keys:
            - doc (original record)
            - bm25_score (float)
        Returns a list of enriched dicts sorted by final_score.
        """
        enriched = []
        for entry in retrieved:
            doc = entry["doc"]
            bm25 = entry["bm25_score"]
            trad_match = bool(tradition) and doc.get("tradition", "").lower() == tradition.lower()
            theme_matches = 0
            if themes:
                doc_themes = [t.lower() for t in doc.get("themes", [])]
                theme_matches = sum(1 for t in themes if t.lower() in doc_themes)
            trad_bonus = self.tradition_bonus if trad_match else 0.0
            theme_bonus = self.theme_bonus * theme_matches
            final = bm25 + trad_bonus + theme_bonus
            enriched.append({
                "doc_id": doc.get("id"),
                "bm25_score": bm25,
                "tradition_match": trad_match,
                "theme_match_count": theme_matches,
                "tradition_bonus": trad_bonus,
                "theme_bonus": theme_bonus,
                "final_score": final,
                "record": doc,
            })
        enriched.sort(key=lambda x: x["final_score"], reverse=True)
        return enriched
