# Heroize – Personalized Philosophical Guidance

> **CA-2 Research Project** — *A Preference-Aware Framework for Personalized
> Self-Development Through Multi-Philosophical Knowledge Retrieval*

---

## 1. Project Overview

Heroize is a lightweight web application that provides personalized
philosophical guidance. Users enter a question or personal development goal,
select philosophical traditions and themes, and the system:

1. Retrieves relevant philosophical knowledge via **BM25 lexical retrieval**.
2. Reranks results using **configurable preference bonuses** (tradition + themes).
3. Generates a personalized explanation (Groq LLM or deterministic offline).
4. Returns up to three practical reflection steps.

The project runs fully offline without any mandatory API keys.

---

## 2. Technologies

| Layer | Stack |
|-------|-------|
| Backend | Python 3.11, FastAPI 0.95, Uvicorn, Rank-BM25, Pydantic |
| Frontend | React 18, Vite 5, vanilla CSS |
| Data | JSON files, pandas for evaluation |
| AI (optional) | Groq API (Mixtral-8x7B) |
| Testing | pytest, FastAPI TestClient |

---

## 3. Directory Structure

```
Heroize_CA2_Project/
├── app/                          # FastAPI backend
│   ├── main.py                   # Entry point
│   ├── api/routes.py             # All endpoints
│   ├── core/config.py            # Environment settings
│   ├── core/safety.py            # Keyword risk filter
│   ├── retrieval/bm25_engine.py  # BM25 retrieval
│   ├── retrieval/preference_ranker.py  # Preference reranking
│   ├── generation/groq_generator.py    # Online LLM
│   ├── generation/offline_generator.py # Deterministic fallback
│   ├── planner/action_planner.py       # Practice step selection
│   └── services/heroize_service.py     # Orchestration
├── frontend/                     # React + Vite UI
│   ├── src/App.jsx
│   ├── src/components/QueryForm.jsx
│   ├── src/components/ResultPanel.jsx
│   └── src/index.css
├── data/
│   ├── philosophical_knowledge.json    # 19 curated records
│   └── evaluation_scenarios.json       # 16 synthetic scenarios
├── evaluation/
│   ├── evaluate.py               # Evaluation runner
│   ├── metrics.py                # P@3, R@3, MRR, Preference@1
│   └── results/                  # Generated CSV + chart
├── tests/
│   ├── test_retrieval.py
│   ├── test_personalization.py
│   ├── test_generation.py
│   └── test_api.py
├── docs/architecture.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 4. Installation

```bash
cd Heroize_CA2_Project

# Backend (requires Python 3.11)
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd frontend
npm install --legacy-peer-deps
cd ..
```

---

## 5. Configuration (Optional)

```bash
cp .env.example .env
# Edit .env to add GROQ_API_KEY for online LLM generation.
# Without a key the system uses the deterministic offline generator.
```

---

## 6. Running the Application

**Terminal 1 — Backend:**
```bash
source venv/bin/activate
uvicorn app.main:app --port 8000 --reload
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

Open **http://localhost:5173** in your browser.

---

## 7. API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check (`{"status":"ok"}`) |
| GET | `/traditions` | Available philosophical traditions |
| GET | `/themes` | Available themes from the dataset |
| POST | `/retrieve` | BM25 retrieval (baseline or personalized) |
| POST | `/generate` | Full guidance generation |
| GET | `/dataset/info` | Dataset statistics |
| POST | `/evaluate` | Run evaluation and return results |

### Example `/generate` Request

```json
{
  "query": "I want to overcome fear and develop confidence.",
  "tradition": "Stoicism",
  "themes": ["Fear", "Courage"],
  "mode": "personalized",
  "tone": "calm"
}
```

### Example Response (abbreviated)

```json
{
  "generation_mode": "offline (deterministic)",
  "explanation": "Below is a calm, practical explanation...",
  "practice_steps": [
    {"title": "Morning Reflection", "explanation": "...", "instruction": "..."}
  ],
  "retrieved": [ ... ],
  "scores": [
    {"doc_id": "doc1", "bm25_score": 1.23, "tradition_bonus": 2.0,
     "theme_bonus": 1.0, "final_score": 4.23, "tradition_match": true,
     "theme_match_count": 2, "record": {...}}
  ]
}
```

---

## 8. Evaluation

```bash
source venv/bin/activate
python -m evaluation.evaluate
```

This computes Precision@3, Recall@3, MRR, and Preference@1 for both
**baseline BM25** and **personalized BM25** across all 16 scenarios.

Outputs:
- `evaluation/results/metrics.csv` — per-scenario metrics
- `evaluation/results/metrics_chart.html` — visual comparison chart

---

## 9. Testing

```bash
source venv/bin/activate
pytest -q
```

Tests cover: dataset loading, BM25 retrieval, preference ranking, offline
generation, safety review, action planner, and all API endpoints.

---

## 10. Known Limitations

- The offline generator is deterministic but not stylistically rich.
- The safety review is **keyword-based only** — it does NOT replace
  professional clinical assessment or crisis detection.
- The knowledge base contains 19 records for CA-2 scope; production use
  would require a larger, curated dataset.
- Evaluation scenarios are synthetic and clearly identified as such.

---

*Heroize — Preference-Aware Philosophical Guidance System · CA-2 Submission*
