"""Independently reconstruct the Observatory traces from the two trusted synthetic bundles."""

import argparse
import json
import re
import tempfile
from datetime import UTC, date, datetime, time
from pathlib import Path

from .cognition import activate
from .model import Recall
from .repository import ScopeRepository, Snapshot, restore_bundle


def verify(directory: Path) -> int:
    report = json.loads((directory / "results.json").read_text())
    if report.get("synthetic") is not True:
        raise ValueError("expected a synthetic experiment")
    frames = report["tasks"] + report["handoff"]["epochs"]
    if not frames:
        raise ValueError("empty experiment")
    with tempfile.TemporaryDirectory() as scratch:
        home = Path(scratch)
        (home / "knowledge").mkdir()
        repos = {name: ScopeRepository(home, name) for name in ("harbor", "studio")}
        for name, repo in repos.items():
            restore_bundle(directory / f"{name}.bundle", repo.repo)
            repo._git("fsck", "--strict")
        for frame in frames:
            request = Recall.model_validate(frame["request"])
            if set(request.scopes) != set(repos) or set(frame["heads"]) != set(repos):
                raise ValueError("unexpected scope in demonstration")
            corpus = []
            for name, repo in repos.items():
                head = frame["heads"][name]
                if not re.fullmatch("[0-9a-f]{40}", head):
                    raise ValueError("invalid commit ID")
                repo._git("merge-base", "--is-ancestor", head, repo.ref)
                corpus.extend(Snapshot(repo.repo, name, head).knowledge().values())
            day = date.fromisoformat(frame["trace"]["evaluated_on"])
            result = activate(corpus, request, datetime.combine(day, time.min, UTC))
            if result["trace"] != frame["trace"]:
                raise ValueError(f"activation trace mismatch for {frame['title']}")
            expected = [item["node"] for item in frame["working_memory"]]
            if [item["node"] for item in result["working_memory"]] != expected:
                raise ValueError(f"ranking mismatch for {frame['title']}")
    return len(frames)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path, help="trusted experiment with results.json and scope bundles")
    count = verify(parser.parse_args().directory)
    print(f"Rebuilt {count} activation traces and rankings exactly from the Git bundles.")
