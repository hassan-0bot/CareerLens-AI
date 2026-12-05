"""Shared vocabulary, contracts and a fixed semantic coordinate system."""

import hashlib
import json
import os
import re
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Literal

import networkx as nx
import numpy as np
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

ROOT = Path(__file__).resolve().parents[1]
SKILLS = json.loads((ROOT / "data/skills.json").read_text())
DEMO = json.loads((ROOT / "data/profile.json").read_text())
GRAPH = nx.DiGraph()
for skill, data in SKILLS.items():
    if (
        not isinstance(data["hours"], int)
        or data["hours"] <= 0
        or not isinstance(data["cost"], int)
        or data["cost"] < 0
        or set(data["requires"]) - SKILLS.keys()
    ):
        raise ValueError(f"Invalid hours, cost or prerequisites for {skill}.")
    GRAPH.add_node(skill)
    GRAPH.add_edges_from((p, skill) for p in data["requires"])
if not nx.is_directed_acyclic_graph(GRAPH):
    raise ValueError("Skill prerequisites must form an acyclic graph.")
MODE = Literal["Remote", "Hybrid", "On-site"]
TRACKS = {
    "Structures": "stress load structural analysis stiffness deformation finite element durability",
    "Fluids": "airflow pressure turbulence aerodynamics flow simulation thermal cooling",
    "Analytics": "business insights reporting dashboard tabular analysis data analyst",
    "Decision science": "allocation scheduling logistics operations research optimal planning",
    "Software": "backend services server endpoints application engineering web development",
    "Intelligence": "predictive modelling forecasting machine learning artificial intelligence classification",
    "Dynamics": "motion feedback stability robotics automation controls",
    "Design": "product prototyping drafting manufacturing geometry mechanical design",
    "Scientific computing": "simulation solvers numerical integration differential equations scientific computing",
}


def has(text, phrase):
    return bool(
        re.search(r"(?<!\w)" + re.escape(phrase.lower()) + r"(?!\w)", text.lower())
    )


def extract(text):
    return [
        s for s, d in SKILLS.items() if any(has(text, w) for w in [s, *d["aliases"]])
    ]


def tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - {
        "the",
        "and",
        "for",
        "with",
        "a",
        "in",
        "of",
        "to",
        "me",
        "show",
        "find",
    }


@lru_cache(maxsize=1)
def encoder():
    model_path = os.getenv("CAREERLENS_MODEL_DIR")
    if model_path:
        from sentence_transformers import SentenceTransformer

        folder = Path(model_path).resolve(strict=True)
        digest = hashlib.sha256()
        for file in sorted(p for p in folder.rglob("*") if p.is_file()):
            digest.update(str(file.relative_to(folder)).encode())
            with file.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
        return digest.hexdigest(), SentenceTransformer(
            str(folder), local_files_only=True, trust_remote_code=False
        )
    vocab = json.dumps([SKILLS, TRACKS], sort_keys=True).encode()
    return "concept-v1:" + hashlib.sha256(vocab).hexdigest(), None


def vector(text):
    _, model = encoder()
    if model is not None:
        return np.asarray(
            model.encode(text, normalize_embeddings=True), dtype="float32"
        )

    # Sparse conceptual evidence embedded in a stable dense vector space.
    words = tokens(text)
    found = set(extract(text))
    arr = np.array(
        [float(s in found) for s in SKILLS]
        + [
            min(1, len(words & tokens(name + " " + terms)) / 2)
            for name, terms in TRACKS.items()
        ],
        dtype="float32",
    )
    return arr / max(float(np.linalg.norm(arr)), 1e-9)


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


def known(skills):
    if len(skills) != len(set(skills)) or set(skills) - SKILLS.keys():
        raise ValueError("Use distinct skills from the catalogue.")
    return skills


class Profile(Strict):
    skills: list[str] = Field(max_length=32)
    education: str = Field(default="", max_length=500)
    projects: str = Field(default="", max_length=1500)
    experience: float | None = Field(default=None, ge=0, le=65)
    interest: str = Field(default="", max_length=120)
    preferred_mode: MODE | None = None
    _known = field_validator("skills")(known)


class Filters(Strict):
    query: str = Field(default="", max_length=500)
    location: str = ""
    mode: MODE | None = None
    salary: int | None = Field(default=None, ge=0)
    max_experience: float | None = Field(default=None, ge=0)
    kind: Literal["Internship", "Full-time"] | None = None
    required_skill: str | None = None
    excluded_modes: list[MODE] = Field(default_factory=list, max_length=3)
    method: Literal["keyword", "semantic", "hybrid"] = "hybrid"
    weights: list[float] = Field(
        default=[0.5, 0.3, 0.15, 0.05], min_length=4, max_length=4
    )

    @model_validator(mode="after")
    def valid(self):
        if min(self.weights) < 0 or abs(sum(self.weights) - 1) > 1e-6:
            raise ValueError("Four nonnegative weights must sum to one.")
        if self.mode and self.mode in self.excluded_modes:
            raise ValueError("Work mode also excluded.")
        if self.required_skill:
            known([self.required_skill])
        return self


class Job(Strict):
    id: str = Field(pattern=r"^CL-[0-9]{3,6}$")
    title: str = Field(min_length=1, max_length=120)
    company: str = Field(min_length=1, max_length=120)
    track: str
    location: str
    mode: MODE
    kind: Literal["Internship", "Full-time"]
    salary: int | None = Field(ge=0)
    experience: float | None = Field(ge=0)
    description: str = Field(max_length=3000)
    mandatory: list[str] = Field(min_length=1)
    preferred: list[str]
    desirability: int = Field(ge=1, le=5)
    expires: date
    _known = field_validator("mandatory", "preferred")(known)

    @model_validator(mode="after")
    def valid(self):
        if set(self.mandatory) & set(self.preferred):
            raise ValueError("Overlapping requirements")
        return self


def job_text(j):
    return " ".join(
        [j["title"], j["track"], j["description"], *j["mandatory"], *j["preferred"]]
    )


def learning_order(skills):
    return [s for s in nx.lexicographical_topological_sort(GRAPH) if s in skills]
