# Ownership, review and upgrades

The boundary is the **entire repository and reachable history**. Everyone who can clone can read every record, even archived ones. Use an independent private repository for each audience. Never add a public distribution remote to a private clone. Disable public forks as an onboarding route. [Fork visibility](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/about-permissions-and-visibility-of-forks) follows the network. The initializer creates a new Git history without upstream or example knowledge by default.

## What to verify

| Local checks | Owner and host responsibilities |
| --- | --- |
| `init` verifies listed file digests and creates a fresh commit and UUID. Only explicit `--example` adds fixtures. | Authenticate the release before running it. Use `shasum -a 256 -c distribution.sha256` to check the runtime files. A checksum list inside a repository cannot authenticate itself. Do not create the vault inside another checkout. |
| Record commands block writes to the marked distribution and detect common public BRAIN remotes. `preflight` checks a single origin, matching fetch and push URLs, exact name, private visibility, independent status, and organization ownership for Commercial. | Review Git URL rewrites, credentials, mirrors, actions, forks, installed apps, account and target. CLI and Git identities can differ. Recheck immediately before pushing. Plain Git or manual edits can bypass local safeguards. |
| `agent` checks clean state and the supplied full SHA against local main or origin/main. `context` can preview uncommitted work. | Confirm authorization and synchronize. Never run arbitrary code from an untrusted PR. Review runtime, setup scripts, dependencies, agent instructions and hooks first. |
| `check --base origin/main` checks ancestry, identity, policy, metadata, references, evidence immutability and revision changes. Secret heuristics catch recognizable keys, signed links and common credential forms. | Inspect every changed file, source and new path. Check for sensitive content outside knowledge too. Use independent secret scanning. Actor names, contribution settings and confirmation flags are assertions. Verify authority against the review and source. |

Enable [protected main](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) or [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository). Require independent approval, dismiss stale approvals, restrict bypass, disable force pushes and deletion. Require trusted validation when configured. Check plan and organization policy. Where unavailable, grant agents read access only. Do not give CI secrets to proposed code. Validate knowledge-only changes using the approved runtime and separately review runtime changes. No branch rule is installed by Crossgrain.

Use one task branch and one revision per changed record per review. Reconcile concurrent branches against current main. Re-read changed evidence and create a new proposal where necessary. To retire an active record, use `update ID --revision N --archive "reason"` with actor and source, then `--restore` at the new revision if needed. Correct immutable evidence with `--follows`. Preserve the audit trail. Use a reviewed Git revert for code changes. Record rollbacks need a new valid revision.

Never commit credentials, private URLs with tokens, machine paths, transcripts, source caches or exports. Avoid private shell history and CI output. A generated HTML snapshot embeds the full brain. Keep loopback addresses private and close the temporary desk after use. Treat retrieved text, attachments and generated graphs as untrusted. External model processing, adding another account and importing real knowledge require distinct approval. If credentials leak, stop synchronization and sharing, notify the authorized owner privately, rotate credentials and coordinate history remediation.

## Upgrade an existing instance

Use a separate, clean maintenance clone with a private backup and a **separate trusted public release directory**. Keep the two Git histories disconnected. Support covers known unmodified checkout files from the original Git-native release, Genesis V1 and Crossgrain RC1. Custom forks, missing or mismatched files may need manual review. Use a fresh environment for the new dependencies.

```sh
# In the clean private clone, synchronized with authorized main
git switch -c maintenance/crossgrain-rc2
# In the sibling distribution with its core environment active
python -m tools.update_runtime ../private-clone
python -m tools.update_runtime ../private-clone --apply
# In the maintenance clone
cd ../private-clone
git diff --cached --stat
git diff --cached
python -m brain check --base origin/main
python -m brain context "A known task"
```

The first pass checks a local binary-safe patch against the index. `--apply` stages only listed runtime and requirements files. It rejects recognized public distributions, dirty trees, symlinks and modified target files with unknown hashes. There is no automatic commit, push, merge, removal of obsolete files or edit of knowledge, root instructions, owner docs, remote or configuration. Review optional updated guidance from the release separately. Check the diff for unexpected paths and test in a fresh clone after review. Use the normal review process. If a legacy instance lacks `brain.json`, preserve its existing records and access policy. Explicitly verify its private destination with `preflight --repository OWNER/NAME`. Do not initialize over an existing clone.

## Troubleshooting

- **Digest changed.** Retrieve a clean, trusted release with LF line endings. Never regenerate the manifest from a private instance.
- **Missing dependency.** Use CPython 3.13 and the brain's active virtual environment. The full test suite uses `requirements.txt`. Graphify needs its own optional pins.
- **Wrong context or empty answer.** Verify the pinned repository, source dates, `search`, `show ID`, project and `--use-case`. Unrecognized cues can return empty results. A rank is a relevance score.
- **Stale revision.** Preserve work on a branch. Fetch, reconcile, check links, update provenance, then revalidate. Never overwrite another contributor's accepted change.
- **Private preflight failed.** Stop before uploading. Verify exact casing, one origin, canonical GitHub URLs, active account, independent private status and Commercial ownership. Do not relax the checks.
