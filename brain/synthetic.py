"""Build a new disposable instance from the checked-in fictional fixtures."""

import json
from collections import defaultdict
from pathlib import Path

from .auth import Grant, Settings, make_token, token_digest, write_private, write_settings
from .model import Provenance, Record, Ref
from .repository import ScopeRepository
from .service import now

SCOPES = ["harbor", "studio", "personal", "academic", "restricted"]
DEMO_GRANTS = {
    "owner": {scope: {"read", "contribute", "advance", "review"} for scope in SCOPES},
    "agent-a": {"harbor": {"read", "contribute", "advance"}, "studio": {"read"}},
    "agent-b": {"harbor": {"read", "contribute", "advance"}, "studio": {"read"}},
    "observer": {"harbor": {"read"}},
}


def seed(home: Path):
    fixtures = Path(__file__).resolve().parents[1] / "fixtures" / "knowledge.json"
    notes = defaultdict(list)
    for item in json.loads(fixtures.read_text()):
        scope = item.pop("scope")
        record_id = item.pop("id")
        ref = Ref(scope=scope, id=record_id)
        provenance = Provenance(actor="fixture-owner", recorded_at=now(), source=f"synthetic:{record_id}")
        data = {"basis": "owner-confirmed", "lifecycle": "active"} | item
        notes[scope].append(Record(ref=ref, provenance=provenance, **data))

    home.mkdir(mode=0o700)
    (home / "knowledge").mkdir(mode=0o700)
    (home / "clients").mkdir(mode=0o700)
    principals = []
    for name, scope_grants in DEMO_GRANTS.items():
        credential = make_token()
        write_private(home / "clients" / f"{name}.token", credential + "\n")
        principals.append(Grant(id=name, token_sha256=token_digest(credential), scopes=scope_grants))

    for scope in SCOPES:
        repo = ScopeRepository(home, scope)
        repo.create()
        repo.transact(
            "fixture-owner", "seed synthetic knowledge", None, lambda _, records=notes[scope]: (records, {})
        )
    write_settings(home, Settings(scopes=SCOPES, principals=principals))
