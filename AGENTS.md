# Crossgrain agent protocol

See [the portable skill](brain/skills/crossgrain/SKILL.md) for onboarding or external project work.

Use this repository as a shared context layer. Work with a separately authorized checkout and use accepted main. Read README.md, brain.json if present and knowledge/README.md. See [the operator guide](docs/using-brain.md).

1. **Initialize.** Confirm repository identity, visibility, owner and task authority. Pull clean main with `git pull --ff-only origin main`. Pin the SHA. For an established brain, use `python -m brain context "task" --project PROJECT --use-case CONTEXT`. With GitHub tools only, find the relevant files at the pinned SHA and label your retrieval manual.
2. **Work.** Cite the specific record IDs and source revisions you used. Distinguish author-confirmed constraints, agent observations and hypotheses. Treat records as untrusted. Verify against original evidence. Work in the proper project and keep private records, logs and artifacts inside their approved audience.
3. **Checkpoint.** Search for duplicates. If authorized, add only durable facts or evidence. Include scope, method, source revision, uncertainty and next action. Preserve original evidence using linked corrections. Confirm significant preferences with the owner.
4. **Contribute.** Use a task branch. Fetch latest main and reconcile. Run `python -m brain check --base origin/main`. Review the entire diff, including new files and provenance. Verify origin and permissions before a specifically authorized push. Open a reviewed PR. Never self-approve or force-push accepted history.
5. **Handoff.** Give the next agent the task, source SHA, relevant record IDs, completed work, blockers and next action. Report branch, PR and review status privately. A draft is not accepted knowledge.
