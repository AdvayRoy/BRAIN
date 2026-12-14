"""Small local acquisition test. Run python -m tools.graphify_trial with the optional extra."""

import json
import tempfile
from pathlib import Path
from time import perf_counter

from brain.__main__ import parser
from brain.checkout import ROOT, git, run

SOURCES = {
    "gate.py": "from ledger import settle\n\ndef submit():\n    return settle()\n",
    "ledger.py": "from journal import append\n\ndef settle():\n    return append()\n",
    "journal.py": "def append():\n    return True\n",
    "export.py": "from redact import mask\n\ndef publish():\n    return mask()\n",
    "redact.py": "def mask():\n    return 'sample'\n",
}
QUESTIONS = [
    ("What depends directly on ledger?", "gate.py:L4 calls ledger.py:L3"),
    ("Which component calls journal?", "ledger.py:L4 calls journal.py:L1"),
    ("Where is redact used?", "export.py:L4 calls redact.py:L1"),
]


def commit(repo):
    git(repo, "add", "--", *SOURCES)
    git(
        repo,
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgSign=false",
        "commit",
        "-qm",
        "Synthetic change",
    )
    return git(repo, "rev-parse", "HEAD")


def trial():
    cli = parser()
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        code = scratch / "source"
        vault = scratch / "vault"
        git(scratch, "init", "-b", "main", "--template=", str(code))
        for name, data in SOURCES.items():
            (code / name).write_text(data)
        sha = commit(code)
        run(ROOT, cli.parse_args(["init", str(vault), "--name", "Fixture", "--example"]))

        def call(*args):
            return run(vault, cli.parse_args(args))

        def evaluate():
            results = []
            for query, answer in QUESTIONS:
                ranking = call("recall", query, "--project", "harborlight", "--limit", "3")["working_memory"]
                position = next(
                    (i for i, item in enumerate(ranking, 1) if answer in item["record"]["body"]), None
                )
                brief = call("context", query, "--project", "harborlight", "--limit", "3")
                results.append(
                    {
                        "question": query,
                        "answer_rank": position,
                        "brief_bytes": len(brief.encode()),
                        "answer_in_brief": answer in brief,
                    }
                )
            return results

        before = evaluate()
        files = [word for name in SOURCES for word in ("--file", name)]
        argv = ["analyze", str(code), "--source", "synthetic", "--project", "harborlight", *files]
        start = perf_counter()
        report = call(*argv)
        elapsed = perf_counter() - start
        if git(vault, "status", "--porcelain") or (code / "graphify-out").exists():
            raise ValueError("Read-only analysis produced unexpected working files.")
        draft = call(*argv, "--draft", "module-map", "--actor", "engineer")
        finding = vault / "knowledge/module-map.md"
        original = finding.read_bytes()
        if report["paths"] != draft["paths"] or sha.encode() not in original:
            raise ValueError("Analysis is inconsistent or lacks provenance.")
        check = call("check", "--base", "HEAD")
        after = evaluate()
        (code / "gate.py").write_text("from journal import append\n\ndef submit():\n    return append()\n")
        new_sha = commit(code)
        changed = call(*argv, "--draft", "module-map-next", "--actor", "engineer", "--follows", "module-map")
        if (
            finding.read_bytes() != original
            or new_sha not in changed["source"]
            or "gate.py:L4 calls journal.py:L1" not in changed["paths"]
            or QUESTIONS[0][1] in changed["paths"]
        ):
            raise ValueError("Updated graph or immutable evidence mismatch.")
        return {
            "before": before,
            "after": after,
            "read_only_analysis_seconds": round(elapsed, 3),
            "extraction": report,
            "finding_bytes": len(original),
            "after_one": check,
            "after_rebuild": call("check", "--base", "HEAD"),
            "updated_paths": changed["paths"],
        }


if __name__ == "__main__":
    print(json.dumps(trial(), indent=2))
