"""Construct a disposable, task-conditioned graph from authorized Git snapshots."""

from collections import Counter, defaultdict
from datetime import UTC, datetime
from math import dist, exp, log

import igraph as ig
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .model import Recall, Record

DAMPING = 0.68
REGION = {
    "visual-identity": "visual",
    "reference": "visual",
    "preference": "taste",
    "writing-style": "language",
    "procedure": "engineering",
    "hypothesis": "engineering",
    "decision": "engineering",
    "finding": "experience",
    "observation": "experience",
    "handoff": "experience",
    "reflection": "experience",
    "strategy": "strategy",
    "ambition": "ambition",
    "identity": "ambition",
    "project": "project",
    "task": "executive",
    "lesson": "strategy",
}
FOCUS = {
    "exhibit-poster": {"visual", "taste", "language"},
    "visitor-guide": {"language", "experience", "taste"},
    "wayfinding": {"visual", "taste"},
    "technical-report": {"engineering", "language", "visual"},
    "engineering-handoff": {"engineering", "project", "experience", "executive"},
    "planning": {"project", "strategy", "executive", "ambition"},
}
RELATION = {
    "depends-on": 1.0,
    "supports": 0.9,
    "follows": 0.65,
    "documents": 0.55,
    "reference-for": 0.85,
    "illustrates": 0.75,
    "guides": 1.0,
    "motivates": 0.8,
}


def node_id(record):
    return f"{record.ref.scope}/{record.ref.id}"


def eligible(record, request):
    if record.kind not in REGION or record.lifecycle not in {"active", "evidence"}:
        return False
    project = request.project
    membership = record.ref.id if record.kind == "project" else record.project_id
    return not (project and membership and (project.scope, project.id) != (record.ref.scope, membership))


def document(r):
    parts = [r.title, r.body, *r.applies_to]
    for key, value in (r.attributes or {}).items():
        parts.extend([key, value])
    if r.state:
        parts.extend([r.state.summary, r.state.next_action or ""])
    if r.claim:
        parts.extend([r.claim.key, r.claim.value])
    return " ".join(parts)


def lexical_scores(records, task):
    # L2-normalized TF-IDF. Fit on the current eligible corpus only.
    vectorizer = TfidfVectorizer(stop_words="english", sublinear_tf=True)
    try:
        matrix = vectorizer.fit_transform(document(r) for r in records)
    except ValueError as exc:
        if "empty vocabulary" not in str(exc):
            raise
        return np.zeros(len(records))
    return (matrix @ vectorizer.transform([task]).T).toarray().ravel()


def palette_match(query, palette):
    if not query or not palette:
        return 0.0

    def rgb(color):
        return tuple(bytes.fromhex(color[1:]))

    def distance(a, b):
        return sum(min(dist(rgb(x), rgb(y)) for y in b) for x in a) / len(a)

    return exp(-(distance(query, palette) + distance(palette, query)) / 100)


def gate(record, request, at):
    age_days = max(0, (at.astimezone(UTC).date() - record.provenance.recorded_at.astimezone(UTC).date()).days)
    region = REGION[record.kind]
    due = bool(record.review_after_days and age_days > record.review_after_days)
    factors = {}
    if region in FOCUS.get(request.use_case, ()):
        factors["focus"] = 1.6
    if request.use_case and record.applies_to:
        factors["applicability"] = 1.8 if request.use_case in record.applies_to else 0.0
    if record.basis == "hypothesis":
        factors["speculation"] = 0.35
    if region == "experience":
        factors["recency"] = 0.25 + 0.75 * 2 ** (-age_days / 45)
    if record.task_status:
        factors["status"] = {"done": 0.15, "blocked": 1.6, "open": 1.25}[record.task_status]
    if record.state and record.state.stage == "blocked":
        factors["blocker"] = 1.4
    if due:
        factors["review_due"] = 0.5
    if request.project and record.ref == request.project:
        factors["project"] = 1.25
    return factors


def associations(records, corpus, request, gains):
    ids = {node_id(r): i for i, r in enumerate(records)}
    votes = Counter()
    for r in corpus:
        s = r.signal
        if r.kind == "feedback" and s and s.use_case == request.use_case:
            key = (r.ref.scope, s.origin, s.target, s.relation, s.origin_revision, s.target_revision)
            votes[key] += 1 if s.outcome == "helpful" else -1
    edges = []
    for i, r in enumerate(records):
        for link in r.links:
            j = ids.get(f"{r.ref.scope}/{link.target}")
            if j is None or link.relation not in RELATION or i == j:
                continue
            active = not link.contexts or request.use_case in link.contexts
            key = (r.ref.scope, r.ref.id, link.target, link.relation, r.revision, records[j].revision)
            plasticity = 2 ** (max(-3, min(3, votes[key])) / 2)
            strength = link.weight * RELATION[link.relation] * plasticity
            if not active or not gains[i] or not gains[j]:
                strength = 0.0
            edges.append((i, j, link.relation, link.weight, plasticity, strength * gains[j]))
            # Evidence points back to its project. A weaker reverse link makes it discoverable.
            if link.relation in {"documents", "follows", "supports"}:
                edges.append(
                    (j, i, "reverse-" + link.relation, link.weight, plasticity, 0.45 * strength * gains[i])
                )
    # A project can bind matching style records in an explicitly requested second scope.
    # This connection exists for this query only and never writes a foreign ID into Git.
    if request.project and request.use_case:
        project = ids[f"{request.project.scope}/{request.project.id}"]
        for i, record in enumerate(records):
            if (
                record.ref.scope != request.project.scope
                and request.use_case in record.applies_to
                and record.basis == "owner-confirmed"
                and record.kind in {"writing-style", "visual-identity"}
            ):
                edges.append((project, i, "task-context", 0.35, 1.0, 0.35 * gains[i]))
    return edges


def spread(seed, edges, trace):
    """Solve PPR with PRPACK, then independently replay a short prefix for inspection."""
    arcs = [(i, j) for i, j, *_, weight in edges if weight]
    weights = [e[-1] for e in edges if e[-1]]
    graph = ig.Graph(n=len(seed), edges=arcs, directed=True)
    rank = np.array(
        graph.personalized_pagerank(
            damping=DAMPING, reset=seed.tolist(), weights=weights, directed=True, implementation="prpack"
        )
    )
    totals = np.bincount([i for i, _ in arcs], weights=weights, minlength=len(seed))
    probabilities = [weight / totals[i] if weight else 0.0 for i, _, *rest, weight in edges]
    frames = []
    if trace:
        current = seed
        for _ in range(6):
            reset_mass = 1 - DAMPING + DAMPING * current[totals == 0].sum()
            following = reset_mass * seed
            for (i, j, *_), p in zip(edges, probabilities):
                following[j] += current[i] * DAMPING * p
            frames.append(following.tolist())
            current = following
    return rank, probabilities, frames


def routes(seed, edges, probabilities, winners, ids):
    """Most probable single walk from a cue. Cyclic aggregate flow is reported separately."""
    source = len(ids)
    arcs = [(source, i) for i, mass in enumerate(seed) if mass]
    costs = [-log(mass) for mass in seed if mass]
    for (i, j, *_), p in zip(edges, probabilities):
        if p:
            arcs.append((i, j))
            costs.append(-log(DAMPING * p))
    graph = ig.Graph(n=source + 1, edges=arcs, directed=True)
    paths = graph.get_shortest_paths(source, to=winners, weights=costs)
    return [[ids[index] for index in path[1:]] for path in paths]


def activate(corpus: list[Record], request: Recall, at: datetime) -> dict:
    records = sorted((r for r in corpus if eligible(r, request)), key=node_id)
    ids = [node_id(r) for r in records]
    lexical = lexical_scores(records, request.task)
    factors = [gate(r, request, at) for r in records]
    gains = np.array([float(np.prod(list(f.values()))) for f in factors])
    cues = lexical.copy()
    visual = np.zeros(len(records))
    if request.mode != "lexical":
        cues *= gains
        for i, r in enumerate(records):
            if request.use_case and request.use_case in r.applies_to:
                cues[i] += 0.14 * gains[i]
            if request.project == r.ref:
                cues[i] += 0.16 * gains[i]
            if request.palette and REGION[r.kind] == "visual":
                match = palette_match(request.palette, r.palette)
                if match > 0.4 and gains[i]:
                    visual[i] = match
        # An exact palette supplies an unambiguous visual cue. Approximate matches
        # can still receive activation via links, without competing for seed mass.
        if (visual == 1).any():
            visual[visual < 1] = 0
        cues += visual * gains
    seed = cues / cues.sum() if cues.sum() else cues
    graph_mode = request.mode in {"associative", "learned"}
    edges = associations(records, corpus, request, gains) if graph_mode else []
    flags = []
    diagnostic = request.trace and len(records) <= 256
    if request.trace and not diagnostic:
        flags.append("trace_too_large")
    if graph_mode and seed.any():
        rank, probabilities, frames = spread(seed, edges, diagnostic)
    else:
        rank, probabilities, frames = seed, [0.0] * len(edges), []
    scores = rank.copy()
    learned = {}
    if request.mode == "learned" and seed.any():
        from .learning import predict

        learned = predict(request.task)
        for i, r in enumerate(records):
            scores[i] *= 0.5 + learned.get(REGION[r.kind], 0.5)
        scores /= scores.sum()
    order = sorted(
        (i for i, x in enumerate(scores) if x > 1e-12), key=lambda i: (-round(scores[i], 12), ids[i])
    )
    winners = order[: request.limit]
    paths = routes(seed, edges, probabilities, winners, ids) if winners else []
    if not winners:
        flags.append("no_matching_cue")
    elif not lexical.any() and not visual.any():
        flags.append("context_only")
    if any(records[i].basis == "hypothesis" for i in winners):
        flags.append("hypothesis_present")
    if any("review_due" in factors[i] for i in winners):
        flags.append("review_due")
    region_mass = defaultdict(float)
    for r, score in zip(records, scores):
        region_mass[REGION[r.kind]] += float(score)
    result = {
        "mode": request.mode,
        "working_memory": [
            {
                "node": ids[i],
                "region": REGION[records[i].kind],
                "score": float(scores[i]),
                "lexical": float(lexical[i]),
                "seed": float(seed[i]),
                "path": path,
                "gates": factors[i],
            }
            for i, path in zip(winners, paths)
        ],
        "assessment": {"flags": flags, "abstain": not winners, "retained_mass": float(scores[winners].sum())},
        "regional_mass": dict(region_mass),
    }
    if diagnostic:
        result["trace"] = {
            "evaluated_on": at.astimezone(UTC).date().isoformat(),
            "nodes": [
                {
                    "id": name,
                    "title": r.title,
                    "kind": r.kind,
                    "region": REGION[r.kind],
                    "basis": r.basis,
                    "revision": r.revision,
                    "gates": factors[i],
                    "provenance": r.provenance.model_dump(mode="json"),
                    "lexical": float(lexical[i]),
                    "visual_cue": float(visual[i]),
                    "palette": r.palette,
                }
                for i, (name, r) in enumerate(zip(ids, records))
            ],
            "edges": [
                {
                    "from": ids[i],
                    "to": ids[j],
                    "relation": relation,
                    "base": base,
                    "plasticity": multiplier,
                    "weight": float(weight),
                    "p": float(p),
                    "flow": float(DAMPING * rank[i] * p),
                }
                for (i, j, relation, base, multiplier, weight), p in zip(edges, probabilities)
            ],
            "damping": DAMPING,
            "seed": seed.tolist(),
            "rounds": frames,
            "stationary": rank.tolist(),
            "scores": scores.tolist(),
            "learned_region_scores": learned,
        }
    return result
