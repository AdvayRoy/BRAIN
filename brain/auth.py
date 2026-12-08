"""Authentication and capabilities for the loopback prototype."""

import hashlib
import json
import os
import re
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

from pydantic import Field, StringConstraints, model_validator

from .model import Action, Slug, StrictModel

Digest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
Token = re.compile(r"brn_[A-Za-z0-9_-]{43}")


class Grant(StrictModel):
    id: Slug
    token_sha256: Digest
    scopes: dict[Slug, set[Action]]


class Settings(StrictModel):
    scopes: Annotated[list[Slug], Field(min_length=1)]
    principals: Annotated[list[Grant], Field(min_length=1)]

    @model_validator(mode="after")
    def validate_grants(self):
        if len(self.scopes) != len(set(self.scopes)):
            raise ValueError("duplicate scope")
        ids = {p.id for p in self.principals}
        hashes = {p.token_sha256 for p in self.principals}
        if len(ids) != len(self.principals) or len(hashes) != len(self.principals):
            raise ValueError("principal IDs and credentials must be unique")
        for principal in self.principals:
            for scope, actions in principal.scopes.items():
                if scope not in self.scopes or "read" not in actions:
                    raise ValueError("a grant must reference a configured scope and include read")
        return self


@dataclass(frozen=True)
class Actor:
    id: str
    scopes: dict[str, frozenset[str]]

    def allows(self, scope: str, action: Action) -> bool:
        return action in self.scopes.get(scope, ())


class Auth:
    def __init__(self, settings: Settings):
        self.actors = {
            p.token_sha256: Actor(p.id, {scope: frozenset(actions) for scope, actions in p.scopes.items()})
            for p in settings.principals
        }

    def authenticate(self, authorization: str) -> Actor | None:
        scheme, _, credential = authorization.partition(" ")
        if scheme.lower() != "bearer" or not Token.fullmatch(credential):
            return None
        return self.actors.get(token_digest(credential))


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def make_token() -> str:
    return "brn_" + secrets.token_urlsafe(32)


def write_private(path: Path, content: str):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as file:
        file.write(content)


def write_settings(home: Path, settings: Settings):
    document = settings.model_dump(mode="json")
    write_private(home / "grants.json", json.dumps(document, indent=2) + "\n")


def load_settings(home: Path) -> Settings:
    path = home / "grants.json"
    if path.stat().st_mode & 0o077:
        raise ValueError("grants.json must be private to the current OS user")
    return Settings.model_validate_json(path.read_bytes())


def token_from(path: Path) -> str:
    if path.stat().st_mode & 0o077:
        raise ValueError("token file must be private to the current OS user")
    token = path.read_text().strip()
    if not Token.fullmatch(token):
        raise ValueError("invalid token file")
    return token
