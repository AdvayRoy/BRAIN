"""Paired, deterministic evaluation on authored synthetic tasks. Labels stay outside the engine."""

import json
from math import log2
from pathlib import Path
from statistics import mean

from .cognition import activate
from .model import Recall, Search
from .service import now

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SCOPES = ["harbor", "studio"]
METHODS = ("search", "lexical", "gated", "associative", "learned")


def measures(ranking, relevant):
    hits = [1 / log2(i + 2) for i, node in enumerate(ranking) if node in relevant]
    ideal = sum(1 / log2(i + 2) for i in range(min(3, len(relevant))))
    return {
        "recall@3": len(hits) / len(relevant),
        "mrr@3": next((1 / i for i, node in enumerate(ranking, 1) if node in relevant), 0),
        "ndcg@3": sum(hits) / ideal,
    }


def benchmark(brain, actor):
    repos = [brain.repo(actor, scope) for scope in SCOPES]
    heads = [repo.snapshot() for repo in repos]
    corpus = [r for snapshot in heads for r in snapshot.knowledge().values()]
    tasks = json.loads((FIXTURES / "retrieval.json").read_text())
    at = now()
    for case in tasks:
        request = Recall(scopes=SCOPES, task=case["task"], use_case=case.get("use_case"), limit=3)
        hits = brain.search(actor, Search(scopes=SCOPES, query=request.task, limit=3))["hits"]
        rankings = {"search": [h["ref"]["scope"] + "/" + h["ref"]["id"] for h in hits]}
        for mode in METHODS[1:]:
            result = activate(corpus, request.model_copy(update={"mode": mode}), at)
            rankings[mode] = [item["node"] for item in result["working_memory"]]
        case["rankings"] = rankings
    if any(repo.head() != snapshot.commit for repo, snapshot in zip(repos, heads)):
        raise RuntimeError("benchmark corpus changed during evaluation")
    summary = {}
    for group in ("overall", "direct", "associative", "contextual"):
        cases = [c for c in tasks if c["relevant"] and group in ("overall", c["group"])]
        summary[group] = {"n": len(cases)}
        for method in METHODS:
            metrics = [measures(c["rankings"][method], c["relevant"]) for c in cases]
            summary[group][method] = {k: round(mean(m[k] for m in metrics), 4) for k in metrics[0]}
    negative = [c for c in tasks if not c["relevant"]]
    summary["correct_abstentions"] = {
        "n": len(negative),
        **{m: sum(not c["rankings"][m] for c in negative) for m in METHODS},
    }
    return {"summary": summary, "cases": tasks, "heads": {s.scope: s.commit for s in heads}}
