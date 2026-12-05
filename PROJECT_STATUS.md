# Project status — 5 December 2026

## Delivered and verified

| Area | Evidence | Scope |
|---|---|---|
| Reproducible startup | Installed requirements-dev.txt into a fresh Python 3.12 virtual environment on Linux; pytest passed | Default CPU-only environment |
| Catalogue and retrieval | 120 synthetic records, 114 active at the fixed snapshot; 12-query labelled benchmark | Lexical, curated concept embeddings and hybrid |
| Scenario integration | The optimiser's unlocked IDs match the simulator in an API regression test; browser transfers the plan across screens | Simulated skill possession and filter changes |
| Optimisation | 32 randomly seeded small instances checked by an independent per-job oracle; exhaustive and MILP tied at 127 in the default studio | Positive rewards, two bounded resources and curated prerequisites |
| Learning graph | NetworkX validates the DAG and orders acquired skills; browser checked all 16 rendered nodes | Pedagogical assumptions |
| Dynamic index | Replay printed changed top-four IDs, deduplication, update, expiry and incremental embedding decisions | JSON imports and isolated simulation |
| Profile and memory | PDF draft parsing, reviewed profile saves, isolated sessions, persisted filters/recent IDs, shortlist and feedback verified | Text PDFs; no OCR |
| Reliability | All 13 conditions in evaluation/results.json passed. Six offline commands matched expected tools and arguments | Scripted cases and offline grammar |
| Regression suite | 44 pytest cases passed, including 32 generated oracle cases | API, model contract, algorithms, import rollback and data handling |
| Browser UI | Headless Chromium exercised planning, applying a scenario, location-mode changes, search, feedback, saving, agent shortlist, graph, dashboard, profile persistence and 390-pixel layout | Linux desktop and mobile viewport; screenshots in docs |
| Handoff | README, formal model, Windows walkthrough, modification exercises, 46 interview questions, résumé bullets, Docker and CI configuration | Private local project |

## Implemented with limited verification

- Ollama native function calls, structured résumé extraction and source-bound evidence selection are implemented. No Ollama service or model weights were present. The live evaluation attempted four requests and returned provider-unavailable errors. The scripted boundary test exercises a successful tool response and a rejected invented citation. Live LLM accuracy, instruction-following and model resistance to untrusted input remain unmeasured.
- The optional local Sentence Transformers adapter supports normalised embeddings and model fingerprinting. No pretrained weights were available. The measured semantic results use the default 25-dimensional concept encoder.
- The app ran on Linux and Chromium. Windows commands are provided; a Windows machine, Docker daemon and hosted GitHub Actions run were unavailable. The fresh install produced dependency deprecation warnings from Starlette's test client. They did not prevent test execution.
- Container and CI configuration are included. No public hosting, production traffic, real job market coverage or employer outcome data.

## Observed failures and interpretation

- Keyword search ranked Business Analytics first on “investigate airflow around a wing”; domain evidence put Thermal Flow first in semantic and hybrid retrieval. Unknown words can still map to zero vectors, creating ID-order ties.
- Greedy reached 107 against an exact 127 on the 40-hour default. Its local bundle choice can leave unusable budget. A solver certificate concerns this mathematical model and these estimates.
- The offline command parser understands a limited set of phrasing. Free-form ambiguity can require an explicit choice or a revised command. The contradiction test covers explicit incompatible work modes, not every natural-language contradiction.
- Many roles repeat across synthetic employers. Family labels and latency measurements on this small catalogue cannot establish generalisation, fairness or scaling to a live jobs feed.

## Next verification steps

Run evaluation.live on the chosen local model, inspect errors by query and retain the model name and quantisation. Benchmark the optional pretrained encoder on independently judged, disjoint listings. Exercise Docker and Windows locally before claiming support from hands-on verification. A public multi-user release would additionally need authentication, retention controls and operational testing.

