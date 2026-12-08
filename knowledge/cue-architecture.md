---
name: cue-architecture
description: BRAIN decision record
metadata:
  scope: workshop
  status: active
  type: decision
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: cue-architecture
  revision: 1
  kind: decision
  title: A deterministic replay boundary
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.552761Z'
    source: synthetic:cue-architecture
  project_id: harborlight
  links:
  - relation: guides
    target: build-workflow
    weight: 0.85
    contexts: []
  applies_to: []
  palette: []
---
The synthetic kiosk accepts ordered button events through a replay adapter. The adapter logs event time and chime time in milliseconds. Derive duration after collection so another worker can recompute it.
