import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.generation.offline_generator import OfflineGenerator
from app.core.safety import SafetyReview
from app.planner.action_planner import ActionPlanner


class TestOfflineGenerator:
    def setup_method(self):
        self.gen = OfflineGenerator()

    def test_generates_text(self):
        """Should return non-empty string."""
        docs = [{"summary": "Stoics teach control.", "practice_steps": []}]
        result = self.gen.generate("How to handle fear?", docs, "calm")
        assert isinstance(result, str)
        assert len(result) > 20

    def test_includes_summary_content(self):
        """Generated text should include content from retrieved summaries."""
        docs = [{"summary": "Mindfulness helps observe fear as fleeting.", "practice_steps": []}]
        result = self.gen.generate("How to deal with fear?", docs, "calm")
        assert "Mindfulness" in result or "mindfulness" in result.lower()

    def test_handles_empty_docs(self):
        """Should handle case with no retrieved documents gracefully."""
        result = self.gen.generate("test query", [], "calm")
        assert isinstance(result, str)
        assert "no relevant" in result.lower() or len(result) > 0

    def test_deterministic_output(self):
        """Same input should always produce the same output (deterministic)."""
        docs = [{"summary": "Accept your fate.", "practice_steps": []}]
        r1 = self.gen.generate("accept fate", docs, "calm")
        r2 = self.gen.generate("accept fate", docs, "calm")
        assert r1 == r2


class TestSafetyReview:
    def setup_method(self):
        self.safety = SafetyReview()

    def test_safe_query(self):
        assert not self.safety.contains_risk("I want to develop confidence")

    def test_risky_query_suicide(self):
        assert self.safety.contains_risk("I want to commit suicide")

    def test_risky_query_self_harm(self):
        assert self.safety.contains_risk("thinking about self-harm")

    def test_case_insensitive(self):
        assert self.safety.contains_risk("I feel like I need to HARM ANYONE around me")


class TestActionPlanner:
    def setup_method(self):
        self.planner = ActionPlanner()

    def test_selects_up_to_three(self):
        docs = [
            {"practice_steps": [
                {"title": "Step A", "explanation": "...", "instruction": "..."},
                {"title": "Step B", "explanation": "...", "instruction": "..."},
            ]},
            {"practice_steps": [
                {"title": "Step C", "explanation": "...", "instruction": "..."},
                {"title": "Step D", "explanation": "...", "instruction": "..."},
            ]},
        ]
        steps = self.planner.select_steps(docs)
        assert len(steps) == 3

    def test_handles_empty(self):
        steps = self.planner.select_steps([])
        assert steps == []

    def test_fewer_than_three(self):
        docs = [{"practice_steps": [{"title": "Only", "explanation": "x", "instruction": "y"}]}]
        steps = self.planner.select_steps(docs)
        assert len(steps) == 1
