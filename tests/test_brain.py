import asyncio
import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import httpx2

from brain.auth import Auth, load_settings, make_token
from brain.client import json_call, mcp_session, token_from
from brain.demo import PROJECT, PROJECT_REQUEST, exercise, running_server
from brain.model import Advance, Capture, Get, History, Propose, Ref, Review, ReviewQueue
from brain.repository import ScopeRepository, bundle, restore_bundle
from brain.service import Brain, Problem
from brain.synthetic import seed

PROJECT_REF = Ref.model_validate(PROJECT)
DECISION = {"scope": "harbor", "id": "cue-latency-decision"}
RESTRICTED = {"scope": "restricted", "id": "sensor-blueprint"}


def capture(request_id, *, value="360", follows=None):
    return Capture(
        request_id=request_id,
        scope="harbor",
        project_id="harborlight",
        evidence={
            "title": "Tail sample",
            "body": "Observed synthetic replay.",
            "source": "synthetic:unit",
            "claim": {"key": "max-latency-ms", "value": value},
            "follows": follows,
        },
    )


def advancement(request_id):
    return Advance(
        project=PROJECT_REF,
        request_id=request_id,
        expected_revision=1,
        state={"stage": "running", "summary": "A simulated replay was measured."},
        finding={"title": "Trial run", "body": "Samples were retained.", "source": "synthetic:unit"},
        handoff={
            "title": "Trial handoff",
            "body": "Check the sample tail.",
            "source": "synthetic:unit-handoff",
        },
    )


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name) / "brain"
        seed(self.home)
        settings = load_settings(self.home)
        self.brain = Brain(self.home, settings)
        self.auth = Auth(settings)
        self.a = self.actor("agent-a")
        self.b = self.actor("agent-b")
        self.owner = self.actor("owner")
        self.repo = self.brain.repositories["harbor"]

    def actor(self, name):
        return self.auth.authenticate("Bearer " + token_from(self.home / "clients" / f"{name}.token"))

    def race(self, call_a, call_b):
        """Force both contenders to prepare against the same branch head."""
        barrier = threading.Barrier(2, timeout=10)
        first_head = self.repo.head()
        snapshot = self.repo.snapshot
        seen = threading.local()

        def synchronized():
            result = snapshot()
            if not getattr(seen, "started", False):
                seen.started = True
                if result.commit != first_head:
                    raise AssertionError("the two writers did not start at the same head")
                barrier.wait()
            return result

        def request(call):
            try:
                return call()
            except Problem as error:
                return error.out

        with patch.object(self.repo, "snapshot", synchronized), ThreadPoolExecutor(max_workers=2) as pool:
            a, b = pool.submit(request, call_a), pool.submit(request, call_b)
            return a.result(timeout=15), b.result(timeout=15)

    def test_competing_updates_commit_one_complete_change(self):
        results = self.race(
            lambda: self.brain.advance_project(self.a, advancement("a-race")),
            lambda: self.brain.advance_project(self.b, advancement("b-race")),
        )
        success = next(result for result in results if "changed" in result)
        self.assertIn({"error": {"code": "stale_revision", "current_revision": 2}}, results)
        self.assertEqual(len(success["changed"]), 3)
        head = self.repo.head()
        changed = (
            self.repo._git("diff-tree", "--no-commit-id", "--name-only", "-r", head)
            .stdout.decode()
            .splitlines()
        )
        self.assertEqual(len(changed), 4)
        self.assertEqual(
            {"harborlight", *[c["ref"]["id"] for c in success["changed"]]},
            {path[:-3] for path in changed if path.endswith(".md")},
        )
        self.assertEqual(sum(path.startswith("receipts/") for path in changed), 1)
        history = self.brain.history(self.a, History(ref=PROJECT_REF))
        self.assertEqual([v["record"]["revision"] for v in history["versions"]], [2, 1])
        self.assertEqual(history["versions"][0]["record"]["state_basis"], "agent-reported")
        self.assertEqual(history["versions"][1]["record"]["state"]["stage"], "planned")

    def test_independent_captures_survive_a_branch_conflict(self):
        first, second = self.race(
            lambda: self.brain.capture(self.a, capture("a-note")),
            lambda: self.brain.capture(self.b, capture("b-note")),
        )
        self.assertNotEqual(first["changed"], second["changed"])
        self.assertTrue(
            {entry["changed"][0]["ref"]["id"] for entry in (first, second)}
            <= set(self.repo.snapshot().knowledge())
        )
        self.assertEqual(sum(len(entry["possible_duplicates"]) for entry in (first, second)), 1)

    def test_simultaneous_retry_records_once_and_key_cannot_change_meaning(self):
        start = self.repo.head()
        req = capture("retry")
        first, second = self.race(
            lambda: self.brain.capture(self.a, req),
            lambda: self.brain.capture(self.a, req),
        )
        self.assertEqual(first, second)
        self.assertEqual(self.repo._git("rev-list", "--count", f"{start}..main").stdout.strip(), b"1")
        with self.assertRaisesRegex(Problem, "idempotency_key_reused"):
            self.brain.capture(self.a, capture("retry", value="440"))

    def test_candidate_requires_review_and_stale_approval_leaves_evidence(self):
        target = Ref.model_validate(DECISION)
        first = self.brain.propose(
            self.a,
            Propose(
                target=target,
                expected_revision=1,
                request_id="proposal-one",
                title="Document the original gate",
                body="Keep every synthetic event at or under 350 ms. Include the count above threshold.",
                source="synthetic:review-a",
            ),
        )["changed"][0]["ref"]
        second = self.brain.propose(
            self.b,
            Propose(
                target=target,
                expected_revision=1,
                request_id="proposal-two",
                title="Competing wording",
                body="Second wording for review.",
                source="synthetic:review-b",
            ),
        )["changed"][0]["ref"]
        self.assertEqual(self.brain.get(self.a, Get(ref=target))["record"]["revision"], 1)
        with self.assertRaisesRegex(Problem, "not_found"):
            self.brain.get(self.b, Get(ref=first))
        with self.assertRaisesRegex(Problem, "insufficient_capability"):
            self.brain.review(
                self.a,
                Review(
                    proposal=first,
                    decision="approve",
                    reason="Requested by the fixture",
                    request_id="agent-review",
                ),
            )
        approved = self.brain.review(
            self.owner,
            Review(
                proposal=first,
                decision="approve",
                reason="Clarifies the original gate.",
                request_id="owner-review",
            ),
        )
        self.assertEqual(len(approved["changed"]), 2)
        self.assertEqual(self.brain.get(self.a, Get(ref=first))["record"]["reviewed_by"], "owner")
        with self.assertRaisesRegex(Problem, "stale_revision"):
            self.brain.review(
                self.owner,
                Review(
                    proposal=second,
                    decision="approve",
                    reason="Competing revision.",
                    request_id="stale-review",
                ),
            )
        self.assertEqual(
            len(self.brain.review_queue(self.owner, ReviewQueue(scope="harbor"))["proposals"]), 1
        )
        record = self.brain.get(self.a, Get(ref=target))["record"]
        self.assertEqual(record["provenance"]["actor"], "owner")
        self.assertEqual(record["claim"]["value"], "350")
        self.assertEqual(
            [
                v["record"]["revision"]
                for v in self.brain.history(
                    self.a,
                    History(ref=target),
                )["versions"]
            ],
            [2, 1],
        )
        rejected = self.brain.review(
            self.owner,
            Review(
                proposal=second,
                decision="reject",
                reason="The target changed.",
                request_id="reject-stale",
            ),
        )
        self.assertEqual(len(rejected["changed"]), 1)
        self.assertEqual(self.brain.get(self.b, Get(ref=second))["record"]["lifecycle"], "rejected")

    def test_disagreement_remains_attributed(self):
        self.brain.capture(self.a, capture("claim-a"))
        result = self.brain.capture(self.b, capture("claim-b", value="310"))
        (conflict,) = result["conflicts"]
        self.assertEqual(
            {(r["value"], r["actor"]) for r in conflict["claims"]}, {("360", "agent-a"), ("310", "agent-b")}
        )
        self.assertEqual(self.brain.get(self.a, Get(ref=PROJECT_REF))["record"]["revision"], 1)

    def test_evidence_cannot_link_to_a_different_scope(self):
        with self.assertRaisesRegex(Problem, "not_found"):
            self.brain.capture(self.a, capture("bad-link", follows="sensor-blueprint"))

    def test_backup_restore_keeps_history_and_retry_receipt(self):
        req = advancement("bundle-replay")
        receipt = self.brain.advance_project(self.a, req)
        target = self.home.parent / "harbor.bundle"
        bundle(self.repo, target)
        isolated_home = self.home.parent / "restored"
        (isolated_home / "knowledge").mkdir(parents=True)
        repo = ScopeRepository(isolated_home, "harbor")
        restore_bundle(target, repo.repo)
        self.assertEqual(repo.head(), self.repo.head())
        recovered = Brain(isolated_home, load_settings(self.home))
        result = recovered.advance_project(self.a, req)
        self.assertEqual(result, receipt)
        versions = recovered.history(self.a, History(ref=PROJECT_REF))["versions"]
        self.assertEqual([v["record"]["revision"] for v in versions], [2, 1])
        self.assertEqual({path.name for path in (isolated_home / "knowledge").iterdir()}, {"harbor.git"})

    def test_stale_task_revision_refuses_the_whole_batch(self):
        start = self.repo.head()
        req = advancement("wrong-task").model_dump()
        req["tasks"] = [{"id": "replay-check", "expected_revision": 2, "status": "done"}]
        with self.assertRaisesRegex(Problem, "stale_revision"):
            self.brain.advance_project(self.a, Advance.model_validate(req))
        self.assertEqual(self.repo.head(), start)


class NetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.home = Path(scratch.name) / "brain"
        seed(cls.home)
        server = running_server(cls.home)
        cls.url = server.__enter__()
        cls.addClassCleanup(server.__exit__, None, None, None)

    def call(self, operation, data, name="agent-a"):
        token = token_from(self.home / "clients" / f"{name}.token")
        return json_call(self.url, token, operation, data)

    def test_scopes_are_enforced_across_read_search_history_and_context(self):
        restricted = {"ref": RESTRICTED}
        missing = {"ref": {"scope": "does-not-exist", "id": "does-not-exist"}}
        expected = (404, {"error": {"code": "not_found"}})
        self.assertEqual(self.call("get", restricted), expected)
        self.assertEqual(self.call("get", missing), expected)
        self.assertEqual(
            self.call("search", {"scopes": ["harbor", "restricted"], "query": "tideglass"}), expected
        )
        self.assertEqual(self.call("history", restricted), expected)
        self.assertEqual(
            self.call("context", PROJECT_REQUEST | {"creative_scopes": ["restricted"]}), expected
        )
        self.assertEqual(self.call("get", restricted, name="owner")[0], 200)

    def test_scoped_search_and_creative_retrieval(self):
        _, poster = self.call("context", PROJECT_REQUEST)
        _, report = self.call("context", PROJECT_REQUEST | {"use_case": "technical-report"})
        self.assertEqual(poster["creative"]["visual-identity"]["record"]["ref"]["id"], "dock-poster-identity")
        self.assertEqual(report["creative"]["visual-identity"]["record"]["ref"]["id"], "lab-report-identity")
        self.assertEqual(poster["creative"]["writing-style"]["record"]["ref"]["id"], "visitor-caption-voice")
        self.assertEqual(report["creative"]["writing-style"]["record"]["ref"]["id"], "validation-voice")
        status, hits = self.call(
            "search", {"scopes": ["harbor", "academic"], "query": "synthetic cue"}, name="owner"
        )
        self.assertEqual(status, 200)
        self.assertEqual({hit["ref"]["scope"] for hit in hits["hits"]}, {"harbor", "academic"})

    def test_http_and_mcp_recall_share_the_scoped_engine(self):
        token = token_from(self.home / "clients" / "agent-a.token")
        query = {"scopes": ["harbor", "studio"], "task": "Pier nine", "use_case": "engineering-handoff"}
        status, data = self.call("recall", query)
        self.assertEqual(status, 200)

        async def check(client):
            return await client.call_tool("brain_recall", {"request": query})

        result = asyncio.run(mcp_session(self.url, token, check))
        self.assertEqual(data, result.structured_content)
        self.assertEqual(self.call("recall", query | {"scopes": ["restricted"]})[0], 404)

    def test_mcp_policy_matches_http_for_a_separate_principal(self):
        token = token_from(self.home / "clients" / "observer.token")

        async def check(client):
            missing = await client.call_tool("brain_get", {"request": {"ref": RESTRICTED}})
            refused = await client.call_tool("brain_capture", {"request": capture("observer").model_dump()})
            return missing, refused

        missing, refused = asyncio.run(mcp_session(self.url, token, check))
        self.assertTrue(missing.is_error and refused.is_error)
        self.assertEqual(missing.structured_content, {"error": {"code": "not_found"}})
        self.assertEqual(refused.structured_content, {"error": {"code": "insufficient_capability"}})

    def test_credentials_cannot_be_written_and_identity_cannot_be_set_in_request(self):
        repo = ScopeRepository(self.home, "harbor")
        start = repo.head()
        data = capture("secret-test").model_dump()
        data["evidence"]["body"] = make_token()
        self.assertEqual(self.call("capture", data), (422, {"error": {"code": "unsafe_record"}}))
        spoofed = capture("wrong-author").model_dump() | {"actor": "owner"}
        self.assertEqual(self.call("capture", spoofed), (422, {"error": {"code": "invalid_request"}}))
        self.assertEqual(repo.head(), start)

    def test_listener_rejects_missing_credentials_and_other_origins(self):
        token = token_from(self.home / "clients" / "agent-a.token")
        with httpx2.Client(trust_env=False, timeout=10) as client:
            forbidden = client.post(
                self.url + "/v1/get",
                json={"ref": PROJECT},
                headers={"Authorization": f"Bearer {token}", "Origin": "https://example.invalid"},
            )
            unauthenticated = client.post(self.url + "/v1/get", json={"ref": PROJECT})
            mcp_unauthenticated = client.post(self.url + "/mcp", json={})
            rebinding = client.get(self.url + "/healthz", headers={"Host": "example.invalid"})
            oversize = client.post(
                self.url + "/v1/capture",
                content=json.dumps({"data": "x" * (140 * 1024)}),
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            )
        self.assertEqual(
            [
                forbidden.status_code,
                unauthenticated.status_code,
                mcp_unauthenticated.status_code,
                rebinding.status_code,
                oversize.status_code,
            ],
            [403, 401, 401, 403, 413],
        )
        self.assertEqual(unauthenticated.headers["Cache-Control"], "no-store")

    def test_end_to_end_independent_processes_and_restart(self):
        with tempfile.TemporaryDirectory() as scratch:
            result = exercise(Path(scratch) / "demo")
        self.assertEqual(result["agent_a"]["median_ms"], 250)
        self.assertEqual(result["agent_b"]["max_ms"], 360)
        self.assertEqual(result["current_stage"], "blocked")
        self.assertTrue(result["server_restarted_between_clients"])


if __name__ == "__main__":
    unittest.main()
