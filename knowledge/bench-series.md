---
name: bench-series
description: BRAIN finding record
metadata:
  scope: workshop
  status: active
  type: finding
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: bench-series
  revision: 1
  kind: finding
  title: Pier nine replay series
  lifecycle: evidence
  basis: agent-reported
  provenance:
    actor: fixture-researcher
    recorded_at: '2026-12-08T21:32:29.521703Z'
    source: synthetic:bench-series
  project_id: harborlight
  claim:
    key: series-ms
    value: '[210,230,250,265,360]'
  links:
  - relation: depends-on
    target: cue-latency-decision
    weight: 0.95
    contexts: []
  - relation: documents
    target: harborlight
    weight: 0.55
    contexts: []
  applies_to: []
  palette: []
---
Fictional button-to-audio samples in milliseconds, in observation order.
