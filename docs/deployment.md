# GitHub deployment

The accepted `main` branch is the source of truth. Each checkout contains the runtime, operating instructions, dependency pins and the working records in `knowledge/`. Everything necessary for normal retrieval travels in Git. The public distribution is a synthetic example. Read access to a repository includes its reachable history. Every contributor needs GitHub write access or an approved pull-request route.

## Before publication

1. Inspect the file list, commit authors, historical diffs and every source reference. Confirm the data classification and intended account, repository name and visibility. Keep host credentials, local paths, environment files, generated HTML, serialized models, virtual environments and demo homes outside Git. Check any new vendored source and retain licenses.
2. In a clean checkout install the dependencies as shown in the [README](../README.md). Run the checks below with the full test dependencies. Gitleaks is an optional external scanner used for release inspection. Its results complement manual review.
3. Inspect `git remote -v` locally and ensure credentials are handled by the host. Confirm the initial target is unused. Publication requires explicit owner authorization for the target and visibility.

```sh
git status --short --branch
git ls-files
git log --all --format='%h %an <%ae> %s'
git diff --check
git fsck --strict
gitleaks git --redact --log-opts="--all" .
gitleaks dir --redact .
python -m brain check
python -m unittest discover -s tests -v
```

## First push

Initialize an independent instance with [the local quickstart](using-brain.md#start-a-brain). Set its expected private repository in `brain.json`. Obtain explicit approval for creation and upload. Confirm that the target is unused and that no public upstream exists. In a clean instance with no origin, set `TARGET` to the approved `OWNER/NAME`.

```sh
gh repo create "$TARGET" --private --source=. --remote=origin
python -m brain preflight --repository "$TARGET"
git push -u origin main
git rev-parse HEAD
git ls-remote origin refs/heads/main
```

Stop if preflight fails. Compare the commit IDs, verify unauthenticated reads are denied, and enable and verify review controls. Clone independently, install the core dependencies, run `python -m brain check --base origin/main`, and try a context relevant to that instance. For subsequent updates use reviewed task branches. The public infrastructure release has its own explicitly approved review and publication process.

## Review and isolation

For a shared private deployment, enforce review and prevent force pushes on the accepted branch with an appropriate GitHub ruleset where available. Run `check --base origin/main` against a candidate integrated with current main. Verify the author and purpose separately. Git actor labels and local checks provide attribution and validation. Enforcing review requires repository permissions and GitHub configuration. [GitHub branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

A public clone is unsuitable for personal or confidential records. A future private brain should start in its own independently authorized **private repository** with clean history, distinct access grants, isolated caches and a separate backup. Copy only the audited runtime and intended template files. Keep the internal `workshop` scope consistent within each copy. Never share raw clones with agents that may see only part of the history. For finer access, use an isolated filtered adapter or a separate approved repository. The optional [scoped runtime](operations.md) describes those boundaries.

Clone-local `.brain/` holds generated data and is ignored. An Observatory export contains readable record content and metadata. Its audience must match the source repository. The reference installation requires no hosted service or external model. The [real cross-agent test](handoff.md) has independent authorization and access requirements.
