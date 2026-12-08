---
name: gallery-rollout
description: BRAIN task record
metadata:
  scope: workshop
  status: active
  type: task
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: gallery-rollout
  revision: 1
  kind: task
  title: Book a second room
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.536787Z'
    source: synthetic:gallery-rollout
  project_id: harborlight
  task_status: blocked
  links:
  - relation: depends-on
    target: pilot-strategy
    weight: 0.95
    contexts: []
  applies_to: []
  palette: []
---
Hold the booking until the release review clears.
