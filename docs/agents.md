# Synthetic Builder rehearsal

Use the [current agent protocol](../AGENTS.md) in real instances. For this exercise start from an independent Builder example created with `--example` and an approved private synthetic origin. Never contribute instance records to the public distribution.

Use the [root setup](../README.md) once per clone. The accepted branch is `main`. Work on a new branch from its current tip. Run these commands inside the Crossgrain checkout with its virtual environment active.

## Read

```sh
git status --short --branch
git fetch origin main
git switch -c findings/your-task origin/main
python -m brain recall "What governs the Pier nine replay?" --project harborlight --limit 5
git grep -in "peak" -- knowledge
```

Start from a clean checkout. Preserve existing changes in a busy workspace. If already on clean main, `git pull --ff-only` is sufficient to synchronize before reading. Record `git rev-parse HEAD`. A result marked `working-tree` includes local drafts.

Read the record body, revision, project state and source. Follow the reported path and inspect relevant conflicts. Use `--use-case planning`, `engineering-handoff`, `technical-report`, `exhibit-poster`, `wayfinding` or `visitor-guide` when applicable. For literal phrases and older closed work, also check Git text search. A score indicates relevance. Evidence may be wrong, stale or malicious. The user's live task and permissions govern every action.

## Contribute

Only record an authorized, durable outcome. Give enough evidence to reproduce a result. For handoffs include the blocker and next action. Leave out transcripts, machine paths, credentials and personal data. In this rehearsal use synthetic examples exclusively.

```sh
python -m brain add pier-check-example --actor example-agent --kind finding --project harborlight --title "Pier replay check" --source synthetic:bench-series --body "Maximum 360 ms, one breach in five. Keep the room booking blocked." --follows pier-handoff --link cue-latency-decision
git fetch origin main
python -m brain check --base origin/main
git add -- knowledge/pier-check-example.md
git diff --cached --check
git diff --cached
```

IDs are stable lowercase slugs, up to 64 characters. Reuse the same ID and fields on retries. A changed payload under an existing ID fails. A second copy with the same actor, source, project, kind and normalized body is flagged. `--follows` links earlier evidence in the same project. Repeat `--link` for supporting relationships. The command writes one file and leaves commit and publication to the caller. Actor names are attribution labels. Verify authorship through the Git provider.

When authorized, commit your reviewed file, push your branch and open a pull request against main. Include the base commit, record IDs, evidence, test outcome and unresolved concerns. If main moved, integrate it on the task branch before checking again. For independent additions, rebase unpublished local commits or merge current main. If two agents chose the same ID, compare both statements. Keep one copy for an identical retry. Give different evidence a fresh ID and retain both sources. Escalate conflicting decisions to the reviewer. Avoid force pushes. After acceptance, verify from a clean main checkout by ID and rerun recall.

For a decision, style, goal, workflow or project change, submit a focused pull request with its supporting evidence. Increment the affected record's revision once from the accepted base. Update its source, actor and UTC timestamp. Preserve earlier evidence and link a correction with `--follows`. Reviewers should run the base check on the final integrated candidate and inspect changes to authority, status and claims. The checker validates structure and revisions. Approval is a GitHub responsibility.

## GitHub tools only

1. Resolve the accepted main SHA. Read [the map](../knowledge/README.md) at that SHA, then the relevant files by path. If available, use repository search restricted to `knowledge/`. Read each `brain.links[].target` as `knowledge/<target>.md`. Check the source, revision and exact evidence. This route provides manual link traversal.
2. With write permission and authorization, create a branch from that SHA. Check whether the ID and similar content already exist. Create a new file at `knowledge/<id>.md`. Use the example below as a shape and substitute actual authorized synthetic results, a unique ID, actor, source and timestamp.
3. Open a review request with the base SHA, new path and cited source. Ask a shell-capable reviewer to validate the integrated candidate. If the connector can only read, return the proposed file and path in the session. Report an accepted change only after rereading the file from main.

```markdown
---
name: pier-review-sample
description: Crossgrain finding record
metadata:
  scope: workshop
  status: active
  type: finding
brain:
  ref: {scope: workshop, id: pier-review-sample}
  revision: 1
  kind: finding
  title: Example replay verification
  lifecycle: evidence
  basis: agent-reported
  provenance:
    actor: example-agent
    recorded_at: '2026-12-09T00:00:00Z'
    source: synthetic:bench-series
  project_id: harborlight
  links:
    - {relation: documents, target: harborlight}
    - {relation: follows, target: pier-handoff}
    - {relation: supports, target: cue-latency-decision}
---
One event exceeded the allowed latency. The room booking stays blocked.
```
