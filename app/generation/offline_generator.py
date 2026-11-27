import random
from typing import List, Dict

class OfflineGenerator:
    """Deterministic fallback generator.
    It simply concatenates the summaries of the top retrieved records and adds
    practice steps. The output is stable across runs.
    """

    def generate(self, query: str, retrieved: List[Dict], tone: str = "calm") -> str:
        # Build a short intro
        intro = f"Below is a {tone}, practical explanation for your query: \"{query}\".\n"
        # Summaries from retrieved records (ordered by final score already)
        summaries = []
        for rec in retrieved:
            summary = rec.get("summary", "")
            if summary:
                summaries.append(f"- {summary}")
        if not summaries:
            body = "No relevant philosophical knowledge could be found."
        else:
            body = "Relevant philosophical insights:\n" + "\n".join(summaries)
        return intro + "\n" + body
