# Crossgrain

**Change agents. Keep your place.**

Crossgrain gives you and your agents a shared memory in a GitHub repository you control. Keep the decision, the reference and the reason together. An authorized agent can open its own clone, retrieve a short working brief and propose a handoff for review.

[![Watch the Crossgrain launch film](docs/identity/film.jpg)](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain.mp4)

**[Watch the film · 47 seconds](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain.mp4)** · [4K poster](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain-4K.png) · [Complete release kit](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain-RC.zip) · [Release notes](https://github.com/AdvayRoy/BRAIN/releases/tag/v1.1.0-rc.1)

This distribution includes Harborlight, a fictional museum project. Keep your own information in a separate private repository. The existing `brain` command, Markdown format and `brain.json` remain compatible with BRAIN Genesis.

## Explore the example

Download the [standalone Observatory](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain-Observatory.html) and open it locally for a read-only tour.

For interactive retrieval, use Git and CPython 3.13 in the distribution directory.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python -m brain desk --tour
```

Choose a task at the top of the map. Compare a poster with a technical report. Replay the signal, inspect a record and open **Agent brief**. Stop the local session with Ctrl-C. For a standalone copy run `python -m brain observe --tour` and open `.brain/observatory.html`.

## Make your own

```sh
python -m brain start ../my-vault
cd ../my-vault
python -m brain context "First practice"
```

Press Enter to skip optional questions. Each vault starts its own Git history. The five editions share one runtime. No command here creates a remote or sends records anywhere.

- [Quickstart, editions and daily workflow](docs/quickstart.md)
- [Owner guide](docs/using-brain.md) · [Agent instructions](AGENTS.md) · [Portable agent skill](brain/skills/crossgrain/SKILL.md)
- [Example vault](knowledge/README.md) · [How retrieval works](docs/connectome.md)
- [Optional lab interfaces](docs/operations.md) · [Architecture](docs/architecture.md) · [Historical Genesis verification](docs/genesis.md)

The CLI and standalone Observatory need no server, provider or database. The older scoped HTTP/MCP lab uses its own layout. Install `requirements.txt` for that lab or the full test suite, then run `python -m unittest discover -s tests`.

Original code is under [Apache 2.0](LICENSE). See [Khala upstream attribution](brain/_vendor/khala/UPSTREAM.md), [Khala license](brain/_vendor/khala/LICENSE) and [Inter font license](brain/Inter-LICENSE.txt).

## Project resources

[Identity and wordmarks](docs/identity/IDENTITY.md) · [Editable film](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain-Film-Source.zip) · [BRAIN Genesis V1 and earlier films](https://github.com/AdvayRoy/BRAIN/releases/tag/v1.0.0)
