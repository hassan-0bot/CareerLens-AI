# Defending CareerLens AI

### A one-minute introduction

“I wanted to answer a question I actually face as a mechanical engineering and mathematics student: if I have 40 hours to invest, which skills change my options? I built a local career planning studio around a synthetic job market. It first ranks active jobs and explains which requirements I meet. It then solves a binary integer programme to choose a prerequisite-feasible portfolio within time and spending limits. I can apply that portfolio in a simulator and inspect exactly which job IDs become eligible. In the default scenario the exact and exhaustive methods both reach 127 coverage points, compared with 107 for greedy. I can also inspect the same records through a tool-calling interface. The assumptions, tests and measured limits are included so someone else can challenge the result.”

### A three-minute technical explanation

**First minute.** Walk through CL-001 in the catalogue. Separate the canonical ID, employer metadata and typed requirements. Describe the exclusive expiry check. Explain how cached normalised vectors and lexical overlap supply relevance, then show the four ranked components. Distinguish the user’s soft remote preference from a hard remote filter. A candidate can possess all required skills while lacking the listed years of experience.

**Second minute.** Define one binary acquisition variable per missing skill. Two knapsack-style constraints bound hours and money. Dependencies restrict feasible combinations. Each job pays a base reward only once all mandatory skills are available. Preferred skills contribute an additional capped reward on eligible jobs. Identical missing bundles can share one indicator. Explain the 40-hour comparison and how the simulator reuses the ranking engine. Topological sorting turns the chosen skill set into one valid learning order.

**Third minute.** Describe an actual API transaction: the agent stores recent IDs, then compares two of those active records on a follow-up. Ollama selects a native function; validated arguments meet an allowlisted dispatcher. The generated evidence selector points to an ID and field, and the application supplies the stored value. Explain what was exercised with real HTTP requests, browser actions and scripted model outputs. Live inference still requires local verification. End with the oracle and the failed keyword example. Say where you would collect better evidence before using this with real candidates.

### Suggested live demo

| Time | Action | What the reviewer can verify |
|---|---|---|
| 0:00 | Open Skill investment at 40 h and ₹1,000 | Same target market for all algorithms |
| 0:35 | Inspect the exact plan and greedy comparison | Feasible, different objectives; exhaustive agreement |
| 1:05 | Simulate the plan, then change proposed mode | Real IDs become eligible or leave the filter scope |
| 1:40 | Search “investigate airflow around a wing” and expand a card | Traceable retrieval and component scores |
| 2:15 | Search remote internships, refine pay and compare first two in chat | Stored context and tool arguments |
| 2:55 | Show evaluation ledger and market replay | A failure, measured results and expiration handling |

### Read the code in this order

| Module | Inputs → outputs | What to look for |
|---|---|---|
| data/generate.py, jobs.json, skills.json | Role families and curated prerequisites → deterministic fixtures | Variety, template duplication and synthetic priorities |
| app/domain.py | Structured user or job data → validated objects and vectors | Alias boundaries, explicit missing values and finite weights |
| app/schema.sql, app/db.py | JSON records → relational IDs, requirements and cached vectors | Atomic writes, uniqueness and expiry index |
| app/ranking.py | Active records, profile, filters → ranked evidence or scenario delta | Hard filters, neutral unknowns, complete result-set diff |
| app/optimise.py | Filtered targets and budgets → three plans | Conjunctive rewards, DAG and independent recomputation |
| app/agent.py | User utterance and session → validated tool output | Structured provider requests, bounded calls and ID checks |
| app/main.py | REST requests → domain functions | Session cookies, PDF drafts and response validation |
| app/index.py | JSON import or simulated events → changed index | Duplicate detection and embedding invalidation |
| app/static | Workspace APIs → interactive studio | Trace the same portfolio from solve to scenario |
| evaluation and tests | Fixed queries, generated instances and scripted turns → measured evidence | Separate retrieval, model boundary and browser evidence |

### Technical interview questions

| # | Question | Answer |
|---:|---|---|
| 1 | What decision does the product support? | Selecting additional skills under explicit budgets and quantifying which current opportunities become accessible under a skill-based rule. |
| 2 | What makes the optimisation component different from retrieval? | Retrieval scores a given candidate against each record. Optimisation jointly selects actions that affect many records at once. |
| 3 | Why is maximising the number of matched skills insufficient? | A job with one mandatory requirement still missing contributes no eligibility reward, even if every other skill matches. |
| 4 | What are the decision variables? | Binary variables select unowned skills. Other binary variables activate rewards for completed requirement bundles. |
| 5 | Why is the model linear? | Separate upper-bound inequalities encode each logical AND. Time, cost and the objective are weighted sums. |
| 6 | Why do upper bounds alone encode AND at optimality? | Each reward has positive weight. Setting the indicator to one improves the objective whenever all its constraints permit that value. |
| 7 | How are preferred requirements valued? | Eligible roles get up to 20% additional weight, split equally among the job's preferred skills. |
| 8 | How do acquired and previously owned skills differ? | Owned skills contribute constant availability at zero new cost. Only newly selected skills consume budget and enforce new prerequisite decisions. |
| 9 | What if the candidate already knows an advanced skill? | Accept their stated competence. Requiring retroactive courses would charge for skills the user already has. |
| 10 | Why use a graph? | Directed edges encode learning dependencies, ancestor closure supplies missing prerequisites, and topological ordering gives a valid sequence. |
| 11 | What would a cycle mean? | The curriculum cannot be ordered as specified. Validate the graph and correct the assumption before planning. |
| 12 | Why can greedy lose? | It commits to a bundle with attractive immediate gain per resource. That choice can consume budget needed for a more valuable later combination. |
| 13 | How does greedy handle zero initial gain from single skills? | It evaluates entire reward bundles plus their unmet prerequisites, allowing complementary skills to be added together. |
| 14 | Does greedy have a proved approximation guarantee here? | None is claimed for this multi-budget conjunctive objective and this heuristic. The measured gap is instance-specific. |
| 15 | Why is the exact problem hard? | Ordinary 0–1 knapsack is a special case with one skill per opportunity and one effective budget. |
| 16 | Why enumerate small instances? | A direct scan of feasible subsets supplies a reference optimum; an independent per-job scorer checks compression and modelling errors. |
| 17 | What are strong boundary tests? | Zero budgets, no targets, jobs already covered, unaffordable prerequisites, expired IDs, missing pay and inconsistent explicit filters. |
| 18 | How do you handle multiple optima? | Compare objective values and feasibility. Different equal-reward portfolios can both be correct. |
| 19 | Can a timeout certify the result? | The application reports exact results only when SciPy returns successful optimality status. A timeout becomes an error. |
| 20 | What does cosine similarity measure? | The dot product divided by both norms, measuring directional alignment. Normalised vectors reduce this to a dot product. |
| 21 | What is encoded in the default vector? | Canonical skill evidence and domain vocabulary overlap. A user can inspect the 25 dimensions and edit the vocabulary. |
| 22 | How would MiniLM differ? | A pretrained neural encoder learns contextual representations from training data. The optional local adapter needs weights and its own evaluation. |
| 23 | Why combine lexical and semantic signals? | Lexical retrieval rewards exact terms, while the concept encoder links some aliases and engineering terms. The benchmark measures their mixture. |
| 24 | Is the final compatibility score calibrated? | No. It is a weighted index. Calibrating employment likelihood would require appropriate outcomes, causal caution and independent validation. |
| 25 | How does missing salary affect filtering? | Keep unknown pay on unfiltered results. A specified minimum requires evidence and removes records with unknown pay. |
| 26 | What is a hard versus a soft preference? | A hard mode filter restricts the candidate set. A preferred mode affects the score of remaining records. |
| 27 | How do you compare ranks across unequal sets? | Join old and new results by stable ID. Missing positions indicate entries or exits; compute numerical movement only when both ranks exist. |
| 28 | How do you ensure a fair counterfactual? | Read one active snapshot and rank it twice with the same algorithm. Vary only the supplied skills and filters. |
| 29 | Why use SQLite? | Local transactions, uniqueness, foreign keys and simple deployment suit a small demonstrator. Shared high-write workloads merit a server database. |
| 30 | Which SQL index matters here? | The expiry index supports active-record selection. A skill/job index supports requirement analysis. The session/job composite key prevents duplicate saves. |
| 31 | What happens on a duplicate import? | The same canonical ID can update a record. A conflicting natural key under another ID is reported as a duplicate. |
| 32 | Why hash the embedding input? | Pay edits need no re-encoding. New descriptive text or a different encoder signature requires a compatible replacement vector. |
| 33 | How does RAG work here? | The tool retrieves catalogue facts. A constrained model selects an evidence field from those records, and the server renders the grounded value. |
| 34 | How does native tool calling differ from an intent parser? | The model receives function schemas and returns a structured function call. The offline path uses explicit command rules. |
| 35 | What stops an invented listing? | Active database membership is checked at dispatch and a generated citation must occur in the retrieved result set. |
| 36 | How is memory isolated? | A random HTTP-only cookie identifies one session. Profile, preferences, recent IDs, history and saves are scoped by that key. |
| 37 | What happens to a résumé? | Bounded PDF input is parsed in memory. Only a reviewed profile is stored after an explicit save. |
| 38 | How is untrusted text handled? | Offline extraction reads known terms. Optional model extraction has a fixed schema and no tools. Job evidence uses selected fields and validates citations. This is bounded testing. |
| 39 | What do Precision@5 and Recall@5 tell you? | Precision is relevant results among five returned. Recall is the fraction of all judged relevant results in those five. |
| 40 | What do MRR and nDCG add? | Reciprocal rank rewards finding a first relevant hit early. nDCG discounts later positions against an ideal ranked prefix. |
| 41 | Why can retrieval metrics look optimistic? | Templates repeat across employers and judgments are authored for a small known vocabulary. New titles and independent assessors are better tests. |
| 42 | How would you scale search? | Push structured filters into indexed columns, batch query encoding and benchmark approximate-nearest-neighbour retrieval against exact recall. |
| 43 | How would you scale planning? | Aggregate equivalent bundles, drop irrelevant variables, measure solver gaps, introduce request limits and support asynchronous solves on immutable snapshots. |
| 44 | Which limits matter most before deployment? | Independent relevance judgments, live-model evaluation, access control, data retention, concurrency/load testing and observability. |
| 45 | What engineering analogy helps? | Material selection under a mass and cost budget is similar. A portfolio has interacting choices, constraints and an explicitly defined objective. |
| 46 | How would you model uncertain learning time? | As a future experiment, use time intervals or scenario samples and compare robust feasible plans. Current estimates are deterministic assumptions. |

### Exercises and evidence

Use the [modification lab](docs/WALKTHROUGH.md). Before an interview, predict the effect of one input change, run it, then explain any discrepancy. Practise deriving the three constraints for a two-skill job on paper. Explain why a single role's ranking can fall despite no changes to that role.

### Résumé lines to adapt after reproducing the project

- Built a local career-planning MVP combining hybrid retrieval, explainable ranking and before/after simulations over 120 synthetic job records.
- Implemented prerequisite-aware binary optimisation with SciPy MILP and NetworkX; on the default scenario, exact planning achieved 127 weighted coverage points versus 107 for greedy under the same budgets.
- Validated solver objectives against independent exhaustive enumeration across 32 seeded small instances, with API checks for expiry, session isolation and scenario consistency.
- Integrated schema-validated Ollama tool calling and source-bound evidence selection; tested the provider boundary with scripted responses and measured offline retrieval on 12 labelled queries.

Only use claims you can reproduce and explain. The available results establish behaviour on synthetic fixtures. No production users, live-model accuracy or hiring outcomes were measured.

