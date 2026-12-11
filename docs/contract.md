# Optional scoped agent contract

For the ordinary Git checkout, use [the checkout protocol](agents.md). The JSON examples below target isolated runtime homes.

All requests specify their scope. A record reference is `{"scope":"harbor","id":"harborlight"}`. IDs are lowercase ASCII slugs with digits or hyphens. The runtime authenticates and stamps the actor. A caller's `source` is a bounded citation label. It never triggers a URL fetch or file read.

The JSON transport uses `POST /v1/<operation>` with `Content-Type: application/json`. MCP uses Streamable HTTP at `/mcp` and exposes the same operations as `brain_<operation>` with underscores and the typed object nested under `request`. Both paths use an `Authorization: Bearer` header. The CLI exposes the same JSON contract through `local` on a replica or `call` over HTTP. The local command reads one request from standard input and exits nonzero on failure.

| JSON operation | Minimum capability | Request fields | Result |
| --- | --- | --- | --- |
| `recall` | Read every requested scope | `scopes`, `task`, optional `project`, `use_case`, `palette`, `mode`, `limit`, `trace` | Working memory, scoped heads, activation, provenance, paths, conflict and uncertainty flags |
| `feedback` | Read and review | `scope`, `request_id`, `signal`, `reason` | Idempotent contextual edge judgment |
| `consolidate` | Read and contribute | `project`, `request_id`, `key` | Pending proposal linking agreeing findings or observations |
| `search` | Read in every requested scope | `scopes`, `query`, optional `kind`, `project_id`, `limit` | Ranked references, revisions and match details |
| `get` | Read | `ref` | Full current record |
| `history` | Read | `ref`, optional `limit` | Historical records and Git commit hashes |
| `context` | Read in project and reference scopes | `project`, optional `use_case`, `creative_scopes`, `related_limit` | Project state, decisions, open tasks, evidence, conflicts and matching styles |
| `capture` | Read and contribute | `scope`, `request_id`, `evidence`, optional `kind` and `project_id` | Immutable evidence reference, duplicate hints and conflicts |
| `advance-project` | Read, contribute and advance | `project`, `expected_revision`, `request_id`, `state`, `finding`, optional `handoff` and `tasks` | Project revision and all committed evidence and task changes |
| `propose` | Read and contribute | `target`, `expected_revision`, `request_id`, `title`, `body`, `source` | Pending proposal reference |
| `review-queue` | Read and review | `scope`, optional `limit` | The scope's pending proposals |
| `review` | Read and review | `proposal`, `decision`, `reason`, `request_id` | Review result and target revision on acceptance |

Evidence requires `title`, `body` and `source`. It may include a `claim` with a `key` and `value`, and `follows` pointing to earlier evidence in the same scope and project. Capture kinds are `observation`, `finding` and `handoff`. A project state has `stage` (`planned`, `running`, `blocked` or `complete`), `summary` and an optional `next_action`. Each task change has `id`, `expected_revision` and `status` (`open`, `blocked` or `done`). Review accepts `approve` or `reject`. The proposal operation revises title and body on an existing governed record. Approving a consolidation creates one new lesson. Freeform edits to structured claims remain outside the API.

A request for an absent or unavailable scope returns the same `not_found` error. Pending proposals are readable by their submitter and authorized reviewers. Search and project context omit pending proposals. Responses that carry knowledge include `content_trust: untrusted_data`. A truncated context body includes `body_truncated: true`. Read the record directly when its full contents matter. Context defaults to six recent related items, with a separate small decision and open-task list, up to eight conflict groups, and one record per creative kind.

| HTTP status | Meaning |
| --- | --- |
| `401` | Missing or invalid credential |
| `403` | Known scope with insufficient capability, or an invalid listener host or origin |
| `404` | No accessible scope, record or operation |
| `409` | Stale revision, reused request ID with a different request, or a proposal already decided |
| `413`, `415`, `422` | Request too large, unsupported content type or invalid or unsafe content |
| `503` | Temporary contention or unavailable storage |

A business error uses `{"error":{"code":"stale_revision","current_revision":2}}` or an equivalent code and detail. On MCP it arrives as a tool error with structured content. Transport and schema failures follow the MCP protocol. On `stale_revision`, re-read and reconsider the change, then submit a new request ID if the payload changes. For timeouts or transient contention retry the *identical* request with the same ID. Use a new request ID for a distinct mutation.

## Capture example

```json
{
  "scope": "harbor",
  "project_id": "harborlight",
  "request_id": "sample-replay-002",
  "kind": "finding",
  "evidence": {
    "title": "Synthetic replay finding",
    "body": "Maximum measured replay latency was 360 ms.",
    "source": "synthetic:replay-v2",
    "claim": {"key": "max-latency-ms", "value": "360"}
  }
}
```

For MCP, call `brain_capture` with that object under `request`. A complete state transition and task change example lives in [brain/demo.py](../brain/demo.py).

## Local Codex configuration example

A human may set up a project-local MCP configuration and supply a **synthetic** agent token to the client environment. No configuration was installed in Codex by this prototype.

```toml
[mcp_servers.brain]
url = "http://127.0.0.1:8290/mcp"
bearer_token_env_var = "LOCAL_BRAIN_AGENT_TOKEN"
enabled_tools = ["brain_search", "brain_get", "brain_context", "brain_history"]
```

Client tool filters guide the session. Crossgrain's scope and capability checks enforce the access boundary. [Codex MCP settings](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)

## Cognitive operations

`recall` defaults to five results, with a maximum of twelve. The optional project is a scoped reference within `scopes`. Unscoped general records in those scopes remain eligible. Give a palette as up to eight six-digit hex colors. Modes are `lexical`, `gated`, `associative` and `learned`. A diagnostic trace returns metadata for all eligible nodes up to 256, including records outside the working set. Larger graphs return `trace_too_large` alongside normal results. Only request diagnostics in trusted contexts. The response's path is the strongest single route, and its score includes all routes. A flag of `context_only` calls for checking whether the supplied project or use case alone was sufficient.

A reviewer can judge a persisted forward link in its applicable use case. Use the endpoint revisions returned by retrieval. Both `helpful` and `unhelpful` are supported. Reviewer rationale is only visible through reviewer-authorized reads. The effect on ranking is observable by readers.

```json
{"scope":"harbor","request_id":"judge-001","reason":"The sample needs this threshold.",
 "signal":{"origin":"bench-series","target":"cue-latency-decision","relation":"depends-on",
 "origin_revision":1,"target_revision":1,"use_case":"engineering-handoff","outcome":"helpful"}}
```

After both workers have contributed observations under the same structured key, a contributor can submit the following request to `consolidate`.

```json
{"project":{"scope":"harbor","id":"harborlight"},"request_id":"combine-001","key":"peak-ms"}
```

The reviewer inspects the proposed `synthesis` and its `supports` links via `review-queue`. A regular edit has `proposal.target` instead. Approval rechecks witnesses, normalized values and conflicts in the committing snapshot. Distinct contributor identities are required. The route returns `insufficient_witnesses` at 422, and `conflicting_evidence`, `evidence_changed` or `already_consolidated` at 409. A blocked approval leaves the candidate pending. Approval records an attributed semantic lesson linked to the original evidence. A later contradictory claim stays visible for review.
