"""Ephemeral single-user browser adapter. No static file handler, Git writes or remote I/O."""

import json
import secrets
import subprocess
import webbrowser
from argparse import Namespace
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Literal

from pydantic import Field, ValidationError
from yaml import YAMLError

from ._vendor.khala.rules import RuleError
from ._vendor.khala.store import StoreError
from .checkout import git, read_config, read_notes, report_for, run
from .model import Body, Kind, Palette, Short, Slug, StrictModel
from .observatory import page_html


class Query(StrictModel):
    task: Short | None = None
    project: Slug | None = None
    use_case: Slug | None = None
    limit: int = 5
    palette: Palette = Field(default_factory=list)


class Draft(StrictModel):
    command: Literal["record", "update"]
    id: Slug
    actor: Slug
    source: Short
    kind: Kind | None = None
    title: Short | None = None
    body: Body | None = None
    rel: list[Short] = Field(default_factory=list)
    applies: list[Slug] = Field(default_factory=list)
    palette: Palette = Field(default_factory=list)
    project: Slug | None = None
    confirm_owner: bool = False
    revision: int | None = None
    archive: Short | None = None
    restore: bool = False
    task_status: Literal["open", "blocked", "done"] | None = None

    def arguments(self):
        if self.command == "record":
            if (
                not self.title
                or not self.body
                or not self.kind
                or self.kind in {"feedback", "proposal"}
                or self.revision
                or self.archive
                or self.restore
            ):
                raise ValueError("Provide a title, body and supported record type.")
        elif (
            not self.revision
            or (self.archive and self.restore)
            or self.kind
            or self.applies
            or self.palette
            or self.project
        ):
            raise ValueError("Select a revision and one update.")
        return Namespace(
            **self.model_dump(),
            body_file=None,
            attribute=[],
            claim=None,
            follows=None,
            stage=None,
            summary=None,
            next_action=None,
            review_after=None,
        )


def branch_for_drafts(root):
    branch = git(root, "branch", "--show-current")
    if not branch.startswith("draft/") or not read_config(root):
        raise ValueError("Drafting requires an independent instance on a draft/ branch.")
    return branch


def make_server(root, *, draft=False, tour=False):
    branch = branch_for_drafts(root) if draft else None
    nonce = secrets.token_urlsafe(32)
    shell = page_html({"checkout": True, "live": True})

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, status, payload):
            html = isinstance(payload, str)
            raw = (payload if html else json.dumps(payload, allow_nan=False)).encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8" if html else "application/json")
            self.send_header("Content-Security-Policy", "frame-ancestors 'none'")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if self.path != "/" or self.headers.get("Host") != host:
                return self.reply(404, {})
            self.reply(200, shell)

        def do_POST(self):
            if (
                self.path not in {"/query", "/draft"}
                or self.headers.get("Host") != host
                or self.headers.get("Origin") != "http://" + host
                or self.headers.get_content_type() != "application/json"
                or not secrets.compare_digest(self.headers.get("X-Vault", "").encode(), nonce.encode())
            ):
                return self.reply(403, {"error": "Reopen the current session URL."})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 65536:
                    return self.reply(413, {"error": "Request exceeds limit."})
                raw = self.rfile.read(size)
                if self.path == "/draft":
                    if not branch or branch_for_drafts(root) != branch:
                        return self.reply(403, {"error": "Drafting is disabled in this session."})
                    args = Draft.model_validate_json(raw).arguments()
                    if args.command == "update" and git(
                        root, "status", "--porcelain", "--", f"knowledge/{args.id}.md"
                    ):
                        raise ValueError(
                            "This record already has a pending edit. Review it in Git before revising again."
                        )
                    result = run(root, args)
                else:
                    query = Query.model_validate_json(raw)
                    args = Namespace(**query.model_dump(), tour=tour and not query.task, command="observe")
                    result = report_for(root, args, read_notes(root), read_config(root))
                    result.update(live=True, branch=branch)
                self.reply(200, result)
            except (ValidationError, RuleError, StoreError, YAMLError, subprocess.SubprocessError, OSError):
                self.reply(400, {"error": "Check the record, source, IDs and current repository state."})
            except ValueError as exc:
                self.reply(400, {"error": str(exc)})

    server = HTTPServer(("127.0.0.1", 0), Handler)
    host = "127.0.0.1:" + str(server.server_port)
    return server, "http://" + host + "/#" + nonce


def open_desk(root, args):
    server, url = make_server(root, draft=args.draft, tour=args.tour)
    with server:
        print("Temporary local session. Keep this link private. Ctrl-C closes it.\n" + url, flush=True)
        if not args.no_open:
            webbrowser.open(url)
        server.serve_forever()
