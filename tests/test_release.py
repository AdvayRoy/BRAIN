"""Acceptance tests on synthetic, local-only brains."""

import json
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from brain.__main__ import parser
from brain.checkout import ROOT, git, read_notes, run
from brain.instance import read_config
from brain.repository import git_environment
from tools.update_runtime import upgrade


def cli(root, *args):
    return run(root, parser().parse_args(args))


def process(root, *args, ok=True):
    result = subprocess.run(
        [sys.executable, "-m", "brain", *args],
        env=git_environment(),
        cwd=root,
        check=False,
        text=True,
        capture_output=True,
        timeout=60,
    )
    if (result.returncode == 0) != ok:
        raise AssertionError(result.stderr or "Unexpected CLI success")
    return result.stdout if ok else result.stderr


def commit(repo):
    git(repo, "add", "knowledge")
    git(
        repo,
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=test@example.invalid",
        "-c",
        "commit.gpgSign=false",
        "commit",
        "-qm",
        "Test review",
    )
    return git(repo, "rev-parse", "HEAD")


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def new(self, edition, *args):
        path = self.base / edition
        cli(ROOT, "init", str(path), "--name", "Sample", "--edition", edition, *args)
        return path

    def test_profiles_and_task_boundaries(self):
        self.assertEqual(set(cli(ROOT, "profiles")["editions"]), {"personal", "commercial", "builder"})
        p = self.new("personal", "--example")
        c = self.new("commercial", "--example")
        self.assertIn("sunday.md", cli(p, "context", "next commitment", "--use-case", "reading"))
        self.assertNotIn("bookplate.md", cli(p, "context", "bookplate", "--use-case", "index"))
        result = cli(
            c, "context", "Prepare a discovery call", "--use-case", "sales", "--project", "example-project"
        )
        for text in ["positioning.md", "discovery.md", "maple.md", "Never promise"]:
            self.assertIn(text, result)
        self.assertNotIn("dispatch-shift.md", result)
        self.assertEqual(cli(p, "recall", "Maple")["working_memory"], [])
        self.assertNotIn("Maple Transit", cli(p, "context", "Maple"))
        self.assertEqual(read_config(self.new("enterprise", "--example")).edition, "enterprise")

    def test_public_guard_and_private_destination(self):
        common = [
            "add",
            "test",
            "--title",
            "Sample",
            "--source",
            "synthetic:one",
            "--actor",
            "sam",
            "--body",
            "Sample",
        ]
        with self.assertRaisesRegex(ValueError, "public distribution"):
            cli(ROOT, *common)
        repo = self.new("commercial", "--repository", "fiction/ops")
        git(repo, "remote", "add", "origin", "https://github.com/fiction/ops.git")
        git(repo, "remote", "set-url", "--push", "origin", "git@github.com:AdvayRoy/BRAIN.git")
        with self.assertRaisesRegex(ValueError, "public distribution"):
            cli(repo, *common)
        with self.assertRaisesRegex(ValueError, "push URL"):
            cli(repo, "agent", "Review", "--at", git(repo, "rev-parse", "HEAD"))
        git(repo, "remote", "set-url", "--push", "origin", "git@github.com:fiction/ops.git")

        def check(**kwargs):
            data = {
                "full_name": "fiction/ops",
                "private": True,
                "visibility": "private",
                "owner": {"type": "Organization"},
                "permissions": {"pull": True},
            } | kwargs
            fake = [
                subprocess.CompletedProcess([], 0, x)
                for x in [
                    "origin\n",
                    "https://github.com/fiction/ops.git\n",
                    "git@github.com:fiction/ops.git\n",
                    json.dumps(data),
                ]
            ]
            with patch("brain.vault.subprocess.run", side_effect=fake):
                return cli(repo, "preflight")

        self.assertFalse(check()["permissions"]["push"])
        for bad in (
            {"owner": {"type": "User"}},
            {"fork": True},
            {"visibility": "public"},
            {"archived": True},
        ):
            with self.assertRaises(ValueError):
                check(**bad)

    def test_pin_guard_sensitive_fields_and_update(self):
        root = self.new("personal")
        pin = git(root, "rev-parse", "HEAD")
        self.assertIn(pin, cli(root, "agent", "Empty", "--at", pin))
        (root / "knowledge/ignored.md").write_text("Invalid draft")
        with self.assertRaisesRegex(ValueError, "clean clone"):
            cli(root, "agent", "Empty", "--at", pin)
        (root / "knowledge/ignored.md").unlink()
        args = [
            "record",
            "look",
            "--title",
            "Poster",
            "--kind",
            "visual-identity",
            "--body",
            "Use ink",
            "--actor",
            "artist",
            "--source",
            "synthetic:review",
        ]
        for bad in ("secret=Bearer " + "a" * 18, "url=https://example.invalid/?token=samplevalue"):
            with self.assertRaises(ValueError):
                cli(root, *args, "--attribute", bad)
        cli(root, *args, "--attribute", "density=airy", "--confirm-owner")
        commit(root)
        with self.assertRaisesRegex(ValueError, "clean clone"):
            cli(root, "agent", "Empty", "--at", pin)
        new = [
            "update",
            "look",
            "--revision",
            "1",
            "--actor",
            "artist",
            "--source",
            "synthetic:two",
            "--attribute",
            "density=compact",
        ]
        with self.assertRaisesRegex(ValueError, "confirmation"):
            cli(root, *new)
        cli(root, *new, "--confirm-owner")
        self.assertIn("density: compact", cli(root, "context", "compact"))
        cli(root, "check", "--base", "HEAD")

    def test_runtime_customization_protection(self):
        root = self.new("builder")
        self.assertEqual(upgrade(root), [])
        (root / "brain/vault.py").write_text("# owner extension")
        git(root, "add", "brain/vault.py")
        commit(root)
        with self.assertRaisesRegex(ValueError, "customization"):
            upgrade(root, True)

    def test_clean_process_handoff_offline_and_concurrent_revision(self):
        a = self.new("builder", "--agent", "worker", "--contributions", "review")
        self.assertEqual(read_notes(a), {})
        self.assertFalse((a / "distribution.sha256").exists())
        common = ["--actor", "owner", "--source", "synthetic:interview"]
        process(
            a,
            "record",
            "north",
            "--kind",
            "project",
            "--title",
            "North",
            "--body",
            "Atlas revision",
            "--stage",
            "running",
            "--summary",
            "Proof needed",
            *common,
        )
        process(
            a,
            "record",
            "north-style",
            "--kind",
            "writing-style",
            "--title",
            "Label voice",
            "--body",
            "State the location first",
            "--applies",
            "labels",
            "--attribute",
            "tone=plain",
            "--confirm-owner",
            "--project",
            "north",
            *common,
        )
        process(
            a,
            "record",
            "north-rule",
            "--kind",
            "procedure",
            "--title",
            "Proofing",
            "--body",
            "Test at actual size",
            "--project",
            "north",
            *common,
        )
        process(a, "check", "--base", "HEAD")
        pin = commit(a)
        git(self.base, "clone", "--bare", "--no-local", str(a), "shared.git")
        git(a, "remote", "add", "origin", str(self.base / "shared.git"))
        git(a, "fetch", "origin")
        b = self.base / "worker"
        git(self.base, "clone", "--no-local", "--template=", "shared.git", "worker")
        brief = process(b, "agent", "Draft labels", "--project", "north", "--at", pin)
        for text in (pin, "Proof needed", "tone: plain", "Test at actual size", "worker"):
            self.assertIn(text, brief)
        git(b, "switch", "-c", "draft/labels")
        process(
            b,
            "add",
            "proof",
            "--kind",
            "handoff",
            "--project",
            "north",
            "--title",
            "Label proof",
            "--body",
            "Missing one route. Recheck legend.",
            "--actor",
            "worker",
            "--source",
            "synthetic:proof",
        )
        accepted = commit(b)
        process(b, "check", "--base", "origin/main")
        git(b, "push", "origin", "HEAD:refs/heads/draft/labels")
        git(a, "fetch", "origin")
        git(a, "merge", "--ff-only", "origin/draft/labels")
        process(a, "check", "--base", "origin/main")
        git(a, "push", "origin", "main")
        git(a, "fetch", "origin")
        self.assertIn("Recheck legend", process(a, "agent", "Resume North labels", "--at", accepted))
        self.assertIn("clean clone", process(b, "agent", "North", "--at", accepted, ok=False))
        git(b, "fetch", "origin")
        git(b, "switch", "main")
        git(b, "merge", "--ff-only", "origin/main")
        for repo, state in [(a, "waiting"), (b, "drafted")]:
            process(
                repo, "update", "north", "--revision", "1", "--stage", "running", "--summary", state, *common
            )
            commit(repo)
        git(a, "push", "origin", "main")
        git(b, "fetch", "origin")
        self.assertIn("ancestry", process(b, "check", "--base", "origin/main", ok=False))
        with self.assertRaises(subprocess.CalledProcessError):
            git(b, "merge", "--ff-only", "origin/main")
        git(a, "remote", "remove", "origin")
        self.assertIn("waiting", process(a, "context", "Resume North labels"))

    def test_extractor_fails_closed(self):
        root = self.new("builder", "--example")
        code = self.base / "code"
        git(self.base, "init", "--template=", "-b", "main", str(code))
        (code / "sample.py").write_text("raise Exception()")
        (code / "link.py").symlink_to("sample.py")
        git(code, "add", "sample.py", "link.py")
        git(
            code,
            "-c",
            "user.name=Review",
            "-c",
            "user.email=fixture@example.invalid",
            "commit",
            "-qm",
            "Test",
        )
        for bad in ("../other.py", "link.py", "no.py", "settings_local.py", "sample.py"):
            with self.assertRaises(ValueError):
                cli(
                    root,
                    "analyze",
                    str(code),
                    "--project",
                    "harborlight",
                    "--source",
                    "demo",
                    "--file",
                    "sample.py",
                    "--file",
                    bad,
                )
        self.assertFalse(git(root, "status", "--porcelain"))

    @unittest.skipUnless(find_spec("graphify"), "optional Graphify dependency")
    def test_static_graph(self):
        from tools.graphify_trial import trial

        result = trial()
        self.assertTrue(all(not r["answer_rank"] for r in result["before"]))
        self.assertTrue(all(r["answer_in_brief"] for r in result["after"]))
        self.assertEqual(result["after_rebuild"]["records"], result["after_one"]["records"] + 1)
