---
name: cue-latency-decision
description: BRAIN decision record
metadata:
  scope: workshop
  status: active
  type: decision
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: cue-latency-decision
  revision: 1
  kind: decision
  title: Cue latency acceptance rule
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.493064Z'
    source: synthetic:cue-latency-decision
  project_id: harborlight
  claim:
    key: latency-gate-ms
    value: '350'
  links:
  - relation: documents
    target: harborlight
    weight: 1.0
    contexts: []
  - relation: guides
    target: replay-protocol
    weight: 0.8
    contexts: []
  - relation: guides
    target: field-lesson
    weight: 0.85
    contexts: []
  applies_to: []
  palette: []
---
For this fixture, every synthetic button-to-audio latency must be at or below 350 ms. The median describes the sample and does not decide the gate.
