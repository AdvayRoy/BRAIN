"""Operator setup for a trusted, whole-scope local Git replica."""

import tempfile
from pathlib import Path

from .auth import Grant, Settings, make_token, token_digest, write_private, write_settings
from .repository import Busy, ScopeRepository, Snapshot


def fast_forward(repo: ScopeRepository, source: Path) -> str:
    """Import a reviewed local main only. Never merge, execute hooks from a checkout or push."""
    old = repo.head()
    source = source.resolve(strict=True)
    # Resolve the advertised object first. FETCH_HEAD is shared between concurrent fetches.
    advertised = repo._git("ls-remote", "--exit-code", "--", str(source), repo.ref).stdout
    head = advertised.decode().split()[0]
    if old == head:
        return head
    repo._git("fetch", "--no-tags", "--no-write-fetch-head", "--", str(source), head)
    if old and repo._git("merge-base", "--is-ancestor", old, head, check=False).returncode:
        raise ValueError("divergent replica, replay the intended mutation on the accepted head")
    if not Snapshot(repo.repo, repo.scope, head).knowledge():
        raise ValueError("expected BRAIN records for this scope")
    if not repo._swap(repo.ref, head, old or None):
        raise Busy()
    return head


def provision(home: Path, source: Path, scope: str, actor: str, grants: list[str]) -> str:
    """Create fresh host credentials outside the repository. Only an operator provisions a home."""
    token = make_token()
    grant = Grant(id=actor, token_sha256=token_digest(token), scopes={scope: {"read", *grants}})
    settings = Settings(scopes=[scope], principals=[grant])
    if home.exists():
        raise FileExistsError(home)
    with tempfile.TemporaryDirectory(dir=home.parent) as staging:
        root = Path(staging) / "instance"
        root.mkdir(mode=0o700)
        (root / "knowledge").mkdir(mode=0o700)
        (root / "clients").mkdir(mode=0o700)
        repo = ScopeRepository(root, scope)
        repo.create()
        head = fast_forward(repo, source)
        write_settings(root, settings)
        write_private(root / "clients" / f"{actor}.token", token + "\n")
        root.rename(home)
    return head
