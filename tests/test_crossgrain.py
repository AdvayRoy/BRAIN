"""Product acceptance on disposable instances and synthetic evidence only."""

import json
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from brain.__main__ import parser
from brain.checkout import ROOT, git, read_notes, run
from brain.desk import make_server
from brain.instance import read_config, write_config


def cli(root, *args):
    return run(root, parser().parse_args(args))


class CrossgrainTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def new(self, folder, example=False):
        dest = self.path / folder
        cli(ROOT, "init", str(dest), "--name", "Harborlight", *(["--example"] if example else []))
        return dest

    def wizard(self, root, args, answers):
        with patch("builtins.input", side_effect=answers), redirect_stdout(StringIO()):
            return cli(root, *args)

    def test_guided_start_configure_teach_and_first_recall(self):
        vault = self.path / "vault"
        answers = [
            "Studio",
            "custom",
            "writing visual",
            "",
            "",
            "Show sources",
            "Use grid paper.",
            "Field trips",
        ]
        self.wizard(ROOT, ["start", str(vault)], answers + ["n"])
        self.assertFalse(vault.exists())
        brief = self.wizard(ROOT, ["start", str(vault)], answers + ["y"])
        self.assertIn("Show sources", brief)
        self.assertIn("Use grid paper", brief)
        self.assertEqual(git(vault, "status", "--porcelain"), "")
        self.wizard(vault, ["configure"], ["", "research", "", "", "", "", "y"])
        self.assertEqual(read_config(vault).edition, "research")
        self.wizard(
            vault,
            ["teach"],
            [
                "visual-identity",
                "fold",
                "Field guide",
                "Broad margins",
                "Tight grid",
                "Gloves",
                "Maps",
                "synthetic:fold",
                "jules",
                "field-guide",
                "first-practice",
                "#FE6223",
                "n",
                "y",
            ],
        )
        r = read_notes(vault)["fold"]
        self.assertEqual(r.basis, "hypothesis")
        self.assertIn("Gloves", r.body)
        self.assertIn("knowledge/fold.md", cli(vault, "context", "Prepare the field guide"))
        self.assertEqual(cli(vault, "check", "--base", "HEAD")["links"], 1)

    def test_distinct_histories_and_boundary_review(self):
        a, b = self.new("a"), self.new("b")
        self.assertNotEqual(git(a, "rev-parse", "HEAD"), git(b, "rev-parse", "HEAD"))
        self.assertEqual(git(a, "remote"), "")
        write_config(a, read_config(b))
        with self.assertRaisesRegex(ValueError, "identity"):
            cli(a, "check", "--base", "HEAD")

    def test_operational_context_and_tour_are_real(self):
        vault = self.new("a", True)
        brief = cli(vault, "context", "Harborlight exhibit poster")
        self.assertIn("dock-poster-identity", brief)
        self.assertNotIn("lab-report-identity", brief)
        other = cli(vault, "context", "Harborlight technical report")
        self.assertIn("lab-report-identity", other)
        self.assertNotIn("dock-poster-identity", other)
        work = cli(vault, "context", "Harborlight engineering handoff")
        self.assertIn("pier-handoff", work)
        cli(vault, "observe", "--tour")
        html = (vault / ".brain/observatory.html").read_text()
        report = json.loads(html.split('id="report" type="application/json">')[1].split("</script>")[0])
        self.assertEqual(len(report["tasks"]), 3)
        for task in report["tasks"]:
            actual = cli(
                vault,
                "recall",
                task["task"],
                "--project",
                "harborlight",
                "--use-case",
                task["use_case"],
                "--trace",
            )
            self.assertEqual(task["trace"], actual["trace"])
            self.assertEqual(task["working_memory"], actual["working_memory"])

    def test_authenticated_local_drafts_and_stale_edits(self):
        v = self.new("a", True)
        with self.assertRaises(ValueError):
            make_server(v, draft=True)
        git(v, "switch", "-c", "draft/test")
        server, url = make_server(v, draft=True)
        self.addCleanup(server.server_close)
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        self.addCleanup(server.shutdown)
        origin, key = url.split("/#")

        def post(action, data, token=key, site=origin):
            req = Request(
                origin + "/" + action,
                json.dumps(data).encode(),
                headers={"Content-Type": "application/json", "X-Vault": token, "Origin": site},
            )
            with urlopen(req, timeout=6) as response:
                return json.load(response)

        with urlopen(origin, timeout=6) as response:
            self.assertNotIn(b"Pier nine review", response.read())
        for token, site in [("bad", origin), (key, "https://example.invalid")]:
            with self.assertRaises(HTTPError) as err:
                post("query", {}, token, site)
            self.assertEqual(err.exception.code, 403)
        record = {
            "command": "record",
            "id": "map-specimen",
            "kind": "reference",
            "title": "Map sample",
            "body": "Cream background",
            "source": "synthetic:sample",
            "actor": "jules",
        }
        self.assertIn("created", post("draft", record))
        self.assertIn("map-specimen", post("query", {"task": "cream"})["tasks"][0]["brief"])
        git(v, "add", "knowledge/map-specimen.md")
        git(
            v,
            "-c",
            "user.name=Studio",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "Review sample",
        )
        update = {
            "command": "update",
            "id": "map-specimen",
            "revision": 1,
            "rel": ["supports:harborlight"],
            "actor": "jules",
            "source": "synthetic:review",
        }
        self.assertEqual(post("draft", update)["revision"], 2)
        with self.assertRaises(HTTPError):
            post("draft", update)
        with self.assertRaises(HTTPError):
            post("draft", record | {"body_file": "README.md"})
        git(v, "switch", "-c", "other")
        with self.assertRaises(HTTPError):
            post("draft", record | {"id": "another"})
        self.assertNotIn("another", read_notes(v))
