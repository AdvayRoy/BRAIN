"""A real Git remote in a temporary directory, with independent workspaces."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from brain.__main__ import parser
from brain._vendor.khala.rules import RuleError
from brain.checkout import ROOT, read_notes, run
from brain.repository import git_environment


def git(root, *args, check=True):
    return subprocess.run(
        [
            "git",
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@brain.invalid",
            "-c",
            "core.hooksPath=/dev/null",
            *args,
        ],
        cwd=root,
        text=True,
        capture_output=True,
        check=check,
        env=git_environment(),
        timeout=30,
    )


def command(root, *args):
    return run(root, parser().parse_args(args))


def finding(root, key, actor, text, *links):
    return command(
        root,
        "add",
        key,
        "--actor",
        actor,
        "--project",
        "harborlight",
        "--source",
        "synthetic:qa",
        "--title",
        "Cobalt review",
        "--body",
        text,
        *links,
    )


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        base = Path(scratch.name)
        self.a = base / "first"
        self.b = base / "second"
        git(base, "init", "--bare", "-b", "main", "--template=", "remote.git")
        git(base, "clone", "--template=", "remote.git", "first")
        shutil.copytree(ROOT / "knowledge", self.a / "knowledge")
        git(self.a, "add", "knowledge")
        git(self.a, "commit", "-m", "Synthetic workshop")
        git(self.a, "push", "-u", "origin", "main")
        git(base, "clone", "--no-local", "--template=", "remote.git", "second")

    def commit(self, root, key):
        git(root, "add", f"knowledge/{key}.md")
        git(root, "commit", "-m", key)

    def test_independent_agents_exchange_evidence_and_recover_from_divergence(self):
        finding(
            self.a, "first-peak", "first", "Cobalt raw batch 312, 352 and 318 ms.", "--link", "bench-series"
        )
        self.commit(self.a, "first-peak")
        git(self.a, "push")
        finding(self.b, "second-note", "second", "Inspect the apparatus.")
        self.commit(self.b, "second-note")
        self.assertNotEqual(git(self.b, "push", check=False).returncode, 0)
        git(self.b, "fetch", "origin")
        with self.assertRaises(subprocess.CalledProcessError):
            command(self.b, "check", "--base", "origin/main")
        git(self.b, "rebase", "origin/main")
        command(self.b, "check", "--base", "origin/main")
        first = command(self.b, "recall", "Cobalt raw batch")["working_memory"][0]["record"]
        self.assertEqual(first["ref"]["id"], "first-peak")
        self.assertIn("352", first["body"])
        finding(
            self.b,
            "second-peak",
            "second",
            "Cobalt maximum 352 ms breaches the gate.",
            "--follows",
            first["ref"]["id"],
            "--link",
            "cue-latency-decision",
        )
        self.commit(self.b, "second-peak")
        git(self.b, "push")
        git(self.a, "pull", "--ff-only")
        response = command(self.a, "recall", "Cobalt maximum breaches")
        answer = next(w["record"] for w in response["working_memory"] if w["node"] == "workshop/second-peak")
        self.assertEqual(answer["provenance"]["actor"], "second")
        self.assertIn("first-peak", [link["target"] for link in answer["links"]])
        self.assertIn("second-note", read_notes(self.a))
        self.assertEqual(git(self.a, "rev-parse", "HEAD").stdout, git(self.b, "rev-parse", "HEAD").stdout)
        command(self.a, "observe", "Cobalt maximum")
        self.assertIn("workshop/second-peak", (self.a / ".brain/observatory.html").read_text())

    def test_same_id_fails_closed_and_identical_retries_are_idempotent(self):
        self.assertIn("created", finding(self.a, "trial", "first", "Original result"))
        self.assertIn("existing", finding(self.a, "trial", "first", "Original result"))
        with self.assertRaisesRegex(ValueError, "already in use"):
            finding(self.a, "trial", "first", "Different result")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            finding(self.a, "another", "first", "Original result")
        finding(self.b, "trial", "second", "Competing result")
        for repo in (self.a, self.b):
            self.commit(repo, "trial")
        git(self.a, "push")
        self.assertNotEqual(git(self.b, "push", check=False).returncode, 0)
        git(self.b, "fetch", "origin")
        self.assertNotEqual(git(self.b, "merge", "origin/main", check=False).returncode, 0)
        self.assertIn("Original result", (self.a / "knowledge/trial.md").read_text())

    def test_evidence_is_immutable_and_bad_links_or_paths_are_rejected(self):
        with self.assertRaises(ValueError):
            finding(self.a, "missing-link", "first", "Observe", "--link", "absent")
        with self.assertRaises(ValueError):
            finding(self.a, "local-data", "first", "Location " + "/ho" + "me/example/local")
        with self.assertRaisesRegex(RuleError, "credential"):
            finding(self.a, "unsafe", "first", "A token brn_" + "a" * 43)
        self.assertEqual(git(self.a, "status", "--porcelain").stdout, "")
        path = self.a / "knowledge/bench-series.md"
        path.write_text(path.read_text() + "Changed.")
        with self.assertRaisesRegex(ValueError, "linked correction"):
            command(self.a, "check", "--base", "origin/main")

    def test_review_edits_require_new_revision_and_provenance(self):
        path = self.a / "knowledge/cue-latency-decision.md"
        path.write_text(path.read_text() + "Changed.")
        with self.assertRaisesRegex(ValueError, "revision and provenance"):
            command(self.a, "check", "--base", "origin/main")
        path.write_text(
            path.read_text()
            .replace("revision: 1", "revision: 2")
            .replace("actor: fixture-owner", "actor: second-reviewer")
        )
        command(self.a, "check", "--base", "origin/main")
