import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.retrieval.bm25_engine import BM25Engine
from app.retrieval.preference_ranker import PreferenceRanker


class TestPreferenceRanker:
    def setup_method(self):
        self.engine = BM25Engine()
        self.ranker = PreferenceRanker(tradition_bonus=2.0, theme_bonus=0.5)

    def _get_raw(self, query, top_k=5):
        return self.engine.retrieve(query, top_k=top_k)

    def test_tradition_bonus_applied(self):
        """Matching tradition should add tradition_bonus to final_score."""
        raw = self._get_raw("fear and courage")
        ranked = self.ranker.rank(raw, tradition="Stoicism", themes=[])
        for r in ranked:
            if r["tradition_match"]:
                assert r["tradition_bonus"] == 2.0
                assert r["final_score"] == r["bm25_score"] + 2.0 + r["theme_bonus"]
            else:
                assert r["tradition_bonus"] == 0.0

    def test_theme_bonus_applied(self):
        """Matching themes should add theme_bonus per matching theme."""
        raw = self._get_raw("fear and courage")
        ranked = self.ranker.rank(raw, tradition=None, themes=["Fear", "Courage"])
        for r in ranked:
            doc_themes = [t.lower() for t in r["record"].get("themes", [])]
            expected_count = sum(1 for t in ["Fear", "Courage"] if t.lower() in doc_themes)
            assert r["theme_match_count"] == expected_count
            assert r["theme_bonus"] == pytest.approx(0.5 * expected_count)

    def test_personalized_reranks_vs_baseline(self):
        """Personalized ranking with preferences should differ from baseline order."""
        raw = self._get_raw("fear", top_k=5)
        baseline_ids = [r["doc"]["id"] for r in raw]
        ranked = self.ranker.rank(raw, tradition="Stoicism", themes=["Acceptance"])
        personalized_ids = [r["doc_id"] for r in ranked]
        # With Stoicism and Acceptance preference, Stoic docs with Acceptance jump ahead
        assert personalized_ids != baseline_ids
        assert ranked[0]["tradition_match"] is True

    def test_no_preferences_preserves_bm25_order(self):
        """With no tradition or themes, final_score should equal bm25_score."""
        raw = self._get_raw("discipline and self control")
        ranked = self.ranker.rank(raw, tradition=None, themes=[])
        for r in ranked:
            assert r["final_score"] == pytest.approx(r["bm25_score"])
            assert r["tradition_bonus"] == 0.0
            assert r["theme_bonus"] == 0.0

    def test_all_enriched_fields_present(self):
        """Ranked results must have all required enriched fields."""
        raw = self._get_raw("awareness practice")
        ranked = self.ranker.rank(raw, tradition="Vedanta", themes=["Awareness"])
        required = {"doc_id", "bm25_score", "tradition_match", "theme_match_count",
                     "tradition_bonus", "theme_bonus", "final_score", "record"}
        for r in ranked:
            for field in required:
                assert field in r, f"Missing field: {field}"

    def test_ranked_sorted_by_final_score(self):
        """Results should be sorted descending by final_score."""
        raw = self._get_raw("purpose and meaning")
        ranked = self.ranker.rank(raw, tradition="Existentialism", themes=["Purpose"])
        scores = [r["final_score"] for r in ranked]
        assert scores == sorted(scores, reverse=True)

    def test_tradition_case_insensitive(self):
        """Tradition matching should be case insensitive."""
        raw = self._get_raw("fear")
        ranked_upper = self.ranker.rank(raw, tradition="STOICISM", themes=[])
        ranked_lower = self.ranker.rank(raw, tradition="stoicism", themes=[])
        for ru, rl in zip(ranked_upper, ranked_lower):
            assert ru["tradition_match"] == rl["tradition_match"]
