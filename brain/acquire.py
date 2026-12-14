"""Bounded, offline Graphify adapter. Only selected Git blobs reach the parser."""

import ast
import json
import re
import subprocess
import sys
import tempfile
from argparse import Namespace
from pathlib import Path

from .instance import safe_text
from .repository import git_environment

MAX_FILES = 32
MAX_BYTES = 256 * 1024
NAME = re.compile(r"(?:[a-zA-Z0-9_][a-zA-Z0-9_-]*/)*[a-zA-Z_][a-zA-Z0-9_]*\.py")


def stage(repo, names, directory):
    def git(*args):
        return subprocess.run(
            ["git", "--no-replace-objects", *args],
            cwd=repo,
            env=git_environment() | {"GIT_NO_LAZY_FETCH": "1"},
            capture_output=True,
            check=True,
            timeout=12,
        ).stdout

    if not 2 <= len(names) <= MAX_FILES or len({n.casefold() for n in names}) != len(names):
        raise ValueError("Select 2–32 distinct, authorized .py files with repeated --file.")
    if Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() != repo.resolve():
        raise ValueError("Specify the Git checkout root.")
    sha = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    for name in names:
        if (
            len(name) > 150
            or not NAME.fullmatch(name)
            or set(name.lower().split("/"))
            & {
                "credentials.py",
                "secrets.py",
                "settings_local.py",
                "venv",
                "node_modules",
                "vendor",
                "build",
                "dist",
            }
        ):
            raise ValueError("Select ordinary repository-relative Python source paths only.")
        safe_text(name)
        entry = git("ls-tree", "-z", sha, "--", name)
        if not entry.startswith((b"100644 blob ", b"100755 blob ")) or entry.count(b"\0") != 1:
            raise ValueError("Every selected path must be a regular file committed at HEAD.")
        meta, path = entry[:-1].split(b"\t", 1)
        if path.decode() != name:
            raise ValueError("Select exact source paths.")
        oid = meta.split()[2].decode()
        if int(git("cat-file", "-s", oid)) > MAX_BYTES:
            raise ValueError("Select files up to 256 KiB each.")
        data = git("cat-file", "blob", oid)
        try:
            source = data.decode("utf-8")
            safe_text(source)
            ast.parse(source)
        except (SyntaxError, ValueError, RecursionError):
            raise ValueError("Check source syntax, encoding and sensitive content before analysis.") from None
        path = directory / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    return sha


def analyze(root, notes, args):
    from .checkout import add_note

    project = notes.get(args.project)
    if not project or project.kind != "project" or project.lifecycle != "active":
        raise ValueError("Choose an active project ID. Use search --kind project.")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", args.source):
        raise ValueError("Supply a short repository label without URLs or credentials.")
    safe_text(args.source)
    if (args.draft and not args.actor) or (not args.draft and (args.actor or args.follows)):
        raise ValueError("Use --draft ID with --actor ID to propose a finding.")
    names = sorted(args.file)
    with tempfile.TemporaryDirectory(prefix="crossgrain-") as tmp:
        sha = stage(args.checkout, names, Path(tmp))
        proc = subprocess.run(
            [sys.executable, "-I", "-B", str(Path(__file__).with_name("graph_worker.py")), *names],
            check=False,
            cwd=tmp,
            env={"HOME": tmp, "TMPDIR": tmp, "XDG_CACHE_HOME": tmp, "PATH": "/usr/bin:/bin"},
            capture_output=True,
            timeout=45,
        )
        if proc.returncode == 3:
            raise ValueError(
                "Install the pinned optional packages with pip install -r requirements-graphify.txt."
            )
        if proc.returncode:
            raise ValueError(
                "Graphify could not analyze this selection. Check parser versions and source files."
            )
        metrics = json.loads(proc.stdout)
    result = {"source": f"{args.source}@{sha}", "files": names, **metrics}
    if args.draft:
        if not metrics["paths"]:
            raise ValueError("No cross-file calls resolved. Select the caller and its imported dependencies.")
        body = "Graphify 0.9.130 · static Python call candidates. Verify in source before relying on runtime behavior.\n\n"
        body += "\n".join("- " + line for line in metrics["paths"][:6])
        if len(metrics["paths"]) > 6:
            body += "\nAdditional dependencies omitted. Rebuild from the selected files."
        result["draft"] = add_note(
            root / "knowledge",
            notes,
            Namespace(
                id=args.draft,
                title=f"Module dependencies in {args.source}",
                body=body,
                source=result["source"],
                project=args.project,
                actor=args.actor,
                kind="finding",
                follows=args.follows,
                link=[],
            ),
        )
    return result
