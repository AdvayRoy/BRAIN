"""Local initialization and configuration. A profile supplies defaults, never permissions."""

import re
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field

from ._vendor.khala.rules import SECRET
from .model import Short, Slug, StrictModel
from .repository import CREDENTIAL, git_environment

EDITION = Literal["personal", "builder", "enterprise", "research", "custom"]
DOMAINS = {
    "identity": "Identity, principles and confirmed preferences",
    "visual": "Visual identities, references and taste",
    "writing": "Writing styles and audience conventions",
    "engineering": "Architecture, standards and technical decisions",
    "projects": "Project state, tasks and handoffs",
    "research": "Hypotheses, methodology, evidence and contradictions",
    "experience": "Experiences, reflections and lessons",
    "strategy": "Goals, priorities and strategy",
    "operations": "Procedures and operating standards",
}
PROFILES = {
    "personal": ("identity", "writing", "experience", "strategy"),
    "builder": ("engineering", "visual", "writing", "projects", "research", "operations", "strategy"),
    "enterprise": ("identity", "visual", "writing", "projects", "strategy", "operations", "engineering"),
    "research": ("research", "projects", "engineering", "writing", "operations"),
    "custom": (),
}
LOCAL_PATH = re.compile(r"(?:/(?:Users|home|private/var|tmp)/|[A-Za-z]:[\\/]Users[\\/])", re.IGNORECASE)
FILENAME = "brain.json"
RUNTIME_FILES = {"requirements-core.txt", "requirements.txt", "AGENTS.md", ".gitignore", "LICENSE"}


class Instance(StrictModel):
    version: Literal[1] = 1
    instance_id: uuid.UUID | None = None
    name: Short
    edition: EDITION
    owner: Short | None = None
    purpose: Short | None = None
    guidance: Short | None = None
    domains: Annotated[list[Slug], Field(max_length=len(DOMAINS))]
    policy: Literal["private", "synthetic"] = "private"
    repository: Annotated[str, Field(pattern=r"^[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+$", max_length=140)] | None = (
        None
    )


def safe_text(text):
    if any(pattern.search(text) for pattern in (CREDENTIAL, SECRET, LOCAL_PATH)):
        raise ValueError("Remove possible credentials or local paths.")


def validate_config(config):
    safe_text(config.model_dump_json())
    if set(config.domains) - DOMAINS.keys() or len(set(config.domains)) != len(config.domains):
        raise ValueError("Choose distinct domains from `python -m brain profiles`.")
    return config


def read_config(root):
    path = root / FILENAME
    if path.is_symlink():
        raise ValueError("brain.json must be a regular file.")
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_size > 16384:
        raise ValueError("Invalid brain.json.")
    return validate_config(Instance.model_validate_json(path.read_text(encoding="utf-8")))


def config_for(args):
    return validate_config(
        Instance(
            name=args.name,
            owner=args.owner,
            purpose=args.purpose,
            guidance=args.guidance,
            edition=args.edition,
            domains=list(dict.fromkeys([*PROFILES[args.edition], *args.domain])),
            policy="synthetic" if args.example else "private",
            repository=args.repository,
        )
    )


def run_git(root, *args, **kwargs):
    return subprocess.run(
        ["git", *args],
        cwd=root,
        env=git_environment(),
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
        **kwargs,
    ).stdout.strip()


def write_config(root, config):
    data = validate_config(config).model_dump_json(indent=2, exclude_none=True) + "\n"
    target = root / FILENAME
    if target.is_symlink():
        raise ValueError("Refusing to replace a symlink.")
    with tempfile.NamedTemporaryFile(dir=root, mode="w", encoding="utf-8", delete=False) as tmp:
        tmp.write(data)
    pending = Path(tmp.name)
    try:
        pending.replace(target)
    finally:
        pending.unlink(missing_ok=True)


def initialize(source, args, *, config=None, first=None):
    dest = Path(args.directory).expanduser().absolute()
    config = (config or config_for(args)).model_copy(update={"instance_id": uuid.uuid4()})
    if not dest.parent.is_dir() or dest.exists() or dest.is_symlink():
        raise ValueError("Choose a new directory with an existing parent.")
    # A separately initialized repository inside another worktree is easily staged by mistake.
    probe = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=dest.parent,
        check=False,
        env=git_environment(),
        capture_output=True,
        text=True,
        timeout=30,
    )
    if probe.stdout.strip() == "true":
        raise ValueError("Choose a directory outside existing Git worktrees.")
    dest.mkdir(mode=0o700)
    try:
        for path in sorted((source / "brain").rglob("*")):
            relative = path.relative_to(source)
            if path.is_symlink() or not path.is_file() or "__pycache__" in relative.parts:
                continue
            if path.suffix in {".py", ".html", ".js", ".css", ".woff2", ".svg"} or path.name in {
                "UPSTREAM.md",
                "LICENSE",
                "Inter-LICENSE.txt",
                "SKILL.md",
            }:
                (dest / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, dest / relative)
        for name in sorted(RUNTIME_FILES):
            path = source / name
            if path.is_file() and not path.is_symlink():
                shutil.copyfile(path, dest / name)
        for name in ("using-brain.md", "quickstart.md"):
            (dest / "docs").mkdir(exist_ok=True)
            shutil.copyfile(source / "docs" / name, dest / "docs" / name)
        (dest / "knowledge").mkdir()
        (dest / "knowledge" / "README.md").write_text(
            "# Knowledge\n\nSee [brain.json](../brain.json) for edition and domains and "
            "[the user guide](../docs/using-brain.md) for capture and review.\n",
            encoding="utf-8",
        )
        (dest / "README.md").write_text(
            "# Crossgrain\n\nStart with [the quickstart](docs/quickstart.md). Read [brain.json](brain.json) for this instance's profile, "
            "[AGENTS.md](AGENTS.md) for the agent protocol and "
            "[the guide](docs/using-brain.md) for setup.\n",
            encoding="utf-8",
        )
        write_config(dest, config)
        if args.example:
            from .examples import seed

            seed(dest, config.edition)
        from .checkout import read_notes

        if first:
            from .__main__ import parser
            from .checkout import run

            run(
                dest,
                parser().parse_args(
                    [
                        "record",
                        "first-practice",
                        "--title",
                        "First practice",
                        "--kind",
                        "preference",
                        "--body=" + first,
                        "--source",
                        "onboarding:explicit-confirmation",
                        "--actor",
                        "local-owner",
                        "--confirm-owner",
                    ]
                ),
            )
        read_notes(dest)
        run_git(dest, "init", "--template=", "-b", "main")
        run_git(dest, "add", ".")
        # Keep the owner's identity and credentials out of the generated bootstrap commit.
        run_git(
            dest,
            "-c",
            "user.name=Crossgrain",
            "-c",
            "user.email=brain@brain.invalid",
            "-c",
            "commit.gpgSign=false",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qm",
            "Initialize Crossgrain vault",
        )
    except BaseException:
        shutil.rmtree(dest)
        raise
    return {
        "directory": str(dest),
        "edition": config.edition,
        "domains": config.domains,
        "head": run_git(dest, "rev-parse", "HEAD"),
    }
