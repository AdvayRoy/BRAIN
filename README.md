# BRAIN

BRAIN turns a task into a bounded working memory, explains how records became relevant and persists attributed outcomes for the next agent. Each sensitivity domain has one Git history. In the GitHub design the accepted private `main` is canonical. Authorized replicas run offline. HTTP and MCP are optional adapters.

The included experiment runs two independent workers against local Git repositories with fictional Harborlight data. It exercises a real Git exchange and a simulated acceptance authority on one machine. GitHub provisioning and hosted agents await authorization. The retained [Khala foundation](brain/_vendor/khala/UPSTREAM.md) supplies Git and Markdown primitives.

## Run the connectome

Use CPython 3.13 and Git from this directory. Each demo requires a new destination.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
mkdir -p .brain
.venv/bin/python -m brain.experiment --home .brain/experiment
.venv/bin/python -m brain.replay .brain/experiment
.venv/bin/python -m unittest discover -s tests -v
```

Open `.brain/experiment/observatory.html` locally. Choose a task, select a node and scrub from the seed to the stationary distribution. **Git handoff** replays the same stimulus across five snapshots. Use `python -m brain.replay ../evidence` to check the delivered run from its two bundles. The report includes the exact task inputs, ranked context, underlying edge flows and measured benchmarks in `results.json`. The matching `harbor.bundle` and `studio.bundle` preserve the two Git histories. Keep the other files under the experiment home private. They include disposable credentials.

## Ask BRAIN directly

```sh
.venv/bin/python -m brain init-demo --home .brain/direct
.venv/bin/python -m brain local --home .brain/direct --token-file .brain/direct/clients/agent-a.token recall <<'JSON'
{
  "scopes": ["harbor", "studio"],
  "task": "Can Pier nine pass and how should I document it?",
  "project": {"scope":"harbor", "id":"harborlight"},
  "use_case": "engineering-handoff",
  "limit": 5
}
JSON
```

Add `"trace":true` for the graph and round-by-round activation. The default uses deterministic personalized PageRank. `"mode":"learned"` adds a neural region reranker trained locally from 32 synthetic judgments. The [engine and evidence](docs/connectome.md) explain why the default won the small evaluation and where it lost.

## Run the original HTTP and MCP handoff

```sh
demo_root=$(mktemp -d .brain/harborlight.XXXXXX)
.venv/bin/python -m brain.demo run --home "$demo_root/instance"
```

Agent A runs as a separate HTTP client. It saves a finding and a handoff. The demo stops the server, restarts it from disk, then runs Agent B as a separate MCP client. Agent B reads Agent A's five values and the project acceptance rule, checks the maximum, closes the check task and leaves the project blocked. The run prints the attributed conflict, retained revisions and authorization results. Each invocation uses a new instance.

## Use the optional service

```sh
mkdir -p .brain
.venv/bin/python -m brain init-demo --home .brain/manual
.venv/bin/python -m brain serve --home .brain/manual --port 8290
```

Run the context request from a second terminal.

```sh
.venv/bin/python -m brain call --token-file .brain/manual/clients/agent-a.token context <<'JSON'
{
  "project": {"scope": "harbor", "id": "harborlight"},
  "creative_scopes": ["studio"],
  "use_case": "technical-report"
}
JSON
```

MCP clients can use Streamable HTTP at `http://127.0.0.1:8290/mcp` with the same principal's token sent as a bearer credential. The service listens on loopback. The generated owner token belongs with the human operator. Each agent gets only its own credential and reaches the service through the API.

```sh
.venv/bin/python -m unittest discover -s tests -v
```

## Documentation

- [Architecture and knowledge lifecycle](docs/architecture.md)
- [Repository evaluation and pinned source evidence](docs/foundations.md)
- [Agent API and example payloads](docs/contract.md)
- [Agent platform compatibility](docs/interoperability.md)
- [Threat model, backup procedure and deployment roadmap](docs/operations.md)
- [Verified prototype results](docs/verification.md)
- [Khala attribution and pin](brain/_vendor/khala/UPSTREAM.md)

See the [replica procedure](docs/operations.md) before granting access. A full Git checkout reveals the whole scope history, including reviewer material.
