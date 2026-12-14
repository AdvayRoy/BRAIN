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
    if edition == "commercial":
        edition = "enterprise"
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

    def add(slug, kind, title, body, contexts=(), target="example-practice", **fields):
        evidence = kind in {"handoff", "observation"}
        records.append(
            Record(
                ref=Ref(scope="workshop", id=slug),
                kind=kind,
                title=title,
                body=body,
                basis="agent-reported" if evidence else "owner-confirmed",
                lifecycle="evidence" if evidence else "active",
                provenance=Provenance(
                    actor="fixture-agent" if evidence else "fixture-owner",
                    source="synthetic:" + slug,
                    recorded_at=now(),
                ),
                project_id=None if kind == "identity" else "example-project",
                applies_to=list(contexts),
                links=[{"relation": "guides", "target": target, "contexts": list(contexts)}],
                **fields,
            )
        )

    if edition == "enterprise":
        add(
            "maple",
            "identity",
            "Maple Transit",
            "Fictional publisher of route disruption notices for regional transit teams. Dispatch stays with the operator.",
            target="example-project",
        )
        add(
            "positioning",
            "strategy",
            "Approved sales positioning",
            "Offer a supervised service notice pilot. Never promise automated dispatch, savings or delivery guarantees.",
            ["sales", "marketing"],
            "maple",
            attributes={"audience": "transit operations leads", "avoid": "unverified performance claims"},
        )
        add(
            "discovery",
            "procedure",
            "Sales discovery call",
            "Ask how detours are verified. Offer a sample notice using invented routes. Request approval before outreach.",
            ["sales"],
            "positioning",
        )
        add(
            "market-study",
            "observation",
            "Pilot interview",
            "A fictional planner requested multilingual alerts. One interview cannot establish market demand.",
            ["research", "marketing"],
            "positioning",
        )
        add(
            "rider-board",
            "visual-identity",
            "Platform notice board",
            "Route first, then time range and a text alternative. Pair color with a label.",
            ["station"],
            palette=["#19384E", "#FFF9EA"],
            attributes={
                "typography": "large route numerals",
                "contrast": "dark type on cream",
                "exception": "Use monochrome for printouts.",
            },
        )
        add(
            "ingest",
            "decision",
            "Feed validation",
            "Reject schedules with missing stop identifiers. Keep the last validated timetable.",
            ["engineering-handoff"],
            "notice-release",
        )
        add(
            "new-shift",
            "procedure",
            "Dispatcher onboarding",
            "Shadow one service change. Rehearse the duty review using a fictional route.",
            ["onboarding"],
            "notice-release",
        )
        add(
            "dispatch-shift",
            "handoff",
            "Detour test",
            "Sample timetable passed. Retest missing identifiers before any pilot.",
            ["engineering-handoff"],
            "ingest",
        )
    if edition == "personal":
        add(
            "reading-goal",
            "ambition",
            "Reading goal",
            "Collect twelve essays on forgotten waterways and compare their arguments.",
            ["reading"],
        )
        add(
            "sunday",
            "task",
            "Sunday commitment",
            "Return the borrowed canal atlas after the next reflection.",
            ["reading"],
            "reading-goal",
            task_status="open",
        )
        add(
            "field-notes",
            "writing-style",
            "Reading notebook",
            "Use first person. Separate quotation from inference and record the page.",
            ["reading"],
        )
        add(
            "bookplate",
            "visual-identity",
            "Notebook bookplate",
            "One engraved initial. Leave the margin free for annotations.",
            ["notebook"],
            attributes={"texture": "rough paper", "density": "sparse"},
        )
        add(
            "library-card",
            "visual-identity",
            "Library index",
            "Compact rows with dates aligned. No decoration.",
            ["index"],
            attributes={"spacing": "tight", "typography": "tabular digits"},
        )
        add(
            "morning",
            "reflection",
            "After the walk",
            "The canal walk made the atlas easier to understand. Pair the next chapter with a route.",
            ["reading"],
            "reading-goal",
        )
    for record in records:
        (root / "knowledge" / (record.ref.id + ".md")).write_text(encode(record, None), encoding="utf-8")
