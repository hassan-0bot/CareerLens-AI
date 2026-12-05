import hashlib
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import date

import numpy as np

from .domain import ROOT, SKILLS, Job, encoder, job_text, vector


def asof():
    return date.fromisoformat(os.getenv("CAREERLENS_AS_OF", "2026-12-05"))


@contextmanager
def connection():
    db = sqlite3.connect(os.getenv("CAREERLENS_DB", "careerlens.sqlite3"), timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def upsert(db, job):
    j = Job.model_validate(job).model_dump(mode="json")
    identity = "|".join(
        " ".join(j[k].casefold().split())
        for k in ("company", "title", "location", "mode")
    )
    previous = db.execute("SELECT * FROM jobs WHERE id=?", (j["id"],)).fetchone()
    other = db.execute(
        "SELECT id FROM jobs WHERE identity_key=? AND id<>?", (identity, j["id"])
    ).fetchone()
    if other:
        return {"status": "duplicate", "id": other["id"], "embedded": False}
    text = job_text(j)
    digest = hashlib.sha256((encoder()[0] + ":" + text).encode()).hexdigest()
    changed = not previous or previous["text_hash"] != digest
    embedding = vector(text).tobytes() if changed else previous["embedding"]
    db.execute(
        """INSERT INTO jobs VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET identity_key=excluded.identity_key,
    expires=excluded.expires,payload=excluded.payload,text_hash=excluded.text_hash,embedding=excluded.embedding""",
        (j["id"], identity, j["expires"], json.dumps(j), digest, embedding),
    )
    db.execute("DELETE FROM requirements WHERE job=?", (j["id"],))
    db.executemany(
        "INSERT INTO requirements VALUES(?,?,?)",
        [
            (j["id"], s, int(kind == "mandatory"))
            for kind in ("mandatory", "preferred")
            for s in j[kind]
        ],
    )
    return {
        "status": "updated" if previous else "added",
        "id": j["id"],
        "embedded": bool(changed),
    }


def init():
    with connection() as db:
        db.executescript((ROOT / "app/schema.sql").read_text())
        db.execute("BEGIN IMMEDIATE")
        db.executemany("INSERT OR IGNORE INTO skills VALUES(?)", [(s,) for s in SKILLS])
        signature = db.execute(
            "SELECT value FROM metadata WHERE key='encoder'"
        ).fetchone()
        if not signature or signature[0] != encoder()[0]:
            for r in db.execute("SELECT payload FROM jobs").fetchall():
                upsert(db, json.loads(r[0]))
            db.execute(
                "INSERT OR REPLACE INTO metadata VALUES('encoder',?)", (encoder()[0],)
            )
        if not db.execute("SELECT 1 FROM jobs LIMIT 1").fetchone():
            for j in json.loads((ROOT / "data/jobs.json").read_text()):
                upsert(db, j)


def active(db):
    return [
        (json.loads(r["payload"]), np.frombuffer(r["embedding"], dtype="float32"))
        for r in db.execute(
            "SELECT payload,embedding FROM jobs WHERE expires>? ORDER BY id",
            (asof().isoformat(),),
        )
    ]
