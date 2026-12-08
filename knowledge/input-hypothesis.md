---
name: input-hypothesis
description: BRAIN hypothesis record
metadata:
  scope: workshop
  status: active
  type: hypothesis
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: input-hypothesis
  revision: 1
  kind: hypothesis
  title: Long cue latency may come from the input debounce interval
  lifecycle: active
  basis: hypothesis
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.504119Z'
    source: synthetic:input-hypothesis
  project_id: harborlight
  links:
  - relation: depends-on
    target: replay-protocol
    weight: 0.9
    contexts: []
  applies_to: []
  palette: []
---
The debounce explanation is a hypothesis. Compare two runs with one controlled interval change before treating it as a cause.
