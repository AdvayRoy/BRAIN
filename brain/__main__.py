"""Run the prototype locally or call it from a terminal."""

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
    parser = argparse.ArgumentParser(prog="python -m brain")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("recall", "retrieve from this checkout"),
        ("observe", "build the offline graph"),
    ):
        query = commands.add_parser(name, help=help_text)
        query.add_argument("task")
        query.add_argument("--project")
        query.add_argument("--use-case")
        query.add_argument("--limit", type=int, default=5)
        if name == "recall":
            query.add_argument("--trace", action="store_true")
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
    if args.command in {"recall", "observe", "check", "add"}:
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
    except FileExistsError as error:
        raise SystemExit(f"Target already exists: {error.filename or error}") from None
