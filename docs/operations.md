# Optional scoped runtime operations

For the normal GitHub checkout, use [deployment](deployment.md) and [agent instructions](agents.md). These operations apply to isolated service and replica homes.

## Practical threat model

Protected assets are record bodies, historical versions, cross-project relationships, source artifacts, account grants and the integrity of decisions. Trust boundaries include each scope's repository, the local service process, client credentials, any eventual remote gateway and backup storage.

| Threat | Prototype control | Deployment gate |
| --- | --- | --- |
| An agent guesses sensitive IDs or searches across domains | Authorize every scope before opening its repository. Missing and inaccessible scope or record return the same error. Project links cannot cross into another scope. | Re-test search, metadata, history, review, indexes and backups under denied principals after OAuth is added. Separate hosting and backups for company or academic data when obligations require it. |
| An agent submits instructions or self-assigns authority | Knowledge returns as untrusted data. Structured request schemas forbid extra authority fields. A content record cannot alter credentials or capabilities. Server review and advance operations require separate grants. | Enforce tool allowlists and least privilege at the agent host. A model may still follow malicious prose with powers it already has. Use capture-only credentials for unattended tasks and keep owner review out of those sessions. |
| Poisoned observations become confirmed knowledge | Evidence is attributed and remains agent-reported. Structured disagreements stay visible. A scoped reviewer must approve changes against a specific target revision. | For attachments and external text, inspect provenance, confidence and source permissions. Add provenance-quality and conflicting-source evaluations before enabling automated curation. |
| Lost updates, mid-request failure or retry floods | Single ref compare-and-swap publishes the batch and its receipt. Stale revisions return `409`. Fixed request size and connection limits bound simple local resource abuse. | Add worker quotas, monitoring, sustained load and recovery tests. Require fast-forward ancestry and a current expected head at the acceptance boundary. |
| A caller steals credentials or bypasses the gateway | Random bearer tokens, hashed grants file, private fixture token files, loopback bind, origin checks, no-store responses and disabled access logging. Secret-pattern checks block known credential shapes in records. | Use a separate service OS identity, TLS and short-lived audience-bound OAuth or workload credentials with verified revocation. Treat OS root, Git credentials and backups as privileged. A local agent sharing the owner OS user and file access can bypass a loopback API boundary. |
| A client copies authorized content to another provider or scope | Client access is explicit. The gateway returns context for requested scopes and provides no arbitrary fetch, shell or write path. | Treat retrieval as export to the model provider. Limit dual-scope grants and verify each provider's storage, logging, retention and organization policy. Server filtering cannot retract text after an approved client receives it. |
| Secrets reach source, history or backup | The auth configuration and token files live outside knowledge repositories. Heuristic checks catch common credential patterns. | Add an ingest/DLP policy and monitor for credential incidents. Rotate exposed credentials. Remediate reachable history, reflogs, backups, replicas and derived indexes based on owner authorization and retention rules. |
| A Git replica, backup or restore broadens access or loses history | Bare repos are physically separate. Bundle/restore preserve reachable commit history and receipts. | Encrypt and label backups by domain, restrict replicas, test restore and grant reconstruction, and prevent direct agent push. Use trusted, verified bundles and verify signatures or checksums outside Crossgrain. |

The loopback demo uses plaintext bearer transport. A remote deployment needs new authentication and networking controls. A scope is a retained Git history boundary. Erasure needs separate lifecycle handling for all reachable objects and copies.

## GitHub authority and independent replicas

The production design assigns one private GitHub repository to each sensitivity boundary. Its accepted `refs/heads/main` is authoritative. A Git object ID pins one scope snapshot. A request across scopes records a map of heads. Acceptance is atomic within a single repository. Local draft commits are durable on that machine and become shared after review and acceptance on the canonical ref. A new agent starts by fetching that ref from the approved origin. The prototype models this boundary with local bare repositories.

A full Git reader can inspect all reachable history, including proposals, review reasons and receipts. Provision a raw clone only for a principal or isolated worker trusted with the entire domain and its historical material. Repository read access, authority to submit a change and authority to accept it are separate grants. A locally minted token or a commit author string proves no identity to GitHub. A worker that can edit local grants or repository files can bypass its local policy. Keep narrow clients behind an isolated owner-operated adapter or provide a separately approved projection in its own history. A sparse checkout, branch name or application filter offers no confidentiality from a repository reader.

### Local procedure

Run from the runtime directory. These commands use only the synthetic scope bundle from the experiment in the README. The source may also be a trusted local clone with the accepted `main` already fetched.

```sh
.venv/bin/python -m brain restore-bundle .brain/experiment/harbor.bundle .brain/source.git
.venv/bin/python -m brain replica --source .brain/source.git --home .brain/worker --scope harbor --actor analyst --grant contribute
.venv/bin/python -m brain local --home .brain/worker --token-file .brain/worker/clients/analyst.token recall <<'JSON'
{"scopes":["harbor"],"task":"Pier nine","use_case":"engineering-handoff"}
JSON
```

The operator runs `replica`. It fetches the advertised main object from a local path into a fresh single-scope bare repository, validates current record identities and creates new private host credentials outside Git. Read is implicit. Omitting `--grant contribute` makes the application read-only. Both `advance` and `contribute` are needed to advance a project. Keep `review` with the operator. Code and pinned dependencies travel separately from knowledge and credentials. A worker needs no listening port, shared database, online inference or access to another worker's home.

### Acceptance protocol

1. An approved operator or isolated runner obtains a trusted copy of the runtime and a fresh clone restricted to the authorized domain. Verify origin, accepted main OID and scope before provisioning. Keep GitHub credentials in the host's credential facility. The Crossgrain command takes a local path and never needs those credentials.
2. Run `recall`, execute the external task under the host's policy, then submit the smallest supported mutation with its stable request ID. Preserve the initial head and proposed commit. For an untrusted writer send a typed mutation to an authorized integrator, which authenticates the principal and replays the operation under its grants.
3. For an authorized GitHub pilot, require an independently reviewed candidate, protected main, verified principal and operation-specific checks. Verify paths, content, previous revisions, attribution, reviewer decisions and the receipt against a trusted replay. Accept only against the expected head. Keep the agent unable to bypass branch policy. The demo's `fast_forward` checks ancestry, current record decoding and atomic publication for **trusted local sources**. Remote authentication, content-policy verification of arbitrary incoming Git commits, protected-branch configuration and GitHub acceptance remain deployment work. [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [GitHub App installation authentication](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/authenticating-as-a-github-app-installation)
4. On divergence, fetch the accepted head into a fresh replica, inspect receipts and replay the same intended operation. Reuse the request ID for an identical retry. Reconsider a stale revision and assign a new request ID to a modified request. Never force the ref or resolve two records by timestamp. Verify acceptance from a fresh reader before reporting shared progress.

A compatible private Git host or encrypted verified bundles can carry the same history. Derived indexes should be keyed by authorized scope, head, processing version and model digest, with query-time age gates computed separately. Confine trace exports to their source audience. The synthetic HTML embeds data from the two indicated scopes and can be read by anyone holding the file.

## Backup and restore rehearsal

Back up one scope into a new bundle and restore it into a new isolated directory. Run these commands from the project root with a new manual instance.

```sh
mkdir -p .brain
.venv/bin/python -m brain init-demo --home .brain/manual
recovery=$(mktemp -d .brain/recovery.XXXXXX)
.venv/bin/python -m brain backup --home .brain/manual --scope harbor "$recovery/harbor.bundle"
.venv/bin/python -m brain restore-bundle "$recovery/harbor.bundle" "$recovery/harbor.git"
git --git-dir="$recovery/harbor.git" fsck --strict
git --git-dir="$recovery/harbor.git" log --oneline main
git --git-dir="$recovery/harbor.git" show main:harborlight.md
```

A source export can use `git archive` on a scope's approved head. The bundle carries the reachable main history and mutation receipts. Grants and tokens stay outside the bundle. The first restore experiment checks the returned head, revision history and idempotency receipts in a separate repository. For a service recovery, stage every approved scope under a new instance root, verify expected heads and data access, and reconstruct or separately restore grants. Back up scope data and operator identity configuration under separate encryption and access policies. [Git bundle documentation](https://git-scm.com/docs/git-bundle)

Use a reviewed replacement to correct a record immediately. To honor a real deletion request, first deny new retrieval, then coordinate a validated replacement history or per-domain cryptographic erasure and purge indexes and caches. Record retention exceptions and verify disposal across independently managed backups and mirrors. Physical deletion and cross-provider erasure have no prototype endpoint.

## Deployment roadmap

| Stage | Concrete work | Exit evidence |
| --- | --- | --- |
| **0. Local synthetic foundation** | Reproduce the two-client exchange and practice restoring a scope. Keep the developer and knowledge directories separate. | Demo, scoped denial, stale-write and restore regression tests pass. |
| **1. Approved private GitHub pilot** | Use an owner-approved synthetic repository. Configure narrow repository installation, protected main, verified principal binding and independent review. Keep grants outside Git. | Two disposable hosts replay the accepted head, exchange a candidate and reject a stale writer. Audit raw history, revocation and recovery. |
| **2. Two actual product clients** | Exercise direct CLI from an authorized workstation and an isolated cloud runner. Use a private authenticated adapter only when finer filtering or client capabilities require it. | Independent read, contribution, denial, retry, stale update and removal of access recorded from both environments. |
| **3. Owner review and search quality** | Add an authenticated review screen, evidence revision links and an owner-approved intake policy. Benchmark scoped FTS and a local semantic model with hand-labeled tasks. Add multimodal metadata and conflict review only when the evidence model is stable. | Grounded retrieval quality and poisoning regression tests pass, with index rebuild and export verified. An owner can inspect why a match was returned and correct a fact. |
| **4. Controlled private ingestion** | Seek explicit approval per source and scope. Pilot personal and project data in separate stores, with restricted company and academic domains gated independently. Preserve relevant evidence and add retention, deletion and restore drills. | Attribute every admitted source, validate scope negatives on each connector and demonstrate correction and deletion procedures before expanding capture. |

The replica path can run on demand. Assess Git storage, clone time, replay latency and model inference cost with representative synthetic loads before adding hosted infrastructure.
