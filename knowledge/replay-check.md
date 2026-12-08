---
name: replay-check
description: BRAIN task record
metadata:
  scope: workshop
  status: active
  type: task
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: replay-check
  revision: 1
  kind: task
  title: Check tail latency before exhibit rehearsal
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.498271Z'
    source: synthetic:replay-check
  project_id: harborlight
  task_status: open
  links:
  - relation: depends-on
    target: cue-latency-decision
    weight: 1.0
    contexts: []
  - relation: reference-for
    target: bench-series
    weight: 0.65
    contexts: []
  applies_to: []
  palette: []
---
Report the maximum and count of synthetic events above the latency gate.
