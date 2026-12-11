"""One bare Git repository per scope. An update publishes one immutable tree."""

import json
import os
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

import yaml

from ._vendor.khala import rules
from ._vendor.khala.store import Store, StoreError
from .model import Record

STATUS = {
    "active": "active",
    "evidence": "active",
    "proposed": "proposed",
    "approved": "outdated",
    "rejected": "outdated",
    "archived": "outdated",
}
CREDENTIAL = re.compile(r"\bbrn_[A-Za-z0-9_-]{43}\b")
GIT_KEYS = {
    "GIT_INDEX_FILE",
    "GIT_AUTHOR_NAME",
    "GIT_AUTHOR_EMAIL",
    "GIT_COMMITTER_NAME",
    "GIT_COMMITTER_EMAIL",
}


def git_environment(extra=None):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
    env.update({key: extra[key] for key in GIT_KEYS if extra and key in extra})
    return env


def encode(record: Record, previous: str | None) -> str:
    header = {
        "name": record.ref.id,
        "description": f"Crossgrain {record.kind} record",
        "metadata": {
            "scope": record.ref.scope,
            "status": STATUS[record.lifecycle],
            "type": record.kind,
        },
        "brain": record.model_dump(mode="json", exclude={"body"}, exclude_none=True),
    }
    text = "---\n" + yaml.safe_dump(header, sort_keys=False, allow_unicode=True) + "---\n" + record.body
    if CREDENTIAL.search(text):
        raise rules.RuleError("content looks like it contains a credential")
    text, _ = rules.check_write(text, previous, lambda scope: scope == record.ref.scope, lambda _: False)
    return text


def decode(path: str, text: str, scope: str) -> Record:
    header = rules.FRONT.match(text)
    if not header:
        raise StoreError("record is missing frontmatter")
    data = yaml.safe_load(header[1])
    if not isinstance(data, dict) or not isinstance(data.get("brain"), dict) or "body" in data["brain"]:
        raise StoreError("record is missing its BRAIN metadata")
    record = Record.model_validate({"body": text[header.end() :], **data["brain"]})
    if record.ref.scope != scope or path != record.ref.id + ".md":
        raise StoreError("record identity does not match its repository")
    return record


class Snapshot(Store):
    """Reuse Khala's bulk reader at one fixed Git revision."""

    def __init__(self, repo: Path, scope: str, head: str):
        super().__init__(repo)
        self.scope = scope
        self.commit = head

    def _git(self, *args, input=None, env=None, check=True):
        return super()._git(*args, input=input, env=git_environment(env), check=check)

    def head(self):
        return self.commit

    def knowledge(self) -> dict[str, Record]:
        return {r.name[:-3]: decode(r.name, r.text, self.scope) for r in self.records().values()}

    def receipt(self, path: str) -> dict | None:
        if not self.commit:
            return None
        entry = self._git("ls-tree", "-z", self.commit, "--", path).stdout
        if not entry:
            return None
        info, _ = entry.decode().split("\t", 1)
        _, kind, blob = info.split()
        if kind != "blob":
            raise StoreError("invalid mutation receipt")
        return json.loads(self._git("cat-file", "blob", blob).stdout)

    def versions(self, record_id: str, limit: int) -> list[dict]:
        if not self.commit:
            return []
        name = record_id + ".md"
        versions = []
        for commit in self._log(["-n", str(limit), self.commit, "--", name]):
            _, changed = commit["blobs"][name]
            if changed:
                record = decode(name, self.blob_text(changed), self.scope)
                versions.append(
                    {
                        "commit": commit["sha"],
                        "commit_actor": commit["author"],
                        "record": record.model_dump(mode="json"),
                    }
                )
        return versions


class ScopeRepository(Store):
    def __init__(self, root: Path, scope: str):
        super().__init__(root / "knowledge" / f"{scope}.git")
        self.scope = scope

    def _git(self, *args, input=None, env=None, check=True):
        return super()._git(*args, input=input, env=git_environment(env), check=check)

    def create(self):
        self.repo.mkdir(mode=0o700)
        self._git("init", "--quiet", "--bare", "--initial-branch=main", "--object-format=sha1", "--template=")

    def snapshot(self) -> Snapshot:
        return Snapshot(self.repo, self.scope, self.head())

    def transact(
        self,
        actor: str,
        operation: str,
        receipt_path: str | None,
        prepare: Callable[[Snapshot], tuple[list[Record], dict]],
    ) -> dict:
        for _ in range(5):
            snapshot = self.snapshot()
            writes, result = prepare(snapshot)
            if not writes:
                return result
            previous = snapshot.records()
            contents = {}
            for record in writes:
                name = record.ref.id + ".md"
                if record.ref.scope != self.scope or name in contents:
                    raise StoreError("invalid records for scope transaction")
                old = previous.get(name)
                contents[name] = encode(record, old.text if old else None)
            if receipt_path:
                contents[receipt_path] = json.dumps(result, sort_keys=True)
            files = {name: self._blob(content) for name, content in contents.items()}
            ident = (actor, f"{actor}@brain.invalid")
            head = snapshot.commit or None
            commit = self._commit_tree(self._tree(head, files), head, f"BRAIN: {operation}", ident)
            if self._swap(self.ref, commit, head):
                return result
        raise Busy()


class Busy(Exception):
    pass


def bundle(repository: ScopeRepository, target: Path):
    if target.exists():
        raise FileExistsError(target)
    repository._git("bundle", "create", str(target.resolve()), repository.ref)


def restore_bundle(source: Path, target: Path):
    if target.exists():
        raise FileExistsError(target)
    subprocess.run(
        ["git", "clone", "--quiet", "--bare", "--template=", "--", str(source.resolve()), str(target)],
        env=git_environment(),
        check=True,
        capture_output=True,
        timeout=30,
    )
