---
name: field-lesson
description: BRAIN lesson record
metadata:
  scope: workshop
  status: active
  type: lesson
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: field-lesson
  revision: 1
  kind: lesson
  title: Separate the sample summary from acceptance
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.561793Z'
    source: synthetic:field-lesson
  project_id: harborlight
  links:
  - relation: supports
    target: cue-latency-decision
    weight: 0.85
    contexts: []
  - relation: guides
    target: validation-voice
    weight: 0.85
    contexts:
    - technical-report
  applies_to: []
  palette: []
---
A typical response can conceal a late event. Publish the sample count and maximum beside the median whenever every event must pass.
