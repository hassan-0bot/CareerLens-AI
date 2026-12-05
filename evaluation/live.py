"""Live Ollama evaluation, separately from offline command accuracy."""

import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


def run():
    cases = [
        ("Find remote internships", "search_jobs", {"mode": "Remote"}),
        (
            "Only keep opportunities paying at least 30000",
            "search_jobs",
            {"salary": 30000},
        ),
        ("Compare the first two", "compare_jobs", {}),
        ("Show my profile", "get_candidate_profile", {}),
    ]
    outputs = []
    with (
        tempfile.TemporaryDirectory() as tmp,
        patch.dict(os.environ, {"CAREERLENS_DB": str(Path(tmp) / "test.sqlite")}),
        TestClient(app) as c,
    ):
        c.get("/api/workspace")
        recent = []
        for query, name, args in cases:
            response = c.post("/api/chat", json=dict(message=query, mode="ollama"))
            r = response.json()
            if name == "compare_jobs":
                args = {"ids": recent[:2]}
            valid = response.is_success
            correct = valid and all(
                r.get("arguments", {}).get(k) == v for k, v in args.items()
            )
            result = r.get("result", {})
            jobs = result.get("jobs", []) if isinstance(result, dict) else result
            if r.get("tool") == "search_jobs":
                recent = [j["id"] for j in jobs]
            e = r.get("evidence")
            grounded = (
                any(j["id"] == e["id"] and j[e["field"]] == e["value"] for j in jobs)
                if e
                else None
            )
            outputs.append(
                dict(
                    query=query,
                    valid=valid,
                    tool_ok=r.get("tool") == name,
                    args_ok=correct,
                    grounded=grounded,
                    response=r,
                )
            )
    print(json.dumps(outputs, indent=2))


if __name__ == "__main__":
    run()
