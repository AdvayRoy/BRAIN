---
name: dock-poster-identity
description: BRAIN visual-identity record
metadata:
  scope: workshop
  status: active
  type: visual-identity
brain:
  schema_version: 1
  ref:
    scope: workshop
    id: dock-poster-identity
  revision: 1
  kind: visual-identity
  title: Dock poster visual identity
  lifecycle: active
  basis: owner-confirmed
  provenance:
    actor: fixture-owner
    recorded_at: '2026-12-08T21:32:29.506810Z'
    source: synthetic:dock-poster-identity
  links:
  - relation: reference-for
    target: dock-poster-reference
    weight: 1.0
    contexts: []
  - relation: guides
    target: signal-taste
    weight: 0.75
    contexts: []
  - relation: guides
    target: visitor-caption-voice
    weight: 0.75
    contexts:
    - exhibit-poster
  applies_to:
  - exhibit-poster
  - wayfinding
  palette:
  - '#172537'
  - '#ff5928'
  - '#fff2d8'
  review_after_days: 120
---
Use dark ink, safety orange and condensed grotesk type on uncoated stock. Give route markers a broad margin and test print legibility at six metres.
