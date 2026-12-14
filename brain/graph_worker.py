"""Run under Python -I with a disposable cwd, home and Graphify cache."""

import json
import re
import sys
from contextlib import redirect_stdout
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


def extract_paths(names):
    try:
        if any(
            version(package) != pin
            for package, pin in (
                ("graphifyy", "0.9.130"),
                ("tree-sitter", "0.25.2"),
                ("tree-sitter-python", "0.25.0"),
            )
        ):
            raise SystemExit(3)
        from graphify.extract import extract
    except (ImportError, PackageNotFoundError):
        raise SystemExit(3) from None
    root = Path.cwd()
    graph = extract([root / n for n in names], root=root, cache_root=root, parallel=False)
    if graph.get("failed_sources") or graph.get("skipped_sources"):
        raise SystemExit(2)
    nodes = {n["id"]: n for n in graph["nodes"]}
    paths = {}
    for edge in graph["edges"]:
        if edge["relation"] != "calls" or edge.get("confidence") != "EXTRACTED":
            continue
        caller = nodes.get(edge["source"], {}).get("source_file")
        callee = nodes.get(edge["target"], {})
        target = callee.get("source_file")
        if (
            caller not in names
            or target not in names
            or caller == target
            or edge.get("source_file") != caller
        ):
            continue
        a, b = edge.get("source_location", ""), callee.get("source_location", "")
        if all(re.fullmatch(r"L[0-9]+", loc) for loc in (a, b)):
            paths.setdefault((caller, target), f"{caller}:{a} calls {target}:{b}")
    return {
        "nodes": len(nodes),
        "edges": len(graph["edges"]),
        "paths": sorted(paths.values()),
        "graph_bytes": len(json.dumps(graph, ensure_ascii=False).encode()),
    }


if __name__ == "__main__":
    with redirect_stdout(sys.stderr):
        result = extract_paths(sys.argv[1:])
    print(json.dumps(result))
