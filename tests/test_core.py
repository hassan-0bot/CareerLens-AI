import itertools
import json
import random
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.db import active, connection, upsert
from app.domain import SKILLS
from app.index import replay
from app.main import app
from app.optimise import Problem
from evaluation.run import reliability


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("CAREERLENS_DB", str(tmp_path / "test.sqlite"))
    monkeypatch.setenv("CAREERLENS_AS_OF", "2026-12-05")
    with TestClient(app) as c:
        c.get("/api/workspace")
        yield c


def test_reliability(client):
    cases = reliability(client)
    assert all(c["status"] == "pass" for c in cases), cases


@pytest.mark.parametrize("seed", range(32))
def test_milp_oracle(seed):
    # Independent oracle counts job coverage directly, without the compressed terms.
    rng = random.Random(seed)
    domain = [
        "SQL",
        "Python",
        "Mathematics",
        "Pandas",
        "Statistics",
        "Optimisation",
        "Docker",
    ]
    owned = set(rng.sample(domain[:3], rng.randrange(4)))
    jobs = []
    for i in range(9):
        must = rng.sample(domain, rng.randrange(1, 4))
        pref = rng.sample(sorted(set(domain) - set(must)), rng.randrange(3))
        jobs.append(
            dict(id=str(i), mandatory=must, preferred=pref, weight=rng.randrange(1, 6))
        )
    hours, cost = rng.randrange(70), rng.randrange(800)
    solver = Problem(jobs, owned, hours, cost)
    best = 0
    for flags in itertools.product([False, True], repeat=len(domain)):
        plan = {s for s, f in zip(domain, flags) if f} - owned
        available = plan | owned
        if any(set(SKILLS[s]["requires"]) - available for s in plan):
            continue
        if (
            sum(SKILLS[s]["hours"] for s in plan) > hours
            or sum(SKILLS[s]["cost"] for s in plan) > cost
        ):
            continue
        score = sum(
            j["weight"]
            * (
                1
                + 0.2
                * len(set(j["preferred"]) & available)
                / max(1, len(j["preferred"]))
            )
            for j in jobs
            if set(j["mandatory"]) <= available
        )
        best = max(score, best)
    results = solver.run()["algorithms"]
    assert results["exact"]["objective"] == pytest.approx(best)
    assert results["exhaustive"]["objective"] == pytest.approx(best)
    assert results["greedy"]["objective"] <= best + 1e-6


def test_session_isolation(client):
    client.post("/api/chat", json={"message": "save CL-001"})
    client.cookies.clear()
    assert (
        client.post("/api/chat", json={"message": "show saved jobs"}).status_code == 401
    )
    client.get("/api/workspace")
    assert (
        client.post("/api/chat", json={"message": "show saved jobs"}).json()["result"]
        == []
    )


def test_market(client):
    r = replay()
    assert (
        r["expired_absent"]
        and r["expired"] not in r["after"]
        and r["before"] != r["after"]
    )
    assert [e["embedded"] for e in r["events"]] == [True, False, False, True, False]


def test_simulator_agrees_with_plan(client):
    post = lambda p, d: client.post("/api/" + p, json=d).json()
    plan = post("optimise", {"hours": 40, "cost": 1000, "filters": {"mode": "Remote"}})[
        "algorithms"
    ]["exact"]
    diff = post(
        "simulate",
        {
            "added": plan["plan"],
            "before": {"mode": "Remote"},
            "after": {"mode": "Remote"},
        },
    )
    assert set(plan["unlocked"]) == {d["id"] for d in diff["changes"] if d["gain"]}
    moved = post(
        "simulate", {"before": {"mode": "Remote"}, "after": {"mode": "On-site"}}
    )
    assert all(r["before"] is None or r["after"] is None for r in moved["changes"])


def test_tool_contract(client):
    messages = [
        {
            "tool_calls": [
                {"function": {"name": "get_job_details", "arguments": {"id": "CL-001"}}}
            ]
        },
        {"content": json.dumps({"job_id": "CL-001", "field": "salary"})},
    ]
    with patch("app.agent.provider", side_effect=messages) as provider:
        data = client.post(
            "/api/chat", json={"mode": "ollama", "message": "what does CL-001 pay?"}
        ).json()
    assert data["evidence"]["value"] == data["result"][0]["salary"]
    assert len(provider.call_args_list[0].args[0]["tools"]) == 7
    assert "records" in provider.call_args_list[1].args[0]["messages"][-1]["content"]


def test_invalid_pdf(client):
    assert (
        client.post(
            "/api/resume", files={"file": ("no.pdf", b"%PDF-invalid")}
        ).status_code
        == 422
    )


def test_empty_target(client):
    a = client.post("/api/optimise", json={"target_ids": []}).json()["algorithms"][
        "exact"
    ]
    assert a["objective"] == 0 and a["plan"] == []


def test_atomic_import(client):
    with pytest.raises(ValueError), connection() as db:
        j = active(db)[0][0]
        upsert(db, dict(j, id="CL-955", company="Rollback fixture"))
        upsert(db, dict(j, mandatory=["Unknown"]))
    with connection() as db:
        assert not db.execute("select 1 from jobs where id='CL-955'").fetchone()


def test_http_validation(client):
    assert (
        client.post("/api/optimise", json={"target_ids": ["CL-999"]}).status_code == 422
    )
    assert (
        client.post("/api/simulate", json={"added": ["Invented skill"]}).status_code
        == 422
    )
    assert client.post("/api/search", json={"weights": [1, 2, 3, 4]}).status_code == 422


def test_feedback_and_pdf_review(client):
    from app.domain import ROOT

    data = client.post(
        "/api/resume",
        files={"file": ("demo.pdf", (ROOT / "data/demo-resume.pdf").read_bytes())},
    ).json()
    assert set(data["skills"]) == {"Mathematics", "Python", "Mechanics"}
    assert data["experience"] == 0
    for value in [True, False]:
        assert (
            client.put(
                "/api/feedback", json={"id": "CL-001", "useful": value}
            ).status_code
            == 200
        )
    with connection() as db:
        assert [r[0] for r in db.execute("SELECT useful FROM feedback")] == [0]


def test_similar_anchor_and_mode_refinement(client):
    def cmd(message):
        return client.post("/api/chat", json={"message": message}).json()["result"]

    original = cmd("Find Python internships")["jobs"][0]["id"]
    similar = cmd("Show me similar jobs")
    assert similar["jobs"] and all(row["id"] != original for row in similar["jobs"])
    filtered = cmd("Remove on-site opportunities")
    assert all(row["mode"] != "On-site" for row in filtered["jobs"])


def test_exclusive_expiry_and_targets(client):
    with connection() as db:
        j = active(db)[0][0]
        upsert(db, dict(j, expires="2026-12-05"))
        assert j["id"] not in {r["id"] for r, _ in active(db)}
    r = client.post(
        "/api/simulate", json={"target_ids": ["CL-002"], "added": ["CFD"]}
    ).json()
    assert [j["id"] for j in r["changes"]] == ["CL-002"]
