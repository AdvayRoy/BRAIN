---
name: harborlight
description: BRAIN project record
metadata:
  scope: workshop
  status: active
  type: project
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: harborlight
  revision: 1
  kind: project
  title: Harborlight exhibit cue
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.486063Z'
    source: synthetic:harborlight
  state:
    stage: planned
    summary: The five synthetic latency measurements are ready for review.
    next_action: Measure the median latency, then hand off the tail check.
  state_basis: owner-confirmed
  links:
  - relation: depends-on
    target: replay-check
    weight: 0.9
    contexts: []
  - relation: guides
    target: pilot-strategy
    weight: 0.65
    contexts:
    - planning
  - relation: reference-for
    target: bench-series
    weight: 0.75
    contexts:
    - engineering-handoff
  - relation: reference-for
    target: cue-architecture
    weight: 0.85
    contexts:
    - engineering-handoff
  - relation: guides
    target: dock-poster-identity
    weight: 0.85
    contexts:
    - exhibit-poster
    - wayfinding
  - relation: guides
    target: lab-report-identity
    weight: 0.85
    contexts:
    - technical-report
  - relation: guides
    target: validation-voice
    weight: 0.85
    contexts:
    - engineering-handoff
    - technical-report
  applies_to: []
  palette: []
---
Harborlight is a fictional museum prototype by Mira Vale. The exhibit uses a tactile button and an audible feedback cue. Work is limited to a synthetic event replay.
