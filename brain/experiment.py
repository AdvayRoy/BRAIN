"""Rebuild the synthetic benchmark, real Git handoff and offline Observatory snapshots."""

import argparse
import json
import os
import statistics
import subprocess
import sys
from pathlib import Path

from .auth import Auth, load_settings, token_from
from .model import Advance, Consolidate, ContextRequest, Feedback, Recall, Review
from .replica import fast_forward, provision
from .repository import ScopeRepository, bundle
from .service import Brain
from .synthetic import seed

PROJECT = {"scope": "harbor", "id": "harborlight"}
STIMULUS = "Check tail latency against the Pier nine measurements"


def session(home, name):
    settings = load_settings(home)
    actor = Auth(settings).authenticate("Bearer " + token_from(home / "clients" / f"{name}.token"))
    if not actor:
        raise RuntimeError("missing synthetic identity")
    return Brain(home, settings), actor


def worker(home, name):
    """Independent worker process. Its only input is the new single-scope replica."""
    brain, actor = session(home, name)
    recall = brain.recall(
        actor,
        Recall(task=STIMULUS, scopes=["harbor"], project=PROJECT, use_case="engineering-handoff", limit=8),
    )
    memory = {item["record"]["ref"]["id"]: item["record"] for item in recall["working_memory"]}
    samples = json.loads(memory["bench-series"]["claim"]["value"])
    gate = int(memory["cue-latency-decision"]["claim"]["value"])
    project = memory["harborlight"]
    maximum = max(samples)
    evidence = {
        "title": "Peak replay duration",
        "body": f"Maximum of {len(samples)} samples was {maximum} ms.",
        "source": f"synthetic:{name}/bench-series@1",
        "claim": {"key": "peak-ms", "value": str(maximum)},
    }
    result = {
        "actor": name,
        "read_head": recall["heads"]["harbor"],
        "recalled": list(memory),
        "maximum_ms": maximum,
        "gate_ms": gate,
    }
    if name == "agent-a":
        median = statistics.median(samples)
        state = {
            "stage": "running",
            "summary": f"Median {median} ms. Independent tail check pending.",
            "next_action": "Verify the maximum against the decision.",
        }
        extra = {
            "handoff": {
                "title": "Second pass requested",
                "body": "Independently check the peak.",
                "source": "synthetic:review-request",
            }
        }
        result["median_ms"] = median
    else:
        context = brain.context(actor, ContextRequest(project=PROJECT))
        handoff = next(r for r in context["related"] if r["kind"] == "handoff")
        prior = next(
            r for r in context["related"] if r["kind"] == "finding" and r["provenance"]["actor"] == "agent-a"
        )
        if not any(link["target"] == prior["ref"]["id"] for link in handoff["links"]):
            raise RuntimeError("handoff lost its evidence")
        evidence["follows"] = prior["ref"]["id"]
        result["verified_handoff"] = handoff["ref"]
        count = sum(value > gate for value in samples)
        result["exceedances"] = count
        state = {
            "stage": "blocked" if count else "complete",
            "summary": f"{count} of {len(samples)} events exceeded {gate} ms.",
        }
        extra = {
            "tasks": [
                {
                    "id": "replay-check",
                    "expected_revision": memory["replay-check"]["revision"],
                    "status": "done",
                }
            ]
        }
    result["receipt"] = brain.advance_project(
        actor,
        Advance(
            project=PROJECT,
            request_id="replay-analysis",
            expected_revision=project["revision"],
            state=state,
            finding=evidence,
            **extra,
        ),
    )
    if name == "agent-b":
        candidate = brain.consolidate(
            actor, Consolidate(project=PROJECT, request_id="combine-peaks", key="peak-ms")
        )
        result["proposal"] = candidate["changed"][0]["ref"]
    return result


def snapshot(brain, actor, task, use_case, title, **options):
    request = Recall(
        scopes=["harbor", "studio"],
        task=task,
        use_case=use_case,
        trace=True,
        limit=6,
        project=PROJECT,
        **options,
    )
    return {
        "title": title,
        "task": task,
        "use_case": use_case,
        "request": request.model_dump(mode="json"),
        **brain.recall(actor, request),
    }


def handoff(root, brain, owner):
    authority = brain.repo(owner, "harbor")
    log = []

    def epoch(title):
        log.append(snapshot(brain, owner, STIMULUS, "engineering-handoff", title))

    epoch("Initial brief")
    workers = []
    for name in ("agent-a", "agent-b"):
        replica = root / name
        base = provision(replica, authority.repo, "harbor", name, ["contribute", "advance"])
        process = subprocess.run(
            [sys.executable, "-m", "brain.experiment", "--home", str(replica), "--worker", name],
            check=True,
            capture_output=True,
            text=True,
            timeout=90,
        )
        output = json.loads(process.stdout)
        if base != output["read_head"]:
            raise RuntimeError("worker did not start from the accepted commit")
        output["accepted_head"] = fast_forward(authority, ScopeRepository(replica, "harbor").repo)
        workers.append(output)
        epoch("A · Measured" if name == "agent-a" else "B · Verified")
    brain.review(
        owner,
        Review(
            proposal=workers[-1]["proposal"],
            request_id="review-peak",
            decision="approve",
            reason="Both calculations agree on the same fixture.",
        ),
    )
    epoch("Reviewed lesson")
    feedback = Feedback(
        scope="harbor",
        request_id="highlight-source",
        signal={
            "origin": "bench-series",
            "target": "cue-latency-decision",
            "origin_revision": 1,
            "target_revision": 1,
            "relation": "depends-on",
            "use_case": "engineering-handoff",
            "outcome": "helpful",
        },
        reason="Judging this series required the exact acceptance rule.",
    )
    receipt = brain.feedback(owner, feedback)
    epoch("Feedback")
    if brain.feedback(owner, feedback) != receipt or log[-1]["heads"]["harbor"] != authority.head():
        raise RuntimeError("retry appended a second judgment")
    final = root / "rebuild"
    provision(final, authority.repo, "harbor", "verifier", [])
    independent, observer = session(final, "verifier")
    request = Recall(scopes=["harbor"], task=STIMULUS, use_case="engineering-handoff", trace=True)
    if independent.recall(observer, request) != brain.recall(owner, request):
        raise RuntimeError("a clean replica failed to reproduce recall")
    changes = []
    for frame in log[-2:]:
        edge = next(
            e
            for e in frame["trace"]["edges"]
            if e["from"] == "harbor/bench-series" and e["relation"] == "depends-on"
        )
        names = [node["id"] for node in frame["trace"]["nodes"]]
        changes.append(
            {
                "head": frame["heads"]["harbor"],
                "edge": edge,
                "target_mass": frame["trace"]["stationary"][names.index(edge["to"])],
            }
        )
    if changes[1]["target_mass"] <= changes[0]["target_mass"]:
        raise RuntimeError("the helpful judgment did not raise the associated record's activation")
    return {
        "workers": workers,
        "epochs": log,
        "feedback_effect": changes,
        "rebuild_equal": True,
        "stage": authority.snapshot().knowledge()["harborlight"].state.stage,
    }


def experiment(root):
    from .benchmark import benchmark

    root.mkdir(mode=0o700)
    home = root / "accepted"
    seed(home)
    brain, owner = session(home, "owner")
    evaluation = benchmark(brain, owner)
    tasks = [
        snapshot(brain, owner, "Why wait to book a second room?", "planning", "Expansion decision"),
        snapshot(brain, owner, "Retrieve the fogged glass proof", "exhibit-poster", "Exhibit poster"),
        snapshot(brain, owner, "Prepare the dock display", "technical-report", "Technical report"),
        snapshot(
            brain,
            owner,
            "Match this palette",
            "wayfinding",
            "Palette match",
            palette=["#151c29", "#ff6033", "#fff2d9"],
        ),
        snapshot(brain, owner, "Find the glove trial and its potential cause", None, "Field observation"),
        snapshot(
            brain,
            owner,
            "Verify the tail measurements",
            "engineering-handoff",
            "Neural reranking",
            mode="learned",
        ),
    ]
    return {
        "synthetic": True,
        "benchmark": evaluation,
        "tasks": tasks,
        "handoff": handoff(root, brain, owner),
    }


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", required=True, type=Path, help="new experiment directory")
    parser.add_argument("--worker", choices=["agent-a", "agent-b"], help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(args.home, args.worker)))
        return
    report = experiment(args.home)
    for scope in ("harbor", "studio"):
        bundle(ScopeRepository(args.home / "accepted", scope), args.home / f"{scope}.bundle")
    (args.home / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    from .observatory import render

    render(report, args.home / "observatory.html")
    print(
        json.dumps(
            {
                "benchmark": report["benchmark"]["summary"],
                "workers": report["handoff"]["workers"],
                "feedback": report["handoff"]["feedback_effect"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
