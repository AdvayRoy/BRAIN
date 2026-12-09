# Genesis V1

The reusable runtime, five edition profiles and owner and agent workflows are available in Genesis V1. The product entry point is the [quickstart](../README.md). See [Use BRAIN](using-brain.md) for initialization, visual identity capture, agent context, Git review, feedback, archiving and Observatory commands.

## Verified locally

- Clean CPython 3.13 installation from the dependency pins. 32 tests passed. The suite includes all existing storage, scoped service, Git and connectome tests.
- Independent initialization for all five editions, with isolated history and empty knowledge by default. Domain changes use configuration. Small opt-in examples illustrate each edition. The Builder demo reuses fictional Harborlight.
- Context gating selected the Harborlight dock identity for an exhibit poster and the lab identity for a technical report. The wrong identity was excluded from each top-five result. Research fixtures produced a structured contradictory-claim report.
- A local bare Git remote connected two independent clones. A fresh clone retrieved the project, acceptance rule and measurements before writing its linked finding on a branch. The measured maximum was 360 ms. One of five observations exceeded the 350 ms cap. The receiving clone inspected the single-file diff, fast-forwarded, and retrieved the accepted finding. This is the public fictional Harborlight exercise.
- The checkout regression measured increased flow after authorized synthetic feedback on an edge with a competing eligible edge. Archive removed a visual identity from recall while preserving its source, links and history.
- The desktop browser displayed measured activation and responded to phase changes and node selection. Vault search, type filtering, palettes, source inspection, linked handoff and Git history were exercised. A separate test verified that record text is escaped in the standalone page and in agent context. The CLI tested a redirected public push destination without connecting to it.

## Reproduce

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m brain init ../harborlight-demo --name "Harborlight Studio" --edition builder --example
cd ../harborlight-demo
python -m brain context "Pier nine review handoff" --project harborlight --use-case engineering-handoff --limit 8
python -m brain show bench-series
python -m brain show cue-latency-decision
python -m brain observe "Pier nine review handoff" --project harborlight --use-case engineering-handoff
```

Open `.brain/observatory.html`. Use the captured source IDs and a local task branch to draft the calculation with `add`. Use `--follows pier-handoff --link cue-latency-decision`, validate with `check --base main`, then use a disposable bare Git remote and a second clone to rehearse review and synchronization. The guide covers the approved GitHub equivalent.

The original scoped synthetic benchmark also reproduced 85.19% Recall@3 for associative activation, 64.81% for TF-IDF and 33.33% for exact-token search across 18 labeled positive cases. Both empty-cue controls abstained in all methods. The experimental learned reranker scored 83.33%. Run `python -m brain.experiment --home .brain/new-lab` from the release checkout to reproduce. This tiny labeled fixture tests repeatability. Retrieval quality on real knowledge remains unmeasured.

## Using real knowledge

Use an independent private instance. Review the audience, installed apps and repository protections before importing approved material. Test live external agent access and the review workflow separately. The synthetic results above cover local clients and Git synchronization.

The Observatory is read-only and regenerated locally. The graph replays a supplied task, with a 256-node trace limit. The vault and history are available without a task. In-browser task execution, automatic image ingestion and provider-specific automation are deferred. Authorized agents can inspect references and submit attributed observations through the shared workflow.
