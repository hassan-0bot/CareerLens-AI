import math

from .domain import Filters, Profile, job_text, tokens, vector


def rank(records, profile: Profile, f: Filters):
    skills = set(profile.skills)
    query = f.query or " ".join([profile.interest, *profile.skills])
    q = vector(query)
    words = tokens(query)
    output = []
    for j, v in records:
        if j["mode"] in f.excluded_modes:
            continue
        if (
            f.mode
            and j["mode"] != f.mode
            or f.location
            and j["location"].casefold() != f.location.casefold()
        ):
            continue
        if (
            f.kind
            and j["kind"] != f.kind
            or f.required_skill
            and f.required_skill not in j["mandatory"]
        ):
            continue
        if f.salary is not None and (j["salary"] is None or j["salary"] < f.salary):
            continue
        if f.max_experience is not None and (
            j["experience"] is None or j["experience"] > f.max_experience
        ):
            continue
        doc = tokens(job_text(j))
        lex = len(words & doc) / math.sqrt(max(1, len(words) * len(doc)))
        sem = min(1, max(0, float(q @ v)))
        rel = {"keyword": lex, "semantic": sem, "hybrid": 0.35 * lex + 0.65 * sem}[
            f.method
        ]
        must = set(j["mandatory"])
        pref = set(j["preferred"])
        overlap = (len(must & skills) + 0.5 * len(pref & skills)) / (
            len(must) + 0.5 * len(pref)
        )
        preference = (
            0.5
            if not profile.preferred_mode
            else float(j["mode"] == profile.preferred_mode)
        )
        exp = (
            0.5
            if j["experience"] is None or profile.experience is None
            else float(profile.experience >= j["experience"])
        )
        parts = dict(
            relevance=rel, skills=overlap, preference=preference, experience=exp
        )
        score = sum(w * x for w, x in zip(f.weights, parts.values()))
        output.append(
            dict(
                **j,
                score=score,
                parts=parts,
                matched=sorted((must | pref) & skills),
                missing=sorted(must - skills),
                preferred_missing=sorted(pref - skills),
                eligible=must <= skills,
            )
        )
    return sorted(output, key=lambda j: (-j["score"], j["id"]))


def simulate(records, profile, before, after, added):
    a = rank(records, profile, before)
    b = rank(
        records,
        profile.model_copy(update={"skills": sorted(set(profile.skills) | set(added))}),
        after,
    )

    def index(rows):
        return {j["id"]: (i, j) for i, j in enumerate(rows, 1)}

    old, new = index(a), index(b)
    delta = []
    for key in dict.fromkeys([*new, *old]):
        i, x = old.get(key, (None, {}))
        k, y = new.get(key, (None, {}))
        delta.append(
            dict(
                id=key,
                title=(y or x)["title"],
                before=i,
                after=k,
                score_before=x.get("score"),
                score_after=y.get("score"),
                gain=bool(y.get("eligible") and not x.get("eligible")),
                lost=bool(x.get("eligible") and not y.get("eligible")),
                missing=y.get("missing"),
                previous_gaps=x.get("missing"),
                movement=i - k if i and k else None,
            )
        )
    return dict(
        before=sum(j["eligible"] for j in a),
        after=sum(j["eligible"] for j in b),
        changes=delta,
    )
