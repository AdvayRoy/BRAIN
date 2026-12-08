"""Knowledge operations shared by every transport."""

import hashlib
import re
from collections import defaultdict
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .auth import Actor, Settings
from .model import (
    Action,
    Advance,
    Capture,
    Consolidate,
    ContextRequest,
    EvidenceInput,
    Feedback,
    Get,
    History,
    Link,
    Mutation,
    Propose,
    ProposedChange,
    Provenance,
    Recall,
    Record,
    Ref,
    Review,
    ReviewQueue,
    Search,
)
from .repository import ScopeRepository, Snapshot

CONTENT_TRUST = "untrusted_data"
GOVERNED = {
    "identity",
    "preference",
    "visual-identity",
    "writing-style",
    "procedure",
    "decision",
    "task",
    "hypothesis",
    "reflection",
    "reference",
    "strategy",
    "ambition",
}


class Problem(Exception):
    def __init__(self, status: int, code: str, **details):
        super().__init__(code)
        self.status = status
        self.out = {"error": {"code": code, **details}}


def not_found():
    return Problem(404, "not_found")


def normalize(value: str) -> str:
    return " ".join(value.casefold().split())


def words(value: str) -> set[str]:
    return set(re.findall(r"[^\W_]+", value.casefold()))


def now() -> datetime:
    return datetime.now(UTC)


def disclose(record: Record, compact: bool = False) -> dict:
    result = record.model_dump(mode="json")
    if compact and len(record.body) > 2400:
        result["body"] = record.body[:2400]
        result["body_truncated"] = True
    return result


def review_due(record: Record) -> bool:
    return bool(
        record.review_after_days
        and now() > record.provenance.recorded_at + timedelta(days=record.review_after_days)
    )


def evidence_record(
    scope: str,
    record_id: str,
    kind: str,
    actor: Actor,
    evidence: EvidenceInput,
    project_id: str | None,
    links: list[Link],
) -> Record:
    if evidence.follows:
        links = [*links, Link(relation="follows", target=evidence.follows)]
    return Record(
        ref=Ref(scope=scope, id=record_id),
        kind=kind,
        title=evidence.title,
        body=evidence.body,
        lifecycle="evidence",
        basis="agent-reported",
        project_id=project_id,
        claim=evidence.claim,
        provenance=Provenance(actor=actor.id, recorded_at=now(), source=evidence.source),
        links=links,
    )


def conflict_groups(records: list[Record]) -> list[dict]:
    groups = defaultdict(list)
    for record in records:
        if record.claim and record.lifecycle in {"active", "evidence"}:
            groups[(record.ref.scope, record.project_id, record.claim.key)].append(record)
    conflicts = []
    for (scope, project, key), matches in groups.items():
        representatives = {}
        for match in matches:
            representatives.setdefault(normalize(match.claim.value), match)
        if len(representatives) < 2:
            continue
        conflicts.append(
            {
                "scope": scope,
                "project_id": project,
                "key": key,
                "evidence_count": len(matches),
                "claims": [
                    {
                        "ref": r.ref.model_dump(),
                        "value": r.claim.value,
                        "basis": r.basis,
                        "actor": r.provenance.actor,
                    }
                    for r in list(representatives.values())[:8]
                ],
            }
        )
    return conflicts


def visible(actor: Actor, record: Record) -> bool:
    if record.kind == "feedback":
        return actor.allows(record.ref.scope, "review")
    if record.kind != "proposal":
        return True
    return actor.id == record.provenance.actor or actor.allows(record.ref.scope, "review")


def require_record(records: dict[str, Record], record_id: str, actor: Actor) -> Record:
    record = records.get(record_id)
    if record is None or not visible(actor, record):
        raise not_found()
    return record


def require_revision(record: Record, expected: int):
    if record.revision != expected:
        raise Problem(409, "stale_revision", current_revision=record.revision)


def require_evidence_link(
    records: dict[str, Record],
    evidence: EvidenceInput,
    project_id: str | None,
    actor: Actor,
):
    if evidence.follows:
        ref = require_record(records, evidence.follows, actor)
        if ref.kind not in {"observation", "finding", "handoff"} or ref.project_id != project_id:
            raise Problem(422, "invalid_evidence_link")


def corroboration(records: dict[str, Record], project: str, key: str) -> list[Record]:
    matches = [
        r
        for r in records.values()
        if r.project_id == project
        and r.claim
        and r.claim.key == key
        and r.lifecycle in {"active", "evidence"}
    ]
    if len({normalize(r.claim.value) for r in matches}) > 1:
        raise Problem(409, "conflicting_evidence")
    if any(r.kind == "lesson" for r in matches):
        raise Problem(409, "already_consolidated")
    witnesses = {}
    for r in sorted(matches, key=lambda item: item.ref.id):
        if r.kind in {"observation", "finding"} and r.lifecycle == "evidence":
            witnesses.setdefault(r.provenance.actor, r)
    if len(witnesses) < 2:
        raise Problem(422, "insufficient_witnesses")
    return list(witnesses.values())[:10]


def recall_context(data: dict[str, dict[str, Record]], request: Recall, heads: dict[str, str]) -> dict:
    """Assemble a bounded result from an already authorized set of records."""
    from .cognition import activate

    corpus = [r for scope in data.values() for r in scope.values() if r.kind != "proposal"]
    result = activate(corpus, request, now())
    selected = []
    claims = set()
    for item in result["working_memory"]:
        scope, name = item["node"].split("/")
        record = data[scope][name]
        selected.append({**item, "record": disclose(record, compact=True)})
        if record.claim:
            claims.add((scope, record.project_id, record.claim.key))
    conflicts = [g for g in conflict_groups(corpus) if (g["scope"], g["project_id"], g["key"]) in claims]
    if conflicts:
        result["assessment"]["flags"].append("contradictory_claims")
    return {
        **result,
        "working_memory": selected,
        "content_trust": CONTENT_TRUST,
        "heads": heads,
        "conflicts": conflicts,
    }


class Brain:
    def __init__(self, home: Path, settings: Settings):
        self.repositories = {scope: ScopeRepository(home, scope) for scope in settings.scopes}

    def repo(self, actor: Actor, scope: str, action: Action = "read") -> ScopeRepository:
        if not actor.allows(scope, "read"):
            raise not_found()
        if not actor.allows(scope, action):
            raise Problem(403, "insufficient_capability")
        return self.repositories[scope]

    def search(self, actor: Actor, request: Search) -> dict:
        repositories = [self.repo(actor, scope) for scope in dict.fromkeys(request.scopes)]
        terms = words(request.query)
        hits = []
        for repo in repositories:
            for record in repo.snapshot().knowledge().values():
                if record.kind in {"feedback", "proposal"} or record.lifecycle not in {"active", "evidence"}:
                    continue
                if (
                    request.project_id
                    and record.project_id != request.project_id
                    and not (record.kind == "project" and record.ref.id == request.project_id)
                ):
                    continue
                if request.kind and request.kind != record.kind:
                    continue
                title = words(record.title)
                paragraphs = [record.body, *record.applies_to]
                if record.state:
                    paragraphs += [record.state.summary, record.state.next_action or ""]
                if record.claim:
                    paragraphs += [record.claim.key, record.claim.value]
                content = words(" ".join(paragraphs))
                if not terms or not terms <= (title | content):
                    continue
                hits.append((len(terms & title), record))
        hits.sort(key=lambda hit: (-hit[0], hit[1].ref.scope, hit[1].ref.id))
        return {
            "content_trust": CONTENT_TRUST,
            "hits": [
                {
                    "ref": r.ref.model_dump(),
                    "title": r.title,
                    "kind": r.kind,
                    "revision": r.revision,
                    "basis": r.basis,
                    "lifecycle": r.lifecycle,
                    "review_due": review_due(r),
                    "matched_title_terms": sorted(terms & words(r.title)),
                }
                for _, r in hits[: request.limit]
            ],
        }

    def get(self, actor: Actor, request: Get) -> dict:
        records = self.repo(actor, request.ref.scope).snapshot().knowledge()
        return {
            "content_trust": CONTENT_TRUST,
            "record": disclose(require_record(records, request.ref.id, actor)),
        }

    def history(self, actor: Actor, request: History) -> dict:
        snapshot = self.repo(actor, request.ref.scope).snapshot()
        require_record(snapshot.knowledge(), request.ref.id, actor)
        return {"content_trust": CONTENT_TRUST, "versions": snapshot.versions(request.ref.id, request.limit)}

    def context(self, actor: Actor, request: ContextRequest) -> dict:
        repo = self.repo(actor, request.project.scope)
        creative = {scope: self.repo(actor, scope) for scope in dict.fromkeys(request.creative_scopes)}
        records = repo.snapshot().knowledge()
        project = require_record(records, request.project.id, actor)
        if project.kind != "project":
            raise not_found()
        related = [
            r
            for r in records.values()
            if r.project_id == project.ref.id
            and r.kind not in {"proposal", "feedback"}
            and r.lifecycle in {"active", "evidence"}
        ]
        related.sort(key=lambda r: (r.provenance.recorded_at, r.ref.id), reverse=True)
        matches = []
        if request.use_case:
            for scope, other in creative.items():
                candidates = records if scope == repo.scope else other.snapshot().knowledge()
                matches.extend(
                    r
                    for r in candidates.values()
                    if r.kind in {"writing-style", "visual-identity"}
                    and r.lifecycle == "active"
                    and r.basis == "owner-confirmed"
                    and request.use_case in r.applies_to
                    and (
                        r.project_id is None
                        or r.ref.scope == project.ref.scope
                        and r.project_id == project.ref.id
                    )
                )
        matches.sort(key=lambda r: (r.project_id is None, review_due(r), r.ref.scope, r.ref.id))
        selected = {}
        for match in matches:
            selected.setdefault(
                match.kind,
                {
                    "record": disclose(match, compact=True),
                    "matched_use_case": request.use_case,
                    "review_due": review_due(match),
                },
            )
        conflicts = conflict_groups([project, *related])
        return {
            "content_trust": CONTENT_TRUST,
            "project": disclose(project, compact=True),
            "related": [disclose(r, compact=True) for r in related[: request.related_limit]],
            "open_tasks": [
                disclose(r, compact=True)
                for r in related
                if r.kind == "task" and r.task_status in {"open", "blocked"}
            ][:4],
            "decisions": [disclose(r, compact=True) for r in related if r.kind == "decision"][:4],
            "creative": selected,
            "conflicts": conflicts[:8],
            "additional_conflicts": max(len(conflicts) - 8, 0),
        }

    def recall(self, actor: Actor, request: Recall) -> dict:
        repos = {scope: self.repo(actor, scope) for scope in sorted(set(request.scopes))}
        snapshots = {scope: repo.snapshot() for scope, repo in repos.items()}
        data = {scope: snapshot.knowledge() for scope, snapshot in snapshots.items()}
        if request.project:
            project = require_record(data.get(request.project.scope, {}), request.project.id, actor)
            if project.kind != "project":
                raise not_found()
        return recall_context(data, request, {scope: s.commit for scope, s in snapshots.items()})

    def feedback(self, actor: Actor, request: Feedback) -> dict:
        repo = self.repo(actor, request.scope, "review")
        signal = request.signal

        def apply(records, suffix):
            origin = require_record(records, signal.origin, actor)
            target = require_record(records, signal.target, actor)
            require_revision(origin, signal.origin_revision)
            require_revision(target, signal.target_revision)
            if not any(
                link.target == signal.target
                and link.relation == signal.relation
                and (not link.contexts or signal.use_case in link.contexts)
                for link in origin.links
            ) or any(r.kind in {"proposal", "feedback"} for r in (origin, target)):
                raise Problem(422, "invalid_association")
            event = Record(
                ref=Ref(scope=repo.scope, id=f"feedback-{suffix}"),
                kind="feedback",
                title="Contextual retrieval judgment",
                body=request.reason,
                lifecycle="evidence",
                basis="agent-reported",
                signal=signal,
                provenance=Provenance(actor=actor.id, recorded_at=now(), source="association-review"),
            )
            return [event], {}

        return self._mutation(actor, repo, "feedback", request, apply)

    def consolidate(self, actor: Actor, request: Consolidate) -> dict:
        repo = self.repo(actor, request.project.scope, "contribute")

        def apply(records, suffix):
            project = require_record(records, request.project.id, actor)
            if project.kind != "project":
                raise not_found()
            witnesses = corroboration(records, project.ref.id, request.key)
            claim = witnesses[0].claim
            change = Record(
                ref=Ref(scope=repo.scope, id=f"proposal-{suffix}"),
                kind="proposal",
                title=f"Consolidate {claim.key}",
                body=f"{claim.key} = {claim.value}",
                lifecycle="proposed",
                basis="agent-reported",
                project_id=project.ref.id,
                synthesis=claim,
                links=[Link(relation="supports", target=r.ref.id) for r in witnesses],
                provenance=Provenance(actor=actor.id, recorded_at=now(), source="evidence-consolidation"),
            )
            return [change], {}

        return self._mutation(actor, repo, "consolidate", request, apply)

    def _mutation(
        self,
        actor: Actor,
        repo: ScopeRepository,
        operation: str,
        request: Mutation,
        apply: Callable[[dict[str, Record], str], tuple[list[Record], dict]],
    ) -> dict:
        identity = f"{actor.id}/{request.request_id}"
        key = hashlib.sha256(identity.encode()).hexdigest()
        fingerprint = hashlib.sha256((operation + "\n" + request.model_dump_json()).encode()).hexdigest()
        path = f"receipts/{key}.json"

        def prepare(snapshot: Snapshot):
            receipt = snapshot.receipt(path)
            if receipt:
                if receipt["fingerprint"] != fingerprint:
                    raise Problem(409, "idempotency_key_reused")
                return [], receipt
            writes, extra = apply(snapshot.knowledge(), key[:32])
            return writes, {
                "fingerprint": fingerprint,
                "result": {
                    "content_trust": CONTENT_TRUST,
                    "changed": [{"ref": r.ref.model_dump(), "revision": r.revision} for r in writes],
                    **extra,
                },
            }

        return repo.transact(actor.id, operation, path, prepare)["result"]

    def capture(self, actor: Actor, request: Capture) -> dict:
        repo = self.repo(actor, request.scope, "contribute")

        def apply(records, suffix):
            if request.project_id and require_record(records, request.project_id, actor).kind != "project":
                raise not_found()
            require_evidence_link(records, request.evidence, request.project_id, actor)
            links = [Link(relation="documents", target=request.project_id)] if request.project_id else []
            note = evidence_record(
                repo.scope,
                f"{request.kind}-{suffix}",
                request.kind,
                actor,
                request.evidence,
                request.project_id,
                links,
            )
            duplicates = [
                match.ref.model_dump()
                for match in records.values()
                if match.kind == note.kind
                and match.project_id == note.project_id
                and normalize(match.title) == normalize(note.title)
                and normalize(match.body) == normalize(note.body)
                and match.claim == note.claim
            ]
            groups = conflict_groups([*records.values(), note])
            conflicts = [
                g
                for g in groups
                if note.claim and g["project_id"] == note.project_id and g["key"] == note.claim.key
            ]
            return [note], {"possible_duplicates": duplicates[:8], "conflicts": conflicts}

        return self._mutation(actor, repo, "capture", request, apply)

    def advance_project(self, actor: Actor, request: Advance) -> dict:
        repo = self.repo(actor, request.project.scope, "advance")
        self.repo(actor, repo.scope, "contribute")

        def apply(records, suffix):
            project = require_record(records, request.project.id, actor)
            if project.kind != "project":
                raise not_found()
            require_revision(project, request.expected_revision)
            require_evidence_link(records, request.finding, project.ref.id, actor)
            links = [Link(relation="documents", target=project.ref.id)]
            finding = evidence_record(
                repo.scope, f"finding-{suffix}", "finding", actor, request.finding, project.ref.id, links
            )
            updated = project.model_copy(
                update={
                    "revision": project.revision + 1,
                    "state": request.state,
                    "state_basis": "agent-reported",
                    "provenance": Provenance(
                        actor=actor.id, recorded_at=now(), source=request.finding.source
                    ),
                    "links": [link for link in project.links if link.relation != "supports"]
                    + [Link(relation="supports", target=finding.ref.id)],
                }
            )
            writes = [updated, finding]
            if len({change.id for change in request.tasks}) != len(request.tasks):
                raise Problem(422, "duplicate_task_change")
            for change in request.tasks:
                task = require_record(records, change.id, actor)
                if task.kind != "task" or task.project_id != project.ref.id:
                    raise not_found()
                require_revision(task, change.expected_revision)
                writes.append(
                    task.model_copy(
                        update={
                            "revision": task.revision + 1,
                            "task_status": change.status,
                            "provenance": updated.provenance,
                        }
                    )
                )
            if request.handoff:
                require_evidence_link(records, request.handoff, project.ref.id, actor)
                writes.append(
                    evidence_record(
                        repo.scope,
                        f"handoff-{suffix}",
                        "handoff",
                        actor,
                        request.handoff,
                        project.ref.id,
                        [*links, Link(relation="supports", target=finding.ref.id)],
                    )
                )
            conflicts = conflict_groups(
                [r for r in records.values() if r.project_id == project.ref.id] + writes
            )
            return writes, {"conflicts": conflicts[:8]}

        return self._mutation(actor, repo, "advance-project", request, apply)

    def propose(self, actor: Actor, request: Propose) -> dict:
        repo = self.repo(actor, request.target.scope, "contribute")

        def apply(records, suffix):
            target = require_record(records, request.target.id, actor)
            if target.kind not in GOVERNED:
                raise Problem(422, "target_cannot_be_proposed")
            require_revision(target, request.expected_revision)
            change = Record(
                ref=Ref(scope=repo.scope, id=f"proposal-{suffix}"),
                kind="proposal",
                title=f"Change to {target.ref.id}",
                body=request.body,
                lifecycle="proposed",
                basis="agent-reported",
                provenance=Provenance(actor=actor.id, recorded_at=now(), source=request.source),
                project_id=target.project_id,
                links=[Link(relation="proposes", target=target.ref.id)],
                proposal=ProposedChange(
                    target=target.ref.id, base_revision=target.revision, title=request.title
                ),
            )
            return [change], {}

        return self._mutation(actor, repo, "propose", request, apply)

    def review_queue(self, actor: Actor, request: ReviewQueue) -> dict:
        records = self.repo(actor, request.scope, "review").snapshot().knowledge()
        proposals = [r for r in records.values() if r.kind == "proposal" and r.lifecycle == "proposed"]
        proposals.sort(key=lambda r: (r.provenance.recorded_at, r.ref.id))
        return {
            "content_trust": CONTENT_TRUST,
            "proposals": [disclose(r) for r in proposals[: request.limit]],
        }

    def review(self, actor: Actor, request: Review) -> dict:
        repo = self.repo(actor, request.proposal.scope, "review")

        def apply(records, _):
            proposal = require_record(records, request.proposal.id, actor)
            if proposal.kind != "proposal":
                raise not_found()
            if proposal.lifecycle != "proposed":
                raise Problem(409, "proposal_already_reviewed")
            change = proposal.proposal
            reviewed = proposal.model_copy(
                update={
                    "revision": proposal.revision + 1,
                    "lifecycle": "approved" if request.decision == "approve" else "rejected",
                    "review_reason": request.reason,
                    "reviewed_by": actor.id,
                    "reviewed_at": now(),
                }
            )
            writes = [reviewed]
            if request.decision == "approve" and proposal.synthesis:
                witnesses = corroboration(records, proposal.project_id, proposal.synthesis.key)
                if proposal.synthesis != witnesses[0].claim or [r.ref.id for r in witnesses] != [
                    link.target for link in proposal.links
                ]:
                    raise Problem(409, "evidence_changed")
                writes.append(
                    Record(
                        ref=Ref(scope=repo.scope, id=proposal.ref.id.replace("proposal-", "lesson-", 1)),
                        kind="lesson",
                        title=f"Reviewed finding · {proposal.synthesis.key}",
                        body=proposal.body,
                        lifecycle="active",
                        basis="owner-confirmed",
                        claim=proposal.synthesis,
                        project_id=proposal.project_id,
                        links=[*proposal.links, Link(relation="documents", target=proposal.project_id)],
                        provenance=Provenance(
                            actor=actor.id, recorded_at=now(), source=f"proposal:{proposal.ref.id}"
                        ),
                    )
                )
            elif request.decision == "approve":
                target = require_record(records, change.target, actor)
                require_revision(target, change.base_revision)
                writes.append(
                    target.model_copy(
                        update={
                            "title": change.title,
                            "body": proposal.body,
                            "revision": target.revision + 1,
                            "provenance": Provenance(
                                actor=actor.id, recorded_at=now(), source=f"proposal:{proposal.ref.id}"
                            ),
                            "basis": "owner-confirmed",
                        }
                    )
                )
            return writes, {"decision": request.decision}

        return self._mutation(actor, repo, "review", request, apply)
