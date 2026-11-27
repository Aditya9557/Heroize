import json
from pathlib import Path
from typing import List, Dict, Any

from app.retrieval.bm25_engine import BM25Engine
from app.retrieval.preference_ranker import PreferenceRanker
from app.generation.groq_generator import GroqGenerator
from app.generation.offline_generator import OfflineGenerator
from app.planner.action_planner import ActionPlanner
from app.core.safety import SafetyReview
from app.core.config import settings


class HeroizeService:
    def __init__(self):
        self.bm25_engine = BM25Engine()
        self.ranker = PreferenceRanker(
            tradition_bonus=settings.TRADITION_BONUS,
            theme_bonus=settings.THEME_BONUS,
        )
        self.groq = GroqGenerator()
        self.offline = OfflineGenerator()
        self.planner = ActionPlanner()
        self.safety = SafetyReview()

    def _docs(self) -> List[Dict]:
        return self.bm25_engine.documents

    def get_available_traditions(self) -> List[str]:
        return sorted({d.get("tradition", "") for d in self._docs() if d.get("tradition")})

    def get_available_themes(self) -> List[str]:
        themes = set()
        for d in self._docs():
            themes.update(d.get("themes", []))
        return sorted(themes)

    def dataset_statistics(self) -> Dict[str, Any]:
        docs = self._docs()
        return {
            "record_count": len(docs),
            "traditions": self.get_available_traditions(),
            "themes": self.get_available_themes(),
        }

    def retrieve(self, query: str, tradition: str = None,
                 themes: List[str] = None, mode: str = "personalized") -> List[Dict]:
        if not query or not query.strip():
            raise ValueError("Query must not be empty")
        raw = self.bm25_engine.retrieve(query, top_k=settings.MAX_RESULTS)
        if mode == "baseline":
            return [
                {
                    "doc_id": e["doc"].get("id"),
                    "bm25_score": e["bm25_score"],
                    "tradition_match": False,
                    "theme_match_count": 0,
                    "tradition_bonus": 0.0,
                    "theme_bonus": 0.0,
                    "final_score": e["bm25_score"],
                    "record": e["doc"],
                }
                for e in raw
            ]
        return self.ranker.rank(raw, tradition=tradition, themes=themes or [])

    def generate_guidance(self, query: str, tradition: str = None,
                          themes: List[str] = None, tone: str = "calm",
                          mode: str = "personalized") -> Dict:
        if self.safety.contains_risk(query):
            raise ValueError("Your query contains terms that require professional support. "
                             "Please reach out to a qualified counsellor.")
        retrieved = self.retrieve(query, tradition, themes, mode)
        docs = [r["record"] for r in retrieved]

        if settings.GROQ_API_KEY:
            explanation = self.groq.generate(query, tradition, themes or [], docs, tone)
            gen_mode = "online (Groq)"
        else:
            explanation = self.offline.generate(query, docs, tone)
            gen_mode = "offline (deterministic)"

        steps = self.planner.select_steps(docs[:3])
        return {
            "generation_mode": gen_mode,
            "explanation": explanation,
            "practice_steps": steps,
            "retrieved": docs,
            "scores": retrieved,
        }
