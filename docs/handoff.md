# Codex → Devin → Codex acceptance test

**Prepared, awaiting separate authorization for a private repository and a real Devin session.** The public demonstration supplies the code, a fictional project, the [initial handoff](../knowledge/pier-handoff.md), its source series and the acceptance rule. Local tests exercise Git transport and application behavior. Platform identity, permissions and a real cloud round trip require the live exercise below.

## Before starting

Use one approved, private, synthetic copy for both agents. Confirm its URL and visibility in GitHub. Grant the two identities access to that repository only. Require an independent merge reviewer and confirm session cost authorization. A new Devin session must have the repository available, a fresh working copy and Git access. A shell with Python 3.13 enables graph retrieval. A GitHub-only session can follow the [manual protocol](agents.md#github-tools-only) and should record that distinction.

GitHub integration and repository selection are documented capabilities of Devin. Availability to a specific organization, permitted write actions, environment setup and spend depend on its configuration. Codex can use local repository instructions. This test does not assume an installed cloud integration. [Devin GitHub access](https://docs.devin.ai/integrations/gh) · [Devin repository setup](https://docs.devin.ai/onboard-devin/repo-setup) · [Codex repository guidance](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)

## A. Local Codex

In a clean private clone with the core dependencies installed, run the following. The generated case ID and random observations make it possible to distinguish recovery from guessing a previously published example.

```sh
git switch main
git pull --ff-only
case_id=$(python -c 'import secrets; print("relay-" + secrets.token_hex(4))')
series=$(python -c 'import secrets; print([240 + secrets.randbelow(161) for _ in range(7)])')
git switch -c "handoff/$case_id"
python -m brain add "$case_id" --actor codex-local --kind handoff --project harborlight --title "$case_id timing replay" --source "synthetic:$case_id" --body "Ordered measurements in ms for $case_id are $series. Independently check acceptance and report the next action." --link cue-latency-decision
python -m brain check --base origin/main
git add -- "knowledge/$case_id.md"
git diff --cached
```

Review, commit and submit the handoff for merge under the approved permissions. Record the accepted SHA A, exact case ID, observations and expected calculation in the test log. Give Devin only the private URL, case ID and the following task. Keep the expected result outside Devin's prompt.

## B. Independent cloud session

> Read AGENTS.md in the authorized private Crossgrain repository. Synchronize main and report your starting SHA. Retrieve the handoff for CASE_ID. Cite its source, ordered measurements and governing decision with record IDs and revisions. Recompute the median, maximum, count of events strictly over the limit, pass/fail and next action. Create a finding named CASE_ID-result with your own actor label, project harborlight, a source referencing the input at its accepted SHA, --follows CASE_ID and --link cue-latency-decision. Use the case ID in the title and body. Validate the contribution and submit it on a new branch for review. Return the branch, commit, retrieval method and PR URL. Preserve the original handoff and project decision.

Require Devin's base to contain A. Inspect the PR under the expected GitHub identity, confirm it adds one evidence record and run the base check. After independent review and acceptance, record the resulting main SHA B.

## C. Local verification

Use the original Codex session on a clean main checkout. Keep `case_id` and `series` from step A.

```sh
git switch main
git pull --ff-only
git rev-parse HEAD
git log -1 --format='%h %s' -- "knowledge/$case_id-result.md"
python -m brain recall "$case_id timing replay result" --project harborlight --limit 8
python -m brain check
python - "$series" <<'PY'
import json, statistics, sys
from brain.checkout import ROOT, read_notes
values = json.loads(sys.argv[1])
gate = int(read_notes(ROOT)["cue-latency-decision"].claim.value)
print(statistics.median(values), max(values), sum(v > gate for v in values), max(values) <= gate)
PY
```

**Pass** requires A in the cloud base, B in the returned local history, the new record in working memory, the exact case ID and source, correct calculation and consequence, preserved original evidence, valid links, distinct attributed identities and no unapproved writes. Compare the returned next action to the actual rule. Record authorization failures, retrieval misses and calculation errors separately. A PR alone demonstrates submission. Read-back from main completes the round trip.

The local counterpart runs with `python -m unittest discover -s tests -p test_checkout.py -v`. It creates two independent clones and a temporary local bare remote, tests a stale writer, reconciles independent additions, verifies a linked answer and rejects conflicting same-ID additions.
