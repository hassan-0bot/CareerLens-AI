# The skill investment model

### Start with one job

Suppose a role needs Python and SQL, prefers Docker and carries priority 4. A candidate with Python earns zero points for that job until they add SQL. SQL brings the job into the eligible set for 4 points. If the candidate also knows Docker it earns 4.8. Learning Docker alone earns nothing on this role. This complementarity is why ranking individual missing skills by popularity can fail.

### Variables, constraints and objective

Fix a single active catalogue snapshot and a target set J after hard filters. Let O be the owned skills. For job j, Mⱼ and Pⱼ are disjoint mandatory and preferred sets. Each job has a positive synthetic priority from 1 to 5, optionally doubled for the selected target field to obtain wⱼ. Let xₛ be binary acquisition of an unowned skill and aₛ be availability: aₛ = 1 for owned skills and xₛ otherwise. Select from mentioned skills and their prerequisite closure. Existing competencies are taken as given.

For estimated hours hₛ, monetary costs cₛ and budgets H and C:

- Σ hₛ xₛ ≤ H and Σ cₛ xₛ ≤ C.
- xₛ ≤ aₚ for every prerequisite edge p → s of a newly acquired skill.
- Binary eligibility yⱼ ≤ aₛ for all s in Mⱼ.
- Binary preferred-credit zⱼₚ ≤ yⱼ and zⱼₚ ≤ aₚ for each p in Pⱼ.

Maximise the sum over jobs of **wⱼ yⱼ + (0.2 wⱼ / |Pⱼ|) Σₚ zⱼₚ**. Empty preferred sets have zero bonus. All coefficients are positive, so maximisation makes each credit indicator 1 whenever allowed. Negative rewards would require lower-bound constraints to enforce equivalence. Reported coverage includes already-eligible jobs. Subtract the fixed baseline for improvement. Count newly eligible job IDs separately.

### What the code solves

A base reward is earned for possessing Mⱼ. Each preferred increment is earned for possessing the union Mⱼ ∪ {p}. Remove owned skills from each such set and sum weights for identical sets. A fully satisfied empty requirement contributes a constant. For each remaining distinct set T, introduce binary bₜ with bₜ ≤ xₛ for every s in T. Maximise Σ Wₜ bₜ plus the constant. For any feasible skill vector both formulations pay the same reward term by term. The compression reduces repeated constraints across similar postings.

For a minimisation API pass negative rewards and sparse linear inequalities to SciPy/HiGHS. The solver requires a successful optimality status with zero requested relative gap. A timeout raises an error. Reconstruct the objective from the selected skills and check the budgets and prerequisite closure again. Remove selections that make no difference to the objective when feasible. Multiple portfolios can tie. The output supplies one optimal portfolio; it does not promise the globally cheapest among all ties.

### Algorithms

| Algorithm | Decision rule | Cost and caveat |
|---|---|---|
| Bundle greedy | Try each reward bundle with all still-missing prerequisites. Select the greatest positive marginal gain per normalised incremental budget consumption. Repeat until no feasible improvement. | At most n additions or bundle rounds. Each round scans bundles, recomputes closure and scores the candidate against the reward sets. Early profitable choices may block a better combination. |
| Exact MILP | Jointly choose binary skill and reward indicators with both budgets and DAG constraints. | Worst-case exponential. With one budget, one skill per job and no prerequisites, the problem contains 0–1 knapsack. Sparse matrices and aggregation help for the synthetic catalogue. |
| Exhaustive search | Enumerate subsets, reject infeasible ones and retain the largest feasible score. | 2ⁿ candidate subsets, with additional polynomial scoring/checking per subset. Explicitly capped at 14 unowned relevant skills in the app. |

The denominator used by greedy is Δhours / max(1,H) + Δcost / max(1,C). Costs are nonnegative and every skill has positive hours. Time is treated as additive individual effort. No shared course discounts, confidence intervals or parallel study. Within a feasible plan the returned topological order is instructional; several orders can be valid.

### Worked experiment

The base profile knows Python, Mathematics and Mechanics. At 40 hours and ₹1,000:

| Method | Added portfolio | Hours | INR | Newly eligible | Weighted coverage |
|---|---|---:|---:|---:|---:|
| No acquisition | — | 0 | 0 | 0 | 35 |
| Greedy | FastAPI, Pandas, SQL | 32 | 0 | 24 | 107 |
| MILP | Pandas, SQL, Statistics | 36 | 200 | 28 | 127 |
| Enumeration | Pandas, SQL, Statistics | 36 | 200 | 28 | 127 |

At these inputs greedy loses 20 points. Some budget remains because the next rewarding feasible bundle does not fit. Cutting the rupee limit to zero rules out Statistics at its current estimated cost. Re-solve before explaining the resulting plan. These comparisons quantify this model of a fixed market. They provide no evidence about time to mastery, interview success, real demand or employer decisions.

### Prerequisite assumptions and validation

The directed edges in data/skills.json are **curated pedagogical assumptions**. For example, Pandas follows Python, FEA follows Mechanics and CAD, and CFD follows Fluid mechanics. CAD before FEA models a geometry-first training path. Other curricula can differ. NetworkX checks acyclicity at startup. An owned skill need not force users to claim its entire documented background. New acquisitions require each unowned prerequisite recursively.

The app enumeration shares reward aggregation with the MILP. To catch a common modelling bug, tests/test_core.py also enumerates raw skill subsets and computes each eligible job’s score directly. It samples known skills, budgets, preferred sets and mandatory bundles across 32 seeded instances. An API test passes the exact portfolio into the simulator and compares unlocked IDs. This checks agreement between the optimisation and ranking modules.

