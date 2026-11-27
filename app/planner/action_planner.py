import random
from typing import List, Dict

class ActionPlanner:
    """Select up to three practical reflection steps from retrieved records.
    Each record may contain a "practice_steps" list; we take the first step(s) from the highest‑scoring records.
    """

    def select_steps(self, records: List[Dict]) -> List[Dict]:
        steps = []
        for rec in records:
            ps = rec.get("practice_steps", [])
            for step in ps:
                # Expect step to be a dict with title, explanation, instruction
                steps.append(step)
                if len(steps) >= 3:
                    return steps
        return steps
