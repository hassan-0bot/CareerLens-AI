"""Binary planning over a filtered snapshot. Rewards accrue only on eligible roles."""

import itertools
from time import perf_counter

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from .domain import GRAPH, SKILLS, learning_order


class Problem:
    def __init__(self, jobs, owned, hours, cost):
        self.jobs = jobs
        self.owned = set(owned)
        self.hours, self.cost = hours, cost
        relevant = set().union(*(set(j["mandatory"] + j["preferred"]) for j in jobs))
        self.skills = sorted(self.closure(relevant))
        # Compress identical requirement sets. A preferred skill earns 20% / |P|.
        terms = {}
        for j in jobs:
            mandatory = frozenset(j["mandatory"]) - self.owned
            weight = j["weight"]
            terms[mandatory] = terms.get(mandatory, 0) + weight
            for s in j["preferred"]:
                key = mandatory | (set([s]) - self.owned)
                terms[key] = terms.get(key, 0) + 0.2 * weight / len(j["preferred"])
        self.terms = terms

    def closure(self, skills):
        needed = set(skills) - self.owned
        for s in list(needed):
            for p in GRAPH.predecessors(s):
                if p not in self.owned:
                    needed.update(self.closure([p]))
        return needed

    def usage(self, plan):
        return tuple(sum(SKILLS[s][k] for s in plan) for k in ("hours", "cost"))

    def feasible(self, plan):
        h, c = self.usage(plan)
        return h <= self.hours and c <= self.cost and self.closure(plan) == set(plan)

    def value(self, plan):
        return sum(w for need, w in self.terms.items() if need <= plan)

    def exact(self):
        if not self.skills:
            return set()
        idx = {s: i for i, s in enumerate(self.skills)}
        terms = [(t, w) for t, w in self.terms.items() if t]
        n = len(idx) + len(terms)
        ri, ci, val, limits = [], [], [], []

        def row(coeff, bound):
            for col, v in coeff.items():
                ri.append(len(limits))
                ci.append(col)
                val.append(v)
            limits.append(bound)

        for field, limit in [("hours", self.hours), ("cost", self.cost)]:
            row({i: SKILLS[s][field] for s, i in idx.items()}, limit)
        for s, i in idx.items():
            for p in GRAPH.predecessors(s):
                if p not in self.owned:
                    row({i: 1, idx[p]: -1}, 0)
        for k, (need, _) in enumerate(terms, len(idx)):
            for s in need:
                row({k: 1, idx[s]: -1}, 0)
        matrix = coo_matrix((val, (ri, ci)), shape=(len(limits), n)).tocsr()
        result = milp(
            [0] * len(idx) + [-w for _, w in terms],
            integrality=np.ones(n),
            bounds=Bounds(0, 1),
            constraints=LinearConstraint(matrix, -np.inf, limits),
            options={"mip_rel_gap": 0, "time_limit": 20},
        )
        if not result.success:
            raise ValueError("Solver did not certify optimality within its limit.")
        chosen = {s for s, i in idx.items() if result.x[i] > 0.5}
        if not np.isclose(
            self.value(chosen), -result.fun + self.terms.get(frozenset(), 0)
        ):
            raise ArithmeticError("Objective reconstruction failed.")
        # Drop redundant selections without changing coverage.
        for s in reversed(learning_order(chosen)):
            smaller = chosen - {s}
            if (
                self.feasible(smaller)
                and abs(self.value(smaller) - self.value(chosen)) < 1e-8
            ):
                chosen = smaller
        return chosen

    def greedy(self):
        chosen = set()
        while True:
            best = None
            for term in self.terms:
                candidate = self.closure(chosen | term)
                if candidate == chosen or not self.feasible(candidate):
                    continue
                gain = self.value(candidate) - self.value(chosen)
                h, c = self.usage(candidate - chosen)
                ratio = gain / (h / max(1, self.hours) + c / max(1, self.cost))
                if gain > 1e-8 and (best is None or ratio > best[0]):
                    best = (ratio, candidate)
            if best is None:
                return chosen
            chosen = best[1]

    def exhaustive(self):
        if len(self.skills) > 14:
            raise ValueError("Enumeration limited to 14 unknown skills.")
        best = set()
        for n in range(1, len(self.skills) + 1):
            for subset in itertools.combinations(self.skills, n):
                candidate = set(subset)
                if (
                    self.feasible(candidate)
                    and self.value(candidate) > self.value(best) + 1e-8
                ):
                    best = candidate
        return best

    def run(self, methods=("greedy", "exact", "exhaustive")):
        results = {}
        for name in methods:
            if name == "exhaustive" and len(self.skills) > 14:
                continue
            t = perf_counter()
            plan = getattr(self, name)()
            elapsed = 1000 * (perf_counter() - t)
            if not self.feasible(plan):
                raise ArithmeticError("Infeasible learning plan.")
            h, c = self.usage(plan)
            unlocked = [
                j["id"]
                for j in self.jobs
                if set(j["mandatory"]) <= self.owned | plan
                and not set(j["mandatory"]) <= self.owned
            ]
            results[name] = dict(
                plan=learning_order(plan),
                objective=round(self.value(plan), 6),
                hours=h,
                cost=c,
                runtime_ms=elapsed,
                feasible=True,
                unlocked=unlocked,
            )
        return dict(
            algorithms=results,
            baseline=round(self.value(set()), 6),
            jobs=len(self.jobs),
            unknown=len(self.skills),
        )


def problem(rows, owned, hours, cost, focus=""):
    return Problem(
        [
            dict(j, weight=j["desirability"] * (2 if focus == j["track"] else 1))
            for j in rows
        ],
        owned,
        hours,
        cost,
    )
