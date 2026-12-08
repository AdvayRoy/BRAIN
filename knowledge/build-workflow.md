---
name: build-workflow
description: BRAIN procedure record
metadata:
  scope: workshop
  status: active
  type: procedure
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: build-workflow
  revision: 1
  kind: procedure
  title: Reproduce a timing regression
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.555399Z'
    source: synthetic:build-workflow
  project_id: harborlight
  links:
  - relation: depends-on
    target: replay-protocol
    weight: 0.85
    contexts: []
  - relation: guides
    target: engineering-practice
    weight: 0.85
    contexts: []
  - relation: depends-on
    target: cue-latency-decision
    weight: 0.85
    contexts: []
  applies_to: []
  palette: []
---
Pin the input series and revision. Replay the sample, compute the maximum and check the gate. Change one parameter, replay again and preserve both runs.
