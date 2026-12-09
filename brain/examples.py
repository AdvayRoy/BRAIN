"""Explicit synthetic examples for onboarding. Never seed from the active checkout's knowledge."""

import json
from pathlib import Path

from .model import Provenance, Record, Ref
from .repository import encode
from .service import now

EXAMPLES = {
    "personal": (
        "Jules keeps a reading practice and prefers short weekly reflections.",
        "preference",
        "Weekly reading reflection",
        "Record one idea and one question after finishing a book.",
    ),
    "enterprise": (
        "Maple Transit is a fictional team producing rider notices.",
        "writing-style",
        "Maple Transit service notices",
        "Lead with the affected route, dates and an alternative. Define operational terms in plain language.",
    ),
    "research": (
        "Cedar Lab is a fictional team studying condensation on coated panels.",
        "procedure",
        "Cedar Lab replication protocol",
        "Log temperature, humidity and coating batch. Record a matched uncoated control before comparing.",
    ),
    "custom": (
        "Paper Atlas is a fictional one-project archive for a folding map.",
        "reference",
        "Paper Atlas fold specimen",
        "Use a sixteen-panel accordion mock-up as the fold reference. Synthetic specimen, no image attached.",
    ),
}


def seed(root: Path, edition):
    sample = Path(__file__).resolve().parent / "examples" / "builder.json"
    if edition == "builder":
        if not sample.is_file():
            raise ValueError("Run Builder example setup from the release checkout.")
        for name, markdown in json.loads(sample.read_text(encoding="utf-8")).items():
            if Path(name).name != name or not name.endswith(".md"):
                raise ValueError("Invalid bundled example filename.")
            (root / "knowledge" / name).write_text(markdown, encoding="utf-8")
        return
    summary, kind, title, body = EXAMPLES[edition]
    records = [
        Record(
            ref=Ref(scope="workshop", id="example-project"),
            kind="project",
            title="Example project",
            body=summary,
            lifecycle="active",
            basis="owner-confirmed",
            provenance=Provenance(
                actor="fixture-owner", source="synthetic:example-project", recorded_at=now()
            ),
            state={"stage": "planned", "summary": summary, "next_action": title},
            state_basis="owner-confirmed",
            links=[{"relation": "guides", "target": "example-practice"}],
        ),
        Record(
            ref=Ref(scope="workshop", id="example-practice"),
            kind=kind,
            title=title,
            body=body,
            lifecycle="active",
            basis="owner-confirmed",
            provenance=Provenance(
                actor="fixture-owner", source="synthetic:example-practice", recorded_at=now()
            ),
            project_id="example-project",
        ),
    ]
    if edition == "research":
        for label, outcome in (("first", "condensation"), ("second", "dry")):
            slug = f"panel-{label}-trial"
            records.append(
                Record(
                    ref=Ref(scope="workshop", id=slug),
                    kind="finding",
                    title=f"Panel {label} condensation trial",
                    body=f"Synthetic run reported {outcome}. Confirm coating batch and control conditions before pooling.",
                    basis="agent-reported",
                    lifecycle="evidence",
                    project_id="example-project",
                    claim={"key": "coating-outcome", "value": outcome},
                    links=[
                        {"relation": "documents", "target": "example-project"},
                        {"relation": "supports", "target": "example-practice"},
                    ],
                    provenance=Provenance(
                        actor=f"fixture-{label}", source=f"synthetic:{slug}", recorded_at=now()
                    ),
                )
            )
    if edition == "enterprise":
        records.append(
            Record(
                ref=Ref(scope="workshop", id="notice-release"),
                kind="procedure",
                title="Review rider notices",
                body="Confirm route names against the service calendar. Have the duty lead review before issue.",
                basis="owner-confirmed",
                lifecycle="active",
                project_id="example-project",
                links=[{"relation": "guides", "target": "example-practice"}],
                provenance=Provenance(
                    actor="fixture-owner", source="synthetic:maple-notice-checklist", recorded_at=now()
                ),
            )
        )
    for record in records:
        (root / "knowledge" / (record.ref.id + ".md")).write_text(encode(record, None), encoding="utf-8")
