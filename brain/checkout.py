"""Work directly with the Markdown knowledge in a normal, single-domain Git clone."""

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from pydantic import ValidationError
from yaml import YAMLError

from ._vendor.khala import rules
from ._vendor.khala.store import StoreError
from .auth import Actor
from .model import EvidenceInput, Link, Recall, Record, Ref
from .repository import CREDENTIAL, decode, encode, git_environment
from .service import conflict_groups, evidence_record, normalize, recall_context

SCOPE = "workshop"
ROOT = Path(__file__).resolve().parents[1]
LOCAL_PATH = re.compile(r"(?:/(?:Users|home|private/var|tmp)/|[A-Za-z]:[\\/]Users[\\/])", re.IGNORECASE)


def git(root, *args):
    return subprocess.run(
        ["git", *args],
        cwd=root,
        env=git_environment(),
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    ).stdout.strip()


def read_notes(root: Path) -> dict[str, Record]:
    folder = root / "knowledge"
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Expected a knowledge directory in this checkout.")
    notes = {}
    for path in sorted(folder.iterdir()):
        if path.is_symlink() or not path.is_file():
            raise ValueError("Knowledge must contain regular Markdown files only.")
        if path.name.startswith(".") and path.suffix == ".tmp":
            continue
        if path.suffix != ".md" or path.stat().st_size > rules.MAX_BYTES:
            raise ValueError("Expected Markdown files of at most 64 KiB in knowledge/.")
        text = path.read_text(encoding="utf-8")
        if CREDENTIAL.search(text) or rules.SECRET.search(text) or LOCAL_PATH.search(text):
            raise ValueError("Remove possible credentials or local paths from knowledge.")
        if path.name == "README.md":
            continue
        try:
            rules.check_write(text, None, lambda scope: scope == SCOPE, lambda _: False)
            note = decode(path.name, text, SCOPE)
            meta = rules.meta(text)
            if (meta["name"], meta["type"]) != (note.ref.id, note.kind):
                raise ValueError("metadata mismatch")
            if not note.body.strip():
                raise ValueError("empty content")
            if note.provenance.recorded_at.utcoffset() is None:
                raise ValueError("missing time zone")
            if note.lifecycle not in {"active", "evidence"} or note.kind in {"feedback", "proposal"}:
                raise ValueError("review material belongs in the review workflow")
            if note.kind in {"finding", "handoff", "observation"} and (
                note.basis != "agent-reported" or note.lifecycle != "evidence"
            ):
                raise ValueError("observations must stay attributed evidence")
        except (StoreError, ValueError, YAMLError, rules.RuleError) as exc:
            raise ValueError(
                f"Invalid record in {path.name}. Check frontmatter, identity and evidence status."
            ) from exc
        notes[note.ref.id] = note
    if not notes:
        raise ValueError("No knowledge records found.")
    for note in notes.values():
        validate_links(note, notes)
    return notes


def validate_links(note, notes):
    if note.project_id and (note.project_id not in notes or notes[note.project_id].kind != "project"):
        raise ValueError(f"{note.ref.id} has an unknown project.")
    for link in note.links:
        other = notes.get(link.target)
        if not other or other.ref == note.ref:
            raise ValueError(f"{note.ref.id} has a missing or self-referential link to {link.target}.")
        if link.relation == "follows" and (
            other.kind not in {"finding", "observation", "handoff"} or other.project_id != note.project_id
        ):
            raise ValueError("A follows link needs earlier evidence from the same project.")


def check_revisions(root, notes, base):
    """Check a proposed working tree against the last accepted ref, including concurrent edits."""
    commit = git(root, "rev-parse", "--verify", "--end-of-options", base + "^{commit}")
    git(root, "merge-base", "--is-ancestor", commit, "HEAD")
    for name in git(root, "ls-tree", "--name-only", commit + ":knowledge").splitlines():
        if name == "README.md":
            continue
        old = decode(name, git(root, "show", f"{commit}:knowledge/{name}"), SCOPE)
        new = notes.get(old.ref.id)
        if not new:
            raise ValueError(f"Missing established record {name}.")
        # git() strips the final newline. Compare Markdown without trailing whitespace.
        if old.model_copy(update={"body": old.body.rstrip()}) == new.model_copy(
            update={"body": new.body.rstrip()}
        ):
            continue
        if old.lifecycle == "evidence":
            raise ValueError(f"Preserve {name} and add a linked correction.")
        if new.revision != old.revision + 1 or new.provenance == old.provenance:
            raise ValueError(f"Update the revision and provenance of {name} against {base}.")


def add_note(folder, notes, args):
    evidence = EvidenceInput(
        title=args.title, body=args.body.strip(), source=args.source, follows=args.follows
    )

    links = [Link(relation="documents", target=args.project)] if args.project else []
    links.extend(Link(relation="supports", target=name) for name in dict.fromkeys(args.link))
    note = evidence_record(SCOPE, args.id, args.kind, Actor(args.actor, {}), evidence, args.project, links)
    validate_links(note, notes)
    content = encode(note, None)
    if LOCAL_PATH.search(content):
        raise ValueError("Use a repository-relative source and remove local paths.")
    target = folder / f"{note.ref.id}.md"
    existing = notes.get(note.ref.id)
    if existing:
        exclude = {"provenance": {"recorded_at"}}
        if existing.model_dump(exclude=exclude) == note.model_dump(exclude=exclude):
            return {"existing": target.name}
        raise ValueError("Record ID already in use. Choose a new ID for a distinct observation.")
    for other in notes.values():
        if (
            other.kind == note.kind
            and other.project_id == note.project_id
            and normalize(other.body) == normalize(note.body)
            and other.provenance.actor == args.actor
            and other.provenance.source == evidence.source
        ):
            raise ValueError(f"Possible duplicate of {other.ref.id}. Inspect the prior record first.")
    # Link a complete file into place exclusively, even if another process chose the same ID.
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=folder, suffix=".tmp", prefix="."
    ) as out:
        out.write(content)
        out.flush()
        os.link(out.name, target)
    return {"created": "knowledge/" + target.name, "basis": note.basis}


def observe(root, result, args):
    from .observatory import render

    if not result["working_memory"] or not result.get("trace", {}).get("rounds"):
        raise ValueError("Choose a matching cue and at most 256 eligible nodes for a replay.")
    folder = root / ".brain"
    if folder.is_symlink():
        raise ValueError("Expected a local .brain directory.")
    folder.mkdir(mode=0o700, exist_ok=True)
    frame = {"title": args.task, "task": args.task, "use_case": args.use_case, **result}
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        page = Path(temp) / "observatory.html"
        render({"checkout": True, "tasks": [frame]}, page)
        page.replace(folder / "observatory.html")
    return {"page": ".brain/observatory.html", "nodes": len(frame["trace"]["nodes"])}


def run(root, args):
    notes = read_notes(root)
    if args.command == "check":
        if args.base:
            check_revisions(root, notes, args.base)
        return {
            "records": len(notes),
            "links": sum(len(r.links) for r in notes.values()),
            "conflicts": conflict_groups(list(notes.values())),
        }
    if args.command == "add":
        return add_note(root / "knowledge", notes, args)
    project = Ref(scope=SCOPE, id=args.project) if args.project else None
    if project and (project.id not in notes or notes[project.id].kind != "project"):
        raise ValueError("Unknown project.")
    request = Recall(
        task=args.task,
        scopes=[SCOPE],
        use_case=args.use_case,
        project=project,
        limit=args.limit,
        trace=args.command == "observe" or args.trace,
    )
    head = git(root, "rev-parse", "HEAD")
    if git(root, "status", "--porcelain", "--", "knowledge"):
        head = "working-tree"
    result = recall_context({SCOPE: notes}, request, {SCOPE: head})
    return observe(root, result, args) if args.command == "observe" else result


def main(args):
    try:
        print(json.dumps(run(ROOT, args), ensure_ascii=False, indent=2))
    except (ValidationError, YAMLError, StoreError):
        raise SystemExit(
            "Invalid record or arguments. Check IDs, lengths and the knowledge format."
        ) from None
    except subprocess.SubprocessError:
        raise SystemExit("Git operation failed. Check the checkout, base ref and ancestry.") from None
    except OSError:
        raise SystemExit("File operation failed. Check for concurrent contributions and retry.") from None
    except (ValueError, rules.RuleError) as exc:
        raise SystemExit(str(exc)) from None
    return 0
