---
name: validation-voice
description: BRAIN writing-style record
metadata:
  scope: workshop
  status: active
  type: writing-style
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: validation-voice
  revision: 1
  kind: writing-style
  title: Engineering validation prose
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.516274Z'
    source: synthetic:validation-voice
  links:
  - relation: reference-for
    target: lab-report-identity
    weight: 0.8
    contexts:
    - technical-report
  applies_to:
  - technical-report
  - engineering-handoff
  palette: []
---
Give the observed measurement and its units, then identify the acceptance rule. State how the result was obtained and describe the sample limitation.
