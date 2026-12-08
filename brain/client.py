"""Thin local clients for the JSON contract and standard MCP transport."""

from urllib.parse import urlsplit

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from .auth import token_from

__all__ = ["json_call", "local_url", "mcp_session", "token_from"]


def local_url(base: str) -> str:
    parsed = urlsplit(base)
    if (
        parsed.scheme != "http"
        or parsed.hostname != "127.0.0.1"
        or not parsed.port
        or parsed.username
        or parsed.password
        or parsed.path not in {"", "/"}
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("expected an explicit loopback URL like http://127.0.0.1:8290")
    return f"http://127.0.0.1:{parsed.port}"


def json_call(base: str, token: str, operation: str, arguments: dict) -> tuple[int, dict]:
    with httpx2.Client(
        headers={"Authorization": f"Bearer {token}"},
        timeout=15,
        trust_env=False,
        follow_redirects=False,
    ) as client:
        response = client.post(f"{local_url(base)}/v1/{operation}", json=arguments)
        return response.status_code, response.json()


async def mcp_session(base: str, token: str, run):
    async with (
        httpx2.AsyncClient(
            headers={"Authorization": f"Bearer {token}"},
            timeout=15,
            trust_env=False,
            follow_redirects=False,
        ) as http_client,
        streamable_http_client(f"{local_url(base)}/mcp", http_client=http_client) as (read, write),
        ClientSession(read, write) as client,
    ):
        await client.initialize()
        return await run(client)
