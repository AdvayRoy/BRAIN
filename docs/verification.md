# Verification

## Operational checkout

The suite expanded to 28 tests. Two ordinary clones synchronized through a temporary local Git remote. A non-fast-forward push failed, the second agent replayed its independent addition, retrieved the first contribution and wrote a linked finding. The first agent then pulled and recalled that answer. A separate conflicting add/add merge failed as intended. Checks also cover immutable evidence, new revision and provenance for decisions, missing targets, credential-shaped content, local paths, duplicate evidence, idempotent retries and graph generation from contributed notes.

Run the [fresh-clone procedure](../README.md) and [publication checks](deployment.md) to verify a release. The [private platform exercise](handoff.md) is prepared and awaits approval.

## Historical prototype

Original baseline run on 8 December 2026 with CPython 3.13.13 and Git 2.54.0 on macOS arm64. A clean virtual environment installed the pinned runtime dependencies and `pip check` passed. Ruff lint and formatting passed. The 14 automated tests passed on the clean environment.

## Connectome verification on 9 December 2026

The expanded suite passed all 24 tests on CPython 3.13.13 and Git 2.54.0 on macOS arm64. The full dependency set passed `pip check`, Ruff lint and format checks passed, and all original HTTP/MCP tests passed. The expanded fixture includes one separate blocked booking after the replay task closes.

The new tests cover authorized loading before traversal, proposal isolation, bounded revision-specific feedback and rationale privacy, conflict rechecks at approval, time decay, exact palette recognition, out-of-vocabulary abstention, conservation of activation, stationary flow balance, multi-hop recall, deterministic neural rebuild, direct CLI reads, divergent Git history, safe HTML embedding and HTTP/MCP recall parity. The synthetic worker test uses separate processes, homes, credentials and repositories.

Two complete experiments reproduced the retrieval metrics. The final synthetic bundles passed Git integrity checks. An independent reconstruction recovered all eleven recorded traces from their exact commit IDs, task parameters and UTC evaluation days. A Chrome headless check exercised six stimuli, node selection, five Git snapshot controls, feedback inspection, playback, the direct-query benchmark filter and a 390-pixel viewport. The page made zero external requests during this check. The replay checks exact numeric equality in the tested environment. Different math libraries may introduce floating-point differences.

See [measured results and limits](connectome.md) and [Git trust boundaries](operations.md). The local bare authority and deterministic workers model GitHub and agent roles. Hosted execution, GitHub acceptance and actual user data were outside the exercise.

## Cross-client handoff

The hypothesis was that a client could recover enough project context after a server restart to continue another client's work using a different protocol.

- **Data.** The fictional Harborlight project used five synthetic replay measurements in milliseconds, `[210, 230, 250, 265, 360]`. The fixture's project decision states that every event must be at or below 350 ms.
- **Signal and rule.** Compute the median to describe the five observations. Compare the maximum and the number of exceedances against the project decision.
- **Execution.** Agent A ran as a separate HTTP JSON process and recorded a median of 250 ms, the original observations and a handoff. The listener stopped. Agent B ran as a separate MCP SDK process against a restarted listener and used the persisted evidence and decision for its check.
- **Result.** Agent B found a maximum of 360 ms and one violation, closed the check task, and set the project stage to blocked. Project revisions `3, 2, 1` remained readable. A contradictory 310 ms observation stayed attributed alongside the 360 ms finding. Project state remained based on the rule and original sample.
- **Limitation.** These measurements exercise the handoff and persistence path. The fixture offers no estimate of real device performance.

## Concurrency and recovery

- Two writers forced onto the same base branch head produced one complete project transition and one stale-revision error. Git showed the project, finding, handoff and receipt in the winning commit.
- Independent captures admitted both writes after a ref race. Concurrent identical submissions published one commit and returned the same receipt. Reusing a request ID with a different body returned a conflict.
- A stale task revision refused its entire project transition. An approved candidate retained the old target version, and an older candidate based on that target revision stayed pending until a reviewer rejected it.
- A bundle restored into a separate bare repository retained the original head, historical revisions and idempotency receipt. The test exercised the retry on the restored copy.

## Scope isolation and content authority

- With separate authenticated credentials, inaccessible scopes returned the same `not_found` shape as missing scopes. The checks covered direct reads, search, history and context. An owner grant could read the fictional restricted reference.
- A read-only principal received a capture denial over MCP. A write-capable but non-reviewing principal received `403` when attempting the action suggested by the injected record. The retrieved content was marked untrusted.
- A spoofed actor field, synthetic credential-shaped record, invalid origin, oversized request and missing credentials were refused.
- An exhibit poster selected the dock poster identity and visitor-caption voice. A technical report selected the lab identity and engineering-validation voice. A separately authorized search returned synthetic results from both project and academic scopes.

## Runtime and evidence boundaries

The tests used a real local Git object store, live loopback HTTP and a standard MCP client. The simulated agents ran deterministic code and used fictional fixtures. Platform feature claims are sourced from public documentation and require later account and connector pilots. The original baseline covered lexical and context-based retrieval. The [connectome experiment](connectome.md) evaluates propagation and learned routing. Remaining work includes remote authentication, a production review interface, semantic indexing, richer conflict resolution and revocation and deletion drills.

A retry regression found that Khala's ordinary record lookup only resolves Markdown record names. BRAIN's receipt reader now explicitly resolves nested receipt files in the same immutable Git snapshot. Concurrent replay and restore tests cover that storage path.
