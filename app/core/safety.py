import os
from typing import List, Dict

RISK_KEYWORDS = [
    "suicide",
    "self-harm",
    "kill yourself",
    "harm anyone",
    "danger",
    "violent",
    "abuse",
]

class SafetyReview:
    def __init__(self):
        self.keywords = RISK_KEYWORDS

    def contains_risk(self, text: str) -> bool:
        lowered = text.lower()
        return any(kw in lowered for kw in self.keywords)
