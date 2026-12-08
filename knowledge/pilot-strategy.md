---
name: pilot-strategy
description: BRAIN strategy record
metadata:
  scope: workshop
  status: active
  type: strategy
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: pilot-strategy
  revision: 1
  kind: strategy
  title: Rehearsal before rollout
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.527584Z'
    source: synthetic:pilot-strategy
  project_id: harborlight
  links:
  - relation: motivates
    target: quiet-gallery
    weight: 0.85
    contexts: []
  - relation: depends-on
    target: replay-check
    weight: 0.95
    contexts: []
  - relation: motivates
    target: studio-kit
    weight: 0.85
    contexts:
    - planning
  applies_to: []
  palette: []
---
Resolve the acceptance check before expanding to another room. Preserve the counterexample.
