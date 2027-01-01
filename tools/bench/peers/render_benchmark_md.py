"""Render `docs/project/COMMERCIAL_BENCHMARKS.md` directly from live peer benchmark JSON."""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.docs_site import benchmarks_page

LIVE_JSON = ROOT / "artifacts" / "benchmarks" / "peer_suite_live.json"
OUT_MD = ROOT / "docs" / "project" / "COMMERCIAL_BENCHMARKS.md"


def _strip_html(txt: str) -> str:
    return (
        txt.replace("<code>", "`")
        .replace("</code>", "`")
        .replace("&#183;", "·")
        .replace("|", "/")
        .replace("__PV__", "PV")
        .replace("__BLD__", "BLD")
    )


def main() -> int:
    if not LIVE_JSON.is_file():
        print(f"missing {LIVE_JSON}", file=sys.stderr)
        return 1
    data = json.loads(LIVE_JSON.read_text(encoding="utf-8"))
    bench_rows, interop_rows = benchmarks_page.build_rows(data)
    docker = data.get("docker") or {}
    d_line = f"online ({docker.get('version')})" if docker.get("alive") else "offline"

    lines = [
        "# Commercial Head-to-Head Peer Benchmarks",
        "",
        "Generated directly from `artifacts/benchmarks/peer_suite_live.json` via",
        "`tools/bench/peers/render_benchmark_md.py`.",
        "",
        f"- Generated (UTC): `{data.get('generated_at')}`",
        f"- Platform: `{data.get('platform')}` ({data.get('machine')})",
        f"- Docker peer daemon: {d_line}",
        "- Measurement method: isolated child process `ru_maxrss` on host and `/proc/<pid>/status` `VmHWM` inside Linux Docker containers.",
        "",
        "## Verticals V1 to V7",
        "",
        "| Input | Tool Used | Output |",
        "| --- | --- | --- |",
    ]
    for inp, tool, out in bench_rows:
        lines.append(f"| {_strip_html(inp)} | {_strip_html(tool)} | {_strip_html(out)} |")
    lines.extend([
        "",
        "## Vertical V8: Interop and Toolchain Round-Trips",
        "",
        "| Input | Tool Used | Output |",
        "| --- | --- | --- |",
    ])
    for inp, tool, out in interop_rows:
        lines.append(f"| {_strip_html(inp)} | {_strip_html(tool)} | {_strip_html(out)} |")
    lines.extend([
        "",
        "Reproduce with:",
        "",
        "```bash",
        "/opt/anaconda3/envs/physics-engine/bin/python tools/bench/peers/run_peer_benchmarks.py",
        "python3 tools/bench/peers/render_benchmark_md.py",
        "python3 tools/build_docs.py",
        "```",
        "",
    ])
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
