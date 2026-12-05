# CareerLens AI
## An Agentic Career Intelligence and Opportunity Optimisation Engine

A candidate with Python, Mathematics and Mechanics has 40 learning hours and ₹1,000. Which skills would expand their options most? On the bundled market snapshot, the exact optimiser chooses **Pandas, SQL and Statistics**. That portfolio uses 36 estimated hours and ₹200, moves mandatory-skill eligibility from **10 to 38** jobs, and raises weighted coverage from **35 to 127**. A greedy portfolio scores **107**. Open the simulator to inspect all 28 newly eligible job IDs.

![Running skill investment studio](docs/studio.png)

**Start with the optimiser.** The chat interface is a second way to inspect the catalogue. Every rank, scenario delta and solver result comes from stored jobs and deterministic computation. All 120 listings, employers and costs are synthetic. Six listings have expired at the default snapshot of 5 December 2026. A role can be skill-eligible while its experience, location or pay are unsuitable. Hiring probability is outside the model.

### Run on Windows with VS Code

1. Extract the ZIP into a folder you can write to. Open **CareerLens** in VS Code. In Terminal → New Terminal, confirm that `dir` shows `requirements-dev.txt`.
2. Install 64-bit Python **3.12** if needed. In PowerShell run the following commands. Calling the virtual environment directly also works when PowerShell activation scripts are disabled.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

3. Visit **http://127.0.0.1:8000**. The server seeds SQLite on first startup. The fictional profile is preloaded. For interactive request schemas visit **http://127.0.0.1:8000/docs**. Keep the terminal open. Ctrl+C stops the server.
4. Select the virtual environment through VS Code’s *Python: Select Interpreter*. For later commands in this guide, replace `python` with `.\.venv\Scripts\python.exe` if your environment is inactive.

On macOS/Linux use `python3.12 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r requirements-dev.txt`, then `python -m uvicorn app.main:app`. Internet access is needed to install packages. The default application subsequently runs locally without keys, paid inference, downloaded weights or job APIs.

### A five-minute walkthrough

1. **Skill investment** opens with the worked example above. Compare all three algorithms. Set hours to zero and solve again. The original 35 coverage points remain. Restore 40 and solve.
2. Click **Simulate these skills**. Both columns initially use the same target restrictions. Inspect the new IDs and before/after ranks. Switch only the proposed mode to Remote, rerun and inspect rows leaving the market slice. A manually toggled skill represents assumed competence for a counterfactual.
3. **Opportunity index** → search “investigate airflow around a wing”. Compare keyword, semantic and hybrid. Expand a score, inspect components, then save a role. All salary values are INR per month.
4. **Career agent** → offline commands → “Find remote Python internships”, then “Only show ones above ₹30,000”, then “Compare the first two”. Open the tool arguments to inspect what was retained. “Show saved jobs” reads this session’s shortlist. The offline grammar supports a limited set of English commands.
5. Inspect the dependency graph and evaluation ledger. Run `python -m app.index` to replay an addition, duplicate, salary edit, text edit and expiration on a temporary copy. The replay prints the actual top four before and after.
6. **Candidate profile** accepts manual edits or a text PDF. Offline extraction recognises skill aliases, labelled education/projects and explicit years of experience. Review and save the draft. For example, enter the contents of `data/profile.json` manually or use the included fictional PDF. Uploaded bytes stay in memory. Profile fields and typed chat messages persist in the local SQLite database.

![Running scenario comparison](docs/simulator.png)

### Implementation plan and internship fit

The two briefs are consolidated around a single product decision. The database and ranked retrieval feed both what-if experiments and a constrained planning problem. Validated agent calls reuse the same records. The evaluation stage independently checks the optimiser and the tool boundary. Graph and index operations make assumptions and updates inspectable.

| Internship competency | Implementation to inspect |
|---|---|
| Python backends and SQL | FastAPI schemas, SQLite relationships and transactions in app/main.py, app/schema.sql and app/db.py |
| Retrieval and personalisation | Hybrid relevance, explicit filters and score components in app/ranking.py |
| Planning and algorithm design | Bundle greedy, sparse SciPy MILP, exhaustive oracle and topological learning order in app/optimise.py |
| Agent tools, memory and structured outputs | Native Ollama tool definitions, validated dispatcher, persisted session state and source-bound evidence in app/agent.py |
| Reliability on a changing index | Expiration on reads, atomic imports, encoder fingerprints, replay and independent tests |
| Evaluation | Frozen family labels, retrieval metrics, agent fixtures, browser smoke and live-model evaluation command |

### Architecture and data flow

```mermaid
flowchart TD
    U["Browser workspace"] --> A["FastAPI and session"]
    A --> R["Filters and ranking"]
    A --> L["Tool selector"]
    L --> V["Validated dispatcher"]
    V --> R
    R --> D["SQLite jobs and vectors"]
    R --> S["Paired scenarios"]
    R --> O["Integer optimiser"]
    G["Skill prerequisite DAG"] --> O
    V --> E["Retrieved evidence"]
    E --> U
    S --> U
    O --> U
```

The single-process app serves a plain JavaScript frontend and REST API from one origin. This simplifies local launch, cookies and browser testing. Standard sqlite3 provides explicit SQL without ORM overhead. NetworkX supplies the DAG and topological sort. The default encoder uses a closed, interpretable concept vocabulary for a download-free demonstration. A local Sentence Transformers model can replace it. Ollama uses native tool calling through its local HTTP API. These choices keep Python, SQL, embeddings and model boundaries visible in an interview.

### Retrieval and ranking

Hard filters run first. City means the listed employer location even for remote roles. A pay or required-experience ceiling/floor filter excludes unknown values for that field. The required-skill filter matches mandatory requirements. An empty query uses profile interests and skills.

The keyword score is cosine between binary token vectors. The default semantic vector has 16 canonical skill dimensions and nine engineering domain dimensions. Aliases mark skills, and domain term overlap supplies graded evidence. L2 normalisation makes a dot product cosine similarity. The fixed vocabulary handles selected paraphrases and misses unfamiliar vocabulary. Hybrid relevance is 0.35 lexical + 0.65 semantic. The catalogue stores normalised job vectors; queries are encoded at request time.

Final score = **0.50 relevance + 0.30 skill overlap + 0.15 work-mode preference + 0.05 experience compatibility**. Overlap counts each matched mandatory skill at 1 and each preferred skill at 0.5, divided by total requirement weight. Unknown experience and an unspecified mode preference receive 0.5. Known compatible values receive 1, incompatible values 0. An explicit mode filter is hard. These are design weights. Pass four nonnegative weights summing to one in the search API to experiment with sensitivity. Equal scores break ties by job ID.

### Planning mathematics

[Model, proof sketch, complexity and worked example](docs/OPTIMISATION.md). Skill eligibility requires all mandatory skills. Preferred skills add a bounded bonus only on eligible roles. The optimiser uses catalogue priority and optional field emphasis. The retrieval score answers a different question and never becomes a hiring probability.

### API and data management

| Endpoint | Purpose |
|---|---|
| GET /api/workspace | Create/read cookie session, profile, graph and market metadata |
| PUT /api/profile | Validate and save a reviewed profile |
| POST /api/resume | Multipart PDF to draft profile; optional mode=ollama |
| POST /api/search | Filters, retrieval method and ranking weights to active job evidence |
| POST /api/simulate | Paired filters, added skills and optional target IDs to complete rank/eligibility delta |
| POST /api/optimise | Hours, cost, focus, hard filters and optional target IDs to algorithm comparison |
| PUT /api/feedback | Record or revise a session-scoped usefulness signal for an active job |
| POST /api/chat | One message plus offline or ollama mode to validated tool result |
| GET /api/evaluation | Bundled measured benchmark snapshot |

Start with GET /api/workspace before calling a session endpoint. In Swagger UI this sets the browser cookie. Try POST /api/optimise with `{"hours":40,"cost":1000,"filters":{"mode":"Remote"}}`. Search accepts `{"query":"thermal design","weights":[0.5,0.3,0.15,0.05],"method":"hybrid"}`.

To modify a catalogue entry, copy a full record from `data/jobs.json` into a JSON array and run `python -m app.index --import-json changes.json`. A batch is transactional. Source ID identifies edits. A normalised company/title/location/mode key detects duplicate IDs representing a matching role. This conservative key can merge genuinely separate requisitions. Expiry is an **exclusive** ISO date. Set CAREERLENS_AS_OF explicitly to replay a different date. Salary-only edits reuse vectors. Embedding text or model signature changes invalidate them. Changing the default date to today could expire the entire fixed seed.

### Optional genuine LLM and pretrained embeddings

1. Install Ollama locally and download a tool-capable model with `ollama pull qwen3:4b`. Start the Ollama service. The default HTTP address is http://127.0.0.1:11434. Set OLLAMA_MODEL and OLLAMA_HOST in the shell before starting CareerLens if using another model or port. Local hardware and downloads determine latency.
2. In **Career agent**, select **ollama**. A first model invocation receives explicit function schemas, recent IDs, session filters and bounded history. One validated tool executes. For returned job records, a second constrained invocation chooses a verified ID and evidence field. The server renders the database value. Résumé extraction can separately request schema-constrained JSON from the same provider.
3. Run `python -m evaluation.live` to inspect actual tool/argument validity and citation results on your model. The bundled quality numbers cover offline commands and scripted provider tests. The build environment lacked a running model.
4. To try MiniLM, install `sentence-transformers` in a separate environment with the core dependencies and download a full local copy of sentence-transformers/all-MiniLM-L6-v2. Point CAREERLENS_MODEL_DIR to that model directory, use a separate CAREERLENS_DB, and restart. The adapter hashes model files, normalises outputs and forbids remote model code. The shipped benchmark uses the default concept encoder. Pretrained weights and accuracy have not been verified in this build.

### Evaluation and limits

```sh
python -m pytest -q
python -m evaluation.run
python -m app.index
```

| Measured on 12 authored queries and 114 active synthetic records | Precision@5 | Recall@5 | MRR | nDCG@5 |
|---|---:|---:|---:|---:|
| Keyword | .783 | .359 | .848 | .796 |
| Concept semantic | .700 | .317 | .778 | .713 |
| Hybrid | .950 | .451 | 1.000 | .963 |

Labels in evaluation/queries.json were assigned by role family independently of ranking scores. These are author-defined synthetic judgments with repeated job templates and no external human panel. Metrics isolate retrieval using weights [1,0,0,0]. Timing measures the in-process rank call after data loading. The JSON ledger includes raw mean latencies, solver runtimes and feasible objectives at several catalogue sizes. Single-run timings include warm-up effects and do not establish production throughput. Hybrid ranked first on this fixture. Keyword search put Business Analytics first for “investigate airflow around a wing” because of literal token overlap. Default semantic ranked Thermal Flow first from domain evidence. The vague “run simulations” can fall back to ID order when no vocabulary matches.

The offline dispatcher matched 6/6 expected tool selections and argument objects on six scripted commands. Thirteen separate reliability cases test errors, missing data, memory, untrusted text and feasibility. Thirty-two randomly generated small instances compare the MILP against an independently written per-job brute-force objective. See [current verification status](PROJECT_STATUS.md) for limitations. For browser reproduction install `playwright==1.62.0`, run `python -m playwright install chromium`, then `python -m tests.browser_smoke`. Alternatively set CHROMIUM_BIN to a Chromium executable.

### Containers, local deployment and troubleshooting

`docker compose up --build` starts the frontend and backend together on localhost:8000 with SQLite on a named volume. Stop with `docker compose down`. Container and hosted CI execution were unavailable during verification. For a private server, mount a persistent writable /state, operate one app instance and terminate HTTPS at a reverse proxy. Public deployment would need authentication, retention/deletion controls, rate limiting, request limits and operational monitoring. Nothing has been published.

| Symptom | Diagnosis and action |
|---|---|
| pip reports no matching wheel | Verify 64-bit Python 3.12 and select the corresponding VS Code interpreter. |
| Address already in use | Use --port 8001 and open that port. |
| Empty matches | Clear strict salary, city or experience filters and check the snapshot date. |
| PDF produces no text | Image-only PDFs require OCR externally or manual profile entry. |
| Local model unavailable | Check ollama list, the selected model and host reachability from the backend. Containers use their own network namespace. |
| Seed changes absent | Startup preserves existing entries. Import updated records or use a fresh CAREERLENS_DB for a separate demo. |
| SQLite cannot open database | Start in the extracted folder or set CAREERLENS_DB to a writable absolute path. |

### Research and sources

Career Launch documents TF-IDF matching and explainable gaps. The resume-screening-system notebook documents sentence embeddings and cosine ranking. These informed the comparison baseline. CareerLens adds budgeted portfolio selection, paired market scenarios and solver verification. No source implementation was copied. [Career Launch](https://github.com/ladHarsh/Career-Launch) · [Resume screening system](https://github.com/samsonthomas999/resume-screening-system)

Implementation references: [SciPy MILP](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html) · [NetworkX DAG algorithms](https://networkx.org/documentation/stable/reference/algorithms/dag.html) · [Ollama tools](https://docs.ollama.com/capabilities/tool-calling) · [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs) · [Sentence Transformers](https://www.sbert.net/docs/package_reference/sentence_transformer/model.html).

Continue with [the interview guide](INTERVIEW_GUIDE.md) and [the beginner modification lab](docs/WALKTHROUGH.md).

