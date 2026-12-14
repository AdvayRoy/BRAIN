"""Work directly with the Markdown knowledge in a normal, single-domain Git clone."""

import json
import os
import re
import subprocess
import tempfile
from argparse import Namespace
from pathlib import Path

from pydantic import TypeAdapter, ValidationError
from yaml import YAMLError

from . import vault
from ._vendor.khala import rules
from ._vendor.khala.store import StoreError
from .auth import Actor
from .instance import DOMAINS, PRIMARY, PROFILES, initialize, read_config, safe_text
from .model import EvidenceInput, Link, Recall, Record, Ref, Slug
from .repository import STATUS, decode, encode, git_environment
from .service import conflict_groups, evidence_record, normalize, recall_context

SCOPE = "workshop"
ROOT = Path(__file__).resolve().parents[1]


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
        safe_text(text)
        if path.name == "README.md":
            continue
        try:
            rules.check_write(text, None, lambda scope: scope == SCOPE, lambda _: False)
            note = decode(path.name, text, SCOPE)
            safe_text(note.model_dump_json())
            meta = rules.meta(text)
            if (meta["name"], meta["type"], meta["status"]) != (
                note.ref.id,
                note.kind,
                STATUS[note.lifecycle],
            ):
                raise ValueError("metadata mismatch")
            if not note.body.strip():
                raise ValueError("empty content")
            if note.provenance.recorded_at.utcoffset() is None:
                raise ValueError("missing time zone")
            if note.lifecycle not in {"active", "evidence", "archived"} or note.kind == "proposal":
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
    seen = set()
    for note in notes.values():
        validate_links(note, notes)
        vault.check_record(note, notes)
        if note.signal:
            signature = feedback_key(note)
            if signature in seen:
                raise ValueError("Duplicate reviewer judgment for the same association and revisions.")
            seen.add(signature)
    return notes


def feedback_key(note):
    return note.provenance.actor, note.signal.model_dump_json(exclude={"outcome"})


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
    if "brain.json" in git(root, "ls-tree", "--name-only", commit, "--", "brain.json").splitlines():
        from .instance import Instance

        old_config = Instance.model_validate_json(git(root, "show", commit + ":brain.json"))
        config = read_config(root)
        if not config or (old_config.instance_id, old_config.policy) != (config.instance_id, config.policy):
            raise ValueError("Preserve the vault identity and audience policy.")
    established = set()
    for name in git(root, "ls-tree", "--name-only", commit + ":knowledge").splitlines():
        if name == "README.md":
            continue
        old = decode(name, git(root, "show", f"{commit}:knowledge/{name}"), SCOPE)
        established.add(old.ref.id)
        new = notes.get(old.ref.id)
        if not new:
            raise ValueError(f"Missing established record {name}.")
        # git() strips the final newline. Compare Markdown without trailing whitespace.
        if old.model_copy(update={"body": old.body.rstrip()}) == new.model_copy(
            update={"body": new.body.rstrip()}
        ):
            continue
        if old.kind != new.kind:
            raise ValueError(f"Preserve the established record kind for {name}.")
        if old.lifecycle == "evidence":
            raise ValueError(f"Preserve {name} and add a linked correction.")
        if new.revision != old.revision + 1 or new.provenance == old.provenance:
            raise ValueError(f"Update the revision and provenance of {name} against {base}.")

    for slug in notes.keys() - established:
        note = notes[slug]
        if note.revision != 1:
            raise ValueError(f"New record {slug} must start at revision 1.")
        if note.signal and (notes[note.signal.origin].revision, notes[note.signal.target].revision) != (
            note.signal.origin_revision,
            note.signal.target_revision,
        ):
            raise ValueError(f"New feedback {slug} refers to stale revisions.")


def add_note(folder, notes, args):
    evidence = EvidenceInput(
        title=args.title, body=args.body.strip(), source=args.source, follows=args.follows
    )

    links = [Link(relation="documents", target=args.project)] if args.project else []
    links.extend(Link(relation="supports", target=name) for name in dict.fromkeys(args.link))
    note = evidence_record(SCOPE, args.id, args.kind, Actor(args.actor, {}), evidence, args.project, links)
    return create_note(folder, notes, note)


def create_note(folder, notes, note):
    validate_links(note, notes)
    vault.check_record(note, notes)
    content = encode(note, None)
    safe_text(content)
    target = folder / f"{note.ref.id}.md"
    existing = notes.get(note.ref.id)
    if existing:
        exclude = {"provenance": {"recorded_at"}}
        if existing.model_dump(exclude=exclude) == note.model_dump(exclude=exclude):
            return {"existing": target.name}
        raise ValueError("Record ID already in use. Choose a new ID for a distinct observation.")
    for other in notes.values():
        if (
            not note.signal
            and other.kind == note.kind
            and other.applies_to == note.applies_to
            and other.project_id == note.project_id
            and normalize(other.body) == normalize(note.body)
            and other.provenance.actor == note.provenance.actor
            and other.provenance.source == note.provenance.source
        ):
            raise ValueError(f"Possible duplicate of {other.ref.id}. Inspect the prior record first.")
    if note.signal and any(r.signal and feedback_key(r) == feedback_key(note) for r in notes.values()):
        raise ValueError("Duplicate reviewer judgment for the same association and revisions.")
    # Link a complete file into place exclusively, even if another process chose the same ID.
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=folder, suffix=".tmp", prefix="."
    ) as out:
        out.write(content)
        out.flush()
        os.link(out.name, target)
    return {"created": "knowledge/" + target.name, "basis": note.basis}


def verify_snapshot(root, expected):
    """Verify the operator's pin locally. Only the caller can establish freshness and authorization."""
    if not (root / ".git").exists():
        raise ValueError("Use a full Git clone for agent initialization.")
    remotes = git(root, "remote").splitlines()
    if remotes and remotes != ["origin"]:
        raise ValueError("Use an independent checkout with just the approved origin.")
    config = read_config(root)
    if config and config.repository and remotes:
        vault.check_origin(root, config.repository)
    ref = "refs/remotes/origin/main" if remotes else "refs/heads/main"
    if (
        git(root, "rev-parse", "HEAD") != expected
        or git(root, "rev-parse", ref) != expected
        or git(
            root,
            "status",
            "--porcelain",
            "--ignored",
            "--untracked-files=all",
            "--",
            "knowledge",
            "brain.json",
        )
        or git(root, "status", "--porcelain")
    ):
        raise ValueError(
            "Use a clean clone of accepted main and supply its full SHA with --at. For drafts use context."
        )
    # Skip-worktree and assume-unchanged can hide edits from status.
    paths = git(root, "ls-files", "-v", "--", "knowledge", "brain.json").splitlines()
    if any(not line.startswith("H ") for line in paths):
        raise ValueError("Use a full checkout without hidden index changes.")


def writable(root):
    if (root / "distribution.sha256").exists():
        raise ValueError("The public distribution is for examples. Use start to create an independent brain.")
    if not (root / ".git").exists():
        return  # initial practice during bootstrap
    for remote in git(root, "remote").splitlines():
        for flags in ((), ("--push",)):
            urls = subprocess.run(
                ["git", "remote", "get-url", *flags, "--all", "--", remote],
                cwd=root,
                capture_output=True,
                check=True,
                text=True,
                timeout=10,
            ).stdout
            if any(
                re.search(r"github\.com(?::\d+)?[/:]+advayroy/brain(?:\.git)?/*$", url, re.IGNORECASE)
                for url in urls.splitlines()
            ):
                raise ValueError("Remove the public distribution remote before drafting knowledge.")


def snapshot(root):
    if not (root / ".git").exists():
        return "source-snapshot"
    if git(root, "status", "--porcelain", "--", "knowledge", "brain.json"):
        return "working-tree"
    return git(root, "rev-parse", "HEAD")


def query(notes, args, head):
    project = Ref(scope=SCOPE, id=args.project) if args.project else None
    if project and (
        project.id not in notes
        or notes[project.id].kind != "project"
        or notes[project.id].lifecycle != "active"
    ):
        raise ValueError("Unknown or archived project.")
    result = None
    if args.task:
        request = Recall(
            task=args.task,
            scopes=[SCOPE],
            use_case=args.use_case,
            project=project,
            limit=args.limit,
            mode=getattr(args, "mode", "associative"),
            palette=getattr(args, "palette", []),
            trace=args.command == "observe" or getattr(args, "trace", False),
        )
        result = recall_context({SCOPE: notes}, request, {SCOPE: head})
    elif args.command != "observe":
        raise ValueError("Provide a task for this command.")
    return result


def brief(notes, args, result, config):
    project = notes.get(args.project)
    # Fill continuity gaps without perturbing the model's ranked retrieval or crossing projects.
    extras = []
    winners = {x["node"].split("/")[-1] for x in result["working_memory"]}
    if config and config.edition in {"commercial", "enterprise"}:
        identity = next(
            (
                r
                for r in notes.values()
                if r.kind == "identity"
                and not r.project_id
                and not r.applies_to
                and r.lifecycle == "active"
                and r.basis == "owner-confirmed"
            ),
            None,
        )
        if identity and identity.ref.id not in winners:
            extras.append(identity)
    if project:
        candidates = sorted(
            (
                r
                for r in notes.values()
                if r.project_id == args.project
                and r.lifecycle != "archived"
                and (not r.applies_to or args.use_case in r.applies_to)
            ),
            key=lambda r: r.provenance.recorded_at,
            reverse=True,
        )
        from .cognition import FOCUS, REGION

        focus = FOCUS.get(args.use_case)
        for kind in ("handoff", "task", "decision", "procedure"):
            if focus and REGION[kind] not in focus and args.use_case != "engineering-handoff":
                continue
            item = next((r for r in candidates if r.kind == kind and r.task_status != "done"), None)
            if item and item.ref.id not in winners:
                extras.append(item)
    if any(
        link.target in winners
        for note in notes.values()
        if note.lifecycle == "evidence"
        for link in note.links
        if link.relation == "follows"
    ):
        result["assessment"]["flags"].append("later_evidence_exists")
    return vault.agent_context(args, result, config, project, extras)


def infer_scope(args, notes):
    # Only an unambiguous whole ID in the task is eligible. Never infer authority.
    text = " " + " ".join(re.findall("[a-z0-9]+", args.task.lower())) + " "

    def match(ids):
        hits = {v for v in ids if " " + v.replace("-", " ") + " " in text}
        return next(iter(hits)) if len(hits) == 1 else None

    live = [n for n in notes.values() if n.lifecycle != "archived"]
    project = args.project or match(n.ref.id for n in live if n.kind == "project")
    case = args.use_case or match(
        v for n in live if not n.project_id or n.project_id == project for v in n.applies_to
    )
    return Namespace(**(vars(args) | {"project": project, "use_case": case}))


TOUR = (
    ("Dock sign for visitors", "exhibit-poster"),
    ("Technical results table", "technical-report"),
    ("Pier nine review handoff", "engineering-handoff"),
)


def report_for(root, args, notes, config):
    from .cognition import REGION

    head = snapshot(root)
    records = [
        r.model_dump(mode="json", exclude_none=True) | {"region": REGION.get(r.kind, "review")}
        for r in notes.values()
    ]
    tasks = []
    requests = [args] if args.task else []
    if args.tour:
        if "harborlight" not in notes or (
            config and (config.policy != "synthetic" or config.edition != "builder")
        ):
            raise ValueError("The tour is only for the fictional Builder example.")
        requests.extend(
            Namespace(
                **(vars(args) | {"task": task, "project": "harborlight", "use_case": case, "palette": []})
            )
            for task, case in TOUR
        )
    for req in requests:
        req = infer_scope(req, notes)
        result = query(notes, req, head)
        tasks.append(
            {
                "title": req.task,
                "task": req.task,
                "use_case": req.use_case,
                "project": req.project,
                "brief": brief(notes, req, result, config),
                **result,
            }
        )
    history = (
        git(root, "log", "-20", "--format=%h%x09%as%x09%s", "--", "knowledge").splitlines()
        if (root / ".git").exists()
        else []
    )
    report = {
        "checkout": True,
        "profiles": PRIMARY
        | ({config.edition: config.domains} if config and config.edition not in PRIMARY else {}),
        "domains": DOMAINS,
        "tasks": tasks,
        "records": records,
        "head": head,
        "history": history,
        "instance": config.model_dump(mode="json") if config else None,
        "conflicts": conflict_groups(list(notes.values())),
    }
    return report


def observe(root, args, notes, config):
    from .observatory import render

    folder = root / ".brain"
    if folder.is_symlink():
        raise ValueError("Expected a local .brain directory.")
    folder.mkdir(mode=0o700, exist_ok=True)
    report = report_for(root, args, notes, config)
    result = report["tasks"][0] if report["tasks"] else {}
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        page = Path(temp) / "observatory.html"
        render(report, page)
        page.chmod(0o600)
        page.replace(folder / "observatory.html")
    return {
        "page": ".brain/observatory.html",
        "records": len(notes),
        "nodes": len((result or {}).get("trace", {}).get("nodes", [])),
        "flags": (result or {}).get("assessment", {}).get("flags", []),
    }


def run(root, args):
    if args.command in {"teach", "configure", "add", "feedback", "record", "update"} or (
        args.command == "analyze" and args.draft
    ):
        writable(root)
    if args.command == "agent":
        verify_snapshot(root, args.at)
    if args.command in {"start", "configure", "teach"}:
        from .guide import setup, teach

        return teach(root) if args.command == "teach" else setup(root, getattr(args, "directory", None))
    if args.command == "desk":
        from .desk import open_desk

        return open_desk(root, args)
    if args.command == "profiles":
        return {
            "editions": PRIMARY,
            "configurations": {k: v for k, v in PROFILES.items() if k not in PRIMARY},
            "domains": DOMAINS,
        }
    if args.command == "init":
        return initialize(root, args)
    config = read_config(root)
    if args.command == "preflight":
        return vault.preflight(root, config, args.repository)
    notes = read_notes(root)
    if args.command == "analyze":
        from .acquire import analyze

        return analyze(root, notes, args)
    if args.command == "check":
        if args.base:
            check_revisions(root, notes, args.base)
        return {
            "records": len(notes),
            "links": sum(len(r.links) for r in notes.values()),
            "conflicts": conflict_groups(list(notes.values())),
        }
    if args.command == "search":
        return vault.search(notes, args)
    if args.command == "add":
        return add_note(root / "knowledge", notes, args)
    if args.command in {"record", "feedback"}:
        note = (
            vault.make_record(args, SCOPE) if args.command == "record" else vault.feedback(args, notes, SCOPE)
        )
        return create_note(root / "knowledge", notes, note)
    if args.command in {"show", "history", "update"}:
        slug = TypeAdapter(Slug).validate_python(args.id)
        if slug not in notes:
            raise ValueError("Unknown record. Use search to find an ID.")
        path = f"knowledge/{slug}.md"
        if args.command == "history":
            return git(root, "log", "-30", "--format=%h %as %s", "--", path)
        note = notes[slug]
        if args.command == "show":
            return note.model_dump(mode="json")
        changed = vault.update(args, note)
        validate_links(changed, notes)
        vault.check_record(changed, notes)
        return vault.save_update(root / path, changed, note)
    if args.command == "observe":
        return observe(root, args, notes, config)
    if args.command in {"agent", "context"}:
        args = infer_scope(args, notes)
    result = query(notes, args, snapshot(root))
    if args.command == "agent":
        verify_snapshot(root, args.at)
    if args.command in {"agent", "context"}:
        return brief(notes, args, result, config)
    return result


def main(args):
    try:
        result = run(ROOT, args)
        print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2))
    except (ValidationError, YAMLError, StoreError):
        raise SystemExit(
            "Invalid record or arguments. Check IDs, lengths and the knowledge format."
        ) from None
    except subprocess.SubprocessError:
        if args.command == "preflight":
            raise SystemExit(
                "Could not verify destination. Check origin, gh auth status and repository access."
            ) from None
        raise SystemExit("Git operation failed. Check the checkout, base ref and ancestry.") from None
    except FileExistsError:
        raise SystemExit(
            "An update already exists or is in progress. Inspect the checkout before retrying."
        ) from None
    except FileNotFoundError:
        raise SystemExit(
            "A file or command is missing. Check paths and install Git or gh as needed."
        ) from None
    except OSError:
        raise SystemExit("File operation failed. Check checkout permissions and local storage.") from None
    except (ValueError, rules.RuleError) as exc:
        raise SystemExit(str(exc)) from None
    return 0
