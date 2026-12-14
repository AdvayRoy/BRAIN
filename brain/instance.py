"""Local initialization and configuration. A profile supplies defaults, never permissions."""

import hashlib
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

EDITION = Literal["personal", "commercial", "builder", "enterprise", "research", "custom"]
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
    "personal": ("identity", "visual", "writing", "experience", "strategy", "projects"),
    "builder": ("engineering", "visual", "writing", "projects", "research", "operations", "strategy"),
    "commercial": (
        "identity",
        "visual",
        "writing",
        "projects",
        "strategy",
        "operations",
        "engineering",
        "research",
    ),
    "research": ("research", "projects", "engineering", "writing", "operations"),
    "custom": (),
}
PRIMARY = {k: PROFILES[k] for k in ("personal", "commercial", "builder")}
PRESETS = PROFILES | {"enterprise": PROFILES["commercial"][:-1]}
SENSITIVE = re.compile(
    r"(?i)\bbearer\s+[a-z\d._~+/-]{12,}|"
    r"\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|passwd|x-amz-signature|signature)\b[\"']?\s*[:=]\s*[\"']?[^\s\"']{6,}|"
    r"https?://[^\s/@]+@|[?&](?:token|sig|key|auth)=[^\s&]+"
)
LOCAL_PATH = re.compile(r"(?:/(?:Users|home|private/var|tmp)/|[A-Za-z]:[\\/]Users[\\/])", re.IGNORECASE)
FILENAME = "brain.json"


def runtime_files(source):
    manifest = source / "distribution.sha256"
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError("Initialize from a verified Crossgrain distribution, outside an existing vault.")
    for entry in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = entry.split("  ", 1)
        path = source / name
        if (
            (
                not name.startswith(("brain/", "docs/"))
                and name
                not in {
                    ".gitattributes",
                    "AGENTS.md",
                    ".gitignore",
                    "LICENSE",
                    "requirements.txt",
                    "requirements-core.txt",
                    "requirements-graphify.txt",
                }
            )
            or ".." in Path(name).parts
            or path.resolve() != source.resolve() / name
            or not path.is_file()
        ):
            raise ValueError("Invalid distribution path. Use a clean release.")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Distribution changed at {name}. Use a clean release.")
        yield name, data


class Instance(StrictModel):
    version: Literal[1] = 1
    instance_id: uuid.UUID | None = None
    name: Short
    edition: EDITION
    owner: Short | None = None
    purpose: Short | None = None
    guidance: Short | None = None
    domains: Annotated[list[Slug], Field(max_length=len(DOMAINS))]
    agents: Annotated[list[Slug], Field(max_length=24)] = Field(default_factory=list)
    contributions: Literal["suggest", "review", "read-only"] = "suggest"
    policy: Literal["private", "synthetic"] = "private"
    repository: Annotated[str, Field(pattern=r"^[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+$", max_length=140)] | None = (
        None
    )


def safe_text(text):
    if any(pattern.search(text) for pattern in (CREDENTIAL, SECRET, LOCAL_PATH, SENSITIVE)):
        raise ValueError("Remove possible credentials or local paths.")


def validate_config(config):
    safe_text(config.model_dump_json())
    if set(config.domains) - DOMAINS.keys() or len(set(config.domains)) != len(config.domains):
        raise ValueError("Choose distinct domains from `python -m brain profiles`.")
    if config.repository and (
        config.repository.casefold() == "advayroy/brain" or set(config.repository.split("/")) & {".", ".."}
    ):
        raise ValueError("Choose an independent private GitHub repository.")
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
            domains=list(dict.fromkeys([*PRESETS[args.edition], *args.domain])),
            policy="synthetic" if args.example else "private",
            repository=args.repository,
            agents=list(dict.fromkeys(args.agent)),
            contributions=args.contributions,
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
        for name, data in runtime_files(source):
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            (dest / name).write_bytes(data)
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
