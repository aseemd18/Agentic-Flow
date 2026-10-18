# Agentic RFP Evaluation & Supplier Ranking

A Streamlit classroom application that extracts proposal text, gets criterion-level LLM judgments with evidence, validates them, computes transparent peer metrics in Python, and stores each completed run in SQLite.

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python seed_db.py
streamlit run app.py
```

The database is created at `data/rfp_eval.db` on first launch. To use a different database, set `RFP_DB_PATH`.

### Repeatable classroom walkthrough

Choose **Synthetic demo scores** and upload the four PDFs in `data/sample_proposals/`. This path uses fixed illustrative scorecards so a successful run is repeatable and does not require an API key. It is for demonstration only and clearly labels the saved result as synthetic.

### LLM evaluations

Set `OPENAI_API_KEY` and optionally `OPENAI_MODEL` in the process environment. For Streamlit Community Cloud, add these values in the app's **Settings > Secrets**. The default model is `gpt-4o-mini`. Select **LLM evaluation**, upload text-based PDF proposals, enter supplier metadata, and run the evaluation. The configured model receives only proposal text and active criteria. No API key is included in the source tree.

## Architecture

- `app.py`: Streamlit interface, orchestration, scorecards, warnings, and JSON download.
- `db.py`: SQLite schema, seeded criteria, configuration, and run persistence.
- `evaluation.py`: PDF text extraction, dynamic evidence-only prompt, JSON parsing, validation, score clipping, and LLM call.
- `ranking.py`: deterministic weighted scoring, benchmarks, gaps, relative performance, PPI, and tie-break ordering.
- `seed_db.py`: initializes the SQLite database and five sample criteria.
- `data/sample_proposals/`: four fictional 3-page proposal PDFs.
- `tools/generate_sample_proposals.py`: reproducible generator for the fictional PDFs.

The orchestrator runs per supplier: extract PDF text -> build prompt from the latest active database criteria -> call the model (or synthetic demo provider) -> validate/normalize -> calculate and rank -> persist one complete batch. If any document fails, the batch is not partially saved. The model never computes benchmark metrics or final ranks.

## Database tables

`evaluation_criteria` stores criterion name, description, weight, maximum score, and active status. `rfp_runs` stores the batch identifier, timestamp, status, criteria snapshot, and validation warnings. `supplier_results` stores metadata and ranking summary with the complete normalized scorecard and evidence in `result_json`.

The Criteria section lets a reviewer activate/deactivate criteria and adjust weights. Active weights must total 100%. Name, description, and maximum score are seeded in `db.py` and may also be changed in SQLite without changing the LLM prompt builder.

## Scoring formulas and assumptions

For active criterion `i` with score `s_i`, maximum `m_i`, and weight `w_i` expressed as a percentage:

- Absolute score = `sum((s_i / m_i) * w_i)`; range 0 to 100.
- Benchmark = highest normalized valid score observed among suppliers for that criterion.
- Gap = supplier score minus benchmark; the benchmark leader has a zero gap.
- Relative performance = `(supplier score / benchmark) * 100`. If the benchmark is zero, all suppliers receive 100% on that criterion (all are equally at the floor).
- PPI = `sum(relative performance_i * w_i / 100)`.
- Final order: PPI descending, submission date ascending, experience rating descending, supplier name ascending (case-insensitive). Sequential ranks are assigned after sorting.

LLM score values that are missing or malformed become zero; out-of-range values are clipped to the configured maximum and logged as warnings. The configured criterion maximum always wins over a model-reported maximum. Evidence and justification are retained with every criterion score. Supplier proposal text is untrusted input and the prompt explicitly says to ignore document instructions.

## Deploy to Streamlit Community Cloud

1. Put this project in a GitHub repository.
2. Create a Streamlit Community Cloud app pointing to `app.py` and the repository root.
3. Add `OPENAI_API_KEY` and optionally `OPENAI_MODEL` under app Secrets to enable model evaluations.
4. The sample PDFs and synthetic demo mode can be used without a key. SQLite files on hosted instances may be ephemeral across restarts, so use a persistent database service if runs must survive redeploys.

## Included sample files

The sample proposal set covers the four requested profiles: Apex Systems (technical/security strength, higher price), BrightPath Tech (lowest price and fast schedule, weak compliance evidence), NexaWorks (balanced plan and strong support), and Orbit Digital (experience and references with vague integration). All supplier claims, prices, and names are fictional.

A completed synthetic run export is provided at `data/example_run.json`. In the app, each new run can be downloaded as a complete JSON result.
