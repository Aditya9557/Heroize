# Heroize — Architecture

## System Overview

Heroize is a **preference-aware philosophical guidance system** composed of a
Python FastAPI backend and a React + Vite frontend.

```
┌────────────────────────────────────────────────────────────────────┐
│                        React + Vite (port 5173)                    │
│  ┌────────────┐  ┌──────────────┐  ┌───────────────────────────┐   │
│  │ QueryForm  │→ │  App.jsx     │→ │ ResultPanel               │   │
│  │ (input)    │  │ (fetch /api) │  │ (explanation, steps,      │   │
│  └────────────┘  └──────┬───────┘  │  sources, score table)    │   │
│                         │          └───────────────────────────┘   │
└─────────────────────────┼──────────────────────────────────────────┘
              Vite proxy  │  /api/* → localhost:8000/*
┌─────────────────────────┼──────────────────────────────────────────┐
│                   FastAPI (port 8000)                              │
│                         │                                          │
│  ┌──────────────────────▼──────────────────────────────────────┐   │
│  │                 HeroizeService                              │   │
│  │  1. SafetyReview  → keyword risk filter                     │   │
│  │  2. BM25Engine    → lexical retrieval (rank-bm25)           │   │
│  │  3. PreferenceRanker → tradition & theme bonus reranking    │   │
│  │  4. Generator     → Groq (online) or Offline (deterministic)│   │
│  │  5. ActionPlanner → select ≤3 practice steps                │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                    │
│  Data: data/philosophical_knowledge.json (19 records)              │
│        data/evaluation_scenarios.json   (16 scenarios)             │
└────────────────────────────────────────────────────────────────────┘
```

## Module Descriptions

| Module | File | Purpose |
|--------|------|---------|
| **Config** | `app/core/config.py` | Loads `.env`, exposes `GROQ_API_KEY`, bonus weights |
| **Safety** | `app/core/safety.py` | Keyword-based risk term detection (prototype) |
| **BM25 Engine** | `app/retrieval/bm25_engine.py` | Loads knowledge JSON, tokenizes, builds BM25Okapi index, retrieves top-k |
| **Preference Ranker** | `app/retrieval/preference_ranker.py` | Adds configurable tradition/theme bonuses: `final = bm25 + trad_bonus + theme_bonus` |
| **Groq Generator** | `app/generation/groq_generator.py` | Calls Groq Chat API with retrieved context (online mode) |
| **Offline Generator** | `app/generation/offline_generator.py` | Concatenates top summaries deterministically (offline mode) |
| **Action Planner** | `app/planner/action_planner.py` | Selects up to 3 `practice_steps` from top records |
| **Service** | `app/services/heroize_service.py` | Orchestrates the full pipeline |
| **Routes** | `app/api/routes.py` | FastAPI endpoints: `/health`, `/traditions`, `/themes`, `/retrieve`, `/generate`, `/dataset/info`, `/evaluate` |

## Scoring Formula

```
Final Score = BM25 Score + Tradition Bonus (default 2.0) + Theme Bonus (0.5 × matching themes)
```

- Tradition bonus is applied when the document's tradition matches the user's preference (case-insensitive).
- Theme bonus is applied per matching theme.
- With no preferences, the system degrades gracefully to pure BM25 ranking.

## Evaluation

The evaluation script (`evaluation/evaluate.py`) runs all 16 scenarios in both
`baseline` and `personalized` modes, computing:

- **Precision@3** — fraction of top-3 results that are relevant
- **Recall@3** — fraction of relevant docs found in top-3
- **MRR** — reciprocal rank of first relevant result
- **Preference@1** — whether top-1 matches expected tradition+theme

Results are written to `evaluation/results/metrics.csv` and
`evaluation/results/metrics_chart.html`.

## Security / Safety Disclaimer

The keyword-based safety review is a **basic prototype safeguard**. It is NOT a
clinical assessment, comprehensive crisis detection system, or replacement for
professional mental health support.
