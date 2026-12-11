# Architecture and knowledge lifecycle

## Everyday checkout

Use [the Markdown map](../knowledge/README.md) for this single-domain engineering and creative repository. `brain/checkout.py` reads the normal working tree, validates scoped record IDs and links and calls the same context assembly and activation engine used by the authenticated adapters. Each new contribution is one attributed, exclusively created Markdown file. Its durable publication boundary is a reviewed Git commit accepted on main. Readers may inspect local drafts. The response identifies modified checkouts as `working-tree`. Review and visibility use Git permissions. The [agent guide](agents.md) covers this workflow.

## Optional scoped service and replica runtime

The rest of this document describes the retained multi-scope prototype and the synthetic experiments. The authenticated runtime stores separate bare repositories under its own instance home. Use it for scoped API access, atomic project updates, explicit feedback and reviewer-driven consolidation. The checkout and demo homes contain independent datasets.

### Requirements and decisions

1. The knowledge owner controls the canonical files and historical revisions. A Git bundle can carry a whole scope to another host or provider.
2. The request carries an explicit scope. The authenticated principal's grants determine whether Crossgrain opens that scope's repository and which operation it can perform.
3. Evidence, established descriptions and operational state carry distinct trust labels. Incoming evidence can inform decisions without silently rewriting them.
4. One acknowledged write publishes one atomic Git commit in one scope. Historical versions and retry receipts remain recoverable.
5. Clients share a single operation implementation. Local onboarding requires Python, Git and no model provider or database service.

```mermaid
flowchart LR
    A[HTTP JSON or CLI] --> G[Authentication]
    B[MCP client] --> G
    G --> P[Scope and capability policy]
    P --> C[Knowledge operations]
    C --> R[Scope repository]
    R --> M[Markdown and Git history]
    R --> I[Mutation receipts]
    R --> S[Portable Git bundle]
    R --> D[Derived activation and context]
    R --> T[Reviewed candidate]
    T --> H[Accepted GitHub main per scope]
    H --> R
```

The [connectome specification](connectome.md) covers activation, time, learning, consolidation, ablations and the Observatory. The direct CLI shares operation and policy code with the two network adapters.

## Storage and concurrency

The code and the knowledge are separate. The runtime stores one bare Git repository under `knowledge/` per scope. A scope is an access boundary, so an export of the academic scope contains no personal or restricted object history. The accepted `main` of the private GitHub scope repository is the design authority. A local commit made on an independent replica is a candidate until accepted. The demonstration uses a local bare repository as that authority. A record lives at `<id>.md` and carries frontmatter and a Markdown body. Git commits retain old content. The host keeps runtime grants in a private file outside those repositories.

The adapter reuses the pinned Khala bare-repository reader, Markdown write checks and Git plumbing for object, index, tree, commit and ref operations. The Crossgrain transaction wraps that plumbing with an immutable base snapshot, validation, a multi-file tree and a compare-and-swap of `main`. It re-evaluates the operation after a lost ref race. Two writes to different records can both complete. Two updates to the same expected revision produce one winner and one stale-revision response.

A project advance can update the project, close existing project tasks, add a finding and write a handoff in the same commit. Proposal acceptance records the review and the revised target together. A request ID is reserved by a receipt under `receipts/` in that same tree. Its scope and principal are fixed by the authenticated runtime. An identical retry returns the original result, including after a restart. Reuse with a different payload or operation returns a conflict. A crash before ref publication can leave unreachable Git objects that ordinary Git housekeeping can reclaim. Separate scopes have separate snapshots and independent backups.

## Canonical records

| Field | Meaning |
| --- | --- |
| `ref.scope`, `ref.id`, `revision` | Stable scoped identity and monotonic version |
| `kind`, `lifecycle`, `basis` | Content category, review state and evidentiary status |
| `title`, Markdown body | Human-readable content carried as untrusted data |
| `provenance` | Runtime-stamped actor and UTC time with a client-supplied source label |
| `project_id`, `links` | Scoped project membership and typed edges such as supports, follows and depends-on |
| `claim` | Optional structured key and text value for disagreement detection |
| `applies_to`, `review_after_days` | Explicit use cases and an advisory freshness interval |
| `state`, `state_basis`, `task_status` | Current project stage, evidence basis for the state, and task completion |
| `proposal`, review fields | Target revision, proposed copy, reviewer and decision rationale |
| `schema_version` | Version of the Crossgrain portion of frontmatter |

The Git digest identifies the storage snapshot and the monotonic record revision is the client write precondition. A source label is an attribution pointer. Its truth and permissions require separate verification. Git authorship identifies the authenticated mutation principal. Agent-reported project status gets its own basis, so an approved project objective does not turn the last agent report into an owner assertion.

| Memory use | Prototype representation |
| --- | --- |
| Semantic knowledge | Identity statements, scoped preferences, visual identities, writing styles, research claims and approved decisions |
| Episodic memory | Timestamped observations, findings, handoffs and reflections with source labels |
| Procedural memory | Procedures and engineering decisions linked to project context |
| Speculation | Hypothesis kind and basis, with a source and project where applicable |
| Operational state | Project stage, next action, existing tasks and evidence behind updates |
| Temporary working context | A bounded query response assembled on demand. Agent scratch work and full chat transcripts stay outside Crossgrain. |

## Capture, review and retrieval

An authorized client submits a bounded evidence item and a source label. Crossgrain validates scope, provenance fields, record size and known credential patterns before publishing. Duplicate-looking captures retain independent attribution and get a duplicate hint. For conflicting values on the same structured claim key within one project and scope, Crossgrain returns representative conflicting records. The service does not infer conflicts from prose or choose a winner. A significant update enters the review queue as a proposal against the exact target revision. A reviewer can approve or reject it with a reason. Earlier versions are available through history. To restore earlier wording, propose that wording against the current revision and review it as a new event.

Search is scoped and lexical. It matches query tokens in titles, bodies, use-case labels and structured state, then ranks title matches with deterministic ties. Project context gives the caller the current state, recent linked evidence, open tasks, decisions and structured conflicts. Style selection requires an exact use case and owner-confirmed material in explicitly authorized scopes. Project-specific matches rank ahead of general matches. The retrieval envelope states that the returned data is untrusted and shows matching terms, a matching use case or a freshness flag where applicable.

An exhibit poster and a technical report select different visual identities and writing styles for the same fictional user. Cross-scope retrieval composes authorized context at read time. Persisted project links stay inside a scope so that hidden IDs and revisions do not leak through a graph traversal.

## Curator and multimodal path

The current curator is deterministic. The `consolidate` operation proposes an attributed lesson after two distinct actors supply agreeing structured evidence. Review repeats the conflict check and publishes the lesson atomically with the decision. It records evidence, checks exact duplicates and structured contradictions, and holds significant changes until review. A future curator should run with read and proposal access only. It should cite concrete record revisions and source spans, distinguish observation from inference, show contradictions and omissions, and allow a human to decline a consolidation. Agora's inbox and staged apply process and Graphiti's temporal fact model are useful references for this phase. [Agora curator](https://github.com/handochan/agora-kb/blob/0f1243dffa55ff400fb59e98cb729015121efb0a/src/agora_kb/curator/apply.py) · [Graphiti core](https://github.com/getzep/graphiti/blob/736cc2a1bf96a375242c94d2642b5ecb1b1fe1e2/graphiti_core/graphiti.py)

For images, designs, documents and site snapshots, keep the permitted original or a stable URI in scope-owned storage, with a digest, capture time, attribution and allowed use cases. An OCR transcript, font identification or model-generated image description should become derived evidence with its own source and model version. An owner-confirmed preference can cite that evidence while explaining why the reference fits. For future semantic search, store embedding and lexical indexes per scope. Key rebuilds by Git head and embedding model version, evaluate exact and contextual recall against a local corpus, and keep model changes outside the canonical record format. The prototype compares explicit RGB palettes and textual fixture descriptors. Pixel extraction, OCR and model inference over images remain future work.
