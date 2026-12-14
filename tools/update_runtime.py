"""Dry-run by default. Run with python -m tools.update_runtime from a trusted release."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from brain.checkout import ROOT, git, read_notes, writable
from brain.instance import read_config, runtime_files
from brain.repository import git_environment


def plan(root):
    if not (root / ".git").is_dir() or root == ROOT or not (root / "brain/checkout.py").is_file():
        raise ValueError("Choose a separate full clone of an existing brain.")
    writable(root)
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Use a clean maintenance clone.")
    read_config(root)
    read_notes(root)
    prior = json.loads((ROOT / "tools/runtime-bases.json").read_text())
    changes = {}
    for name, data in runtime_files(ROOT):
        if not name.startswith(("brain/", "requirements")):
            continue
        path = root / name
        if path.is_symlink() or path.resolve() != path:
            raise ValueError("Check symlink in runtime path: " + name)
        old = None
        if path.exists():
            old = path.read_bytes()
            if old == data:
                continue
            if hashlib.sha256(old).hexdigest() not in prior.get(name, []):
                raise ValueError("Local runtime customization requires manual review: " + name)
        changes[name] = (old, data)
    return changes


def upgrade(root, apply=False):
    root = root.resolve()
    changes = plan(root)
    if not changes:
        return []
    if apply and not git(root, "branch", "--show-current").startswith("maintenance/"):
        raise ValueError("Apply only on a fresh maintenance/ branch.")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name, pair in changes.items():
            for folder, content in zip(("before", "after"), pair, strict=True):
                (work / folder).mkdir(exist_ok=True)
                if content is not None:
                    path = work / folder / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(content)
        patch = subprocess.run(
            ["git", "diff", "--no-index", "--no-ext-diff", "--binary", "--", "before", "after"],
            cwd=work,
            env=git_environment(),
            capture_output=True,
            check=False,
            timeout=30,
        )
        if patch.returncode != 1 or not patch.stdout:
            raise ValueError("Could not produce the local runtime patch.")
        for flags in [["--check"], []] if apply else [["--check"]]:
            subprocess.run(
                ["git", "apply", "--index", "-p2", *flags, "-"],
                input=patch.stdout,
                cwd=root,
                env=git_environment(),
                capture_output=True,
                check=True,
                timeout=30,
            )
    return list(changes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", type=Path)
    parser.add_argument(
        "--apply", action="store_true", help="stage the reviewed runtime patch on maintenance/*"
    )
    args = parser.parse_args()
    try:
        names = upgrade(args.instance, args.apply)
        print("Staged" if args.apply else "Would stage", len(names), "runtime changes", *names, sep="\n")
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(
            str(exc)
            if isinstance(exc, ValueError)
            else "Check clone, base files and index. Use a fresh maintenance branch."
        ) from None
