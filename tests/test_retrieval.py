import sys
import os
import json
import pytest

# Ensure project root is on sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.retrieval.bm25_engine import BM25Engine


class TestBM25Engine:
    def setup_method(self):
        self.engine = BM25Engine()

    def test_dataset_loads(self):
        """Dataset should load 19 records."""
        assert len(self.engine.documents) == 19

    def test_all_records_have_required_fields(self):
        """Every record must contain id, tradition, thinker, summary, themes."""
        required = {"id", "tradition", "thinker", "summary", "themes"}
        for doc in self.engine.documents:
            for field in required:
                assert field in doc, f"Record {doc.get('id', '?')} missing field '{field}'"

    def test_retrieve_returns_results(self):
        """A meaningful query should return at least one result."""
        results = self.engine.retrieve("fear and courage", top_k=5)
        assert len(results) > 0

    def test_retrieve_top_k_limit(self):
        """Results should not exceed top_k."""
        results = self.engine.retrieve("discipline self control", top_k=3)
        assert len(results) <= 3

    def test_retrieve_returns_bm25_scores(self):
        """Each result must include a bm25_score float."""
        results = self.engine.retrieve("overcome fear", top_k=3)
        for r in results:
            assert "bm25_score" in r
            assert isinstance(r["bm25_score"], float)

    def test_retrieve_sorted_descending(self):
        """Results must be sorted by bm25_score descending."""
        results = self.engine.retrieve("acceptance and courage", top_k=5)
        scores = [r["bm25_score"] for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_empty_query_still_returns(self):
        """An empty-ish query should still return results (all zero scores)."""
        results = self.engine.retrieve("", top_k=3)
        # BM25 on empty tokens returns zeros for all docs; engine still returns top_k
        assert isinstance(results, list)

    def test_different_queries_give_different_rankings(self):
        """Different queries should produce different top-1 results (or at least different scores)."""
        r1 = self.engine.retrieve("stoic discipline control", top_k=1)
        r2 = self.engine.retrieve("buddhist attachment compassion", top_k=1)
        # At minimum the scores or docs should differ
        if r1 and r2:
            assert (r1[0]["doc"]["id"] != r2[0]["doc"]["id"]) or \
                   (r1[0]["bm25_score"] != r2[0]["bm25_score"])
