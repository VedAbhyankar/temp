"""Generate a single repository-wide directed file dependency graph (SVG and interactive HTML).

Edge convention: a directed edge A -> B (tail at A, head at B) exists when file B imports from
file A (provider A to consumer B). Every `.py` and `.c` source file in `mathematics/`, `physics/`,
`simulation/`, `viz/`, `figures/`, and `tools/` is a node grouped inside a circled module cluster.

Usage:
    python3 tools/dep_graph.py
    python3 tools/dep_graph.py --check
"""

from __future__ import annotations

import ast
import collections
import html
import json
import math
import pathlib
import re
import sys

sys.setrecursionlimit(25000)

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKGS = ("mathematics", "physics", "simulation", "viz", "figures", "tools")
OUT_SVG = ROOT / "docs" / "project" / "dependency_graph.svg"
OUT_HTML = ROOT / "docs" / "project" / "dependency_graph.html"

# Layer column ordering (left-to-right data/dependency flow A -> B)
LAYER_COL = {
    "mathematics": 0,
    "physics": 1,
    "simulation": 2,
    "viz": 3,
    "figures": 3,
    "tools": 3,
}

LAYER_STYLE = {
    "mathematics": {"fill": "#f4f7fb", "stroke": "#2b5b84", "node": "#1d4e89", "label": "mathematics/"},
    "physics": {"fill": "#f4faf5", "stroke": "#2d6a4f", "node": "#1b4332", "label": "physics/"},
    "simulation": {"fill": "#fdf8f0", "stroke": "#9c5700", "node": "#8c4a00", "label": "simulation/"},
    "viz": {"fill": "#f8f4fb", "stroke": "#6a3d9a", "node": "#5a189a", "label": "viz/"},
    "figures": {"fill": "#f2f9f9", "stroke": "#0f766e", "node": "#115e59", "label": "figures/"},
    "tools": {"fill": "#f7f7f7", "stroke": "#525252", "node": "#404040", "label": "tools/"},
}

SUBGROUP_ORDER = {
    "simulation/solvers": 0,
    "simulation/numrel": 1,
    "simulation/api": 2,
    "simulation/language": 3,
    "simulation/core": 4,
    "simulation/mixins": 5,
    "simulation/tier_assumptions": 6,
    "simulation/datasets": 7,
    "simulation/presets": 8,
}


def cluster_of(rel: str) -> str:
    """Assign each source file to its circled module subgraph."""
    parts = rel.split("/")
    pkg = parts[0]
    if pkg == "mathematics":
        stem = pathlib.Path(rel).stem
        if stem in ("enforcement", "quantity", "vector", "numbers", "metric", "angles", "handedness", "__init__"):
            return "mathematics/kernel"
        if "units" in stem or stem in ("decimals", "intervals", "ranges"):
            return "mathematics/units"
        return "mathematics/calculus_and_solvers"
    if pkg == "physics":
        return f"physics/{parts[1]}" if len(parts) > 2 else "physics/core"
    if pkg == "simulation":
        if len(parts) > 2:
            return f"simulation/{parts[1]}"
        return "simulation/core"
    if pkg == "viz":
        return f"viz/{parts[1]}" if len(parts) > 2 else "viz/sandbox"
    if pkg == "figures":
        return "figures/svg"
    if pkg == "tools":
        return f"tools/{parts[1]}" if len(parts) > 2 else "tools/cli_and_builders"
    return pkg


def scan_repo() -> dict:
    """Extract all `.py` and `.c` nodes, directed edges `A -> B` (`B` imports `A`), and SCCs."""
    mod_to_path: dict[str, str] = {}
    nodes: dict[str, dict] = {}

    for pkg in PKGS:
        base = ROOT / pkg
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.suffix not in (".py", ".c"):
                continue
            rel = p.relative_to(ROOT).as_posix()
            text = p.read_text(encoding="utf-8", errors="replace")
            loc = len(text.splitlines())
            tier_m = re.search(r"^TIER\s*=\s*(.+)$", text, re.M)
            nodes[rel] = {
                "id": rel,
                "name": p.name,
                "pkg": pkg,
                "cluster": cluster_of(rel),
                "loc": loc,
                "tier": tier_m.group(1).strip() if tier_m else "",
                "in_deg": 0,
                "out_deg": 0,
            }
            if p.suffix == ".py":
                mod = rel[:-3].replace("/", ".")
                if mod.endswith(".__init__"):
                    mod = mod[:-9]
                mod_to_path[mod] = rel

    def resolve(modname: str | None, cur_rel: str, level: int) -> str | None:
        if level > 0:
            cur_mod = cur_rel[:-3].replace("/", ".")
            if cur_mod.endswith(".__init__"):
                parts = cur_mod[:-9].split(".")
            else:
                parts = cur_mod.split(".")[:-1]
            prefix = parts[: max(0, len(parts) - (level - 1))]
            target = ".".join(prefix + ([modname] if modname else []))
        else:
            target = modname or ""
        while target:
            if target in mod_to_path:
                return mod_to_path[target]
            if "." not in target:
                break
            target = target.rsplit(".", 1)[0]
        return None

    # Directed edge (A, B): tail at A, head at B iff B imports from A.
    edge_set: set[tuple[str, str]] = set()
    for rel, info in nodes.items():
        if not rel.endswith(".py"):
            continue
        src_text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(src_text)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            cands: list[tuple[str | None, int]] = []
            if isinstance(node, ast.Import):
                for alias in node.names:
                    cands.append((alias.name, 0))
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    cands.append((node.module, node.level))
                    for alias in node.names:
                        cands.append((f"{node.module}.{alias.name}", node.level))
                else:
                    for alias in node.names:
                        cands.append((alias.name, node.level))
            for cand, lvl in cands:
                provider = resolve(cand, rel, lvl)
                if provider and provider != rel:
                    edge_set.add((provider, rel))  # tail=provider (A), head=consumer (B)
        # Also detect C kernel loads in numrel (`bssn_core.c`, etc.)
        if rel.startswith("simulation/numrel/"):
            for cname in ("bssn_core.c", "diagnostics.c", "hydro.c", "particles.c", "punctures.c"):
                crel = f"simulation/numrel/{cname}"
                if cname in src_text and crel in nodes:
                    edge_set.add((crel, rel))

    adj: dict[str, list[str]] = collections.defaultdict(list)
    for a, b in sorted(edge_set):
        adj[a].append(b)
        nodes[a]["out_deg"] += 1  # number of consumers depending on A
        nodes[b]["in_deg"] += 1  # number of providers B imports from

    # Tarjan SCCs on A -> B
    idx_counter = [0]
    stack: list[str] = []
    index: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    on_stack: set[str] = set()
    sccs: list[list[str]] = []

    def strongconnect(v: str) -> None:
        index[v] = lowlink[v] = idx_counter[0]
        idx_counter[0] += 1
        stack.append(v)
        on_stack.add(v)
        for w in adj.get(v, ()):
            if w not in index:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], index[w])
        if lowlink[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                sccs.append(sorted(comp))

    for n in sorted(nodes):
        if n not in index:
            strongconnect(n)

    scc_nodes = {n for comp in sccs for n in comp}
    for n in nodes:
        nodes[n]["in_cycle"] = n in scc_nodes

    return {
        "nodes": nodes,
        "edges": sorted(edge_set),
        "sccs": sccs,
    }


def compute_layout(graph: dict) -> dict:
    """Compute a crisp layered cluster layout placing every file inside its circled module subgraph."""
    nodes = graph["nodes"]
    clusters: dict[str, list[str]] = collections.defaultdict(list)
    for rel, info in nodes.items():
        clusters[info["cluster"]].append(rel)

    # Sort files inside each cluster by consumer count descending (hubs first) then name
    for cname in clusters:
        clusters[cname].sort(key=lambda r: (-nodes[r]["out_deg"], r))

    col_clusters: dict[int, list[str]] = collections.defaultdict(list)
    for cname in clusters:
        pkg = cname.split("/")[0]
        col_clusters[LAYER_COL[pkg]].append(cname)

    def _cluster_sort(c: str):
        pkg = c.split("/")[0]
        pkg_rank = PKGS.index(pkg)
        sub_rank = SUBGROUP_ORDER.get(c, 50)
        return (pkg_rank, sub_rank, -len(clusters[c]), c)

    for col in col_clusters:
        col_clusters[col].sort(key=_cluster_sort)

    col_x = {0: 60, 1: 720, 2: 1620, 3: 2740}
    col_w = {0: 560, 1: 800, 2: 1020, 3: 820}
    cluster_boxes: dict[str, dict] = {}
    node_pos: dict[str, tuple[float, float]] = {}

    pad_x, pad_y, head_h = 18, 16, 26
    max_y = 0.0

    for col in sorted(col_clusters):
        x0 = col_x[col]
        w = col_w[col]
        y = 110.0
        for cname in col_clusters[col]:
            members = clusters[cname]
            n = len(members)
            # Grid packing inside each circled cluster
            cell_w = 132 if n <= 18 else (106 if n <= 55 else 82)
            cell_h = 22 if n <= 18 else (17 if n <= 55 else 13)
            cols_in = max(1, int((w - 2 * pad_x) // cell_w))
            rows_in = math.ceil(n / cols_in)
            box_h = head_h + pad_y + rows_in * cell_h + 12
            pkg = cname.split("/")[0]
            cluster_boxes[cname] = {
                "name": cname,
                "pkg": pkg,
                "x": x0,
                "y": y,
                "w": w,
                "h": box_h,
                "count": n,
                "cell_w": cell_w,
                "cell_h": cell_h,
            }
            for idx, rel in enumerate(members):
                r = idx // cols_in
                c = idx % cols_in
                nx = x0 + pad_x + c * cell_w + cell_w * 0.5
                ny = y + head_h + r * cell_h + cell_h * 0.5
                node_pos[rel] = (round(nx, 1), round(ny, 1))
            y += box_h + 22
        if y > max_y:
            max_y = y

    return {
        "width": 3640,
        "height": int(max_y + 80),
        "clusters": cluster_boxes,
        "pos": node_pos,
    }


def render_svg(graph: dict, layout: dict) -> str:
    """Render the complete repository graph (all files as nodes, directed A -> B edges) to SVG."""
    nodes = graph["nodes"]
    edges = graph["edges"]
    clusters = layout["clusters"]
    pos = layout["pos"]
    W, H = layout["width"], layout["height"]

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        'style="background:#ffffff;font-family:ui-monospace,SFMono-Regular,Menlo,monospace">',
        "<defs>",
        '  <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">',
        '    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#475569" fill-opacity="0.7"/>',
        "  </marker>",
        '  <marker id="arr-cyc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">',
        '    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#b45309" fill-opacity="0.9"/>',
        "  </marker>",
        "</defs>",
        f'<text x="60" y="42" font-size="24" font-weight="600" fill="#111827">Physics Engine — Repository File Dependency Graph (A → B iff B imports A)</text>',
        f'<text x="60" y="70" font-size="13" fill="#4b5563">{len(nodes)} files across {len(clusters)} circled module subgraphs | '
        f'{len(edges)} directed file-to-file import edges | {len(graph["sccs"])} import cycles (0 in mathematics/, physics/, simulation/solvers/)</text>',
    ]

    # Column banners
    col_titles = [
        (60, "LAYER 0: mathematics/"),
        (720, "LAYER 1: physics/ (TIER DAG)"),
        (1620, "LAYER 2: simulation/ (solvers/, numrel/, api/, language/, mixins/, datasets/, presets/)"),
        (2740, "LAYER 3: viz/, figures/, tools/"),
    ]
    for cx, title in col_titles:
        out.append(f'<text x="{cx}" y="98" font-size="14" font-weight="600" fill="#1f2937">{html.escape(title)}</text>')

    # 1. Circled module subgraphs
    out.append('<g id="clusters">')
    for cname, box in clusters.items():
        st = LAYER_STYLE[box["pkg"]]
        is_kernel = cname in (
            "mathematics/kernel",
            "simulation/solvers",
            "simulation/numrel",
            "simulation/api",
            "simulation/language",
            "physics/theories",
            "physics/analytical",
        )
        sw = 2.4 if is_kernel else 1.2
        dash = "" if is_kernel else ' stroke-dasharray="5,3"'
        out.append(
            f'  <rect x="{box["x"]}" y="{box["y"]}" width="{box["w"]}" height="{box["h"]}" '
            f'rx="16" ry="16" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{sw}"{dash}/>'
        )
        tag = " [KERNEL]" if is_kernel else ""
        out.append(
            f'  <text x="{box["x"] + 14}" y="{box["y"] + 19}" font-size="12" font-weight="600" '
            f'fill="{st["stroke"]}">{html.escape(cname)} ({box["count"]}){tag}</text>'
        )
    out.append("</g>")

    # 2. Directed file-to-file edges A -> B (tail at A, head at B)
    # Render cluster-to-cluster aggregated trunk arrows prominently plus thin individual file edges
    cluster_edge_counts: collections.Counter[tuple[str, str]] = collections.Counter()
    for a, b in edges:
        ca, cb = nodes[a]["cluster"], nodes[b]["cluster"]
        if ca != cb:
            cluster_edge_counts[(ca, cb)] += 1

    out.append('<g id="file-edges" fill="none">')
    for a, b in edges:
        x1, y1 = pos[a]
        x2, y2 = pos[b]
        ca, cb = nodes[a]["cluster"], nodes[b]["cluster"]
        same_cluster = ca == cb
        is_cyc = nodes[a]["in_cycle"] and nodes[b]["in_cycle"]
        dx = x2 - x1
        dy = y2 - y1
        if same_cluster:
            cx = (x1 + x2) * 0.5
            cy = (y1 + y2) * 0.5 - min(18.0, 0.25 * math.hypot(dx, dy))
            d_str = f"M{x1},{y1} Q{cx:.1f},{cy:.1f} {x2},{y2}"
            stroke = "#b45309" if is_cyc else "#94a3b8"
            op = "0.28" if is_cyc else "0.14"
            marker = ' marker-end="url(#arr-cyc)"' if is_cyc else ""
        else:
            mx1 = x1 + dx * 0.38
            mx2 = x2 - dx * 0.38
            d_str = f"M{x1},{y1} C{mx1:.1f},{y1} {mx2:.1f},{y2} {x2},{y2}"
            stroke = "#b45309" if is_cyc else "#64748b"
            op = "0.22" if is_cyc else "0.065"
            marker = ""
        out.append(
            f'  <path data-src="{html.escape(a)}" data-dst="{html.escape(b)}" d="{d_str}" '
            f'stroke="{stroke}" stroke-opacity="{op}" stroke-width="0.9"{marker}/>'
        )
    out.append("</g>")

    # 3. Module-level summary arrows (clear arrowheads showing inter-module flow A -> B)
    out.append('<g id="cluster-arrows" fill="none">')
    for (ca, cb), cnt in sorted(cluster_edge_counts.items(), key=lambda item: item[1]):
        if cnt < 4:
            continue
        ba, bb = clusters[ca], clusters[cb]
        x1 = ba["x"] + ba["w"] if ba["x"] < bb["x"] else (ba["x"] if ba["x"] > bb["x"] else ba["x"] + ba["w"] * 0.5)
        y1 = ba["y"] + ba["h"] * 0.5
        x2 = bb["x"] if ba["x"] < bb["x"] else (bb["x"] + bb["w"] if ba["x"] > bb["x"] else bb["x"] + bb["w"] * 0.5)
        y2 = bb["y"] + bb["h"] * 0.5
        dx = x2 - x1
        sw = min(4.2, 0.8 + math.log2(cnt) * 0.55)
        if abs(dx) < 10:
            bend = ba["x"] + ba["w"] + 28
            d_str = f"M{ba['x'] + ba['w']},{y1:.1f} C{bend},{y1:.1f} {bend},{y2:.1f} {bb['x'] + bb['w']},{y2:.1f}"
        else:
            d_str = f"M{x1:.1f},{y1:.1f} C{x1 + dx * 0.45:.1f},{y1:.1f} {x2 - dx * 0.45:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"
        out.append(
            f'  <path d="{d_str}" stroke="#334155" stroke-opacity="0.34" stroke-width="{sw:.2f}" '
            'marker-end="url(#arr)"/>'
        )
    out.append("</g>")

    # 4. File nodes
    out.append('<g id="nodes">')
    for rel, info in nodes.items():
        x, y = pos[rel]
        st = LAYER_STYLE[info["pkg"]]
        r = min(7.5, 2.4 + math.log1p(info["out_deg"]) * 0.9)
        fill = "#d97706" if info["in_cycle"] else st["node"]
        label = info["name"][:-3] if info["name"].endswith(".py") else info["name"]
        if len(label) > 16:
            label = label[:15] + "…"
        box = clusters[info["cluster"]]
        font_sz = 8.5 if box["cell_h"] >= 20 else (7.0 if box["cell_h"] >= 16 else 5.8)
        out.append(
            f'  <g class="node" data-id="{html.escape(rel)}">'
            f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{fill}" stroke="#ffffff" stroke-width="0.7">'
            f"<title>{html.escape(rel)} | provides to {info['out_deg']} files | imports {info['in_deg']} files</title></circle>"
            f'<text x="{x + r + 2.5:.1f}" y="{y + font_sz * 0.33:.1f}" font-size="{font_sz}" fill="#1e293b">'
            f"{html.escape(label)}</text></g>"
        )
    out.append("</g>")
    out.append("</svg>\n")
    return "\n".join(out)


def render_html(graph: dict, layout: dict) -> str:
    """Render a self-contained interactive pan/zoom/search HTML viewer for the full A -> B file graph."""
    payload = {
        "nodes": graph["nodes"],
        "edges": graph["edges"],
        "sccs": graph["sccs"],
        "layout": layout,
        "styles": LAYER_STYLE,
    }
    data_json = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Physics Engine — Repository File Dependency Graph (A → B)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: ui-sans-serif, system-ui, -apple-system, sans-serif; background: #f8fafc; color: #0f172a; display: flex; flex-direction: column; height: 100vh; overflow: hidden; }}
  header {{ background: #ffffff; border-bottom: 1px solid #cbd5e1; padding: 10px 16px; display: flex; gap: 14px; align-items: center; flex-wrap: wrap; z-index: 2; }}
  header h1 {{ margin: 0; font-size: 15px; font-weight: 600; }}
  .ctrl {{ display: flex; gap: 8px; align-items: center; font-size: 12px; }}
  input[type=text], select {{ padding: 5px 8px; border: 1px solid #94a3b8; border-radius: 5px; font-size: 12px; background: #fff; }}
  button {{ padding: 5px 10px; border: 1px solid #64748b; border-radius: 5px; background: #fff; cursor: pointer; font-size: 12px; }}
  button:hover {{ background: #f1f5f9; }}
  main {{ flex: 1; display: flex; min-height: 0; }}
  #canvas-wrap {{ flex: 1; overflow: hidden; position: relative; cursor: grab; background: #ffffff; }}
  #canvas-wrap:active {{ cursor: grabbing; }}
  #panel {{ width: 330px; border-left: 1px solid #cbd5e1; background: #ffffff; padding: 12px; overflow-y: auto; font-size: 12px; }}
  #panel h2 {{ margin: 0 0 8px 0; font-size: 13px; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; }}
  .pill {{ display: inline-block; padding: 2px 6px; border-radius: 999px; font-size: 11px; margin-right: 4px; }}
  .prov {{ background: #dbeafe; color: #1e40af; }}
  .cons {{ background: #fee2e2; color: #991b1b; }}
  .cyc {{ background: #fef3c7; color: #92400e; }}
  ul.flist {{ list-style: none; padding: 0; margin: 4px 0 12px 0; max-height: 220px; overflow-y: auto; border: 1px solid #e2e8f0; border-radius: 4px; }}
  ul.flist li {{ padding: 3px 6px; cursor: pointer; font-family: ui-monospace, monospace; font-size: 11px; border-bottom: 1px solid #f1f5f9; }}
  ul.flist li:hover {{ background: #f1f5f9; }}
  .legend {{ font-size: 11px; color: #475569; }}
</style>
</head>
<body>
<header>
  <h1>Repository File Dependency Graph — A → B (tail A, head B iff B imports A)</h1>
  <div class="ctrl">
    <input id="search" type="text" placeholder="Filter file path (e.g. state.py, sdk)..." size="28">
    <select id="scope">
      <option value="all">All repository files</option>
      <option value="core">Core engine (excl. presets, datasets, tools)</option>
      <option value="cycles">Cycle members only (SCCs)</option>
    </select>
    <button id="fit">Fit view</button>
    <button id="clear">Clear selection</button>
  </div>
  <div class="legend" id="stats"></div>
</header>
<main>
  <div id="canvas-wrap"><svg id="svg" width="100%" height="100%"></svg></div>
  <aside id="panel">
    <h2>Selection Inspector</h2>
    <div id="info">Click any file node to highlight every provider <b>A → X</b> (blue, files X imports) and consumer <b>X → B</b> (red, files importing X). Scroll to zoom, drag to pan.</div>
  </aside>
</main>
<script>
const DATA = {data_json};
const svg = document.getElementById("svg");
const wrap = document.getElementById("canvas-wrap");
const info = document.getElementById("info");
const stats = document.getElementById("stats");
const searchEl = document.getElementById("search");
const scopeEl = document.getElementById("scope");

const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs = {{}}, parent = null) {{
  const node = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (parent) parent.appendChild(node);
  return node;
}}

const incoming = {{}}, outgoing = {{}};
for (const id of Object.keys(DATA.nodes)) {{ incoming[id] = []; outgoing[id] = []; }}
for (const [a, b] of DATA.edges) {{ outgoing[a].push(b); incoming[b].push(a); }}

let selected = null;
let vb = {{ x: 0, y: 0, w: DATA.layout.width, h: DATA.layout.height }};
function applyVB() {{ svg.setAttribute("viewBox", `${{vb.x}} ${{vb.y}} ${{vb.w}} ${{vb.h}}`); }}

function build() {{
  svg.innerHTML = "";
  const defs = el("defs", {{}}, svg);
  for (const [id, color] of [["arr-base","#64748b"],["arr-in","#2563eb"],["arr-out","#dc2626"],["arr-cyc","#d97706"]]) {{
    const m = el("marker", {{ id, viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 6, markerHeight: 6, orient: "auto-start-reverse" }}, defs);
    el("path", {{ d: "M 0 1.5 L 10 5 L 0 8.5 z", fill: color }}, m);
  }}

  const scope = scopeEl.value;
  const query = searchEl.value.trim().toLowerCase();
  const visible = new Set();
  for (const [id, n] of Object.entries(DATA.nodes)) {{
    if (scope === "core" && (n.cluster === "simulation/presets" || n.cluster === "simulation/datasets" || n.pkg === "tools")) continue;
    if (scope === "cycles" && !n.in_cycle) continue;
    if (query && !id.toLowerCase().includes(query)) continue;
    visible.add(id);
  }}
  if (selected && DATA.nodes[selected]) {{
    visible.add(selected);
    for (const p of incoming[selected]) visible.add(p);
    for (const c of outgoing[selected]) visible.add(c);
  }}

  const gClusters = el("g", {{}}, svg);
  const gEdges = el("g", {{ fill: "none" }}, svg);
  const gHiEdges = el("g", {{ fill: "none" }}, svg);
  const gNodes = el("g", {{}}, svg);

  for (const [cname, box] of Object.entries(DATA.layout.clusters)) {{
    const st = DATA.styles[box.pkg];
    const hasVis = Object.values(DATA.nodes).some(n => n.cluster === cname && visible.has(n.id));
    el("rect", {{
      x: box.x, y: box.y, width: box.w, height: box.h, rx: 16, ry: 16,
      fill: st.fill, stroke: st.stroke, "stroke-width": hasVis ? 1.8 : 0.8,
      opacity: hasVis ? 1 : 0.25
    }}, gClusters);
    const t = el("text", {{ x: box.x + 12, y: box.y + 18, "font-size": 12, "font-weight": 600, fill: st.stroke, opacity: hasVis ? 1 : 0.35 }}, gClusters);
    t.textContent = `${{cname}} (${{box.count}})`;
  }}

  let drawnEdges = 0;
  for (const [a, b] of DATA.edges) {{
    if (!visible.has(a) || !visible.has(b)) continue;
    const [x1, y1] = DATA.layout.pos[a];
    const [x2, y2] = DATA.layout.pos[b];
    const dx = x2 - x1;
    const d = Math.abs(dx) < 10
      ? `M${{x1}},${{y1}} Q${{(x1+x2)/2 + 28}},${{(y1+y2)/2}} ${{x2}},${{y2}}`
      : `M${{x1}},${{y1}} C${{x1 + dx*0.4}},${{y1}} ${{x2 - dx*0.4}},${{y2}} ${{x2}},${{y2}}`;
    if (selected && (a === selected || b === selected)) {{
      const isOut = a === selected;
      el("path", {{
        d, stroke: isOut ? "#dc2626" : "#2563eb", "stroke-width": 2.2, "stroke-opacity": 0.9,
        "marker-end": isOut ? "url(#arr-out)" : "url(#arr-in)"
      }}, gHiEdges);
      drawnEdges++;
    }} else if (!selected) {{
      const cyc = DATA.nodes[a].in_cycle && DATA.nodes[b].in_cycle;
      el("path", {{
        d, stroke: cyc ? "#d97706" : "#64748b", "stroke-width": cyc ? 1.2 : 0.8,
        "stroke-opacity": scope === "all" ? (cyc ? 0.25 : 0.06) : (cyc ? 0.55 : 0.16),
        "marker-end": scope === "cycles" ? "url(#arr-cyc)" : ""
      }}, gEdges);
      drawnEdges++;
    }}
  }}

  const hiSet = selected ? new Set([selected, ...incoming[selected], ...outgoing[selected]]) : null;
  for (const id of visible) {{
    const n = DATA.nodes[id];
    const [x, y] = DATA.layout.pos[id];
    const st = DATA.styles[n.pkg];
    const r = Math.min(8, 2.6 + Math.log1p(n.out_deg) * 0.95);
    const isSel = id === selected;
    const isIn = selected && incoming[selected].includes(id);
    const isOut = selected && outgoing[selected].includes(id);
    const fill = isSel ? "#0f172a" : isIn ? "#2563eb" : isOut ? "#dc2626" : (n.in_cycle ? "#d97706" : st.node);
    const op = !hiSet || hiSet.has(id) ? 1 : 0.15;
    const g = el("g", {{ opacity: op, style: "cursor:pointer" }}, gNodes);
    g.addEventListener("click", (ev) => {{ ev.stopPropagation(); selectNode(id); }});
    el("circle", {{ cx: x, cy: y, r: isSel ? r + 3 : r, fill, stroke: "#fff", "stroke-width": isSel ? 2 : 0.8 }}, g);
    const lbl = el("text", {{ x: x + r + 3, y: y + 3, "font-size": isSel ? 11 : 8, "font-weight": isSel ? 700 : 400, fill: "#0f172a" }}, g);
    lbl.textContent = n.name.replace(/\\.py$/, "");
  }}

  stats.textContent = `${{visible.size}} / ${{Object.keys(DATA.nodes).length}} files shown | ${{drawnEdges}} edges | ${{DATA.sccs.length}} SCC cycles`;
  applyVB();
}}

function selectNode(id) {{
  selected = id;
  build();
  const n = DATA.nodes[id];
  const prov = incoming[id].slice().sort();
  const cons = outgoing[id].slice().sort();
  info.innerHTML = `
    <div style="font-family:monospace;font-weight:700;word-break:break-all;margin-bottom:6px">${{id}}</div>
    <div style="margin-bottom:8px">
      <span class="pill prov">Imports (A → X): ${{prov.length}}</span>
      <span class="pill cons">Used by (X → B): ${{cons.length}}</span>
      ${{n.in_cycle ? '<span class="pill cyc">In SCC Cycle</span>' : ''}}
    </div>
    <div>Module: <code>${{n.cluster}}</code> | LOC: ${{n.loc}}${{n.tier ? ' | TIER ' + n.tier : ''}}</div>
    <h3 style="font-size:12px;margin:10px 0 4px">Providers A → X (${{prov.length}})</h3>
    <ul class="flist">${{prov.map(p => `<li data-jump="${{p}}">${{p}}</li>`).join("") || "<li>(leaf file)</li>"}}</ul>
    <h3 style="font-size:12px;margin:10px 0 4px">Consumers X → B (${{cons.length}})</h3>
    <ul class="flist">${{cons.map(c => `<li data-jump="${{c}}">${{c}}</li>`).join("") || "<li>(entry point / no consumers)</li>"}}</ul>
  `;
  info.querySelectorAll("li[data-jump]").forEach(li => li.addEventListener("click", () => selectNode(li.dataset.jump)));
}}

// Pan & zoom
let dragging = false, sx = 0, sy = 0;
wrap.addEventListener("mousedown", e => {{ dragging = true; sx = e.clientX; sy = e.clientY; }});
window.addEventListener("mouseup", () => {{ dragging = false; }});
window.addEventListener("mousemove", e => {{
  if (!dragging) return;
  const scale = vb.w / wrap.clientWidth;
  vb.x -= (e.clientX - sx) * scale;
  vb.y -= (e.clientY - sy) * scale;
  sx = e.clientX; sy = e.clientY;
  applyVB();
}});
wrap.addEventListener("wheel", e => {{
  e.preventDefault();
  const factor = e.deltaY > 0 ? 1.12 : 0.89;
  const rect = wrap.getBoundingClientRect();
  const mx = (e.clientX - rect.left) / rect.width;
  const my = (e.clientY - rect.top) / rect.height;
  const nw = vb.w * factor, nh = vb.h * factor;
  vb.x += (vb.w - nw) * mx;
  vb.y += (vb.h - nh) * my;
  vb.w = nw; vb.h = nh;
  applyVB();
}}, {{ passive: false }});

document.getElementById("fit").addEventListener("click", () => {{ vb = {{ x: 0, y: 0, w: DATA.layout.width, h: DATA.layout.height }}; applyVB(); }});
document.getElementById("clear").addEventListener("click", () => {{ selected = null; searchEl.value = ""; info.textContent = "Selection cleared."; build(); }});
searchEl.addEventListener("input", build);
scopeEl.addEventListener("change", build);
svg.addEventListener("click", () => {{ if (selected) {{ selected = null; build(); }} }});

build();
</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    graph = scan_repo()
    layout = compute_layout(graph)
    svg_text = render_svg(graph, layout)
    html_text = render_html(graph, layout)
    if "--check" in argv:
        stale = []
        for path, text in ((OUT_SVG, svg_text), (OUT_HTML, html_text)):
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(path.relative_to(ROOT).as_posix())
        if stale:
            print("stale dependency graph outputs:", ", ".join(stale), file=sys.stderr)
            return 1
        print("dependency graph outputs are current.")
        return 0
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(svg_text, encoding="utf-8")
    OUT_HTML.write_text(html_text, encoding="utf-8")
    print(
        f"wrote {OUT_SVG.relative_to(ROOT)} ({len(svg_text)//1024} KB) and "
        f"{OUT_HTML.relative_to(ROOT)} ({len(html_text)//1024} KB): "
        f"{len(graph['nodes'])} files, {len(graph['edges'])} A->B edges, "
        f"{len(layout['clusters'])} circled modules, {len(graph['sccs'])} SCCs"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
