# LLM eval harness for a claims-style RAG assistant

A small, runnable lab that evaluates an LLM answering health-insurance claim questions,
using **DeepEval** (pytest-style LLM evals) and **RAGAS** (RAG retrieval + generation metrics).
All data is synthetic: four policy clauses and one claim (`claims_fixtures.py`).

## What it tests

| File | What it does |
|---|---|
| `test_claims_eval.py` | DeepEval: Faithfulness, Hallucination and a custom G-Eval rubric ("payout matches policy"). Includes **seeded hallucinations** (an invented fee, an excluded service marked as covered) that must fail, to prove the evals catch bad answers. |
| `rag_eval.py` | A tiny keyword retriever + LLM answer over the policy clauses, scored with RAGAS context precision, context recall and faithfulness against a golden Q&A set. |
| `conftest.py` | Throttles the run to stay under the free-tier judge rate limit (15 requests/min). |

Judge and generator: `gemini-3.5-flash-lite` (free tier) through DeepEval's Gemini integration and Gemini's OpenAI-compatible endpoint.

## Results

**DeepEval:** 3/3 passed. The correct answer scored 1.0 on Faithfulness, Hallucination and the payout rubric.
Both seeded hallucinations failed the payout rubric, as intended.

**RAGAS: same inputs, 3 runs, temperature 0**

| Run | Context precision | Context recall | Faithfulness | Faithfulness, Q1 |
|---|---|---|---|---|
| 1 | 0.83 | 1.0 | 0.92 | 0.75 |
| 2 | 0.83 | 1.0 | 1.0 | 1.0 |
| 3 | 0.83 | 1.0 | 1.0 | 1.0 |

**RAGAS: retriever top-2 vs top-1**

| | top-2 | top-1 |
|---|---|---|
| Context precision | 0.83 | 0.67 |
| Context recall | 1.0 | 0.67 (0.0 on the cosmetic-exclusion question) |
| Faithfulness | 1.0 | 1.0 |

## What I learned

- **LLM-judged scores vary run to run.** Faithfulness on one question went 0.75 → 1.0 → 1.0 with identical inputs at temperature 0. Gate releases on repeated runs or a pass rate, not a single run. Keep deterministic checks (exact payout amounts) separate from judged ones.
- **Test retrieval and generation separately.** With top-1 retrieval, recall dropped to 0 on one question while faithfulness stayed 1.0: the model was faithful to the wrong document. A faithfulness-only gate would have passed it.
- **Verify a metric before trusting its threshold.** In this DeepEval version `HallucinationMetric` changed direction (1 = no contradiction, threshold is a minimum). My original `threshold=0.3` would have passed answers only 30% consistent with the source. I checked against a known-bad answer (score 0.0) and moved the threshold to 0.8.
- **The judge is a dependency.** The free tier returned 429 (rate limit) and 503 (overloaded). In CI, retry with backoff and report "judge unavailable" as inconclusive rather than as a failed answer.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY=...   GOOGLE_API_KEY=$GEMINI_API_KEY
deepeval set-gemini --model="gemini-3.5-flash-lite" --prompt-api-key
deepeval test run test_claims_eval.py
python rag_eval.py
```
