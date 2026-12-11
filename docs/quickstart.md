# Crossgrain · From a clean vault to a handoff

With Git and CPython 3.13 installed, open a trusted distribution in a terminal. Keep the environment activated while changing directories.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python -m brain start ../my-vault
cd ../my-vault
python -m brain desk
```

The wizard confirms a local profile, optional operating guidance and one optional practice before writing. The practice enters the initial commit as owner-confirmed only after explicit approval. You can leave it blank. Run `python -m brain configure` later to change the profile. Review changes to brain.json like other knowledge. A profile sets defaults. It grants no permissions.

| Edition | First useful item |
| --- | --- |
| Personal | A reading habit and how to reflect on it |
| Builder | A project, a design reference and an engineering handoff |
| Enterprise | A team decision and an approved operating procedure |
| Research | A question, a method and evidence that could change the conclusion |
| Custom | Choose any combination of the nine supported areas and describe your workflow |

For noninteractive agents use `python -m brain init ../my-vault --edition builder --name "Studio" --guidance "Cite the source of each decision"` from the distribution. Add `--domain` for additional areas. Only `--example` seeds synthetic records. Create each vault outside all existing worktrees.

## Work in the Observatory

The optional desk opens a temporary loopback session. Keep the link private and close the process with Ctrl-C. The Connectome groups real records by region. Select a node to see its source and links. Pan or zoom, search by actor, filter by state or choose a task. The Vault includes archived records. Identities keeps visual systems, audience-specific writing and identity records separate. Activity shows recent knowledge commits and latest record attribution.

**All connections** shows stored links. A task shows computed directed arcs including weaker reverse associations. Dashed arcs have zero effective weight. Orange encodes positive activation or selected connections on the untasked map. Point size follows mass, and the table shows final rank during replay. Replay moves through the cue and six propagation steps, then the independently solved stationary distribution. The white route is the strongest single path for a selected result. Layout and colors aid navigation. They do not estimate biology. Over 256 eligible records the task shows ranked results without a full trace.

The offline page from `python -m brain observe` contains the vault and must stay private. With a task string it embeds that computation. Use `--tour` only for the synthetic Builder example. The Setup tab previews editions. Profile edits happen in the CLI.

## Teach and contribute

From a clean instance, start a change locally.

```sh
git switch -c draft/field-guide
python -m brain desk --draft
```

Use **New record** or select a Vault record to edit, link, archive or restore. Close the desk with Ctrl-C. It writes only working files, one revision per record per review. Immutable evidence needs a linked correction. Use `python -m brain teach` for guided comparisons. Cite permitted URLs or sample IDs and describe the feature, rejected alternative, reason and applicable context. Images stay at their source. No scraping or model training occurs. See [the owner guide](using-brain.md) for weighted links, feedback, palettes and project updates.

```sh
python -m brain check --base HEAD
git status --short
git diff
```

Inspect new files separately. Stage only reviewed files. Refresh accepted main and run `python -m brain check --base origin/main` before submitting an authorized PR. A stale branch requires reconciliation. Use a reviewed Git revert to undo accepted changes. Archiving retains history and is reversible.

## Give another agent context

> Initialize from my authorized Crossgrain repository at [URL] for [task]. Pin accepted main and follow AGENTS.md. Give me the applicable instructions, evidence, uncertainties and next step with sources. Ask before writing or sharing.

In the trusted clone run `python -m brain context "TASK" --project ID --use-case CONTEXT`. Omitting flags allows unambiguous whole IDs in the task to supply scope. Use explicit IDs for precision. The brief adds applicable project continuity to ranked results. The CLI labels uncommitted context. A GitHub-only reader follows links manually at the pinned SHA. Give compatible agents [the portable skill](../brain/skills/crossgrain/SKILL.md) explicitly. Installation and provider access are separate.

Keep the approved private GitHub main canonical. Use an empty, independent private repository, set `repository` in brain.json to its exact OWNER/NAME and verify both fetch and push URLs. Check `python -m brain preflight` with an already authorized GitHub CLI, confirm actor and branch protections, then seek permission for any push. No automatic synchronization occurs. Separate audiences require separate repos.
