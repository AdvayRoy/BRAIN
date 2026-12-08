"""Integration invariants for graph computation, learning and serverless exchange."""

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from brain.benchmark import benchmark
from brain.cognition import activate
from brain.experiment import PROJECT, handoff, session
from brain.learning import train
from brain.model import Capture, Consolidate, Feedback, Get, Propose, Recall, Review, Search
from brain.observatory import render
from brain.replica import fast_forward, provision
from brain.repository import ScopeRepository
from brain.service import Problem, now
from brain.synthetic import seed


def signal(outcome="helpful", request_id="feedback-test"):
    return Feedback(
        request_id=request_id,
        scope="harbor",
        reason="Private reviewer rationale",
        signal={
            "origin": "bench-series",
            "target": "cue-latency-decision",
            "origin_revision": 1,
            "target_revision": 1,
            "relation": "depends-on",
            "outcome": outcome,
            "use_case": "engineering-handoff",
        },
    )


def observation(name, value):
    return Capture(
        request_id=name,
        scope="harbor",
        project_id="harborlight",
        evidence={
            "title": "Bench peak",
            "body": "Synthetic check",
            "source": "synthetic:lab",
            "claim": {"key": "peak-ms", "value": value},
        },
    )


class ConnectomeTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.home = self.root / "accepted"
        seed(self.home)
        self.brain, self.owner = session(self.home, "owner")
        self.a = session(self.home, "agent-a")[1]
        self.b = session(self.home, "agent-b")[1]
        self.repo = self.brain.repo(self.a, "harbor")

    def recall(self, task="Pier nine", scopes=None, **options):
        return self.brain.recall(
            self.a, Recall(scopes=scopes or ["harbor"], task=task, trace=True, **options)
        )

    def test_stationary_flow_matches_solver_and_real_multihop_path(self):
        result = self.recall(limit=12)
        self.assertEqual(result, self.recall(limit=12))
        trace = result["trace"]
        for vector in [trace["seed"], *trace["rounds"], trace["stationary"]]:
            self.assertAlmostEqual(sum(vector), 1)
        incoming = {n["id"]: 0.0 for n in trace["nodes"]}
        for e in trace["edges"]:
            incoming[e["to"]] += e["flow"]
        restart = 1 - sum(incoming.values())
        for i, n in enumerate(trace["nodes"]):
            self.assertAlmostEqual(trace["stationary"][i], incoming[n["id"]] + restart * trace["seed"][i])
        target = next(x for x in result["working_memory"] if x["node"] == "harbor/replay-protocol")
        self.assertEqual(target["lexical"], 0)
        self.assertGreaterEqual(len(target["path"]), 3)
        self.assertEqual(target["path"][0], "harbor/bench-series")

    def test_authorization_precedes_loading_and_proposals_have_no_influence(self):
        with (
            patch.object(self.repo, "snapshot", side_effect=AssertionError("read before auth")),
            self.assertRaisesRegex(Problem, "not_found"),
        ):
            self.recall(scopes=["harbor", "restricted"])
        before = self.recall()
        self.brain.propose(
            self.b,
            Propose(
                request_id="inject",
                target={"scope": "harbor", "id": "replay-protocol"},
                expected_revision=1,
                title="Pier nine",
                body="Secret proposed directions",
                source="test",
            ),
        )
        after = self.recall()
        self.assertEqual(before["trace"], after["trace"])
        self.assertNotIn("Secret proposed", json.dumps(after))
        self.assertNotIn("TIDEGLASS", json.dumps(after))

    def test_contextual_feedback_is_bounded_scoped_private_and_revision_specific(self):
        with self.assertRaisesRegex(Problem, "insufficient_capability"):
            self.brain.feedback(self.a, signal())
        original = self.recall()["trace"]
        for i in range(5):
            receipt = self.brain.feedback(self.owner, signal("unhelpful", f"vote-{i}"))
        with self.assertRaisesRegex(Problem, "not_found"):
            self.brain.get(self.a, Get(ref=receipt["changed"][0]["ref"]))
        self.assertEqual(self.brain.search(self.a, Search(scopes=["harbor"], query="rationale"))["hits"], [])
        self.assertEqual(original, self.recall()["trace"])

        def factor():
            edges = self.recall(use_case="engineering-handoff")["trace"]["edges"]
            return next(
                e["plasticity"]
                for e in edges
                if e["from"] == "harbor/bench-series" and e["relation"] == "depends-on"
            )

        self.assertAlmostEqual(factor(), 2**-1.5)
        change = self.brain.propose(
            self.a,
            Propose(
                request_id="revise-rule",
                target={"scope": "harbor", "id": "cue-latency-decision"},
                expected_revision=1,
                title="Bench rule",
                body="Test revision",
                source="synthetic:test",
            ),
        )
        self.brain.review(
            self.owner,
            Review(
                request_id="approve-change",
                proposal=change["changed"][0]["ref"],
                decision="approve",
                reason="Synthetic review",
            ),
        )
        self.assertEqual(factor(), 1)
        with self.assertRaisesRegex(Problem, "stale_revision"):
            self.brain.feedback(self.owner, signal())

    def test_consolidation_rechecks_conflicts_during_review(self):
        request = Consolidate(request_id="combine", project=PROJECT, key="peak-ms")
        self.brain.capture(self.a, observation("first", "360"))
        self.brain.capture(self.a, observation("repeat", "360"))
        with self.assertRaisesRegex(Problem, "insufficient_witnesses"):
            self.brain.consolidate(self.a, request)
        self.brain.capture(self.b, observation("second", "360"))
        proposal = self.brain.consolidate(self.a, request)["changed"][0]["ref"]
        self.assertFalse(any(n["kind"] == "lesson" for n in self.recall()["trace"]["nodes"]))
        self.brain.capture(self.b, observation("correction", "370"))
        start = self.repo.head()
        with self.assertRaisesRegex(Problem, "conflicting_evidence"):
            self.brain.review(
                self.owner,
                Review(
                    request_id="accept", proposal=proposal, decision="approve", reason="Late disagreement"
                ),
            )
        self.assertEqual(start, self.repo.head())
        self.assertIn("contradictory_claims", self.recall("Bench peak")["assessment"]["flags"])

    def test_time_gates_palette_and_unsupported_cue(self):
        self.assertTrue(self.recall("quasar orbital")["assessment"]["abstain"])
        palette = self.recall("quasar orbital", scopes=["studio"], palette=["#172537", "#ff5928", "#fff2d8"])
        self.assertEqual(palette["working_memory"][0]["node"], "studio/dock-poster-identity")
        records = list(self.repo.snapshot().knowledge().values())
        query = Recall(scopes=["harbor"], task="winter glove", trace=True)
        at = now()
        recent = activate(records, query, at)
        old = activate(records, query, at + timedelta(days=90))
        factor = next(n["gates"]["recency"] for n in old["trace"]["nodes"] if n["id"] == "harbor/glove-trial")
        self.assertAlmostEqual(factor, 0.4375)
        self.assertNotEqual(recent["trace"]["stationary"], old["trace"]["stationary"])

    def test_serverless_handoff_and_immutable_evidence(self):
        result = handoff(self.root, self.brain, self.owner)
        a, b = result["workers"]
        self.assertEqual(a["accepted_head"], b["read_head"])
        self.assertEqual((a["median_ms"], b["maximum_ms"], b["exceedances"]), (250, 360, 1))
        self.assertEqual(result["stage"], "blocked")
        self.assertTrue(result["rebuild_equal"])
        records = self.repo.snapshot().knowledge()
        lesson = next(r for r in records.values() if r.kind == "lesson")
        self.assertEqual(
            {records[e.target].provenance.actor for e in lesson.links if e.relation == "supports"},
            {"agent-a", "agent-b"},
        )

    def test_cli_replica_and_divergent_import(self):
        home = self.root / "peer"
        provision(home, self.repo.repo, "harbor", "peer", ["contribute"])
        cli = [
            sys.executable,
            "-m",
            "brain",
            "local",
            "--home",
            str(home),
            "--token-file",
            str(home / "clients" / "peer.token"),
        ]
        result = subprocess.run(
            [*cli, "recall"],
            input='{"scopes":["harbor"],"task":"Pier nine"}',
            capture_output=True,
            text=True,
            check=True,
            timeout=45,
        )
        self.assertEqual(json.loads(result.stdout)["heads"], {"harbor": self.repo.head()})
        self.assertEqual([p.name for p in (home / "knowledge").iterdir()], ["harbor.git"])
        peer, actor = session(home, "peer")
        peer.capture(actor, observation("mine", "310"))
        self.brain.capture(self.a, observation("other", "360"))
        start = self.repo.head()
        with self.assertRaisesRegex(ValueError, "divergent"):
            fast_forward(self.repo, ScopeRepository(home, "harbor").repo)
        self.assertEqual(self.repo.head(), start)

    def test_retrieval_regression_and_rebuildable_neural_model(self):
        report = benchmark(self.brain, self.a)
        self.assertEqual(report["summary"]["overall"]["n"], 18)
        self.assertEqual(report["summary"]["correct_abstentions"]["associative"], 2)
        multi = report["summary"]["associative"]
        self.assertGreater(multi["associative"]["recall@3"], multi["lexical"]["recall@3"])
        direct = report["summary"]["direct"]
        self.assertEqual(direct["lexical"]["recall@3"], 1)
        self.assertGreaterEqual(direct["associative"]["recall@3"], 0.8)
        first = self.recall("calculate the measurements", mode="learned")
        self.assertNotEqual(first["trace"]["scores"], first["trace"]["stationary"])
        train.cache_clear()
        self.assertEqual(first, self.recall("calculate the measurements", mode="learned"))

    def test_export_encodes_inert_data(self):
        outfile = self.root / "report.html"
        render({"synthetic": True, "task": "</script><script>window.ATTACK=true</script>"}, outfile)
        self.assertNotIn("<script>window.ATTACK", outfile.read_text())
