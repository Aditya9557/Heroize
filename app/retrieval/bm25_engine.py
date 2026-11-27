import json
import os
from pathlib import Path
from typing import List, Dict
from rank_bm25 import BM25Okapi
import re

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "philosophical_knowledge.json"

class BM25Engine:
    def __init__(self):
        self.documents: List[Dict] = []
        self.corpus_tokens: List[List[str]] = []
        self.bm25 = None
        self._load_data()
        self._prepare_corpus()

    def _load_data(self):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

    def _tokenize(self, text: str) -> List[str]:
        # simple whitespace & punctuation tokenization, lowercased
        text = re.sub(r"[\W_]+", " ", text.lower())
        return text.split()

    def _prepare_corpus(self):
        self.corpus_tokens = [self._tokenize(doc.get("summary", "")) for doc in self.documents]
        self.bm25 = BM25Okapi(self.corpus_tokens)

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        query_tokens = self._tokenize(query)
        scores = self.bm25.get_scores(query_tokens)
        # pair each doc with its BM25 score
        scored_docs = [
            {"doc": doc, "bm25_score": float(score)}
            for doc, score in zip(self.documents, scores)
        ]
        # sort descending by score
        scored_docs.sort(key=lambda x: x["bm25_score"], reverse=True)
        return scored_docs[:top_k]
