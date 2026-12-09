# BRAIN

A GitHub-native knowledge vault for humans and their agents. Keep accepted Markdown records, project state and typed relationships in Git. Retrieve compact, attributed task context from a clone. Hand work to another agent through a reviewed change. The core runs locally with Git and Python.

**[Watch BRAIN Genesis V1 · The Signal Cut](https://github.com/AdvayRoy/BRAIN/releases/download/v1.0.0/BRAIN-Genesis-Signal-Cut.mp4)** · 34 seconds · [4K poster](https://github.com/AdvayRoy/BRAIN/releases/download/v1.0.0/BRAIN-Genesis-Signal-Poster-4K.png)

This repository is the reusable runtime and an explicitly fictional Builder example. Personal, Builder, Enterprise, Research and Custom share the same runtime and record format.

## Quickstart

From the BRAIN checkout with Git and CPython 3.13 installed:

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python -m brain profiles
python -m brain init ../my-brain --name "My workshop" --edition builder
cd ../my-brain
python -m brain check
python -m brain observe
```

Open `.brain/observatory.html` in your browser. For a prepared fictional instance add `--example` at initialization. The destination must be a new folder outside any existing Git repository. All editions start with an independent history. The examples are opt-in. Start the Builder example from the release checkout. The initializer works offline after installation and creates no GitHub resource.

## Try the Harborlight example

From the **public BRAIN checkout**, these commands use its existing fictional knowledge.

```sh
python -m brain context "Pier nine review handoff" --project harborlight --use-case engineering-handoff
python -m brain recall "Dock sign for visitors" --project harborlight --use-case exhibit-poster
python -m brain recall "Technical results table" --project harborlight --use-case technical-report
python -m brain observe "Dock sign for visitors" --project harborlight --use-case exhibit-poster
```

- [Use BRAIN](docs/using-brain.md) for onboarding, private Git preflight, teaching design and writing, memory lifecycle, and daily operation.
- [Genesis release notes and verification](docs/genesis.md).
- [Agent protocol](AGENTS.md) and [Harborlight knowledge map](knowledge/README.md).
- [Architecture](docs/architecture.md), [connectome](docs/connectome.md) and [upstream license and attribution](brain/_vendor/khala/UPSTREAM.md).

## Optional lab interfaces

The scoped Khala-backed prototype retains its original synthetic data and experiments. It has a separate storage layout from the daily Markdown checkout. Run it from the distribution with `requirements.txt` installed and a fresh demo home. See [lab operations](docs/operations.md), [HTTP/MCP contract](docs/contract.md), [service handoff](docs/handoff.md) and [synthetic verification](docs/verification.md).

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
mkdir -p .brain
python -m brain.experiment --home .brain/lab
```

The optional learned reranker remains experimental. The agent protocol uses ordinary Git and Markdown. GitHub access rules and review enforcement are configured on the owner's repository.

BRAIN’s original code is licensed under [Apache 2.0](LICENSE). Vendored Khala retains its [upstream Apache 2.0 license and attribution](brain/_vendor/khala/UPSTREAM.md).
