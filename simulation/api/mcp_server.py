"""Zero-dependency Model Context Protocol (MCP) stdio server for the verified physics engine.

Exposes `.scene` compilation, interval-verified execution, symbolic Euler-Lagrange/Noether
principles analysis, two-axis theory-tree regime inference, straight-line Python interval emission, registered
assumption queries, and primary-source empirical dataset lookup over standard JSON-RPC 2.0 stdio.

Synchronous single-threaded execution keeps full compliance with `A0.49` and zero external packages.
Supports both newline-delimited JSON-RPC and `Content-Length` framed stdio transport.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from simulation.api import (
    assumptions_explorer as explorer_mod,
    engineering as eng_mod,
    exec_bundle as bundle_mod,
    fitting as fitting_mod,
    sdk,
    sweep as sweep_mod,
    verifier as verifier_mod,
)

SERVER_NAME = "physics-engine"
SERVER_VERSION = "0.2.0"
PROTOCOL_VERSION = "2024-11-05"

GRAMMAR_PATH = Path(__file__).resolve().parents[1] / "language" / "tables" / "grammar.ebnf"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "physics_check",
        "description": (
            "Compile and validate a .scene physics program (lex, parse, link, unit/dimension check, "
            "assumption check, and Action IR lowering). Reports exact line/column diagnostics and Python "
            "interval emit readiness."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "file": {"type": "string", "description": "Optional virtual or disk path for diagnostics."},
            },
            "required": ["source"],
        },
    },
    {
        "name": "physics_run",
        "description": (
            "Compile and numerically evolve a .scene physics program to its stop. Returns proven "
            "outward-rounded binary64 interval watches, labelled ('proven'/'estimated') answers, "
            "experimental evidence verdicts (3-sigma/5-sigma), and Lohner/Lyapunov diagnostics."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "file": {"type": "string", "description": "Optional path for diagnostics."},
                "backend": {
                    "type": "string",
                    "enum": ["reference", "emitted-py"],
                    "default": "reference",
                    "description": "Execution engine: reference Scene or pure-Python outward-rounded intervals.",
                },
            },
            "required": ["source"],
        },
    },
    {
        "name": "physics_principles",
        "description": (
            "Derive symbolic Euler-Lagrange/Hamilton equations, Noether symmetries and conserved-quantity "
            "drifts, Galilean invariance, well-posedness, non-variational dissipation/entropy balance, "
            "and active registered assumptions for a .scene world."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "file": {"type": "string", "description": "Optional path for diagnostics."},
            },
            "required": ["source"],
        },
    },
    {
        "name": "physics_theory",
        "description": (
            "Evaluate a .scene world on the two-axis theory tree (Core Theory down through relativistic, "
            "post-Newtonian, Newtonian, rigid, continuum, and lumped limits), reporting small parameters, "
            "leading omitted corrections, and optional adaptive handover maps."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "file": {"type": "string", "description": "Optional path for diagnostics."},
                "precision": {"type": "number", "description": "Optional target position precision in metres."},
                "verify": {"type": "boolean", "default": False, "description": "Run candidate theories and measure error."},
                "adaptive_map": {"type": "boolean", "default": False, "description": "Return adaptive handover map."},
            },
            "required": ["source"],
        },
    },
    {
        "name": "physics_certify",
        "description": "Generate an auditable V&V certificate (SHA-256 hash, convergence order, assumptions, phase check).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "file": {"type": "string"},
            },
            "required": ["source"],
        },
    },
    {
        "name": "physics_uq",
        "description": "Run Latin Hypercube uncertainty quantification and first-order sensitivity indices on named `let` parameters.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string"},
                "uncertain_params": {
                    "type": "object",
                    "description": "Map of param name to [mean, sigma] pair.",
                },
                "samples": {"type": "integer", "default": 24},
                "file": {"type": "string"},
            },
            "required": ["source", "uncertain_params"],
        },
    },
    {
        "name": "physics_emit",
        "description": (
            "Compile a .scene physics program into straight-line outward-rounded binary64 Python interval "
            "source code."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "target": {"type": "string", "enum": ["python"], "default": "python"},
                "file": {"type": "string", "description": "Optional path for diagnostics."},
            },
            "required": ["source"],
        },
    },
    {
        "name": "physics_assumptions",
        "description": (
            "Query registered physical assumptions, idealizations, and bendable laws (A<tier>.<n>) "
            "by exact ID, tier, or keyword."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "Exact assumption ID such as 'A0.7' or 'A10.9'."},
                "tier": {"type": "string", "description": "Optional tier filter such as '0', '10', '11a'."},
                "query": {"type": "string", "description": "Case-insensitive substring search."},
            },
        },
    },
    {
        "name": "physics_datasets",
        "description": (
            "List or inspect primary-source empirical physics datasets with cited standard uncertainties."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "Exact dataset key to retrieve full records."},
                "query": {"type": "string", "description": "Optional case-insensitive filter when listing."},
            },
        },
    },
    {
        "name": "physics_theory_tree",
        "description": (
            "Return the full two-axis theory tree (fundamental limits and coarse-graining axis), "
            "ideal-part edges, and documented open physics gaps."
        ),
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "physics_sweep",
        "description": (
            "Run a parameter or step-size sweep over a .scene program, reporting answers, proven "
            "interval radii, and empirical Richardson convergence order across values."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "parameter": {
                    "type": "string",
                    "description": "Parameter to vary ('step', a 'let <name>' binding, or '{name}' placeholder).",
                },
                "values": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Ordered sequence of replacement values (e.g. ['0.04 s', '0.02 s', '0.01 s']).",
                },
                "backend": {
                    "type": "string",
                    "enum": ["reference", "emitted-py"],
                    "default": "reference",
                },
                "file": {"type": "string", "description": "Optional path for diagnostics."},
            },
            "required": ["source", "parameter", "values"],
        },
    },
    {
        "name": "physics_verify_candidate",
        "description": (
            "Grade a candidate .scene program on [0.0, 1.0] across lex/parse, dimensional/unit/tier "
            "checks, numerical execution, and physical checks (evidence, principles, conservation), "
            "returning structured repair_feedback for RLVR reward calculation or multi-turn self-repair."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Candidate .scene program text."},
                "file": {"type": "string", "description": "Optional virtual path for diagnostics."},
                "backend": {
                    "type": "string",
                    "enum": ["reference", "emitted-py"],
                    "default": "reference",
                },
                "expected_keywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Required constructs or symbols that must appear in the program.",
                },
                "expected_assumptions": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Required registered assumption IDs (e.g. ['A10.1']).",
                },
                "expected_dataset": {
                    "type": "string",
                    "description": "Optional primary-source dataset key that evidence must cite.",
                },
                "require_run": {"type": "boolean", "default": True},
                "require_principles": {"type": "boolean", "default": False},
                "require_conservation": {"type": "boolean", "default": False},
                "require_emittable": {"type": "boolean", "default": False},
            },
            "required": ["source"],
        },
    },
    {
        "name": "physics_assumption_space",
        "description": (
            "Return the complete 500-assumption dependency graph, including all 42 registered "
            "bends, mid-run bendability flags, liftable flags, and inter-assumption edges."
        ),
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "physics_compare_universe",
        "description": (
            "Run a .scene world in Our Universe beside a Bent/Lifted Universe (with initial bends, "
            "mid-run scheduled bends, and/or creative-mode lifts), returning trajectories, answer "
            "deltas, withheld conservation laws, mid-run transition log, and ledger entries."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "file": {"type": "string", "description": "Optional path for diagnostics."},
                "bends": {
                    "type": "object",
                    "description": "Map of assumption ID -> bent value (e.g. {'A5.3': 'inverse cube'}).",
                },
                "scheduled_bends": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "time_s": {"type": "number"},
                            "assumption_id": {"type": "string"},
                            "value": {},
                        },
                        "required": ["time_s", "assumption_id", "value"],
                    },
                    "description": "Mid-simulation assumption bends triggered at time_s.",
                },
                "lifts": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of assumption IDs to lift in creative mode.",
                },
            },
            "required": ["source"],
        },
    },
    {
        "name": "physics_fit_scene",
        "description": (
            "Fit named `let` parameters in a .scene program against target observations with standard "
            "uncertainties via bounded Nelder-Mead chi-squared minimization and Fisher-matrix covariance."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "parameters": {
                    "type": "object",
                    "description": "Map of let-name -> start float or {start, low, high}.",
                },
                "targets": {
                    "type": "object",
                    "description": "Map of ask-name -> target float or {value, sigma}.",
                },
                "backend": {
                    "type": "string",
                    "enum": ["reference", "emitted-py"],
                    "default": "reference",
                },
                "max_evals": {"type": "integer", "default": 60},
            },
            "required": ["source", "parameters", "targets"],
        },
    },
    {
        "name": "physics_exec_bundle",
        "description": (
            "Compile, solve, and export a complete verified bundle (solution.json, trajectory.csv, "
            "mandatory phase.svg, player.html, optional microphone.wav and film.mp4) for a .scene program."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Full .scene program text."},
                "out_dir": {"type": "string", "description": "Target output directory path."},
                "video": {"type": "boolean", "default": False, "description": "Render MP4 video if Qt/ffmpeg available."},
                "audio": {"type": "boolean", "default": False, "description": "Mux physics-driven audio track."},
            },
            "required": ["source", "out_dir"],
        },
    },
]

RESOURCES: list[dict[str, Any]] = [
    {
        "uri": "physics://theory-tree",
        "name": "Theory Tree and Coarse-Graining Grid",
        "description": "Structured JSON graph of physical theories, small parameters, and open gaps.",
        "mimeType": "application/json",
    },
    {
        "uri": "physics://language-grammar",
        "name": "Scene Language EBNF Grammar",
        "description": "Authoritative EBNF grammar for .scene world programs.",
        "mimeType": "text/plain",
    },
]


class MCPServer:
    """Synchronous JSON-RPC 2.0 dispatcher implementing MCP tools and resources."""

    def handle_message(self, message: dict[str, Any]) -> dict[str, Any] | None:
        method = message.get("method")
        msg_id = message.get("id")
        params = message.get("params") or {}

        # JSON-RPC notifications carry no id and expect no reply.
        if msg_id is None and isinstance(method, str) and method.startswith("notifications/"):
            return None

        try:
            if method == "initialize":
                result = {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}, "resources": {}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": TOOLS}
            elif method == "tools/call":
                result = self._call_tool(params.get("name", ""), params.get("arguments") or {})
            elif method == "resources/list":
                result = {"resources": RESOURCES}
            elif method == "resources/read":
                result = self._read_resource(params.get("uri", ""))
            else:
                return self._error(msg_id, -32601, f"method not found: {method!r}")
            return {"jsonrpc": "2.0", "id": msg_id, "result": result}
        except KeyError as err:
            return self._error(msg_id, -32602, str(err))
        except ValueError as err:
            return self._error(msg_id, -32602, str(err))
        except Exception as err:  # noqa: BLE001
            return self._error(msg_id, -32603, f"{type(err).__name__}: {err}")

    @staticmethod
    def _error(msg_id: Any, code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}

    @staticmethod
    def _tool_payload(data: Any, *, is_error: bool = False) -> dict[str, Any]:
        text = json.dumps(data, indent=2, ensure_ascii=False)
        return {"content": [{"type": "text", "text": text}], "isError": is_error}

    @staticmethod
    def _validate_backend(backend: str) -> str:
        import os

        b = str(backend or "reference")
        allowed = {"reference", "emitted-py"}
        if os.environ.get("PHYSICS_MCP_ALLOW_NATIVE", "").strip() in ("1", "true", "yes"):
            allowed.update({"c99", "c99-omp"})
        if b not in allowed:
            raise ValueError(
                f"backend {b!r} is not permitted via MCP (allowed: {sorted(allowed)})"
            )
        return b

    @staticmethod
    def _safe_bundle_dir(raw_dir: str) -> Path:
        import os

        env_root = os.environ.get("PHYSICS_MCP_BUNDLE_ROOT", "").strip()
        root = Path(env_root).resolve() if env_root else (Path.cwd() / "artifacts" / "mcp_bundles").resolve()
        root.mkdir(parents=True, exist_ok=True)
        cand = Path(str(raw_dir))
        target = cand.resolve() if cand.is_absolute() else (root / cand).resolve()
        try:
            target.relative_to(root)
        except ValueError as err:
            raise ValueError(
                f"out_dir {raw_dir!r} escapes allowed MCP bundle root {root}"
            ) from err
        return target

    def _call_tool(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "physics_check":
            res = sdk.compile_scene(args["source"], file=args.get("file", "<inline>.scene"))
            return self._tool_payload(res.to_dict(), is_error=not res.ok)
        if name == "physics_run":
            backend = self._validate_backend(args.get("backend", "reference"))
            res = sdk.run_scene(
                args["source"],
                file=args.get("file", "<inline>.scene"),
                backend=backend,
            )
            return self._tool_payload(res.to_dict(), is_error=not res.ok)
        if name == "physics_principles":
            res = sdk.inspect_principles(args["source"], file=args.get("file", "<inline>.scene"))
            return self._tool_payload(res.to_dict(), is_error=not res.ok)
        if name == "physics_theory":
            res = sdk.infer_theory(
                args["source"],
                file=args.get("file", "<inline>.scene"),
                precision=args.get("precision"),
                verify=bool(args.get("verify", False)),
                adaptive_map=bool(args.get("adaptive_map", False)),
            )
            return self._tool_payload(res.to_dict(), is_error=not res.ok)
        if name == "physics_certify":
            cert = eng_mod.certify_scene(args["source"], file=args.get("file", "<inline>.scene"))
            return self._tool_payload(cert, is_error=cert["verdict"] != "CERTIFIED")
        if name == "physics_uq":
            u_map = {str(k): (float(v[0]), float(v[1])) for k, v in (args.get("uncertain_params") or {}).items()}
            res = eng_mod.uq_scene(
                args["source"],
                uncertain_params=u_map,
                samples=int(args.get("samples", 24)),
                file=args.get("file", "<uq>.scene"),
            )
            return self._tool_payload(res, is_error=not res.get("ok"))
        if name == "physics_emit":
            res = sdk.emit_scene(
                args["source"],
                file=args.get("file", "<inline>.scene"),
                target=args.get("target", "python"),
            )
            return self._tool_payload(res.to_dict(), is_error=not res.ok)
        if name == "physics_assumptions":
            if args.get("id"):
                return self._tool_payload(sdk.get_assumption(args["id"]))
            rows = sdk.list_assumptions(tier=args.get("tier"), query=args.get("query"))
            return self._tool_payload({"count": len(rows), "assumptions": rows})
        if name == "physics_datasets":
            if args.get("key"):
                return self._tool_payload(sdk.get_dataset(args["key"]))
            rows = sdk.list_datasets(query=args.get("query"))
            return self._tool_payload({"count": len(rows), "datasets": rows})
        if name == "physics_theory_tree":
            return self._tool_payload(sdk.theory_tree())
        if name == "physics_sweep":
            backend = self._validate_backend(args.get("backend", "reference"))
            rep = sweep_mod.sweep_scene(
                args["source"],
                args["parameter"],
                args["values"],
                backend=backend,
                file=args.get("file", "<sweep>.scene"),
            )
            return self._tool_payload(rep.to_dict(), is_error=not rep.ok)
        if name == "physics_verify_candidate":
            backend = self._validate_backend(args.get("backend", "reference"))
            score = verifier_mod.score_scene_candidate(
                args["source"],
                file=args.get("file", "<candidate>.scene"),
                backend=backend,
                expected_keywords=args.get("expected_keywords") or (),
                expected_assumptions=args.get("expected_assumptions") or (),
                expected_dataset=args.get("expected_dataset"),
                require_run=bool(args.get("require_run", True)),
                require_principles=bool(args.get("require_principles", False)),
                require_conservation=bool(args.get("require_conservation", False)),
                require_emittable=bool(args.get("require_emittable", False)),
                timeout_s=float(args.get("timeout_s", 30.0)),
            )
            return self._tool_payload(score.to_dict(), is_error=False)
        if name == "physics_assumption_space":
            return self._tool_payload(explorer_mod.assumption_space_graph())
        if name == "physics_compare_universe":
            sched = [
                (float(item["time_s"]), str(item["assumption_id"]), item["value"])
                for item in (args.get("scheduled_bends") or ())
            ]
            res = explorer_mod.compare_universes(
                args["source"],
                file=args.get("file", "<compare>.scene"),
                bends=args.get("bends"),
                scheduled_bends=sched,
                lifts=args.get("lifts") or (),
            )
            return self._tool_payload(res, is_error=not res.get("ok"))
        if name == "physics_fit_scene":
            backend = self._validate_backend(args.get("backend", "reference"))
            res = fitting_mod.fit_scene(
                args["source"],
                args["parameters"],
                args["targets"],
                backend=backend,
                max_evals=max(1, min(500, int(args.get("max_evals", 60)))),
            )
            return self._tool_payload(res.to_dict(), is_error=not res.ok)
        if name == "physics_exec_bundle":
            out_dir = self._safe_bundle_dir(args["out_dir"])
            res = bundle_mod.solve_and_bundle(
                args["source"],
                str(out_dir),
                video=bool(args.get("video", False)),
                audio=bool(args.get("audio", False)),
            )
            return self._tool_payload(res, is_error=not res.get("ok"))
        raise ValueError(f"unknown tool: {name!r}")

    def _read_resource(self, uri: str) -> dict[str, Any]:
        if uri == "physics://theory-tree":
            return {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "application/json",
                        "text": json.dumps(sdk.theory_tree(), indent=2, ensure_ascii=False),
                    }
                ]
            }
        if uri == "physics://language-grammar":
            grammar = GRAMMAR_PATH.read_text(encoding="utf-8") if GRAMMAR_PATH.exists() else ""
            return {"contents": [{"uri": uri, "mimeType": "text/plain", "text": grammar}]}
        raise KeyError(f"unknown resource URI: {uri!r}")


MAX_STDIO_MESSAGE_BYTES = 10_485_760


def _read_stdio_message(stream) -> tuple[dict[str, Any] | None, str]:
    """Read one JSON-RPC message in either Content-Length framed mode or NDJSON line mode."""
    while True:
        raw = stream.readline()
        if not raw:
            return None, "ndjson"
        stripped = raw.strip()
        if not stripped:
            continue
        if stripped.lower().startswith(b"content-length:"):
            length = int(stripped.split(b":", 1)[1].strip())
            if length < 0 or length > MAX_STDIO_MESSAGE_BYTES:
                raise ValueError(f"Content-Length {length} exceeds {MAX_STDIO_MESSAGE_BYTES}")
            while True:
                hdr = stream.readline()
                if not hdr or hdr in (b"\r\n", b"\n"):
                    break
            body = stream.read(length)
            return json.loads(body.decode("utf-8")), "framed"
        return json.loads(stripped.decode("utf-8")), "ndjson"


def _write_stdio_message(stream, payload: dict[str, Any], mode: str) -> None:
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if mode == "framed":
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        stream.write(header + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def main(argv: list[str] | None = None) -> int:
    """Run the stdio JSON-RPC Model Context Protocol server loop until EOF and return 0."""
    _ = argv
    server = MCPServer()
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    while True:
        try:
            message, mode = _read_stdio_message(stdin)
        except json.JSONDecodeError as err:
            _write_stdio_message(stdout, MCPServer._error(None, -32700, f"parse error: {err}"), "ndjson")
            continue
        if message is None:
            return 0
        reply = server.handle_message(message)
        if reply is not None:
            _write_stdio_message(stdout, reply, mode)


if __name__ == "__main__":
    sys.exit(main())
