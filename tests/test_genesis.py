"""Exercise the public CLI contract using independent temporary brains."""

import tempfile
import unittest
from pathlib import Path

from brain.__main__ import parser
from brain.checkout import ROOT, git, read_notes, run
from brain.instance import PROFILES, read_config, write_config


def command(root, *args):
    return run(root, parser().parse_args(args))


def commit(root):
    git(root, "add", "knowledge", "brain.json")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@brain.invalid", "commit", "-qm", "Trial")


class GenesisTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def init(self, edition, *options):
        location = self.root / edition
        command(ROOT, "init", str(location), "--name", f"Example {edition}", "--edition", edition, *options)
        return location

    def test_editions_and_configuration_are_independent(self):
        heads = set()
        for edition, domains in PROFILES.items():
            opts = ("--domain", "visual") if edition == "custom" else ()
            root = self.init(edition, *opts)
            self.assertFalse(read_notes(root))
            self.assertFalse(git(root, "remote"))
            heads.add(git(root, "rev-parse", "HEAD"))
            self.assertEqual(read_config(root).domains, list(domains) or ["visual"])
            self.assertFalse((root / "fixtures").exists())
            self.assertFalse((root / "brain/examples/builder.json").exists())
        self.assertEqual(len(heads), 5)
        custom = self.root / "custom"
        config = read_config(custom)
        write_config(custom, config.model_copy(update={"domains": ["visual", "research"]}))
        self.assertIn("research", read_config(custom).domains)
        self.assertNotIn("research", read_config(self.root / "personal").domains)
        data = command(custom, "recall", "a fresh blank workspace")
        self.assertTrue(data["assessment"]["abstain"])
        self.assertEqual(command(custom, "observe")["records"], 0)
        self.assertIn(".brain/observatory.html", git(custom, "check-ignore", ".brain/observatory.html"))

    def test_reviewed_personalization_and_feedback_reach_independent_clone(self):
        root = self.init("builder", "--example")
        common = ("--actor", "test-owner", "--source", "synthetic:review")
        for slug, context in (("technical-panel", "lab-panel"), ("poster-panel", "exhibit-panel")):
            extra = ("--confirm-owner",) if slug == "technical-panel" else ()
            command(
                root,
                "record",
                slug,
                "--kind",
                "visual-identity",
                "--title",
                "Panel typography",
                "--body",
                f"Panel design for {context}.",
                "--applies",
                context,
                "--palette",
                "#223344",
                "--rel",
                "reference-for:dock-poster-reference",
                "--rel",
                "guides:cue-architecture",
                *common,
                *extra,
            )
        command(
            root,
            "record",
            "method-voice",
            "--kind",
            "writing-style",
            "--title",
            "Methods voice",
            "--body",
            "Report steps and scope.",
            "--applies",
            "lab-panel",
            *common,
        )
        context = command(root, "context", "Panel typography", "--use-case", "lab-panel")
        self.assertIn("knowledge/technical-panel.md", context)
        self.assertNotIn("knowledge/poster-panel.md", context)
        self.assertEqual(read_notes(root)["poster-panel"].basis, "hypothesis")
        self.assertEqual(read_notes(root)["technical-panel"].basis, "owner-confirmed")
        query = ("recall", "Panel typography", "--use-case", "lab-panel", "--trace")

        def edge():
            return next(
                e
                for e in command(root, *query)["trace"]["edges"]
                if e["from"] == "workshop/technical-panel" and e["to"] == "workshop/dock-poster-reference"
            )

        # Use an ungated backlink target for this custom context.
        origin = read_notes(root)["technical-panel"]
        self.assertEqual(origin.links[0].target, "dock-poster-reference")
        old = edge()
        command(
            root,
            "feedback",
            "review-1",
            "--origin",
            "technical-panel",
            "--target",
            "dock-poster-reference",
            "--origin-revision",
            "1",
            "--target-revision",
            "1",
            "--relation",
            "reference-for",
            "--use-case",
            "lab-panel",
            "--outcome",
            "helpful",
            "--reason",
            "Reference was useful.",
            *common,
        )
        self.assertGreater(edge()["plasticity"], old["plasticity"])
        self.assertGreater(edge()["flow"], old["flow"])
        command(root, "check", "--base", "HEAD")
        commit(root)
        mirror = self.root / "peer"
        git(self.root, "clone", "--template=", "--no-local", str(root), str(mirror))
        self.assertEqual(git(mirror, "rev-parse", "HEAD"), git(root, "rev-parse", "HEAD"))
        self.assertIn(
            "knowledge/technical-panel.md",
            command(mirror, "context", "Panel typography", "--use-case", "lab-panel"),
        )
        command(mirror, "update", "technical-panel", "--revision", "1", "--archive", "Retired", *common)
        command(mirror, "check", "--base", "origin/main")
        self.assertNotIn(
            "knowledge/technical-panel.md",
            command(mirror, "context", "Panel typography", "--use-case", "lab-panel"),
        )
        self.assertEqual(command(mirror, "show", "technical-panel")["lifecycle"], "archived")
        self.assertEqual(command(root, "show", "technical-panel")["revision"], 1)
        with self.assertRaisesRegex(ValueError, "revision changed"):
            command(mirror, "update", "technical-panel", "--revision", "1", "--restore", *common)

    def test_snapshot_treats_record_text_as_data(self):
        root = self.init("custom")
        command(
            root,
            "record",
            "cue",
            "--kind",
            "observation",
            "--actor",
            "fixture",
            "--source",
            "synthetic:cue",
            "--title",
            "Fixture caption",
            "--body",
            "Caption ending </script> followed by ![example](https://example.invalid/pixel).",
        )
        context = command(root, "context", "Fixture caption")
        self.assertIn("&lt;/script&gt;", context)
        self.assertNotIn("![example]", context)
        command(root, "observe")
        html = (root / ".brain/observatory.html").read_text(encoding="utf-8")
        self.assertIn(r"\u003c/script>", html)
        self.assertEqual(html.count("</script>"), 2)

    def test_research_contradictions_and_public_destination_rejection(self):
        root = self.init("research", "--example")
        result = command(root, "check")
        self.assertEqual(result["conflicts"][0]["key"], "coating-outcome")
        self.assertEqual(len(result["conflicts"][0]["claims"]), 2)
        git(root, "remote", "add", "origin", "https://github.com/example-owner/private-vault.git")
        git(root, "remote", "set-url", "--push", "origin", "https://github.com/AdvayRoy/BRAIN.git")
        with self.assertRaisesRegex(ValueError, "push URL"):
            command(root, "preflight", "--repository", "example-owner/private-vault")
