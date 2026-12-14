"""Crossgrain checkout commands and optional scoped lab."""

import argparse
import json
import os
import sys
from pathlib import Path

from .auth import Auth, load_settings, token_from
from .model import Ref
from .operations import MAX_REQUEST_BYTES, OPERATIONS, invoke_json
from .repository import ScopeRepository, bundle, restore_bundle


def parser():
    parser = argparse.ArgumentParser(
        prog="python -m brain",
        description="Crossgrain • start a vault with start, teach a preference with teach, retrieve a brief with context. Run COMMAND --help for details.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    from typing import get_args

    from .instance import DOMAINS, PRESETS
    from .model import Kind

    kinds = tuple(kind for kind in get_args(Kind) if kind not in {"feedback", "proposal"})

    commands.add_parser("profiles", help="list edition defaults and available domains")
    commands.add_parser("start", help="guided setup of a new vault").add_argument("directory")
    commands.add_parser("configure", help="review or change edition, areas and agent guidance")
    commands.add_parser("teach", help="capture a scoped choice, comparison or reference")
    desk = commands.add_parser("desk", help="temporary loopback Observatory with live retrieval")
    desk.add_argument("--draft", action="store_true", help="allow local record drafts on a draft/ branch")
    desk.add_argument("--tour", action="store_true", help="include Harborlight replays")
    desk.add_argument("--no-open", action="store_true")
    setup = commands.add_parser("init", help="initialize an independent local brain")
    setup.add_argument("directory")
    setup.add_argument("--name", required=True)
    setup.add_argument(
        "--edition", choices=PRESETS, metavar="{personal,commercial,builder}", default="builder"
    )
    setup.add_argument("--owner")
    setup.add_argument("--agent", action="append", default=[], help="expected agent ID, metadata only")
    setup.add_argument("--contributions", choices=("suggest", "review", "read-only"), default="suggest")
    setup.add_argument("--purpose")
    setup.add_argument("--guidance", help="shared operating guidance, never permissions")
    setup.add_argument("--domain", choices=DOMAINS, action="append", default=[])
    setup.add_argument("--repository", help="future private GitHub destination, OWNER/NAME")
    setup.add_argument("--example", action="store_true", help="include fictional sample knowledge")
    preflight = commands.add_parser("preflight", help="verify the intended private origin via GitHub CLI")
    preflight.add_argument("--repository")
    search = commands.add_parser("search", help="look up text or a record ID")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--kind", choices=kinds)
    search.add_argument("--archived", action="store_true")
    show = commands.add_parser("show", help="read one full record with provenance")
    show.add_argument("id")
    history = commands.add_parser("history", help="show Git history for a record")
    history.add_argument("id")

    def attribution(command):
        command.add_argument("id")
        command.add_argument("--actor", required=True)
        command.add_argument("--source", required=True, help="permitted evidence or confirmation reference")

    def state_options(command):
        command.add_argument("--stage", choices=("planned", "running", "blocked", "complete"))
        command.add_argument("--summary")
        command.add_argument("--next-action")
        command.add_argument("--task-status", choices=("open", "blocked", "done"))

    record = commands.add_parser("record", help="draft a knowledge record for review")
    attribution(record)
    record.add_argument("--kind", choices=kinds, required=True)
    record.add_argument("--title", required=True)
    body = record.add_mutually_exclusive_group(required=True)
    body.add_argument("--body")
    body.add_argument("--body-file")
    record.add_argument("--project")
    record.add_argument("--applies", action="append", default=[])
    record.add_argument("--palette", action="append", default=[])
    record.add_argument(
        "--attribute",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="scoped attribute, e.g. spacing=wide, exception=mobile",
    )
    record.add_argument("--rel", action="append", default=[], metavar="TYPE:ID[:WEIGHT[:CONTEXTS]]")
    record.add_argument("--follows")
    record.add_argument("--claim", nargs=2, metavar=("KEY", "VALUE"))
    record.add_argument("--review-after", type=int, metavar="DAYS")
    record.add_argument("--confirm-owner", action="store_true", help="the cited source confirms this claim")
    state_options(record)

    update = commands.add_parser("update", help="revise state or archive an accepted record for review")
    attribution(update)
    update.add_argument("--revision", type=int, required=True)
    update.add_argument("--body")
    update.add_argument("--title")
    update.add_argument(
        "--attribute",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="add or replace a scoped attribute",
    )
    update.add_argument("--rel", action="append", default=[], help="add TYPE:ID[:WEIGHT[:CONTEXTS]]")
    update.add_argument("--confirm-owner", action="store_true")
    lifecycle = update.add_mutually_exclusive_group()
    lifecycle.add_argument("--archive", metavar="REASON")
    lifecycle.add_argument("--restore", action="store_true")
    state_options(update)

    feedback = commands.add_parser("feedback", help="draft a reviewer judgment on a contextual association")
    attribution(feedback)
    for field in ("origin", "target", "relation", "use-case", "reason"):
        feedback.add_argument("--" + field, required=True)
    for field in ("origin-revision", "target-revision"):
        feedback.add_argument("--" + field, type=int, required=True)
    feedback.add_argument("--outcome", choices=("helpful", "unhelpful"), required=True)

    for name, help_text in (
        ("recall", "retrieve from this checkout"),
        ("observe", "build the offline vault and optional activation replay"),
        ("agent", "establish a brief at a verified, clean main snapshot"),
        ("context", "assemble a short, source-linked brief for an agent"),
    ):
        query = commands.add_parser(name, help=help_text)
        if name == "observe":
            query.add_argument("task", nargs="?")
            query.add_argument("--tour", action="store_true", help="include three Harborlight replays")
        else:
            query.add_argument("task")
        query.add_argument("--project")
        query.add_argument("--use-case")
        query.add_argument("--limit", type=int, default=5)
        query.add_argument("--palette", action="append", default=[], metavar="HEX")
        if name == "agent":
            query.add_argument("--at", required=True, help="full SHA of accepted main after synchronization")
        if name == "recall":
            query.add_argument("--trace", action="store_true")
            query.add_argument(
                "--mode",
                choices=("associative", "lexical", "gated"),
                default="associative",
                help="compare retrieval on the same project",
            )
    add = commands.add_parser("add", help="write one new attributed evidence file for Git review")
    add.add_argument("id")
    add.add_argument("--actor", required=True)
    add.add_argument("--kind", choices=["observation", "finding", "handoff"], default="finding")
    add.add_argument("--title", required=True)
    add.add_argument("--body", required=True)
    add.add_argument("--source", required=True)
    add.add_argument("--project")
    add.add_argument("--follows")
    add.add_argument("--link", action="append", default=[], help="supported record ID, repeatable")
    analyze = commands.add_parser(
        "analyze", help="inspect selected committed Python files with optional Graphify"
    )
    analyze.add_argument("checkout", type=Path)
    analyze.add_argument(
        "--file",
        action="append",
        required=True,
        help="permitted repository-relative Python file, repeat for dependencies",
    )
    analyze.add_argument("--project", required=True)
    analyze.add_argument("--source", required=True, help="non-secret source repository ID")
    analyze.add_argument("--draft", metavar="ID", help="save one bounded finding for review")
    analyze.add_argument("--actor")
    analyze.add_argument("--follows")
    check = commands.add_parser("check", help="validate knowledge and optionally compare with a base ref")
    check.add_argument("--base", help="accepted Git ref, for example origin/main")
    init = commands.add_parser("init-demo", help="create a new instance with fictional fixtures")
    init.add_argument("--home", type=Path, required=True)
    serve = commands.add_parser("serve", help="start HTTP JSON and MCP on 127.0.0.1")
    serve.add_argument("--home", type=Path, required=True)
    serve.add_argument("--port", type=int, default=8290)
    call = commands.add_parser("call", help="call the loopback service")
    call.add_argument("--url", default="http://127.0.0.1:8290")
    local = commands.add_parser("local", help="execute directly on a Git replica")
    local.add_argument("--home", type=Path, required=True)
    for command in (call, local):
        command.add_argument("--token-file", required=True, type=Path)
        command.add_argument("operation", choices=[name.replace("_", "-") for name in OPERATIONS])
    replica = commands.add_parser("replica", help="provision an isolated replica from trusted local main")
    replica.add_argument("--home", type=Path, required=True)
    replica.add_argument("--source", type=Path, required=True)
    replica.add_argument("--scope", required=True)
    replica.add_argument("--actor", required=True)
    replica.add_argument("--grant", action="append", choices=["contribute", "advance", "review"], default=[])
    backup = commands.add_parser("backup", help="write a complete Git bundle for one scope")
    backup.add_argument("--home", type=Path, required=True)
    backup.add_argument("--scope", required=True)
    backup.add_argument("bundle", type=Path)
    restore = commands.add_parser("restore-bundle", help="restore one Git bundle to a new bare repository")
    restore.add_argument("bundle", type=Path)
    restore.add_argument("target", type=Path)
    return parser


def main() -> int:
    os.umask(0o077)
    args = parser().parse_args()
    if args.command in {
        "init",
        "agent",
        "analyze",
        "start",
        "configure",
        "teach",
        "desk",
        "profiles",
        "recall",
        "observe",
        "check",
        "add",
        "search",
        "show",
        "history",
        "record",
        "update",
        "feedback",
        "context",
        "preflight",
    }:
        from .checkout import main as checkout

        return checkout(args)
    if args.command == "init-demo":
        from .synthetic import seed

        seed(args.home.resolve())
        print("Initialized synthetic BRAIN instance.")
    elif args.command == "serve":
        import uvicorn

        from .transport import create_app

        if not 1 <= args.port <= 65535:
            raise ValueError("port must be between 1 and 65535")
        uvicorn.run(
            create_app(args.home.resolve()),
            host="127.0.0.1",
            port=args.port,
            proxy_headers=False,
            access_log=False,
            log_level="warning",
            ws="none",
            timeout_keep_alive=5,
            limit_concurrency=32,
        )
    elif args.command == "call":
        from .client import json_call

        status, result = json_call(
            args.url, token_from(args.token_file), args.operation, json.load(sys.stdin)
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return int(status >= 400)
    elif args.command == "replica":
        from .replica import provision

        print(provision(args.home, args.source, args.scope, args.actor, args.grant))
    elif args.command == "local":
        from .service import Brain

        settings = load_settings(args.home)
        actor = Auth(settings).authenticate("Bearer " + token_from(args.token_file))
        if actor is None:
            print(json.dumps({"error": {"code": "unauthenticated"}}))
            return 1
        status, result = invoke_json(
            Brain(args.home.resolve(), settings),
            args.operation.replace("-", "_"),
            actor,
            sys.stdin.buffer.read(MAX_REQUEST_BYTES + 1),
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return int(status >= 400)
    elif args.command == "backup":
        ref = Ref(scope=args.scope, id="backup")
        home = args.home.resolve()
        if ref.scope not in load_settings(home).scopes:
            raise ValueError("scope is missing")
        bundle(ScopeRepository(home, ref.scope), args.bundle)
        print("Wrote scope bundle.")
    elif args.command == "restore-bundle":
        restore_bundle(args.bundle, args.target)
        print("Restored bare Git repository.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        raise SystemExit("Stopped.") from None
    except FileExistsError as error:
        raise SystemExit(f"Target already exists: {error.filename or error}") from None
