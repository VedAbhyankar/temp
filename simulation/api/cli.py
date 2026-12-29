"""Packageable CLI entry point (`world`) for the verified physics compiler and SDK.

Exposes declarative `.scene` checking, execution, C99 interval emission, symbolic principles,
theory-tree inference, assumption lookup, dataset inspection, world listing, and the MCP server
using the standard library and `simulation.api.sdk` alone.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from simulation.api import sdk


def _read_source(target: str) -> tuple[str, str, Path | None]:
    if target == "-":
        return sys.stdin.read(), "<stdin>.scene", None
    p = Path(target)
    if not p.exists():
        raise FileNotFoundError(f"no such file: {target}")
    return p.read_text(encoding="utf-8"), str(p), p.parent


def _print_json(payload) -> None:
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="world",
        description="First-principles verified physics compiler, solver, and epistemic CLI.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check", help="Lex, parse, link, check, and lower a .scene file.")
    p_check.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_check.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_run = sub.add_parser("run", help="Compile and run a .scene file to its stop.")
    p_run.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_run.add_argument("--backend", choices=("reference", "emitted-c", "emitted-py"), default="reference")
    p_run.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_emit = sub.add_parser("emit", help="Emit straight-line interval code (C99, Python, or WebAssembly).")
    p_emit.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_emit.add_argument("--target", choices=("c", "python", "wasm"), default="c")
    p_emit.add_argument("--json", action="store_true", help="Emit JSON metadata and source.")

    p_princ = sub.add_parser("principles", help="Derive Euler-Lagrange/Noether principles and assumptions.")
    p_princ.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_princ.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_th = sub.add_parser("theory", help="Infer theory-tree placement, omitted corrections, or handover map.")
    p_th.add_argument("file", help="Path to a .scene file or '-' for stdin.")
    p_th.add_argument("--precision", type=float, default=None, help="Precision threshold in metres.")
    p_th.add_argument("--verify", action="store_true", help="Run candidate theories and compare.")
    p_th.add_argument("--map", action="store_true", help="Print adaptive handover validity map.")
    p_th.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_assump = sub.add_parser("assumptions", help="Inspect registered A<tier>.<n> assumptions.")
    p_assump.add_argument("--id", dest="aid", default=None, help="Exact assumption ID (e.g. A0.7).")
    p_assump.add_argument("--tier", default=None, help="Filter by tier label (e.g. 0, 10, 11a).")
    p_assump.add_argument("--query", default=None, help="Case-insensitive substring search.")
    p_assump.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_ds = sub.add_parser("datasets", help="Inspect primary-source empirical datasets.")
    p_ds.add_argument("--key", default=None, help="Inspect one dataset by key.")
    p_ds.add_argument("--query", default=None, help="Case-insensitive substring search.")
    p_ds.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_tree = sub.add_parser("tree", help="Print the two-axis theory tree and open physics gaps.")
    p_tree.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_worlds = sub.add_parser("worlds", help="List .scene programs in worlds/.")
    p_worlds.add_argument("--category", default=None, help="Filter by subdirectory (e.g. action, fields, tier0).")
    p_worlds.add_argument("--json", action="store_true", help="Emit JSON output.")

    sub.add_parser("mcp", help="Run the stdio JSON-RPC Model Context Protocol server.")

    p_serve = sub.add_parser("serve", help="Run the local HTTP workbench and PES1 trajectory server.")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind address (default 127.0.0.1).")
    p_serve.add_argument("--port", type=int, default=8765, help="TCP port (default 8765).")

    args = parser.parse_args(argv)

    if args.cmd == "mcp":
        from simulation.api.mcp_server import main as mcp_main

        return mcp_main([])

    if args.cmd == "serve":
        from simulation.api.server import serve as serve_workbench

        return serve_workbench(host=args.host, port=args.port)

    if args.cmd == "tree":
        payload = sdk.theory_tree()
        if args.json:
            _print_json(payload)
        else:
            for key, node in payload["nodes"].items():
                parent = node["parent"] or "ROOT"
                print(f"{key:22s} <- {parent:18s} | {node['name']}")
        return 0

    if args.cmd == "assumptions":
        try:
            if args.aid:
                row = sdk.get_assumption(args.aid)
                _print_json(row) if args.json else print(f"{row['id']} [{row['kind']}]: {row['title']}\n{row['statement']}")
            else:
                rows = sdk.list_assumptions(tier=args.tier, query=args.query)
                if args.json:
                    _print_json(rows)
                else:
                    for row in rows:
                        print(f"{row['id']:10s} [{row['kind']:12s}] {row['title']}")
            return 0
        except KeyError as err:
            print(str(err), file=sys.stderr)
            return 1

    if args.cmd == "datasets":
        try:
            if args.key:
                ds = sdk.get_dataset(args.key)
                if args.json:
                    _print_json(ds)
                else:
                    print(f"{ds['key']}: {ds['title']} ({ds['source']['citation']})")
                    for label, rec in ds["measurements"].items():
                        print(f"  - {label}: {rec['kind']}")
            else:
                rows = sdk.list_datasets(query=args.query)
                if args.json:
                    _print_json(rows)
                else:
                    for row in rows:
                        print(f"{row['key']:28s} ({row['record_count']:2d} records)  {row['title']}")
            return 0
        except KeyError as err:
            print(str(err), file=sys.stderr)
            return 1

    if args.cmd == "worlds":
        rows = sdk.list_worlds(category=args.category)
        if args.json:
            _print_json(rows)
        else:
            for row in rows:
                print(f"{row['path']:48s}  {row['header']}")
        return 0

    try:
        source, filename, folder = _read_source(args.file)
    except FileNotFoundError as err:
        print(str(err), file=sys.stderr)
        return 2

    if args.cmd == "check":
        res = sdk.compile_scene(source, file=filename, folder=folder)
        if args.json:
            print(res.to_json())
        elif res.ok:
            emit_tag = f"emittable ({res.emit_method})" if res.emittable else f"waiting ({res.emit_reason})"
            print(f"{res.file}: ok | tier {res.tier_stated or res.tier_needed} | axes {res.axes} | {emit_tag}")
        else:
            print(res.report, file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "emit":
        res = sdk.emit_scene(source, file=filename, folder=folder, target=args.target)
        if args.json:
            print(res.to_json())
        elif res.ok:
            print(res.source_code)
        else:
            print(f"emit failed: {res.reason}", file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "run":
        res = sdk.run_scene(source, file=filename, folder=folder, backend=args.backend)
        if args.json:
            print(res.to_json())
        elif res.ok:
            print(f"{res.file} [{res.backend}]: {res.stop} ({res.steps} steps)")
            for label, events in res.watches.items():
                print(f"  watch {label}: {len(events)} event(s)")
            for ans in res.answers:
                print(f"  ask {ans.get('name') or ''}: {ans.get('value')} [{ans.get('label', '')}]")
        else:
            print(res.report, file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "principles":
        res = sdk.inspect_principles(source, file=filename, folder=folder)
        if args.json:
            print(res.to_json())
        elif res.ok:
            print(res.text)
        else:
            print(res.reason, file=sys.stderr)
        return 0 if res.ok else 1

    if args.cmd == "theory":
        res = sdk.infer_theory(
            source,
            file=filename,
            folder=folder,
            precision=args.precision,
            verify=args.verify,
            adaptive_map=args.map,
        )
        if args.json:
            print(res.to_json())
        elif res.ok:
            print(res.text)
        else:
            print(res.text, file=sys.stderr)
        return 0 if res.ok else 1

    return 2


if __name__ == "__main__":
    sys.exit(main())
