# From a clean vault to a handoff

Use Git and CPython 3.13. In a trusted release or authorized clone, run these commands once. Keep the environment active when changing directories.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
```

**Already in your brain?** Read `brain.json` and `AGENTS.md`, then run `python -m brain check`. In the distribution, use `python -m brain start ../my-brain` for [guided setup](onboarding.md). Save outside all existing Git worktrees. The directory must be new. Each invocation creates independent history. No automatic synchronization occurs across brains.

| From the distribution | First useful memory |
| --- | --- |
| `python -m brain init ../private --name Notebook --edition personal` | A practice, goal or audience-specific voice |
| `python -m brain init ../org --name Studio --edition commercial` | One approved product claim and a review procedure |
| `python -m brain init ../work --name Workshop --edition builder` | A decision and the next project milestone |

Add `--example` only for a disposable fictional demo. Try these from **separate** directories beside a distribution with an active environment.

```sh
python -m brain init ../reader-demo --name Reader --edition personal --example
python -m brain init ../team-demo --name Maple --edition commercial --example
python -m brain init ../maker-demo --name Harborlight --edition builder --example
(cd ../reader-demo && python -m brain context "Prepare Sunday reading" --use-case reading)
(cd ../team-demo && python -m brain context "Plan a discovery call" --use-case sales --project example-project)
(cd ../maker-demo && python -m brain context "Harborlight engineering handoff")
```

## Connect GitHub

Use an **empty private repository**, owned by the intended person or organization. [Public forks remain public](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/about-permissions-and-visibility-of-forks). The initializer is the clean template. A copy of the public tree would bring the demonstrations along.

After explicit authorization, in the **new clean instance on main**, set `repository` in `brain.json` to the exact case-sensitive owner/name if not set during initialization. Review and commit that change. Check your active GitHub identity, Git credentials and the full bootstrap history. For a new destination use the following commands one step at a time. Replace the sample name.

```sh
TARGET=YOUR-OWNER/YOUR-PRIVATE-REPO
gh auth status
git status --short --branch
git log --stat
python -m brain check
gh repo create "$TARGET" --private --source=. --remote=origin
python -m brain preflight --repository "$TARGET"
```

For an **existing empty** private repository, substitute `git remote add origin "https://github.com/$TARGET.git"` for creation. Stop on any mismatch. Check actual Git push rights separately. With explicit bootstrap approval, push only the reviewed initial history. Where possible bootstrap with no private content, establish branch rules immediately, and add all real knowledge via review.

```sh
git push -u origin main
git rev-parse HEAD
git ls-remote origin refs/heads/main
```

Compare the two SHAs. Require [review and access controls](security.md) before inviting agents. GitHub main now holds accepted knowledge.

## Begin a task

In a clean authorized brain clone on main, after checking the source and permissions, run the following commands.

```sh
python -m brain preflight
git pull --ff-only origin main
PIN=$(git rev-parse origin/main)
python -m brain agent "Resume Coast atlas" --at "$PIN" --project coast
```

Replace the task and ID with real ones or omit `--project`. `preflight` needs GitHub CLI and a configured destination or `--repository OWNER/NAME`. Without it, independently verify identity, visibility, permissions and URLs before syncing. `agent` checks clean local state against the full pin and local origin/main, or local main for an offline instance without remotes. A stale clone cannot establish remote freshness. Recheck the runtime after updating. See [client setup](interoperability.md).

## Everyday commands

Run `python -m brain` before each command below. IDs and context labels use lowercase letters, digits and hyphens, beginning with a letter.

| Task | Command |
| --- | --- |
| Search, inspect links or history | `search "legend"`, `show coast`, `history coast` |
| Preview a draft or work offline | `context "Resume coast" --project coast --limit 3` |
| Compare ranks and paths | `recall "legend" --mode lexical` or `recall "legend" --trace` |
| Capture a choice or reference | `teach` or [structured examples](personalization.md) |
| Add evidence, a decision or a handoff | `add --help` or `record --help` |
| Change state, retire or restore a record | `update --help` with the current `--revision` |
| Inspect authorized Python modules | [`analyze` with optional Graphify](graphify.md) |
| Verify proposals | `check --base origin/main` and review staged files |
| Explore the vault | `desk` or `observe` for a standalone local copy |

## Contribute

In a private clone with the fictional `coast` project already accepted, an authorized contributor could run:

```sh
git switch -c draft/legend
python -m brain search "legend"
python -m brain add legend-test --kind handoff --project coast --actor field-agent --source synthetic:proof-3 --title "Outdoor proof" --body "Read all symbols at noon. Dusk is untested. Next, check the low-light legend."
git add knowledge/legend-test.md
git diff --cached
git status --short
git fetch origin main
python -m brain check --base origin/main
```

On divergence, reconcile in the task branch and recheck revisions. With approval, commit, check again, verify the private destination and push only the task branch for a reviewed PR. Never force-push, self-approve or copy a private brief into a project. Give the next agent the accepted SHA, relevant IDs, outcome, uncertainty and next action.

## Observatory

`desk --draft` requires an independent instance on a `draft/` branch. Close with Ctrl-C. Keep the URL private. `observe --tour` is for the fictional Builder project. The standalone HTML contains the records. Replay shows the cue, six propagation steps and the stationary solution. Full traces stop above 256 eligible records. See [owner guide](using-brain.md).
