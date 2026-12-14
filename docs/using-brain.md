# Use Crossgrain

Crossgrain is a GitHub-native knowledge vault and task context layer. A brain is an independent Git repository. Markdown and typed links are canonical. The CLI builds its search and graph in memory. The Observatory exports a read-only file or opens a temporary [local desk](quickstart.md). An independently authorized agent can use a fresh clone, work offline and synchronize later.

## Start a brain

From a trusted Crossgrain release, install the core dependencies once. These examples use Git and CPython 3.13 in a POSIX shell.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python -m brain profiles
python -m brain init ../my-brain --name "My workshop" --edition builder
cd ../my-brain
python -m brain check
```

Begin with an empty repo and one useful item. `--owner` and `--purpose` are optional and should contain only approved information. Add `--domain visual` to include an area outside the default profile. Review or extend `domains` in `brain.json` later without moving records. Domains describe intent and help guide onboarding. Project and use-case filters affect retrieval. GitHub permissions apply to the entire repository and its history.

| Edition | Start with |
| --- | --- |
| Personal | An approved routine, interest or reflection. Check who can read the whole history. |
| Builder | One project and next action, followed by a decision or visual identity. |
| Commercial | One authorized workflow or brand guideline. Use separate repos for separate trust boundaries. |
| Optional research configuration | A research question and a reproducible method with source and limitations. |
| Optional custom configuration | A named project and one domain. Add others as needed. |

Ask an authorized agent “Help me initialize my Crossgrain.” It should confirm the edition and display name, explain audience and privacy, and offer to skip all other fields. Ask for one explicit preference, project or goal only if useful. Show the proposed values and source before recording anything personal. Initialize locally, run `check`, and try `context` using the first topic. Remote creation, account connection and importing personal data require their own authorization.

This checkout may have no remote. When authorized and ready to use GitHub, set the approved `OWNER/NAME` as `repository` in `brain.json`, link only the intended private `origin`, and run `python -m brain preflight` using an already authorized GitHub CLI. For older checkouts without config, pass `--repository OWNER/NAME`. Verify access scope, installed apps and protected main in GitHub. Preflight checks destination, visibility and the CLI credential's permissions. Git may use different credentials. A private repo's files and reachable history are readable by anyone with clone access. Avoid secrets and restricted assets. Keep the HTML snapshot private. Use separate repos for separate audiences.

## Give an agent a task

> Initialize from my authorized Crossgrain repository at [private repository URL] for [task]. Read AGENTS.md at accepted main. Use a separate clone or pin that SHA with your GitHub tools. Return bounded context with record IDs, applicable practices, project state, uncertainty and authorized next actions. Use it in your task environment. Keep Crossgrain materials in authorized locations. Propose a contribution only if I authorize writing.

Shell agents run `python -m brain context "task" --project PROJECT --use-case CONTEXT` from the Crossgrain checkout. The command is read-only and includes sources and conflicts. For accepted work use the [pinned agent command](quickstart.md#begin-a-task). `--limit 3` narrows the result. A use case is a hyphenated ID used consistently in records, links and tasks. Review the actual files for consequential decisions. A stored suggestion grants no permission. For JSON and diagnostic paths use `recall --trace`. For direct lookup use `search "words"`, `show ID` or `history ID`.

With GitHub tools only, verify the destination and pin the accepted main SHA. Read AGENTS.md, brain.json when present and knowledge/README.md. Find relevant Markdown by project, title, type and applicability, follow available links and cite filenames plus SHA. Label this manual retrieval. If authorized to write, create a branch from that SHA, model a new file on the same record kind and use the same frontmatter contract. Verify the full diff and open a private PR. State that CLI validation is pending if you could not run it. With read-only access, send your suggested change privately to the operator.

## Teach a visual identity

1. Identify the project, audience, medium and context. Gather only authorized examples. Reference source URLs or repository-relative artifact locations and describe usage rights. Keep confidential images or source files at their existing permissioned location.
2. Compare the examples using observable details such as type, scale, layout, density, color, imagery, motion and spacing. Record the observation and your interpretation separately. Ask what the owner preferred, why, and where it applies.
3. Record a reference and link it to an identity. Use distinct contexts for distinct visual systems. Reserve `--confirm-owner` for actual source-backed confirmation.
4. Recall the task with the context ID and inspect the evidence and exceptions. Capture later judgments in an observation. An authorized reviewer can also draft feedback for a specific association. A comparative choice is useful evidence for its stated scope.

These are synthetic examples.

```sh
python -m brain record map-specimen --kind reference --actor example-agent \
  --title "Folded specimen" --body "Fictional sample showing a two-column hierarchy." --source synthetic:specimen
python -m brain record field-map --kind visual-identity --actor example-owner \
  --title "Technical field map" --body "Two columns, restrained labels and generous legend space." \
  --source synthetic:owner-review --confirm-owner --applies field-map \
  --palette '#173A45' --palette '#F6EBDC' --rel reference-for:map-specimen
python -m brain context "Field map with readable legends" --use-case field-map
```

Use `writing-style` for audience, tone, structure and examples. Use `preference` for engineering or creative choices with limits. Unconfirmed claims about identity, style and preferences are labeled `hypothesis`. Use `decision` for scoped judgment and rationale. Use `procedure` for reproducible steps and checks. A curated lesson can link to several findings via `supports` or `depends-on`. A maintained record's provenance cites the current revision. Git preserves the original.

## Capture, review and maintain

On authorized contributions, start on accepted main and use a task branch. Search before writing. Keep large materials outside the vault and cite their location. Use a relevant source such as a repository path and commit or an approved observation ID.

```sh
python -m brain add new-finding --actor agent-a --title "Observed result" \
  --body "State method, observation and uncertainty." --source synthetic:run-1
python -m brain check --base origin/main
git status --short
git diff
```

Use `--project ID --follows EVIDENCE_ID --link DECISION_ID` for linked evidence. Use a `handoff` with objective, source SHA, completed work, blockers and next action. Inspect new files as well as the Git diff. Fetch accepted main again and reconcile. Run `check --base origin/main`, stage only approved files and inspect the staged diff. Preflight and confirm push authorization, then push the branch and open a PR. For local-only rehearsal use `check --base HEAD` before committing. Repo review and authenticated Git actors establish actual authority. An actor string in YAML is attribution.

Each canonical file is `knowledge/<id>.md` with matching YAML name and `brain.ref.id`, scope `workshop`, revision and kind. The YAML `brain` fields hold attribution, lifecycle, applicability, project, claim, palette, attributes, state and typed links. Record bodies are Markdown. Typing `--help` after a command lists its inputs. See a real file with `show` or open it in the vault. Conflicts compare structured `--claim KEY VALUE` entries in the same project. They are signals to inspect the evidence.

- Check revision before updating. `update ID --revision N --actor ACTOR --source SOURCE --stage blocked --summary "…" --next-action "…"` records project state. `--task-status done` completes a task. `--archive "reason"` retires an accepted record from recall while preserving it and its incoming links. `--restore` brings it back with a new revision. Archive or confirmation changes need owner review through Git.
- Correct immutable evidence by adding another finding that follows it. Consolidate by writing a separately reviewed lesson linked to the contributing evidence. Explain which parts generalize. Never delete the evidence to resolve a disagreement.
- `feedback ID --actor REVIEWER --source SOURCE --origin ID --origin-revision N --target ID --target-revision N --relation TYPE --use-case CONTEXT --outcome helpful --reason "…"` drafts an attributed event for reviewer approval. It affects that edge's propagation for that context and those record revisions. It does not confirm a preference or train a model. Analyze `recall --trace` before and after. Review evidence and the proposed draft Git diff before accepting it.
- If Git says the base is stale, fetch and reconcile rather than overwriting. Check one revision past the accepted file and update attribution. If validation rejects a secret-looking string, inspect and remove the material before committing. If context is sparse, use a more specific cue or direct search. No result is valid on an empty brain.

## Open the Observatory

Run `python -m brain observe`. Open the generated `.brain/observatory.html` from the checkout. On macOS run `open .brain/observatory.html`. Search and filter by region, type or lifecycle. Use type `visual-identity` for contextual identities, palettes and their links. History shows recent Git changes to the knowledge directory. The complete history is in Git.

For replay, run `python -m brain observe "task" --project PROJECT --use-case CONTEXT` and reload the page. Pick records and scrub propagation rounds. The graph shows actual task traces, limited to 256 eligible records. The vault works without a trace. The page contains record content in the standalone snapshot. Regenerate after edits and keep it out of Git and external services.
