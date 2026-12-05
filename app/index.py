"""Atomic JSON import and repeatable market replay on a separate database."""

import argparse
import json
import os
import tempfile
from pathlib import Path

from .db import active, connection, init, upsert
from .domain import DEMO, Filters, Profile
from .ranking import rank


def replay():
    with connection() as db:

        def top():
            return [j["id"] for j in rank(active(db), Profile(**DEMO), Filters())[:4]]

        before = top()
        j = json.loads(
            db.execute("SELECT payload FROM jobs WHERE id=?", (before[0],)).fetchone()[
                0
            ]
        )
        fresh = dict(
            j,
            id="CL-901",
            company="Demo Replay Works",
            title="Applied Mathematics Fellow",
        )
        events = [
            upsert(db, fresh),
            upsert(db, dict(fresh, id="CL-902")),
            upsert(db, dict(fresh, salary=47000)),
            upsert(
                db,
                dict(
                    fresh,
                    description="Optimise numerical integration for engineering models.",
                ),
            ),
            upsert(db, dict(j, expires="2020-01-01")),
        ]
        return dict(
            before=before,
            after=top(),
            expired=j["id"],
            events=events,
            expired_absent=j["id"] not in [r["id"] for r, _ in active(db)],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--import-json", type=Path)
    args = parser.parse_args()
    if args.import_json:
        init()
        with connection() as db:
            print([upsert(db, j) for j in json.loads(args.import_json.read_text())])
    else:
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["CAREERLENS_DB"] = str(Path(tmp) / "replay.sqlite")
            init()
            print(json.dumps(replay(), indent=2))
