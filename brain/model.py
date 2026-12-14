"""Wire and canonical record types. Content and authority use separate schemas."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Slug = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9-]{0,63}$")]
Short = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=240)]
Body = Annotated[str, StringConstraints(min_length=1, max_length=12_000)]
Revision = Annotated[int, Field(ge=1)]
Limit = Annotated[int, Field(ge=1, le=30)]
ScopeList = Annotated[list[Slug], Field(min_length=1, max_length=8)]
Color = Annotated[str, StringConstraints(pattern=r"^#[a-fA-F0-9]{6}$")]
Palette = Annotated[list[Color], Field(max_length=8)]
Kind = Literal[
    "identity",
    "preference",
    "visual-identity",
    "writing-style",
    "procedure",
    "decision",
    "project",
    "task",
    "hypothesis",
    "finding",
    "observation",
    "handoff",
    "reflection",
    "reference",
    "proposal",
    "strategy",
    "ambition",
    "feedback",
    "lesson",
]
Basis = Literal["owner-confirmed", "agent-reported", "hypothesis"]
Lifecycle = Literal["active", "evidence", "proposed", "approved", "rejected", "archived"]
EvidenceKind = Literal["observation", "finding", "handoff"]
Action = Literal["read", "contribute", "advance", "review"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Ref(StrictModel):
    scope: Slug
    id: Slug


Relation = Literal[
    "supports",
    "follows",
    "depends-on",
    "documents",
    "reference-for",
    "proposes",
    "guides",
    "motivates",
    "illustrates",
]


class Link(StrictModel):
    relation: Relation
    target: Slug
    weight: Annotated[float, Field(gt=0, le=1)] = 1.0
    contexts: Annotated[list[Slug], Field(max_length=12)] = Field(default_factory=list)


class Signal(StrictModel):
    origin: Slug
    target: Slug
    relation: Relation
    origin_revision: Revision
    target_revision: Revision
    use_case: Slug
    outcome: Literal["helpful", "unhelpful"]


class Claim(StrictModel):
    key: Slug
    value: Short


class ProjectState(StrictModel):
    stage: Literal["planned", "running", "blocked", "complete"]
    summary: Short
    next_action: Short | None = None


class Provenance(StrictModel):
    actor: Slug
    recorded_at: datetime
    source: Short


class ProposedChange(StrictModel):
    target: Slug
    base_revision: Revision
    title: Short


class Record(StrictModel):
    schema_version: Literal[1] = 1
    ref: Ref
    revision: Revision = 1
    kind: Kind
    title: Short
    body: Body
    lifecycle: Lifecycle
    basis: Basis
    provenance: Provenance
    project_id: Slug | None = None
    state: ProjectState | None = None
    state_basis: Basis | None = None
    task_status: Literal["open", "blocked", "done"] | None = None
    claim: Claim | None = None
    links: Annotated[list[Link], Field(max_length=12)] = Field(default_factory=list)
    applies_to: Annotated[list[Slug], Field(max_length=12)] = Field(default_factory=list)
    attributes: Annotated[dict[Slug, Short], Field(max_length=16)] | None = None
    palette: Palette = Field(default_factory=list)
    review_after_days: Annotated[int, Field(ge=1, le=3650)] | None = None
    proposal: ProposedChange | None = None
    signal: Signal | None = None
    synthesis: Claim | None = None
    review_reason: Short | None = None
    reviewed_by: Slug | None = None
    reviewed_at: datetime | None = None


class Search(StrictModel):
    scopes: ScopeList
    query: Short
    kind: Kind | None = None
    project_id: Slug | None = None
    limit: Limit = 8


class Get(StrictModel):
    ref: Ref


class History(Get):
    limit: Limit = 8


class ContextRequest(StrictModel):
    project: Ref
    use_case: Slug | None = None
    creative_scopes: Annotated[list[Slug], Field(max_length=8)] = Field(default_factory=list)
    related_limit: Annotated[int, Field(ge=1, le=8)] = 6


class Mutation(StrictModel):
    request_id: Slug


class Recall(StrictModel):
    scopes: ScopeList
    task: Short
    palette: Palette = Field(default_factory=list)
    use_case: Slug | None = None
    project: Ref | None = None
    mode: Literal["lexical", "gated", "associative", "learned"] = "associative"
    limit: Annotated[int, Field(ge=1, le=12)] = 5
    trace: bool = False


class Feedback(Mutation):
    scope: Slug
    signal: Signal
    reason: Short


class Consolidate(Mutation):
    project: Ref
    key: Slug


class EvidenceInput(StrictModel):
    title: Short
    body: Body
    source: Short
    claim: Claim | None = None
    follows: Slug | None = None


class Capture(Mutation):
    scope: Slug
    kind: EvidenceKind = "observation"
    project_id: Slug | None = None
    evidence: EvidenceInput


class TaskChange(StrictModel):
    id: Slug
    expected_revision: Revision
    status: Literal["open", "blocked", "done"]


class Advance(Mutation):
    project: Ref
    expected_revision: Revision
    state: ProjectState
    finding: EvidenceInput
    handoff: EvidenceInput | None = None
    tasks: Annotated[list[TaskChange], Field(max_length=4)] = Field(default_factory=list)


class Propose(Mutation):
    target: Ref
    expected_revision: Revision
    title: Short
    body: Body
    source: Short


class ReviewQueue(StrictModel):
    scope: Slug
    limit: Limit = 10


class Review(Mutation):
    proposal: Ref
    decision: Literal["approve", "reject"]
    reason: Short
