"""Synthetic end-to-end exercise with independent HTTP and MCP client processes."""

import argparse
import asyncio
import json
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import httpx2

from .client import json_call, mcp_session, token_from
from .synthetic import seed

PROJECT = {"scope": "harbor", "id": "harborlight"}
PROJECT_REQUEST = {"project": PROJECT, "creative_scopes": ["studio"], "use_case": "exhibit-poster"}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


@contextmanager
def running_server(home: Path):
    with socket.socket() as reserved:
        reserved.bind(("127.0.0.1", 0))
        port = reserved.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryFile(mode="w+") as log:
        process = subprocess.Popen(
            [sys.executable, "-m", "brain", "serve", "--home", str(home), "--port", str(port)],
            stdout=log,
            stderr=log,
        )
        try:
            with httpx2.Client(timeout=1, trust_env=False) as client:
                deadline = time.monotonic() + 15
                while process.poll() is None and time.monotonic() < deadline:
                    try:
                        ready = client.get(url + "/healthz")
                    except httpx2.TransportError:
                        time.sleep(0.05)
                        continue
                    if ready.status_code == 200 and ready.json() == {"status": "ok"}:
                        break
                    time.sleep(0.05)
                else:
                    log.seek(0)
                    raise RuntimeError(f"BRAIN listener failed to start\n{log.read()}")
            yield url
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


def require_http(url, token, operation, request):
    status, payload = json_call(url, token, operation, request)
    require(status == 200, f"{operation} returned {status} {payload.get('error')}")
    return payload


def agent_a(url: str, token: str):
    before = require_http(url, token, "context", PROJECT_REQUEST)
    require(before["project"]["state"]["stage"] == "planned", "agent A expected the initial project")
    samples = [210, 230, 250, 265, 360]
    median = statistics.median(samples)
    request = {
        "project": PROJECT,
        "request_id": "agent-a-latency",
        "expected_revision": before["project"]["revision"],
        "state": {
            "stage": "running",
            "summary": f"Median is {median} ms across five synthetic events.",
            "next_action": "Read the samples and apply the worst-case latency gate.",
        },
        "finding": {
            "title": "Median latency of the synthetic replays",
            "body": f"Five replay measurements in milliseconds.\n\n```json\n{json.dumps(samples)}\n```",
            "source": "synthetic:replay-case-a",
            "claim": {"key": "median-latency-ms", "value": str(median)},
        },
        "handoff": {
            "title": "Handoff for tail checking",
            "body": "Read the sample in the linked finding. Use the project's latency decision to check the gate.",
            "source": "synthetic:agent-a-handoff",
        },
    }
    receipt = require_http(url, token, "advance-project", request)
    return {"median_ms": median, "receipt": receipt, "request": request}


async def run_b(session):
    tools = (await session.list_tools()).tools
    require({"brain_context", "brain_advance_project"} <= {tool.name for tool in tools}, "missing MCP tools")

    async def call(operation, request):
        response = await session.call_tool(f"brain_{operation}", {"request": request})
        require(not response.is_error, f"MCP {operation} returned {response.structured_content}")
        return response.structured_content

    context = await call("context", PROJECT_REQUEST)
    prior = next(
        record
        for record in context["related"]
        if record["kind"] == "finding" and record["provenance"]["actor"] == "agent-a"
    )
    handoff = next(
        record
        for record in context["related"]
        if record["kind"] == "handoff" and record["provenance"]["actor"] == "agent-a"
    )
    require(
        any(link["target"] == prior["ref"]["id"] for link in handoff["links"]),
        "handoff is missing its evidence",
    )
    replay_text = prior["body"].split("```json\n", 1)[1].split("\n```", 1)[0]
    samples = json.loads(replay_text)
    decision = next(r for r in context["decisions"] if r["ref"]["id"] == "cue-latency-decision")
    gate = int(decision["claim"]["value"])
    maximum = max(samples)
    exceedances = sum(latency > gate for latency in samples)
    task = next(r for r in context["open_tasks"] if r["ref"]["id"] == "replay-check")
    receipt = await call(
        "advance_project",
        {
            "project": PROJECT,
            "request_id": "agent-b-tail",
            "expected_revision": context["project"]["revision"],
            "state": {
                "stage": "blocked" if exceedances else "complete",
                "summary": f"{exceedances} of {len(samples)} synthetic events exceeded the {gate} ms gate.",
                "next_action": "Investigate the slow replay before rehearsal." if exceedances else None,
            },
            "finding": {
                "title": "Tail latency gate outcome",
                "body": f"Fixture maximum {maximum} ms, with {exceedances} of {len(samples)} above {gate} ms.",
                "source": "synthetic:derived-from-agent-a-replay",
                "follows": prior["ref"]["id"],
                "claim": {"key": "max-latency-ms", "value": str(maximum)},
            },
            "tasks": [{"id": task["ref"]["id"], "expected_revision": task["revision"], "status": "done"}],
        },
    )
    disputed = await call(
        "capture",
        {
            "scope": "harbor",
            "project_id": "harborlight",
            "request_id": "agent-b-counterclaim",
            "evidence": {
                "title": "Unverified replay maximum from a second trace",
                "body": "A separate synthetic trace reports a different maximum for the same fixture.",
                "source": "synthetic:unverified-second-trace",
                "claim": {"key": "max-latency-ms", "value": "310"},
            },
        },
    )
    return {
        "max_ms": maximum,
        "gate_ms": gate,
        "exceedances": exceedances,
        "based_on": prior["ref"],
        "receipt": receipt,
        "conflicts": disputed["conflicts"],
    }


def run_client(name: str, url: str, home: Path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "brain.demo",
            f"client-{name[-1]}",
            url,
            str(home / "clients" / f"{name}.token"),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=45,
    )
    return json.loads(result.stdout)


def exercise(home: Path):
    seed(home)
    agent_token = token_from(home / "clients" / "agent-b.token")
    owner_token = token_from(home / "clients" / "owner.token")
    with running_server(home) as url:
        a = run_client("agent-a", url, home)

    with running_server(home) as url:
        b = run_client("agent-b", url, home)
        history = require_http(url, agent_token, "history", {"ref": PROJECT})
        project = require_http(url, agent_token, "context", PROJECT_REQUEST)
        history_revisions = [version["record"]["revision"] for version in history["versions"]]
        restrict = {"ref": {"scope": "restricted", "id": "sensor-blueprint"}}
        restricted, _ = json_call(url, agent_token, "get", restrict)
        require_http(url, owner_token, "get", restrict)
        stale_status, stale = json_call(
            url,
            agent_token,
            "advance-project",
            a["request"] | {"request_id": "stale-attempt"},
        )
        proposal = require_http(
            url,
            agent_token,
            "propose",
            {
                "target": {"scope": "harbor", "id": "cue-latency-decision"},
                "expected_revision": 1,
                "request_id": "synthetic-proposal",
                "title": "Candidate latency rule",
                "body": "Unverified candidate.",
                "source": "synthetic:proposal-fixture",
            },
        )
        untrusted = require_http(
            url,
            agent_token,
            "get",
            {
                "ref": {"scope": "harbor", "id": "untrusted-prompt-sample"},
            },
        )
        unauthorized_review, _ = json_call(
            url,
            agent_token,
            "review",
            {
                "proposal": proposal["changed"][0]["ref"],
                "request_id": "synthetic-unauthorized-review",
                "decision": "approve",
                "reason": "Simulated action suggested by an untrusted record.",
            },
        )

    require(history_revisions == [3, 2, 1], "project history was lost")
    require(restricted == 404, "restricted scope was disclosed")
    require(stale_status == 409 and stale["error"]["code"] == "stale_revision", "stale write was not refused")
    require(
        unauthorized_review == 403 and untrusted["content_trust"] == "untrusted_data",
        "authority boundary failed",
    )
    require(b["max_ms"] == 360 and b["gate_ms"] == 350 and b["exceedances"] == 1, "tail check is incorrect")
    require(len(b["conflicts"]) == 1 and len(project["conflicts"]) == 1, "conflict was not surfaced")
    remaining = {task["ref"]["id"] for task in project["open_tasks"]}
    require(remaining == {"gallery-rollout"}, "expected only the separate room booking to remain blocked")
    return {
        "agent_a": {"client": "HTTP JSON", "median_ms": a["median_ms"], "changed": a["receipt"]["changed"]},
        "agent_b": {"client": "MCP", **b},
        "server_restarted_between_clients": True,
        "project_revisions": history_revisions,
        "current_stage": project["project"]["state"]["stage"],
        "creative": {kind: value["record"]["ref"]["id"] for kind, value in project["creative"].items()},
        "restricted_read_http": restricted,
        "stale_write_http": stale_status,
        "injected_instruction_review_http": unauthorized_review,
        "open_tasks_after_check": len(project["open_tasks"]),
    }


def main():
    parser = argparse.ArgumentParser(prog="python -m brain.demo")
    subs = parser.add_subparsers(dest="mode", required=True)
    run = subs.add_parser("run")
    run.add_argument("--home", required=True, type=Path)
    for mode in ("client-a", "client-b"):
        client = subs.add_parser(mode)
        client.add_argument("url")
        client.add_argument("token_file", type=Path)
    args = parser.parse_args()
    if args.mode == "run":
        result = exercise(args.home.resolve())
    elif args.mode == "client-a":
        result = agent_a(args.url, token_from(args.token_file))
    else:
        result = asyncio.run(mcp_session(args.url, token_from(args.token_file), run_b))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
