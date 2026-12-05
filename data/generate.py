"""Rebuild the fictional catalogue deterministically. No scraped or live jobs."""

import json
from pathlib import Path

roles = [
    (
        "Structural Simulation",
        "Structures",
        "Mechanics FEA",
        "CAD",
        "Evaluate stress and deformation under cyclic loading.",
    ),
    (
        "Thermal Flow",
        "Fluids",
        "CFD Python",
        "Numerical_methods",
        "Investigate cooling channels and pressure loss.",
    ),
    (
        "Business Analytics",
        "Analytics",
        "SQL Pandas",
        "Statistics",
        "Build reporting tables and investigate changes in demand.",
    ),
    (
        "Operations Research",
        "Decision science",
        "Optimisation Python",
        "SQL",
        "Allocate scarce resources across production schedules.",
    ),
    (
        "Backend Systems",
        "Software",
        "FastAPI Python",
        "Docker",
        "Build web services to serve engineering data.",
    ),
    (
        "Predictive Maintenance",
        "Intelligence",
        "Machine_learning Pandas",
        "Docker",
        "Predict equipment faults using sensor measurements.",
    ),
    (
        "Robotics Control",
        "Dynamics",
        "Control_systems Mathematics",
        "Python",
        "Tune feedback loops for precision motion.",
    ),
    (
        "Mechanical Design",
        "Design",
        "CAD Mechanics",
        "FEA",
        "Prototype mechanisms and prepare manufacturing drawings.",
    ),
    (
        "Scientific Computing",
        "Scientific computing",
        "Numerical_methods Python",
        "Mathematics",
        "Implement differential equation solvers and validate convergence.",
    ),
    (
        "Engineering Analysis",
        "Structures",
        "Mathematics Mechanics",
        "Python",
        "Estimate structural loads using equilibrium and energy methods.",
    ),
    (
        "Data Engineering",
        "Software",
        "Python SQL",
        "Docker",
        "Design database pipelines for factory telemetry.",
    ),
    (
        "Statistical Modelling",
        "Analytics",
        "Statistics Mathematics",
        "Pandas",
        "Estimate uncertainty in production quality measurements.",
    ),
]


def skills(line):
    return [s.replace("_", " ") for s in line.split()]


def build():
    out = []
    companies = [
        "Northline Instruments",
        "Vela Works",
        "Kestrel Dynamics",
        "Arcwell Labs",
        "Indus Motion",
        "Tern Systems",
        "Pioneer Metric",
        "Copperfield Design",
        "Morrow Machines",
        "Eastbank Research",
    ]
    for i, company in enumerate(companies):
        for r, (title, track, mandatory, preferred, desc) in enumerate(roles):
            n = i * len(roles) + r + 1
            m, p = skills(mandatory), skills(preferred)
            if i % 4 == 3 and p:
                m, p = m + p, []
            kind = "Full-time" if i % 4 == 2 else "Internship"
            out.append(
                dict(
                    id=f"CL-{n:03}",
                    title=title + (" Intern" if kind == "Internship" else " Associate"),
                    company=company,
                    track=track,
                    location=["Bengaluru", "Pune", "Gurugram", "Chennai"][(i + r) % 4],
                    mode=["Remote", "Hybrid", "On-site"][(i + 2 * r) % 3],
                    kind=kind,
                    salary=None if n % 9 == 0 else (18 + (n * 7) % 51) * 1000,
                    experience=None
                    if n % 7 == 0
                    else (1 if kind == "Full-time" else 0),
                    description=desc,
                    mandatory=m,
                    preferred=p,
                    desirability=1 + (r + i) % 5,
                    expires="2026-11-30" if n % 19 == 0 else "2027-06-30",
                )
            )
    return out


if __name__ == "__main__":
    Path(__file__).with_name("jobs.json").write_text(json.dumps(build(), indent=2))
