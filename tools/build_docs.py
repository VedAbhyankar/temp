"""Build the graphical HTML documentation portal under `docs/site/`.

Generates six offline, self-contained HTML pages guided by physics concepts with inline SVG
diagrams, searchable language reference tables pulled directly from `simulation/language/tables/`,
live module/registry inventories from `mathematics/`, `physics/`, and `simulation/`, and packaging,
practical simulation, MCP, and small-model RLVR training guides.

Usage:
    python3 tools/build_docs.py           # build docs/site/*.html
    python3 tools/build_docs.py --check   # exit 1 when any page is missing or stale
"""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import sys
import tomllib
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.api import assumptions_explorer, sdk
from tools.docs_site import benchmarks_page, codebase_explorer, language_explorer, product_tour

OUT_DIR = ROOT / "docs" / "site"
TABLES_DIR = ROOT / "simulation" / "language" / "tables"

NAV_ITEMS = (
    ("index.html", "Overview"),
    ("tour.html", "Product Tour"),
    ("benchmarks.html", "Benchmarks"),
    ("codebase.html", "Project Explorer"),
    ("mathematics.html", "Mathematics"),
    ("physics.html", "Physics"),
    ("simulation.html", "Simulation"),
    ("language.html", ".scene Language"),
    ("assumptions.html", "Assumptions"),
    ("gallery.html", "Live Gallery"),
    ("simulation-and-ai.html", "Practical & AI"),
)

CSS = """
:root {
  --bg: #f6f4ef;
  --surface: #ffffff;
  --surface-alt: #f0ece3;
  --ink: #1b222c;
  --muted: #526071;
  --line: #dad3c5;
  --accent: #1d4e89;
  --accent-soft: #e6eef7;
  --teal: #0f766e;
  --teal-soft: #e4f3f1;
  --amber: #9a5b13;
  --amber-soft: #fbf1e1;
  --plum: #6d2869;
  --plum-soft: #f5ebf4;
  --code-bg: #171c24;
  --code-ink: #e8edf4;
  --radius: 10px;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, Helvetica, Arial, sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.62;
  font-size: 15.5px;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
header.topbar {
  position: sticky;
  top: 0;
  z-index: 20;
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--line);
}
.topbar-inner {
  max-width: 1180px;
  margin: 0 auto;
  padding: 12px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}
.brand {
  font-weight: 700;
  font-size: 16px;
  letter-spacing: -0.01em;
  color: var(--ink);
  display: flex;
  align-items: center;
  gap: 10px;
}
.brand-badge {
  background: var(--accent);
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  letter-spacing: 0.03em;
}
nav.nav {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
nav.nav a {
  padding: 6px 12px;
  border-radius: 7px;
  font-size: 14px;
  font-weight: 500;
  color: var(--muted);
}
nav.nav a:hover {
  background: var(--surface-alt);
  color: var(--ink);
  text-decoration: none;
}
nav.nav a.active {
  background: var(--accent);
  color: #ffffff;
}
main {
  max-width: 1180px;
  margin: 0 auto;
  padding: 32px 24px 72px;
}
.hero {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 30px 32px;
  margin-bottom: 28px;
}
.hero h1 {
  margin: 0 0 10px;
  font-size: 31px;
  line-height: 1.2;
  letter-spacing: -0.02em;
}
.hero p.lead {
  margin: 0;
  color: var(--muted);
  font-size: 16.5px;
  max-width: 860px;
}
.stats-bar {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 12px;
  margin-top: 22px;
}
.stat {
  background: var(--bg);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 12px 14px;
}
.stat .num {
  display: block;
  font-size: 22px;
  font-weight: 700;
  color: var(--accent);
  line-height: 1.15;
}
.stat .lbl {
  font-size: 12.5px;
  color: var(--muted);
}
section.block {
  margin-top: 32px;
}
section.block h2 {
  font-size: 22px;
  letter-spacing: -0.015em;
  margin: 0 0 10px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--line);
}
section.block h3 {
  font-size: 17px;
  margin: 20px 0 8px;
}
.grid-2 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 16px;
}
.grid-3 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
}
.card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 18px 20px;
}
.card h3 {
  margin: 0 0 6px;
  font-size: 16px;
}
.card p {
  margin: 6px 0;
  color: var(--muted);
  font-size: 14.5px;
}
.card .meta {
  font-size: 12.5px;
  color: var(--teal);
  font-weight: 600;
  margin-bottom: 6px;
}
.figure-box {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 18px;
  margin: 16px 0;
  overflow-x: auto;
}
.figure-box svg {
  display: block;
  margin: 0 auto;
  max-width: 100%;
  height: auto;
}
.figure-caption {
  margin-top: 10px;
  font-size: 13.5px;
  color: var(--muted);
  text-align: center;
}
pre {
  background: var(--code-bg);
  color: var(--code-ink);
  padding: 16px 18px;
  border-radius: var(--radius);
  overflow-x: auto;
  font-size: 13.2px;
  line-height: 1.5;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.9em;
  background: var(--surface-alt);
  padding: 1px 5px;
  border-radius: 4px;
}
pre code {
  background: transparent;
  padding: 0;
  font-size: inherit;
}
.hi { font-weight: 600; color: var(--ink); }
.pill {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  background: var(--accent-soft);
  color: var(--accent);
  margin-right: 4px;
}
.pill-teal { background: var(--teal-soft); color: var(--teal); }
.pill-amber { background: var(--amber-soft); color: var(--amber); }
.pill-plum { background: var(--plum-soft); color: var(--plum); }
.table-wrap {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  overflow-x: auto;
  margin: 14px 0;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}
th, td {
  text-align: left;
  padding: 9px 12px;
  border-bottom: 1px solid var(--line);
  vertical-align: top;
}
th {
  background: var(--surface-alt);
  font-weight: 600;
  color: var(--ink);
  white-space: nowrap;
}
tr:last-child td { border-bottom: none; }
.search-bar {
  display: flex;
  gap: 10px;
  align-items: center;
  margin: 10px 0 8px;
}
.search-bar input {
  width: 100%;
  max-width: 420px;
  padding: 8px 12px;
  border: 1px solid var(--line);
  border-radius: 8px;
  font-size: 14px;
  background: var(--surface);
  color: var(--ink);
}
.search-count {
  font-size: 13px;
  color: var(--muted);
}
footer {
  max-width: 1180px;
  margin: 0 auto;
  padding: 20px 24px 40px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 13.5px;
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
}
"""

FILTER_JS = """
<script>
function bindTableFilter(inputId, tableId, countId) {
  const input = document.getElementById(inputId);
  const table = document.getElementById(tableId);
  const count = document.getElementById(countId);
  if (!input || !table) return;
  const rows = Array.from(table.querySelectorAll('tbody tr'));
  const update = () => {
    const q = input.value.trim().toLowerCase();
    let shown = 0;
    for (const row of rows) {
      const hit = !q || row.textContent.toLowerCase().includes(q);
      row.style.display = hit ? '' : 'none';
      if (hit) shown += 1;
    }
    if (count) count.textContent = shown + ' of ' + rows.length + ' shown';
  };
  input.addEventListener('input', update);
  update();
}
</script>
"""


def _page_shell(title: str, active: str, body: str, extra_script: str = "") -> str:
    links = []
    for href, label in NAV_ITEMS:
        cls = ' class="active"' if href == active else ""
        links.append(f'<a href="{href}"{cls}>{escape(label)}</a>')
    nav_links = "\n      ".join(links)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} — Physics Engine Documentation</title>
  <style>{CSS}</style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="index.html">
        <span>Physics Engine</span>
        <span class="brand-badge">v0.2.0</span>
      </a>
      <nav class="nav">
      {nav_links}
      </nav>
    </div>
  </header>
  <main>
{body}
  </main>
  <footer>
    <span>Generated from live source registries by <code>tools/build_docs.py</code>.</span>
    <span>
      <a href="../project/dependency_graph.html">Dependency Graph</a> &middot;
      <a href="../language/pipeline.html">Compiler Pipeline</a> &middot;
      <a href="../lab/guide/index.html">Lab Guides</a> &middot;
      <a href="../book/index.html">Volume I Monograph</a>
    </span>
  </footer>
  {extra_script}
</body>
</html>
"""


def _count_py(folder: Path) -> int:
    if not folder.exists():
        return 0
    return sum(1 for p in folder.rglob("*.py") if p.name != "__init__.py")


def _load_language_tables() -> dict[str, Any]:
    units = tomllib.loads((TABLES_DIR / "units.toml").read_text(encoding="utf-8")).get("unit", [])
    functions = tomllib.loads((TABLES_DIR / "functions.toml").read_text(encoding="utf-8")).get("function", [])
    codes = tomllib.loads((TABLES_DIR / "codes.toml").read_text(encoding="utf-8")).get("code", [])
    grammar = (TABLES_DIR / "grammar.ebnf").read_text(encoding="utf-8")
    constructs: list[dict[str, Any]] = []
    for path in sorted((TABLES_DIR / "constructs").glob("*.toml")):
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        for item in data.get("construct", []):
            entry = dict(item)
            entry["_source_file"] = path.name
            constructs.append(entry)
    return {
        "units": units,
        "functions": functions,
        "codes": codes,
        "grammar": grammar,
        "constructs": constructs,
    }


def _collect_metrics(tables: dict[str, Any]) -> dict[str, Any]:
    assumptions = sdk.list_assumptions()
    datasets = sdk.list_datasets()
    worlds = sdk.list_worlds()
    standalone_worlds = [w for w in worlds if w["category"] != "parts"]
    math_py = _count_py(ROOT / "mathematics")
    phys_py = _count_py(ROOT / "physics")
    sim_py = _count_py(ROOT / "simulation")
    viz_py = _count_py(ROOT / "viz")
    book_chapters = len(list((ROOT / "docs" / "book").glob("[0-9][0-9]-*.html")))
    return {
        "assumptions": assumptions,
        "datasets": datasets,
        "worlds": worlds,
        "standalone_worlds": standalone_worlds,
        "math_py": math_py,
        "phys_py": phys_py,
        "sim_py": sim_py,
        "viz_py": viz_py,
        "book_chapters": book_chapters,
        "units_count": len(tables["units"]),
        "functions_count": len(tables["functions"]),
        "codes_count": len(tables["codes"]),
        "constructs_count": len(tables["constructs"]),
    }


def _format_dim(dim: dict[str, int]) -> str:
    if not dim:
        return "1"
    sym = {"length": "L", "time": "T", "mass": "M", "current": "I", "temperature": "Θ", "amount": "N"}
    parts = []
    for k, exp in dim.items():
        if exp == 0:
            continue
        label = sym.get(k, k)
        parts.append(label if exp == 1 else f"{label}^{exp}")
    return " ".join(parts) if parts else "1"


def _build_index(metrics: dict[str, Any]) -> str:
    svg_atlas = """
<svg viewBox="0 0 980 430" width="980" height="430" role="img" aria-label="Concept-to-code architecture atlas">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#526071"/>
    </marker>
  </defs>
  <rect x="10" y="10" width="960" height="410" rx="12" fill="#fbfaf7" stroke="#dad3c5"/>

  <!-- Layer 1: Mathematics -->
  <a href="mathematics.html">
    <rect x="34" y="34" width="205" height="240" rx="10" fill="#e6eef7" stroke="#1d4e89" stroke-width="1.6"/>
    <text x="50" y="62" font-size="15" font-weight="700" fill="#1d4e89">1. Mathematics</text>
    <text x="50" y="81" font-size="12" fill="#334155">mathematics/</text>
    <text x="50" y="108" font-size="12.5" fill="#1b222c">&#8226; Outward-rounded Quantity</text>
    <text x="50" y="128" font-size="12.5" fill="#1b222c">&#8226; 6D SI Dimension algebra</text>
    <text x="50" y="148" font-size="12.5" fill="#1b222c">&#8226; decide() &amp; enforce() (A0.49)</text>
    <text x="50" y="168" font-size="12.5" fill="#1b222c">&#8226; Nested Dual AD &amp; Symbolic</text>
    <text x="50" y="188" font-size="12.5" fill="#1b222c">&#8226; Radau IIA &amp; Lohner boxes</text>
    <text x="50" y="208" font-size="12.5" fill="#1b222c">&#8226; FFT, Lanczos, Monte Carlo</text>
    <text x="50" y="256" font-size="11.5" font-weight="600" fill="#1d4e89">Open Mathematics Explainer &#8594;</text>
  </a>

  <!-- Layer 2: Physics -->
  <a href="physics.html">
    <rect x="270" y="34" width="205" height="240" rx="10" fill="#e4f3f1" stroke="#0f766e" stroke-width="1.6"/>
    <text x="286" y="62" font-size="15" font-weight="700" fill="#0f766e">2. Physical Laws</text>
    <text x="286" y="81" font-size="12" fill="#334155">physics/</text>
    <text x="286" y="108" font-size="12.5" fill="#1b222c">&#8226; 20 domain packages (T0-T19)</text>
    <text x="286" y="128" font-size="12.5" fill="#1b222c">&#8226; Euler-Lagrange &amp; Hamilton</text>
    <text x="286" y="148" font-size="12.5" fill="#1b222c">&#8226; Yoshida4, RK45, Verlet</text>
    <text x="286" y="168" font-size="12.5" fill="#1b222c">&#8226; Two-axis Theory Tree</text>
    <text x="286" y="188" font-size="12.5" fill="#1b222c">&#8226; 500 A&lt;tier&gt;.&lt;n&gt; assumptions</text>
    <text x="286" y="208" font-size="12.5" fill="#1b222c">&#8226; Strict TIER DAG ordering</text>
    <text x="286" y="256" font-size="11.5" font-weight="600" fill="#0f766e">Open Physics Explainer &#8594;</text>
  </a>

  <!-- Layer 3: Simulation & Language -->
  <a href="simulation.html">
    <rect x="506" y="34" width="215" height="240" rx="10" fill="#fbf1e1" stroke="#9a5b13" stroke-width="1.6"/>
    <text x="522" y="62" font-size="15" font-weight="700" fill="#9a5b13">3. Solvers &amp; Compiler</text>
    <text x="522" y="81" font-size="12" fill="#334155">simulation/</text>
    <text x="522" y="108" font-size="12.5" fill="#1b222c">&#8226; 8-stage .scene compiler</text>
    <text x="522" y="128" font-size="12.5" fill="#1b222c">&#8226; Pure-Python interval emit</text>
    <text x="522" y="148" font-size="12.5" fill="#1b222c">&#8226; Fluid2D, Acoustics, Quantum</text>
    <text x="522" y="168" font-size="12.5" fill="#1b222c">&#8226; Dirac, Eigen, SU(3), BSSN</text>
    <text x="522" y="188" font-size="12.5" fill="#1b222c">&#8226; WorldState Strang splitting</text>
    <text x="522" y="208" font-size="12.5" fill="#1b222c">&#8226; {len(metrics['datasets'])} datasets (3&#963; / 5&#963;)</text>
    <text x="522" y="256" font-size="11.5" font-weight="600" fill="#9a5b13">Open Simulation Explainer &#8594;</text>
  </a>

  <!-- Layer 4: Interfaces & AI -->
  <a href="simulation-and-ai.html">
    <rect x="752" y="34" width="194" height="240" rx="10" fill="#f5ebf4" stroke="#6d2869" stroke-width="1.6"/>
    <text x="768" y="62" font-size="15" font-weight="700" fill="#6d2869">4. Surfaces &amp; AI</text>
    <text x="768" y="81" font-size="12" fill="#334155">physics_engine/ &#183; viz/</text>
    <text x="768" y="108" font-size="12.5" fill="#1b222c">&#8226; Python facade &amp; pip wheel</text>
    <text x="768" y="128" font-size="12.5" fill="#1b222c">&#8226; world CLI &amp; sweep driver</text>
    <text x="768" y="148" font-size="12.5" fill="#1b222c">&#8226; CSV, .npy v1.0, .vtk export</text>
    <text x="768" y="168" font-size="12.5" fill="#1b222c">&#8226; physics-mcp &amp; RLVR oracle</text>
    <text x="768" y="188" font-size="12.5" fill="#1b222c">&#8226; Browser PES1 workbench</text>
    <text x="768" y="208" font-size="12.5" fill="#1b222c">&#8226; PySide6 desktop sandbox</text>
    <text x="768" y="256" font-size="11.5" font-weight="600" fill="#6d2869">Open Practical &amp; AI &#8594;</text>
  </a>

  <!-- Directed arrows between layers -->
  <line x1="239" y1="154" x2="268" y2="154" stroke="#526071" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="475" y1="154" x2="504" y2="154" stroke="#526071" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="721" y1="154" x2="750" y2="154" stroke="#526071" stroke-width="2" marker-end="url(#arrow)"/>

  <!-- Bottom horizontal band: Two architectural layers -->
  <rect x="34" y="302" width="441" height="96" rx="10" fill="#ffffff" stroke="#1d4e89" stroke-dasharray="5 3"/>
  <text x="50" y="328" font-size="14" font-weight="700" fill="#1d4e89">Base Default Layer: General World Solver (GOAL.md)</text>
  <text x="50" y="350" font-size="12.5" fill="#1b222c">Arbitrary initial conditions, boundary conditions, actions, PDEs, lattice</text>
  <text x="50" y="369" font-size="12.5" fill="#1b222c">gauge fields, and 3+1 BSSN metrics. Two-way coupling is the default.</text>
  <text x="50" y="388" font-size="12" fill="#526071">100% pure Python stdlib base; zero third-party numeric packages or C extensions.</text>

  <rect x="506" y="302" width="440" height="96" rx="10" fill="#ffffff" stroke="#0f766e" stroke-dasharray="5 3"/>
  <text x="522" y="328" font-size="14" font-weight="700" fill="#0f766e">Opt-In Granular Layer: Pedagogy, Theories &amp; Evidence</text>
  <text x="522" y="350" font-size="12.5" fill="#1b222c">Theory tree handovers (theory adaptive), 500 bendable assumptions,</text>
  <text x="522" y="369" font-size="12.5" fill="#1b222c">279 cut-over presets, 112 empirical datasets, Volume I monograph.</text>
  <text x="522" y="388" font-size="12" fill="#526071">Active only when a world program requests a named limit, preset, or dataset.</text>
</svg>
"""

    body = f"""
    <div class="hero">
      <h1>Physics Engine Documentation</h1>
      <p class="lead">
        A first-principles verified physics compiler, general numerical solver suite, and graduate-level
        laboratory built in 100% pure Python 3.11+ standard library. Every computed
        figure carries outward-rounded binary64 interval bounds, SI dimensions, and registered assumption IDs.
      </p>
      <div class="stats-bar">
        <div class="stat"><span class="num">{metrics['math_py'] + metrics['phys_py'] + metrics['sim_py']}</span><span class="lbl">Core engine modules (0 cycles)</span></div>
        <div class="stat"><span class="num">{len(metrics['assumptions'])}</span><span class="lbl">Registered A&lt;tier&gt;.&lt;n&gt; assumptions</span></div>
        <div class="stat"><span class="num">{len(metrics['datasets'])}</span><span class="lbl">Cited empirical datasets</span></div>
        <div class="stat"><span class="num">{len(metrics['standalone_worlds'])}</span><span class="lbl">Standalone .scene worlds</span></div>
        <div class="stat"><span class="num">{metrics['codes_count']}</span><span class="lbl">Compiler diagnostic codes</span></div>
        <div class="stat"><span class="num">{metrics['book_chapters']}</span><span class="lbl">Volume I monograph chapters</span></div>
      </div>
    </div>

    <section class="block">
      <h2>Concept-to-Code Architecture Atlas</h2>
      <p>
        Each package corresponds to one epistemic layer. Dependencies point strictly left to right
        (verified by <code>tests/test_architecture.py</code> and <a href="../project/dependency_graph.html">the full file dependency graph</a>).
        Click any layer below to walk through its physics concepts and code entry points.
      </p>
      <div class="figure-box">
        {svg_atlas}
        <div class="figure-caption">Interactive concept-to-code flow across the four codebase layers and the two GOAL.md execution modes.</div>
      </div>
    </section>

    <section class="block">
      <h2>Where Every Document Lives</h2>
      <div class="grid-3">
        <div class="card">
          <div class="meta">docs/site/ (You are here)</div>
          <h3>Graphical Documentation Portal</h3>
          <p>Interactive <a href="codebase.html">Codebase Explorer</a> (all modules, conceptual divisions, AST outlines, reading tours), concept-guided explainers for <a href="mathematics.html">mathematics</a>, <a href="physics.html">physics</a>, <a href="simulation.html">simulation</a>, the <a href="language.html">per-stage .scene language explorer</a>, and <a href="simulation-and-ai.html">practical workflows &amp; AI training</a>.</p>
        </div>
        <div class="card">
          <div class="meta">docs/site/benchmarks.html</div>
          <h3>Apples-to-Apples Benchmarks</h3>
          <p>Measured Apple M1 Pro comparisons against Docker <code>dolfinx 0.12.0</code>, <code>OpenFOAM v2512</code>, <code>QuTiP 5.3.1</code>, <code>MuJoCo 4.2.0</code>, <code>scikit-fem 13.1.0</code>, <code>SciPy 1.17.1</code>, and <code>SymPy 1.14.0</code>, plus post-<code>0.2.0</code> fixes and open gaps. <a href="benchmarks.html">Open Benchmarks &#8594;</a></p>
        </div>
        <div class="card">
          <div class="meta">docs/language/</div>
          <h3>Language Spec, Tutorial &amp; Pipeline</h3>
          <p>Nine-chapter <a href="../language/tutorial/README.md">tutorial</a>, formal <a href="../language/specification.md">specification</a>, generated reference tables, and the <a href="../language/pipeline.html">interactive 8-stage compiler pipeline</a>.</p>
        </div>
        <div class="card">
          <div class="meta">docs/project/</div>
          <h3>Goal, Architecture &amp; Dependency Graph</h3>
          <p>Governing <a href="../project/GOAL.md">GOAL.md</a>, <a href="../project/ARCHITECTURE.md">ARCHITECTURE.md</a>, <a href="../project/mathematics_map.md">mathematics map</a>, and the <a href="../project/dependency_graph.html">zoomable 1,159-file module dependency graph</a>.</p>
        </div>
        <div class="card">
          <div class="meta">docs/book/</div>
          <h3>Volume I Graduate Monograph</h3>
          <p>Self-contained graduate textbook (<a href="../book/index.html">42-chapter monograph</a> and <code>docs/book/latex/volume1.tex</code>) with formal proofs, worked numerical examples, interactive applets, and problems.</p>
        </div>
        <div class="card" style="border-color:var(--accent);background:var(--accent-soft);">
          <div class="meta">Interactive Learning</div>
          <h3>Engine Labs &amp; Visual Block Studio</h3>
          <p>Explore 7 hands-on <a href="codebase.html#tab=labs"><strong>Interactive Engine Labs</strong></a> (intervals, Euler&ndash;Lagrange, Yoshida-4 vs RK4, MAC projection, Yee CFL, quantum tunneling) or build worlds visually in the <a href="../../web/wasm/index.html"><strong>Scratch-Style WebAssembly Studio</strong></a>.</p>
        </div>
        <div class="card">
          <div class="meta">docs/lab/guide/</div>
          <h3>Interactive Lab &amp; Tier Guides</h3>
          <p>Twenty <a href="../lab/guide/index.html">interactive lab guide pages</a> covering correctness proofs and Tiers 0 through 13b, paired with <code>docs/notes/tier_notes/</code> and <code>simulation/presets/explainers/</code>.</p>
        </div>
        <div class="card">
          <div class="meta">web/workbench/ &amp; viz/</div>
          <h3>Browser Workbench &amp; Desktop Sandbox</h3>
          <p>Run <code>world serve</code> to open the browser workbench streaming binary <code>PES1</code> trajectories, or launch <code>python3 -m viz</code> for the PySide6 desktop sandbox.</p>
        </div>
      </div>
    </section>

    <section class="block">
      <h2>Five-Minute Quickstart</h2>
      <div class="grid-2">
        <div class="card">
          <h3>Install &amp; CLI</h3>
          <pre><code>pip install -e .                 # pure stdlib core + world + physics-mcp
pip install -e ".[viz,dev]"      # add PySide6 sandbox + pytest + black

world check worlds/general/ROD_PENDULUM.scene
world run worlds/general/ROD_PENDULUM.scene --backend emitted-py
world sweep worlds/general/DAMPED_OSCILLATOR.scene --param step --values "0.004 s,0.002 s,0.001 s"
world verify worlds/general/ROD_PENDULUM.scene --conservation
world serve                      # local browser workbench on :8765</code></pre>
        </div>
        <div class="card">
          <h3>Python Facade</h3>
          <pre><code>import physics_engine as pe

res = pe.run_file("worlds/general/ROD_PENDULUM.scene")
print(res.stop, res.answers)

fluid = pe.FluidProjection2D.taylor_green(32, 32, nu=0.01)
fluid.step(dt=0.005, steps=50)
pe.export_vtk("vorticity.vtk", {{"vorticity": fluid.vorticity()}}, shape=(fluid.ny, fluid.nx))
pe.export_npy("pressure.npy", fluid.pressure_field(), shape=(fluid.ny, fluid.nx))</code></pre>
        </div>
      </div>
    </section>
"""
    return _page_shell("Overview", "index.html", body)


def _build_mathematics(metrics: dict[str, Any]) -> str:
    svg_interval = """
<svg viewBox="0 0 960 280" width="960" height="280" role="img" aria-label="Outward-rounded Quantity and tri-state decide diagram">
  <defs>
    <marker id="arr-m" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4e89"/>
    </marker>
  </defs>
  <rect x="8" y="8" width="944" height="264" rx="12" fill="#fbfaf7" stroke="#dad3c5"/>

  <!-- Quantity box -->
  <rect x="28" y="34" width="275" height="212" rx="10" fill="#e6eef7" stroke="#1d4e89" stroke-width="1.5"/>
  <text x="44" y="60" font-size="14.5" font-weight="700" fill="#1d4e89">Quantity (core/quantity.py)</text>
  <text x="44" y="86" font-size="12.5" fill="#1b222c">Every physical number carries:</text>
  <line x1="52" y1="126" x2="275" y2="126" stroke="#1b222c" stroke-width="2"/>
  <line x1="88" y1="114" x2="88" y2="138" stroke="#1d4e89" stroke-width="3"/>
  <line x1="236" y1="114" x2="236" y2="138" stroke="#1d4e89" stroke-width="3"/>
  <rect x="88" y="119" width="148" height="14" fill="#1d4e89" opacity="0.22"/>
  <circle cx="162" cy="126" r="4.5" fill="#1d4e89"/>
  <text x="72" y="155" font-size="11.5" fill="#1d4e89">lower (FE_DOWN)</text>
  <text x="148" y="111" font-size="11.5" fill="#1b222c">value</text>
  <text x="206" y="155" font-size="11.5" fill="#1d4e89">upper (FE_UP)</text>
  <text x="44" y="186" font-size="12.5" fill="#1b222c">+ Dimension (L, T, M, I, &#920;, N)</text>
  <text x="44" y="206" font-size="12.5" fill="#1b222c">+ Epistemic label: proven | estimated</text>
  <text x="44" y="226" font-size="12" fill="#526071">Guarantee A0.7: true real value &#8712; [lower, upper]</text>

  <!-- Arrow 1 -->
  <line x1="303" y1="140" x2="342" y2="140" stroke="#1d4e89" stroke-width="2" marker-end="url(#arr-m)"/>

  <!-- decide() box -->
  <rect x="344" y="34" width="278" height="212" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <text x="360" y="60" font-size="14.5" font-weight="700" fill="#0f766e">Tri-State decide() (A0.11)</text>
  <text x="360" y="84" font-size="12.5" fill="#1b222c">Comparing [a-, a+] &lt; [b-, b+]:</text>
  <rect x="360" y="98" width="246" height="36" rx="6" fill="#e4f3f1"/>
  <text x="370" y="121" font-size="12.5" fill="#0f766e">a+ &lt; b-  &#8594;  TRUE (disjoint left)</text>
  <rect x="360" y="142" width="246" height="36" rx="6" fill="#fdecec"/>
  <text x="370" y="165" font-size="12.5" fill="#991b1b">a- &#8805; b+  &#8594;  FALSE (disjoint right)</text>
  <rect x="360" y="186" width="246" height="44" rx="6" fill="#fbf1e1"/>
  <text x="370" y="205" font-size="12.5" fill="#9a5b13">Overlap  &#8594;  UNDECIDED</text>
  <text x="370" y="222" font-size="11.5" fill="#526071">bool(UNDECIDED) raises TypeError</text>

  <!-- Arrow 2 -->
  <line x1="622" y1="140" x2="660" y2="140" stroke="#1d4e89" stroke-width="2" marker-end="url(#arr-m)"/>

  <!-- enforce() box -->
  <rect x="662" y="34" width="268" height="212" rx="10" fill="#f5ebf4" stroke="#6d2869" stroke-width="1.5"/>
  <text x="678" y="60" font-size="14.5" font-weight="700" fill="#6d2869">enforce() Gate (A0.49)</text>
  <text x="678" y="86" font-size="12.5" fill="#1b222c">core/enforcement.py</text>
  <text x="678" y="114" font-size="12.5" fill="#1b222c">Every physical precondition check</text>
  <text x="678" y="134" font-size="12.5" fill="#1b222c">cites its registered assumption ID</text>
  <text x="678" y="154" font-size="12.5" fill="#1b222c">on the line of the check.</text>
  <rect x="678" y="174" width="236" height="52" rx="6" fill="#ffffff" stroke="#d8bfd8"/>
  <text x="688" y="195" font-size="12" font-family="monospace" fill="#1b222c">enforce(mass &gt; 0, "A2.2",</text>
  <text x="688" y="213" font-size="12" font-family="monospace" fill="#1b222c">        "mass must be positive")</text>
</svg>
"""

    svg_analysis = """
<svg viewBox="0 0 960 210" width="960" height="210" role="img" aria-label="Calculus, symbolic, ODE, and Lohner enclosure flow">
  <defs>
    <marker id="arr-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#526071"/>
    </marker>
  </defs>
  <rect x="8" y="8" width="944" height="194" rx="12" fill="#fbfaf7" stroke="#dad3c5"/>

  <rect x="28" y="34" width="196" height="142" rx="9" fill="#ffffff" stroke="#1d4e89" stroke-width="1.4"/>
  <text x="42" y="60" font-size="14" font-weight="700" fill="#1d4e89">Symbolic AST</text>
  <text x="42" y="80" font-size="11.5" fill="#526071">analysis/symbolic.py</text>
  <text x="42" y="106" font-size="12.5" fill="#1b222c">Differentiates actions L,</text>
  <text x="42" y="125" font-size="12.5" fill="#1b222c">field densities, and PDEs</text>
  <text x="42" y="144" font-size="12.5" fill="#1b222c">into exact expressions.</text>

  <line x1="224" y1="105" x2="256" y2="105" stroke="#526071" stroke-width="1.8" marker-end="url(#arr-a)"/>

  <rect x="258" y="34" width="206" height="142" rx="9" fill="#ffffff" stroke="#0f766e" stroke-width="1.4"/>
  <text x="272" y="60" font-size="14" font-weight="700" fill="#0f766e">Nested Dual AD</text>
  <text x="272" y="80" font-size="11.5" fill="#526071">analysis/calculus.py, slopes.py</text>
  <text x="272" y="106" font-size="12.5" fill="#1b222c">Exact gradients, Jacobians,</text>
  <text x="272" y="125" font-size="12.5" fill="#1b222c">and Hessians over both</text>
  <text x="272" y="144" font-size="12.5" fill="#1b222c">floats and Quantity ranges.</text>

  <line x1="464" y1="105" x2="496" y2="105" stroke="#526071" stroke-width="1.8" marker-end="url(#arr-a)"/>

  <rect x="498" y="34" width="206" height="142" rx="9" fill="#ffffff" stroke="#9a5b13" stroke-width="1.4"/>
  <text x="512" y="60" font-size="14" font-weight="700" fill="#9a5b13">Quadrature &amp; Stiff ODE</text>
  <text x="512" y="80" font-size="11.5" fill="#526071">analysis/kronrod.py, odes.py</text>
  <text x="512" y="106" font-size="12.5" fill="#1b222c">Gauss-Kronrod integration</text>
  <text x="512" y="125" font-size="12.5" fill="#1b222c">and L-stable Radau IIA for</text>
  <text x="512" y="144" font-size="12.5" fill="#1b222c">stiff multi-scale dynamics.</text>

  <line x1="704" y1="105" x2="736" y2="105" stroke="#526071" stroke-width="1.8" marker-end="url(#arr-a)"/>

  <rect x="738" y="34" width="194" height="142" rx="9" fill="#ffffff" stroke="#6d2869" stroke-width="1.4"/>
  <text x="752" y="60" font-size="14" font-weight="700" fill="#6d2869">Lohner QR Enclosure</text>
  <text x="752" y="80" font-size="11.5" fill="#526071">analysis/lohner.py</text>
  <text x="752" y="106" font-size="12.5" fill="#1b222c">Propagates rotated boxes</text>
  <text x="752" y="125" font-size="12.5" fill="#1b222c">to contain wrapping drift</text>
  <text x="752" y="144" font-size="12.5" fill="#1b222c">and measure Lyapunov time.</text>
</svg>
"""

    subpackages = [
        ("core/", "Numbers, intervals, dimensions, units, enforcement", "quantity.py, numbers.py, rounding.py, enclosure.py, enforcement.py, units_*.py", "Outward-rounded binary64 arithmetic, 6D SI dimensions, tri-state decide(), and A0.49 refusal gates."),
        ("geometry/", "Vectors, complex space, metrics, Minkowski spacetime", "vector.py, complex_vector.py, metric.py, spacetime.py, handedness.py", "Dimensional Euclidean and Lorentzian geometry, dot/cross products, frame handedness, spacetime intervals."),
        ("linalg/", "Linear solvers, matrices, operators, spectra, lattices", "linear.py, matrix.py, operators.py, spectrum.py, lattice.py, heap.py", "LU/QR/Cholesky/GMRES linear solves, Hermitian eigensolvers, sparse operators, periodic lattices."),
        ("special/", "Elementary and special functions with interval enclosures", "angles.py, trigonometric.py, exponential.py, hyperbolic.py, bessel.py, elliptic.py, zeta.py", "Proven range-enclosing trig, exp, log, Bessel J/Y/I, complete elliptic integrals, Riemann zeta."),
        ("analysis/", "Dual AD, symbolic expressions, quadrature, ODEs, Lohner", "calculus.py, slopes.py, symbolic.py, quadrature.py, kronrod.py, odes.py, lohner.py, series.py", "Exact automatic differentiation, symbolic manipulation, Gauss-Kronrod, Radau IIA, QR box enclosures."),
        ("spectral/", "Fourier analysis, statistics, Monte Carlo, sensitivity", "fft.py, statistics.py, montecarlo.py, sensitivity.py", "Radix-2/Bluestein FFT, weighted regression, jackknife/bootstrap, Markov-chain sampling, Sobol/local sensitivity."),
    ]
    rows_html = []
    for sub, title, key_files, role in subpackages:
        cnt = _count_py(ROOT / "mathematics" / sub.rstrip("/"))
        rows_html.append(
            f"<tr><td><code>mathematics/{escape(sub)}</code></td><td>{cnt}</td>"
            f"<td><span class=\"hi\">{escape(title)}</span><br>{escape(role)}</td>"
            f"<td><code>{escape(key_files)}</code></td></tr>"
        )

    body = f"""
    <div class="hero">
      <h1>Mathematics Layer (<code>mathematics/</code>)</h1>
      <p class="lead">
        Pure mathematical objects that know nothing about specific physical laws. Imports only Python's
        <code>math</code> module and itself ({metrics['math_py']} modules across six focused subpackages).
        Every numerical claim in the engine inherits its correctness from this foundation.
      </p>
    </div>

    <section class="block">
      <h2>1. Proven Quantities, Dimensions, and Refusal Gates</h2>
      <p>
        Standard floating-point code silently discards rounding error and mixes units. In
        <code>mathematics/core/</code>, every measurement is an immutable <code>Quantity</code> holding a nominal
        value, an outward-rounded interval <code>[lower, upper]</code>, and a six-dimensional SI exponent vector.
        Arithmetic switches between proven intervals and fast float64 explicitly per run via <code>core/numbers.py</code>.
      </p>
      <div class="figure-box">
        {svg_interval}
        <div class="figure-caption">Data flow from an outward-rounded Quantity through tri-state interval logic into A0.49 assumption enforcement.</div>
      </div>
    </section>

    <section class="block">
      <h2>2. Differentiation, Symbolic Derivation, and Enclosures</h2>
      <p>
        Because physical laws enter the engine as actions, Lagrangians, Hamiltonians, or PDE expressions,
        <code>mathematics/analysis/</code> supplies both symbolic differentiation and forward-mode nested
        <code>Dual</code> numbers that work seamlessly over interval <code>Quantity</code> objects.
      </p>
      <div class="figure-box">
        {svg_analysis}
        <div class="figure-caption">How symbolic expressions, dual numbers, quadrature, stiff ODEs, and Lohner QR boxes fit together.</div>
      </div>
    </section>

    <section class="block">
      <h2>3. Subpackage Guide &amp; Reading Order</h2>
      <p>
        Recommended reading order through the code: <code>core/quantity.py</code> &rarr; <code>core/numbers.py</code>
        &rarr; <code>geometry/vector.py</code> &rarr; <code>linalg/matrix.py</code> &rarr; <code>analysis/calculus.py</code>
        &rarr; <code>analysis/symbolic.py</code>. See also the theorem-level index in
        <a href="../project/mathematics_map.md">docs/project/mathematics_map.md</a>.
      </p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Subpackage</th><th>Modules</th><th>Mathematical Concepts</th><th>Key Files</th></tr>
          </thead>
          <tbody>
            {''.join(rows_html)}
          </tbody>
        </table>
      </div>
    </section>
"""
    return _page_shell("Mathematics", "mathematics.html", body)


def _build_physics(metrics: dict[str, Any]) -> str:
    svg_tree = """
<svg viewBox="0 0 960 360" width="960" height="360" role="img" aria-label="Two-axis theory tree and small parameters">
  <defs>
    <marker id="arr-p" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e"/>
    </marker>
  </defs>
  <rect x="8" y="8" width="944" height="344" rx="12" fill="#fbfaf7" stroke="#dad3c5"/>

  <!-- Root: Core Theory -->
  <rect x="355" y="24" width="250" height="54" rx="9" fill="#1d4e89"/>
  <text x="480" y="47" text-anchor="middle" font-size="14" font-weight="700" fill="#ffffff">Core Theory (QFT + GR)</text>
  <text x="480" y="66" text-anchor="middle" font-size="11.5" fill="#dbeafe">S = S_EH + S_SM (physics/theories/tree.py)</text>

  <!-- Level 2 -->
  <rect x="55" y="122" width="230" height="54" rx="9" fill="#e6eef7" stroke="#1d4e89" stroke-width="1.5"/>
  <text x="170" y="146" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1d4e89">Quantum Mechanics</text>
  <text x="170" y="164" text-anchor="middle" font-size="11.5" fill="#334155">Non-relativistic &amp; Dirac waves (T14, T16)</text>

  <rect x="365" y="122" width="230" height="54" rx="9" fill="#e4f3f1" stroke="#0f766e" stroke-width="1.5"/>
  <text x="480" y="146" text-anchor="middle" font-size="13.5" font-weight="700" fill="#0f766e">Classical Fields</text>
  <text x="480" y="164" text-anchor="middle" font-size="11.5" fill="#334155">GR + Maxwell + Continuum (T11, T13, T15)</text>

  <rect x="675" y="122" width="230" height="54" rx="9" fill="#f5ebf4" stroke="#6d2869" stroke-width="1.5"/>
  <text x="790" y="146" text-anchor="middle" font-size="13.5" font-weight="700" fill="#6d2869">Thermodynamics</text>
  <text x="790" y="164" text-anchor="middle" font-size="11.5" fill="#334155">Coarse-grained ensembles &amp; entropy (T12)</text>

  <!-- Level 3 -->
  <rect x="210" y="216" width="225" height="54" rx="9" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <text x="322" y="239" text-anchor="middle" font-size="13.5" font-weight="700" fill="#0f766e">Special Relativity</text>
  <text x="322" y="257" text-anchor="middle" font-size="11.5" fill="#334155">Flat Minkowski, fast v/c (T13b)</text>

  <rect x="520" y="216" width="235" height="54" rx="9" fill="#ffffff" stroke="#0f766e" stroke-width="1.5"/>
  <text x="637" y="239" text-anchor="middle" font-size="13.5" font-weight="700" fill="#0f766e">Post-Newtonian (1PN EIH)</text>
  <text x="637" y="257" text-anchor="middle" font-size="11.5" fill="#334155">Weak-field O(1/c&#178;) gravity (T15a)</text>

  <!-- Level 4 -->
  <rect x="315" y="294" width="215" height="46" rx="9" fill="#fbf1e1" stroke="#9a5b13" stroke-width="1.5"/>
  <text x="422" y="315" text-anchor="middle" font-size="13.5" font-weight="700" fill="#9a5b13">Newtonian Mechanics</text>
  <text x="422" y="331" text-anchor="middle" font-size="11" fill="#526071">v/c &#8810; 1, GM/rc&#178; &#8810; 1 (T0-T10)</text>

  <rect x="615" y="294" width="215" height="46" rx="9" fill="#fbf1e1" stroke="#9a5b13" stroke-width="1.5"/>
  <text x="722" y="315" text-anchor="middle" font-size="13.5" font-weight="700" fill="#9a5b13">Rigid Bodies</text>
  <text x="722" y="331" text-anchor="middle" font-size="11" fill="#526071">Zero elastic strain limit (T6-T8)</text>

  <!-- Edges with small parameters -->
  <line x1="410" y1="78" x2="220" y2="120" stroke="#0f766e" stroke-width="1.7" marker-end="url(#arr-p)"/>
  <text x="275" y="96" font-size="11" fill="#334155">v/c &#8594; 0, GM/rc&#178; &#8594; 0</text>

  <line x1="480" y1="78" x2="480" y2="120" stroke="#0f766e" stroke-width="1.7" marker-end="url(#arr-p)"/>
  <text x="488" y="103" font-size="11" fill="#334155">&#8463; / S &#8594; 0</text>

  <line x1="550" y1="78" x2="740" y2="120" stroke="#6d2869" stroke-width="1.7" stroke-dasharray="4 3" marker-end="url(#arr-p)"/>
  <text x="662" y="96" font-size="11" fill="#6d2869">1 / &#8730;N (coarse-grain)</text>

  <line x1="425" y1="176" x2="345" y2="214" stroke="#0f766e" stroke-width="1.7" marker-end="url(#arr-p)"/>
  <text x="310" y="198" font-size="11" fill="#334155">GM/rc&#178; &#8594; 0</text>

  <line x1="535" y1="176" x2="615" y2="214" stroke="#0f766e" stroke-width="1.7" marker-end="url(#arr-p)"/>
  <text x="588" y="198" font-size="11" fill="#334155">v/c, GM/rc&#178; small</text>

  <line x1="355" y1="270" x2="395" y2="292" stroke="#9a5b13" stroke-width="1.7" marker-end="url(#arr-p)"/>
  <text x="310" y="286" font-size="11" fill="#9a5b13">v/c &#8594; 0</text>

  <line x1="585" y1="270" x2="475" y2="292" stroke="#9a5b13" stroke-width="1.7" marker-end="url(#arr-p)"/>
  <text x="546" y="286" font-size="11" fill="#9a5b13">1/c&#178; &#8594; 0</text>

  <line x1="530" y1="317" x2="612" y2="317" stroke="#9a5b13" stroke-width="1.7" stroke-dasharray="4 3" marker-end="url(#arr-p)"/>
  <text x="542" y="309" font-size="11" fill="#9a5b13">strain &#8594; 0</text>
</svg>
"""

    svg_action = """
<svg viewBox="0 0 960 205" width="960" height="205" role="img" aria-label="Variational mechanics pipeline in physics/analytical">
  <defs>
    <marker id="arr-v" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4e89"/>
    </marker>
  </defs>
  <rect x="8" y="8" width="944" height="189" rx="12" fill="#fbfaf7" stroke="#dad3c5"/>

  <rect x="26" y="34" width="188" height="136" rx="9" fill="#e6eef7" stroke="#1d4e89" stroke-width="1.4"/>
  <text x="40" y="58" font-size="13.5" font-weight="700" fill="#1d4e89">Action S = &#8747; L dt</text>
  <text x="40" y="78" font-size="11.5" fill="#526071">analytical/lagrangian.py</text>
  <text x="40" y="104" font-size="12" fill="#1b222c">Takes any L(q, q&#775;, t)</text>
  <text x="40" y="122" font-size="12" fill="#1b222c">plus holonomic constraints</text>
  <text x="40" y="140" font-size="12" fill="#1b222c">and Rayleigh dissipation.</text>

  <line x1="214" y1="102" x2="246" y2="102" stroke="#1d4e89" stroke-width="1.8" marker-end="url(#arr-v)"/>

  <rect x="248" y="34" width="206" height="136" rx="9" fill="#e4f3f1" stroke="#0f766e" stroke-width="1.4"/>
  <text x="262" y="58" font-size="13.5" font-weight="700" fill="#0f766e">Legendre &amp; E-L Equations</text>
  <text x="262" y="78" font-size="11.5" fill="#526071">analytical/hamiltonian.py</text>
  <text x="262" y="104" font-size="12" fill="#1b222c">p = &#8706;L/&#8706;q&#775;, H = p&#183;q&#775; &#8722; L</text>
  <text x="262" y="122" font-size="12" fill="#1b222c">Derived by nested Dual AD</text>
  <text x="262" y="140" font-size="12" fill="#1b222c">with exact mass matrix M(q).</text>

  <line x1="454" y1="102" x2="486" y2="102" stroke="#1d4e89" stroke-width="1.8" marker-end="url(#arr-v)"/>

  <rect x="488" y="34" width="214" height="136" rx="9" fill="#fbf1e1" stroke="#9a5b13" stroke-width="1.4"/>
  <text x="502" y="58" font-size="13.5" font-weight="700" fill="#9a5b13">Integrators (integrators.py)</text>
  <text x="502" y="78" font-size="11.5" fill="#526071">Symplectic &amp; adaptive ladder</text>
  <text x="502" y="104" font-size="12" fill="#1b222c">&#8226; stormer_verlet (2nd, symp)</text>
  <text x="502" y="122" font-size="12" fill="#1b222c">&#8226; yoshida4 (4th, symp triple)</text>
  <text x="502" y="140" font-size="12" fill="#1b222c">&#8226; implicit_midpoint (2nd, A-stab)</text>
  <text x="502" y="158" font-size="12" fill="#1b222c">&#8226; rk4 (4th) &amp; rk45 (DP 5(4))</text>

  <line x1="702" y1="102" x2="734" y2="102" stroke="#1d4e89" stroke-width="1.8" marker-end="url(#arr-v)"/>

  <rect x="736" y="34" width="198" height="136" rx="9" fill="#f5ebf4" stroke="#6d2869" stroke-width="1.4"/>
  <text x="750" y="58" font-size="13.5" font-weight="700" fill="#6d2869">Noether &amp; Symplecticity</text>
  <text x="750" y="78" font-size="11.5" fill="#526071">symplectic_defect &amp; chaos.py</text>
  <text x="750" y="104" font-size="12" fill="#1b222c">Checks &#934;&#7488;&#937;&#934; = &#937; (A10.7),</text>
  <text x="750" y="122" font-size="12" fill="#1b222c">Liouville phase-loop area,</text>
  <text x="750" y="140" font-size="12" fill="#1b222c">and Noether drifts (A10.6).</text>
</svg>
"""

    domains = [
        ("kinematics/", "Tiers 0-1", "Position, velocity, acceleration, projectile motion, curvilinear T/N frames, empirical records."),
        ("dynamics/", "Tier 2", "Newton's second and third laws, inertial mass, free-body force balance."),
        ("energy/", "Tier 3", "Work, kinetic energy, conservative potentials, mechanical power, heat bath rise."),
        ("momentum/", "Tier 4", "Linear momentum, impulse, elastic and inelastic point-mass collisions."),
        ("gravitation/", "Tier 5", "Universal gravitation, two-body Kepler orbits, N-body potentials, tidal forces, bent inverse-power laws."),
        ("rotation/", "Tier 6", "Rigid-body kinematics, inertia tensors, torque, angular momentum, quaternions, gyroscopic precession."),
        ("collision/", "Tier 7", "Broad-phase AABB, narrow-phase GJK/SAT manifolds, Coulomb restitution impulses."),
        ("constraints/", "Tier 8", "Holonomic joints, revolute/distance constraints, Coulomb friction, Baumgarte/position projection."),
        ("oscillation/", "Tier 9", "Harmonic/anharmonic oscillators, coupled chains, normal modes, strings, driven resonance."),
        ("analytical/", "Tier 10", "Action principles, Euler-Lagrange, Hamilton/Legendre, Yoshida4/RK45/Verlet/Midpoint, Noether, chaos."),
        ("electromagnetism/", "Tiers 11a-11d", "Electrostatics, magnetostatics, induction, Yee FDTD radiation, Fresnel/Snell optics."),
        ("thermodynamics/", "Tier 12", "Hard-disc kinetic gases, Boltzmann entropy, canonical ensembles, 2D Ising model."),
        ("continuum/", "Tier 13a", "Elasticity, fluid stress tensors, Navier-Stokes balance laws, acoustic waves."),
        ("relativity/", "Tiers 13b, 15a-15d", "Minkowski spacetime, Lorentz boosts, Schwarzschild/Kerr geodesics, 1PN EIH, 3+1 ADM/BSSN."),
        ("quantum/", "Tiers 14a-14e, 16a-16c", "Schrodinger wavepackets, hydrogen spectrum, spin-1/2, exchange statistics, nuclear decay, Dirac/fine structure."),
        ("fields/", "Tiers 17a-17d", "QED processes, path-integral Monte Carlo, SU(N) lattice gauge actions, Standard Model couplings."),
        ("cosmology/", "Tiers 18a-18d", "Friedmann expansion, BBN nucleosynthesis, CMB recombination, linear structure growth."),
        ("stars/", "Tier 19", "Lane-Emden/TOV hydrostatic equilibrium, nuclear burning main sequence, stellar atmospheres."),
        ("theories/", "Cross-tier", "Two-axis theory tree (tree.py) and coarse-graining grid (grid.py) governing adaptive hand-offs."),
        ("assumptions/", "Tiers 0-19", "Registered A<tier>.<n> catalog specifying principles, limits, idealizations, and legal law bends."),
    ]
    dom_rows = []
    for sub, tier_span, desc in domains:
        cnt = _count_py(ROOT / "physics" / sub.rstrip("/"))
        dom_rows.append(
            f"<tr><td><code>physics/{escape(sub)}</code></td><td>{escape(tier_span)}</td>"
            f"<td>{cnt}</td><td>{escape(desc)}</td></tr>"
        )

    assump_rows = []
    for row in metrics["assumptions"]:
        bend = row.get("bend")
        bend_str = "yes" if (isinstance(bend, dict) and bend.get("bendable")) else "no"
        assump_rows.append(
            f"<tr><td><code>{escape(str(row.get('id') or ''))}</code></td><td>{escape(str(row.get('tier') or ''))}</td>"
            f"<td>{escape(str(row.get('kind') or ''))}</td><td>{escape(str(row.get('title') or ''))}</td>"
            f"<td>{escape(str(row.get('statement') or '')[:140])}</td><td>{bend_str}</td></tr>"
        )

    body = f"""
    <div class="hero">
      <h1>Physics Layer (<code>physics/</code>)</h1>
      <p class="lead">
        Physical laws organized by subject across {metrics['phys_py']} modules and 20 subpackages. Every module
        declares top-level <code>TIER = (number, "letter")</code> and imports zero later tiers or later-tier
        identifiers, preventing circular derivations from Newtonian mechanics up to QFT, general relativity, and stars.
      </p>
    </div>

    <section class="block">
      <h2>1. The Two-Axis Theory Tree</h2>
      <p>
        To connect Newtonian, relativistic, quantum, and thermal models in one hierarchy,
        <code>physics/theories/tree.py</code> and <code>grid.py</code> place each theory as an explicit
        asymptotic limit of a parent theory with a quantified small parameter. When a program declares
        <code>theory adaptive</code>, particles climb and descend these edges automatically.
      </p>
      <div class="figure-box">
        {svg_tree}
        <div class="figure-caption">Fundamental-limit edges (solid) and coarse-graining edges (dashed) encoded in physics/theories/.</div>
      </div>
    </section>

    <section class="block">
      <h2>2. Variational Mechanics &amp; Symplectic Integrators</h2>
      <p>
        <code>physics/analytical/</code> turns user-defined Lagrangians and Hamiltonians into numerical trajectories
        via automatic differentiation. The integrator registry spans 1st-order Euler, 2nd-order symplectic Verlet
        and A-stable Implicit Midpoint, 4th-order triple-jump symplectic <code>yoshida4</code>, classical <code>rk4</code>,
        and adaptive Dormand-Prince 5(4) <code>rk45</code>.
      </p>
      <div class="figure-box">
        {svg_action}
        <div class="figure-caption">Pipeline from an arbitrary action functional to verified symplectic phase-space evolution.</div>
      </div>
    </section>

    <section class="block">
      <h2>3. Domain Subpackages (Tiers 0 to 19)</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Package</th><th>Tier Span</th><th>Modules</th><th>Physical Scope</th></tr></thead>
          <tbody>{''.join(dom_rows)}</tbody>
        </table>
      </div>
    </section>

    <section class="block">
      <h2>4. Live Registered Assumptions ({len(metrics['assumptions'])} entries)</h2>
      <p>
        Every idealization, regime limit, and fundamental law has a unique <code>A&lt;tier&gt;.&lt;n&gt;</code>
        identifier enforced on the exact line where code relies on it. Filter the complete live catalog below.
      </p>
      <div class="search-bar">
        <input id="assump-filter" type="search" placeholder="Filter assumptions by ID (e.g. A10.9), tier, kind, or keyword...">
        <span id="assump-count" class="search-count"></span>
      </div>
      <div class="table-wrap" style="max-height: 440px; overflow-y: auto;">
        <table id="assump-table">
          <thead><tr><th>ID</th><th>Tier</th><th>Kind</th><th>Title</th><th>Statement</th><th>Bend</th></tr></thead>
          <tbody>{''.join(assump_rows)}</tbody>
        </table>
      </div>
    </section>
"""
    script = FILTER_JS + "<script>bindTableFilter('assump-filter','assump-table','assump-count');</script>"
    return _page_shell("Physics", "physics.html", body, extra_script=script)


def _build_simulation(metrics: dict[str, Any]) -> str:
    svg_worldstate = """
<svg viewBox="0 0 960 300" width="960" height="300" role="img" aria-label="WorldState and composite pure-Python solver architecture">
  <defs>
    <marker id="arr-s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#9a5b13"/>
    </marker>
  </defs>
  <rect x="8" y="8" width="944" height="284" rx="12" fill="#fbfaf7" stroke="#dad3c5"/>

  <!-- Left: Solver Terms -->
  <rect x="26" y="28" width="236" height="44" rx="8" fill="#e6eef7" stroke="#1d4e89"/>
  <text x="38" y="47" font-size="12.5" font-weight="700" fill="#1d4e89">ActionTerm / ActionSystem</text>
  <text x="38" y="63" font-size="11" fill="#334155">Yoshida4, RK45, Verlet + emitted-py</text>

  <rect x="26" y="82" width="236" height="44" rx="8" fill="#e4f3f1" stroke="#0f766e"/>
  <text x="38" y="101" font-size="12.5" font-weight="700" fill="#0f766e">FluidProjection &amp; AcousticTerm</text>
  <text x="38" y="117" font-size="11" fill="#334155">2D Navier-Stokes &amp; Acoustic Waves</text>

  <rect x="26" y="136" width="236" height="44" rx="8" fill="#e4f3f1" stroke="#0f766e"/>
  <text x="38" y="155" font-size="12.5" font-weight="700" fill="#0f766e">FieldEquation, Quantum &amp; Dirac</text>
  <text x="38" y="171" font-size="11" fill="#334155">Newton-GMRES, 1D/2D C-N, Eigen/HF</text>

  <rect x="26" y="190" width="236" height="44" rx="8" fill="#f5ebf4" stroke="#6d2869"/>
  <text x="38" y="209" font-size="12.5" font-weight="700" fill="#6d2869">EnsembleTerm &amp; SpacetimeTerm</text>
  <text x="38" y="225" font-size="11" fill="#334155">SU(3)/Higgs MC &amp; 3+1 BSSN AMR</text>

  <rect x="26" y="242" width="236" height="36" rx="8" fill="#fbf1e1" stroke="#9a5b13"/>
  <text x="38" y="264" font-size="12.5" font-weight="700" fill="#9a5b13">CouplingTerm (Two-Way Default)</text>

  <!-- Center: WorldState + WorldRunner -->
  <rect x="330" y="42" width="286" height="218" rx="12" fill="#ffffff" stroke="#9a5b13" stroke-width="2"/>
  <text x="473" y="69" text-anchor="middle" font-size="15" font-weight="700" fill="#9a5b13">WorldState &amp; WorldRunner</text>
  <text x="473" y="88" text-anchor="middle" font-size="11.5" fill="#526071">simulation/solvers/state.py</text>
  <rect x="350" y="102" width="246" height="76" rx="7" fill="#fbf1e1"/>
  <text x="362" y="122" font-size="12" fill="#1b222c">&#8226; coords, velocities, masses</text>
  <text x="362" y="140" font-size="12" fill="#1b222c">&#8226; fields (FieldSlot grid arrays)</text>
  <text x="362" y="158" font-size="12" fill="#1b222c">&#8226; scalars (ODE/DAE) &amp; reservoirs</text>
  <text x="350" y="199" font-size="12" fill="#1b222c">Splitting: Lie-Trotter (1st) or</text>
  <text x="350" y="217" font-size="12" fill="#1b222c">symmetric Strang (2nd order).</text>
  <text x="350" y="241" font-size="11.5" font-weight="600" fill="#0f766e">+ regime_check() validity guard</text>

  <!-- Arrows left -> center -->
  <line x1="262" y1="50" x2="328" y2="108" stroke="#9a5b13" stroke-width="1.6" marker-end="url(#arr-s)"/>
  <line x1="262" y1="104" x2="328" y2="132" stroke="#9a5b13" stroke-width="1.6" marker-end="url(#arr-s)"/>
  <line x1="262" y1="158" x2="328" y2="158" stroke="#9a5b13" stroke-width="1.6" marker-end="url(#arr-s)"/>
  <line x1="262" y1="212" x2="328" y2="188" stroke="#9a5b13" stroke-width="1.6" marker-end="url(#arr-s)"/>
  <line x1="262" y1="260" x2="328" y2="218" stroke="#9a5b13" stroke-width="1.6" marker-end="url(#arr-s)"/>

  <!-- Right: Outputs & Evidence -->
  <line x1="616" y1="104" x2="682" y2="74" stroke="#9a5b13" stroke-width="1.8" marker-end="url(#arr-s)"/>
  <line x1="616" y1="152" x2="682" y2="152" stroke="#9a5b13" stroke-width="1.8" marker-end="url(#arr-s)"/>
  <line x1="616" y1="202" x2="682" y2="228" stroke="#9a5b13" stroke-width="1.8" marker-end="url(#arr-s)"/>

  <rect x="684" y="34" width="248" height="72" rx="9" fill="#e6eef7" stroke="#1d4e89"/>
  <text x="700" y="58" font-size="13" font-weight="700" fill="#1d4e89">Scientific Export (exporters.py)</text>
  <text x="700" y="77" font-size="12" fill="#1b222c">CSV tables, NumPy .npy v1.0,</text>
  <text x="700" y="95" font-size="12" fill="#1b222c">VTK Structured Points (.vtk)</text>

  <rect x="684" y="116" width="248" height="72" rx="9" fill="#e4f3f1" stroke="#0f766e"/>
  <text x="700" y="140" font-size="13" font-weight="700" fill="#0f766e">Evidence Verdict (epistemic/)</text>
  <text x="700" y="159" font-size="12" fill="#1b222c">Quadrature model error vs 112</text>
  <text x="700" y="177" font-size="12" fill="#1b222c">datasets: 3&#963; agrees, 5&#963; disagrees</text>

  <rect x="684" y="198" width="248" height="72" rx="9" fill="#f5ebf4" stroke="#6d2869"/>
  <text x="700" y="222" font-size="13" font-weight="700" fill="#6d2869">PES1 Streaming &amp; Workbench</text>
  <text x="700" y="241" font-size="12" fill="#1b222c">Binary PES1 frame codec for</text>
  <text x="700" y="259" font-size="12" fill="#1b222c">browser UI &amp; PySide6 sandbox</text>
</svg>
"""

    subpackages = [
        ("solvers/", "General pure-Python numerical solvers across all domains", "state.py, action_world.py, acoustics.py, fluid_projection.py, quantum.py, dirac.py, eigen_solver.py, qft_rg.py, field_equation.py, gauge_ensemble.py, spacetime_evolved.py"),
        ("language/", "8-stage .scene compiler (frontend, checker, lowering, codegen, analysis, tables)", "pipeline.py, frontend/, checker/, lowering/, codegen/, analysis/, tables/"),
        ("api/", "Public SDK, CLI, MCP server, HTTP/PES1 workbench, sweeps, fit_scene, assumption explorer, exporters, RLVR verifier", "sdk.py, cli.py, mcp_server.py, server.py, sweep.py, fitting.py, assumptions_explorer.py, exporters.py, verifier.py"),
        ("numrel/", "Pure-Python 3+1 BSSN numerical relativity kernels (AMR, puncture BBH, Valencia GRHD)", "bssn_core.py, hydro.py, punctures.py, diagnostics.py, particles.py, spacetime.py, refine.py"),
        ("observables/", "Trajectory, energy, spectrum, fluid, quantum, and film readings", "readings.py, energy_readings.py, mechanics_readings.py, film_readings.py"),
        ("mechanics/", "Lagrangian records, collision handling, rigid bodies, constraints", "lagrangian_systems.py, constraints.py, rigid_body.py"),
        ("spacetime/", "Geodesics, gravitational lensing, post-Newtonian orbits, Neptune ephemeris", "geodesics.py, neptune.py"),
        ("epistemic/", "Empirical comparison engine (3-sigma/5-sigma), model errors, provenance", "data.py, provenance.py"),
        ("mixins/", "Modular Scene capabilities split out of scene.py", "constraints.py, charges_and_springs.py, lagrangian.py, relativity.py"),
        ("presets/", "279 cut-over pedagogical presets built from worlds/tier0-7 + 592 explainers", "explainers/*.md, saved/*.json"),
        ("datasets/", f"{len(metrics['datasets'])} cited primary-source experimental datasets with standard uncertainties", "files/*, __init__.py"),
        ("tier_assumptions/", "Per-tier scene assumption guards wired into enforcement", "tier0.py .. tier19.py"),
    ]
    rows = []
    for sub, role, files in subpackages:
        cnt = _count_py(ROOT / "simulation" / sub.rstrip("/"))
        rows.append(
            f"<tr><td><code>simulation/{escape(sub)}</code></td><td>{cnt}</td>"
            f"<td>{escape(role)}</td><td><code>{escape(files)}</code></td></tr>"
        )

    body = f"""
    <div class="hero">
      <h1>Simulation &amp; General Solvers (<code>simulation/</code>)</h1>
      <p class="lead">
        Compiles declarative <code>.scene</code> worlds, drives general pure-Python numerical solvers across
        arbitrary initial and boundary conditions, composes multi-physics subsystems on one clock, and checks
        predictions against {len(metrics['datasets'])} cited experimental datasets.
      </p>
    </div>

    <section class="block">
      <h2>1. Composite Multi-Physics Architecture</h2>
      <p>
        Every solver family plugs into one shared <code>WorldState</code> through a lightweight <code>Term</code>
        adapter. <code>WorldRunner</code> advances coupled terms with Lie-Trotter or symmetric Strang splitting
        and checks validity margins against the theory tree.
      </p>
      <div class="figure-box">
        {svg_worldstate}
        <div class="figure-caption">Unified WorldState, composable solver terms, bidirectional couplings, and scientific/epistemic outputs.</div>
      </div>
    </section>

    <section class="block">
      <h2>2. General Pure-Python Solver Suite</h2>
      <div class="grid-3">
        <div class="card">
          <div class="meta">simulation/solvers/action_world.py</div>
          <h3>Arbitrary Action Mechanics</h3>
          <p>Compiles general particle, constraint, and field-coupled Lagrangians into Verlet, <code>yoshida4</code>, <code>rk45</code>, or straight-line outward-rounded Python interval code.</p>
        </div>
        <div class="card">
          <div class="meta">simulation/solvers/fluid_projection.py &amp; acoustics.py</div>
          <h3>2D Navier-Stokes &amp; Acoustics</h3>
          <p>Chorin projection with semi-Lagrangian or upwind advection and PCG pressure Poisson solver, plus 1D/2D acoustic FDTD wave solvers with PCM WAV audio sonification.</p>
        </div>
        <div class="card">
          <div class="meta">simulation/solvers/quantum.py, dirac.py &amp; eigen_solver.py</div>
          <h3>Quantum, Dirac &amp; Hartree-Fock</h3>
          <p>Unitary 1D/2D Crank-Nicolson Schrodinger waves, 1+1D split-step Dirac &amp; Pauli spin solvers, and Sturm-Liouville / Helium Hartree-Fock SCF eigensolvers.</p>
        </div>
        <div class="card">
          <div class="meta">simulation/solvers/field_equation.py &amp; qft_rg.py</div>
          <h3>Stiff PDEs, QFT RG &amp; Casimir</h3>
          <p>Symbolic multi-component PDE system with explicit RK4 and stiff Newton-GMRES implicit midpoint, plus 2-loop QED/QCD RG flow and Abel-regulated Casimir sums.</p>
        </div>
        <div class="card">
          <div class="meta">simulation/solvers/gauge_ensemble.py</div>
          <h3>Lattice Gauge &amp; Higgs Monte Carlo</h3>
          <p>Pure-Python Metropolis/heat-bath sampler for Z2, U(1), SU(2), SU(3), and Gauge-Higgs actions on arbitrary 2D-4D periodic lattices with jackknife error bars.</p>
        </div>
        <div class="card">
          <div class="meta">simulation/solvers/spacetime_evolved.py</div>
          <h3>3+1 BSSN AMR &amp; GRHD Spacetime</h3>
          <p>Pure-Python BSSN-OK evolution with Berger-Oliger adaptive mesh refinement, moving-puncture black-hole binary initial data, and Valencia conservative GRHD hydrodynamics.</p>
        </div>
      </div>
    </section>

    <section class="block">
      <h2>3. Subpackage Inventory ({metrics['sim_py']} modules)</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Subpackage</th><th>Py Modules</th><th>Role</th><th>Key Entry Points</th></tr></thead>
          <tbody>{''.join(rows)}</tbody>
        </table>
      </div>
    </section>
"""
    return _page_shell("Simulation", "simulation.html", body)


def _build_language(tables: dict[str, Any]) -> str:
    svg_pipeline = """
<svg viewBox="0 0 980 180" width="980" height="180" role="img" aria-label="Eight-stage .scene compiler pipeline">
  <defs>
    <marker id="arr-l" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4e89"/>
    </marker>
  </defs>
  <rect x="6" y="6" width="968" height="168" rx="12" fill="#fbfaf7" stroke="#dad3c5"/>

  <rect x="20" y="34" width="102" height="112" rx="8" fill="#e6eef7" stroke="#1d4e89"/>
  <text x="71" y="62" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1d4e89">1. Lex</text>
  <text x="71" y="83" text-anchor="middle" font-size="11" fill="#334155">tokens, SI</text>
  <text x="71" y="99" text-anchor="middle" font-size="11" fill="#334155">literals</text>
  <text x="71" y="128" text-anchor="middle" font-size="10.5" fill="#9a5b13">E1xx</text>

  <line x1="122" y1="90" x2="138" y2="90" stroke="#1d4e89" stroke-width="1.6" marker-end="url(#arr-l)"/>

  <rect x="140" y="34" width="102" height="112" rx="8" fill="#e6eef7" stroke="#1d4e89"/>
  <text x="191" y="62" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1d4e89">2. Parse</text>
  <text x="191" y="83" text-anchor="middle" font-size="11" fill="#334155">rows, slots,</text>
  <text x="191" y="99" text-anchor="middle" font-size="11" fill="#334155">expressions</text>
  <text x="191" y="128" text-anchor="middle" font-size="10.5" fill="#9a5b13">E2xx</text>

  <line x1="242" y1="90" x2="258" y2="90" stroke="#1d4e89" stroke-width="1.6" marker-end="url(#arr-l)"/>

  <rect x="260" y="34" width="102" height="112" rx="8" fill="#e4f3f1" stroke="#0f766e"/>
  <text x="311" y="62" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0f766e">3. Link</text>
  <text x="311" y="83" text-anchor="middle" font-size="11" fill="#334155">parts/, lets,</text>
  <text x="311" y="99" text-anchor="middle" font-size="11" fill="#334155">names</text>
  <text x="311" y="128" text-anchor="middle" font-size="10.5" fill="#9a5b13">E3xx</text>

  <line x1="362" y1="90" x2="378" y2="90" stroke="#1d4e89" stroke-width="1.6" marker-end="url(#arr-l)"/>

  <rect x="380" y="34" width="108" height="112" rx="8" fill="#e4f3f1" stroke="#0f766e"/>
  <text x="434" y="62" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0f766e">4. Check</text>
  <text x="434" y="83" text-anchor="middle" font-size="11" fill="#334155">SI dims, tier,</text>
  <text x="434" y="99" text-anchor="middle" font-size="11" fill="#334155">assumptions</text>
  <text x="434" y="128" text-anchor="middle" font-size="10.5" fill="#9a5b13">E4xx-E6xx</text>

  <line x1="488" y1="90" x2="504" y2="90" stroke="#1d4e89" stroke-width="1.6" marker-end="url(#arr-l)"/>

  <rect x="506" y="34" width="104" height="112" rx="8" fill="#fbf1e1" stroke="#9a5b13"/>
  <text x="558" y="62" text-anchor="middle" font-size="12.5" font-weight="700" fill="#9a5b13">5. Lower</text>
  <text x="558" y="83" text-anchor="middle" font-size="11" fill="#334155">Action IR,</text>
  <text x="558" y="99" text-anchor="middle" font-size="11" fill="#334155">Fields, PDE</text>
  <text x="558" y="128" text-anchor="middle" font-size="10.5" fill="#9a5b13">E7xx</text>

  <line x1="610" y1="90" x2="626" y2="90" stroke="#1d4e89" stroke-width="1.6" marker-end="url(#arr-l)"/>

  <rect x="628" y="34" width="104" height="112" rx="8" fill="#fbf1e1" stroke="#9a5b13"/>
  <text x="680" y="62" text-anchor="middle" font-size="12.5" font-weight="700" fill="#9a5b13">6. Emit</text>
  <text x="680" y="83" text-anchor="middle" font-size="11" fill="#334155">Python</text>
  <text x="680" y="99" text-anchor="middle" font-size="11" fill="#334155">nextafter</text>
  <text x="680" y="128" text-anchor="middle" font-size="10.5" fill="#0f766e">interval IR</text>

  <line x1="732" y1="90" x2="748" y2="90" stroke="#1d4e89" stroke-width="1.6" marker-end="url(#arr-l)"/>

  <rect x="750" y="34" width="100" height="112" rx="8" fill="#f5ebf4" stroke="#6d2869"/>
  <text x="800" y="62" text-anchor="middle" font-size="12.5" font-weight="700" fill="#6d2869">7. Run</text>
  <text x="800" y="83" text-anchor="middle" font-size="11" fill="#334155">watches,</text>
  <text x="800" y="99" text-anchor="middle" font-size="11" fill="#334155">asks, PES1</text>
  <text x="800" y="128" text-anchor="middle" font-size="10.5" fill="#9a5b13">E8xx-E9xx</text>

  <line x1="850" y1="90" x2="866" y2="90" stroke="#1d4e89" stroke-width="1.6" marker-end="url(#arr-l)"/>

  <rect x="868" y="34" width="94" height="112" rx="8" fill="#f5ebf4" stroke="#6d2869"/>
  <text x="915" y="62" text-anchor="middle" font-size="12.5" font-weight="700" fill="#6d2869">8. Audit</text>
  <text x="915" y="83" text-anchor="middle" font-size="11" fill="#334155">Noether,</text>
  <text x="915" y="99" text-anchor="middle" font-size="11" fill="#334155">3&#963;/5&#963; check</text>
  <text x="915" y="128" text-anchor="middle" font-size="10.5" fill="#0f766e">RLVR score</text>
</svg>
"""

    unit_rows = []
    for u in tables["units"]:
        unit_rows.append(
            f"<tr><td><code>{escape(str(u.get('name', '')))}</code></td>"
            f"<td>{escape(str(u.get('name_text', '')))}</td>"
            f"<td><code>{escape(_format_dim(u.get('dimension', {})))}</code></td>"
            f"<td>{escape(str(u.get('kind', '')))}</td>"
            f"<td><code>{escape(str(u.get('scale', '')))}</code></td>"
            f"<td>{escape(str(u.get('source', '')))}</td></tr>"
        )

    fn_rows = []
    for fn in tables["functions"]:
        args_fmt = ", ".join(f"{a.get('name')}: {a.get('type')}" for a in fn.get("args", []))
        fn_rows.append(
            f"<tr><td><code>{escape(str(fn.get('name', '')))}({escape(args_fmt)})</code></td>"
            f"<td><code>{escape(str(fn.get('result', '')))}</code></td>"
            f"<td>{escape(str(fn.get('tier', '')))}</td>"
            f"<td><code>{escape(str(fn.get('assumption', '')))}</code></td>"
            f"<td><code>{escape(str(fn.get('example', '')))}</code></td></tr>"
        )

    construct_rows = []
    for c in tables["constructs"]:
        forms = "; ".join(c.get("forms", ()))
        sem = str(c.get("semantics", "")).strip().splitlines()[0] if c.get("semantics") else ""
        construct_rows.append(
            f"<tr><td><code>{escape(str(c.get('word', '')))}</code></td>"
            f"<td>{escape(str(c.get('tier', '')))}</td>"
            f"<td><code>{escape(str(c.get('assumption', '')))}</code></td>"
            f"<td><code>{escape(forms[:90])}</code></td>"
            f"<td>{escape(sem[:170])}</td></tr>"
        )

    code_rows = []
    for err in tables["codes"]:
        code_rows.append(
            f"<tr><td><code>{escape(str(err.get('code', '')))}</code></td>"
            f"<td>{escape(str(err.get('phase', '')))}</td>"
            f"<td>{escape(str(err.get('message', '')))}</td>"
            f"<td>{escape(str(err.get('help', '')))}</td></tr>"
        )

    stage_explorer_html, stage_explorer_js = language_explorer.build_stage_explorer_section()

    body = f"""
    <div class="hero">
      <h1>The <code>.scene</code> Language Specification &amp; Per-Stage Explorer</h1>
      <p class="lead">
        A dimensionally typed, declarative physics programming language compiled to verified interval code
        (pure-Python outward-rounded binary64 intervals). Every literal carries explicit SI units, every construct cites its
        registered assumption, and every experiment states its empirical evidence or explicit idealization.
      </p>
      <p style="margin-top: 12px; font-size: 14px;">
        Companion pages:
        <a href="codebase.html#file=simulation%2Flanguage%2Fpipeline.py">Inspect Compiler Code</a> &middot;
        <a href="../language/pipeline.html">Standalone Pipeline Diagram</a> &middot;
        <a href="../language/specification.md">Full Formal Specification (Markdown)</a> &middot;
        <a href="../language/tutorial/README.md">9-Chapter Tutorial</a>
      </p>
    </div>

    {stage_explorer_html}

    <section class="block">
      <h2>2. Pipeline Architecture Diagram</h2>
      <div class="figure-box">
        {svg_pipeline}
        <div class="figure-caption">Every .scene file passes through eight deterministic stages; any error halts with an exact line/column diagnostic.</div>
      </div>
    </section>

    <section class="block">
      <h2>3. Additional Annotated Patterns</h2>
      <div class="grid-2">
        <div class="card">
          <h3>Symplectic 4th-Order Action World (<code>yoshida4</code>)</h3>
          <pre><code>scene "Harmonic Oscillator (Yoshida4)"
  no_evidence "analytic cosine check: x(t) = cos(t)"

tier 10
axes 1
step 0.04 s
theory newtonian
  integrator yoshida4

let k = 1 N/m

body Bob
  mass 1 kg
  place 1 m
  velocity 0 m/s

potential spring = 0.5 * k * Bob.x^2

stop at 6.283185307179586 s
ask Bob.x at 1 s as "x_at_1s"</code></pre>
        </div>
        <div class="card">
          <h3>Adaptive Theory Handover &amp; Adaptive RK45</h3>
          <pre><code>scene "Fast Probe Handover"
  description "Starts Newtonian and upgrades to special relativity."
  no_evidence "regime handover demonstration"

tier 10
axes 2
step 0.001 s
theory adaptive
  precision 0.01
  integrator rk45

body Probe
  mass 1000 kg
  place (0 m, 0 m)
  velocity (0 m/s, 0 m/s)

potential push = dot((-1e11 N, 0 N), Probe)

stop at 0.5 s
ask Probe.v at 0.5 s as "v_final"</code></pre>
        </div>
      </div>
    </section>

    <section class="block">
      <h2>4. Authoritative EBNF Grammar</h2>
      <p>Loaded live from <code>simulation/language/tables/grammar.ebnf</code>.</p>
      <pre><code>{escape(tables['grammar'].strip())}</code></pre>
    </section>

    <section class="block">
      <h2>5. Language Constructs ({len(tables['constructs'])} rows)</h2>
      <div class="search-bar">
        <input id="c-filter" type="search" placeholder="Search constructs (e.g. theory, potential, field, density, bend, gauge)...">
        <span id="c-count" class="search-count"></span>
      </div>
      <div class="table-wrap" style="max-height: 430px; overflow-y: auto;">
        <table id="c-table">
          <thead><tr><th>Keyword</th><th>Tier</th><th>Assumption</th><th>Forms</th><th>Semantics</th></tr></thead>
          <tbody>{''.join(construct_rows)}</tbody>
        </table>
      </div>
    </section>

    <section class="block">
      <h2>6. SI Units ({len(tables['units'])}) &amp; Built-in Functions ({len(tables['functions'])})</h2>
      <div class="grid-2">
        <div>
          <h3>SI Unit Literals (<code>units.toml</code>)</h3>
          <div class="table-wrap" style="max-height: 380px; overflow-y: auto;">
            <table>
              <thead><tr><th>Unit</th><th>Name</th><th>Dim</th><th>Kind</th><th>Scale</th><th>Source</th></tr></thead>
              <tbody>{''.join(unit_rows)}</tbody>
            </table>
          </div>
        </div>
        <div>
          <h3>Built-in Functions (<code>functions.toml</code>)</h3>
          <div class="table-wrap" style="max-height: 380px; overflow-y: auto;">
            <table>
              <thead><tr><th>Signature</th><th>Result</th><th>Tier</th><th>ID</th><th>Example</th></tr></thead>
              <tbody>{''.join(fn_rows)}</tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="block">
      <h2>7. Diagnostic &amp; Error Codes ({len(tables['codes'])} codes)</h2>
      <div class="search-bar">
        <input id="e-filter" type="search" placeholder="Search diagnostic codes (e.g. E401, lexical, unit, tier, evidence)...">
        <span id="e-count" class="search-count"></span>
      </div>
      <div class="table-wrap" style="max-height: 400px; overflow-y: auto;">
        <table id="e-table">
          <thead><tr><th>Code</th><th>Phase</th><th>Diagnostic Message</th><th>Help</th></tr></thead>
          <tbody>{''.join(code_rows)}</tbody>
        </table>
      </div>
    </section>
"""
    script = (
        stage_explorer_js
        + FILTER_JS
        + "<script>bindTableFilter('c-filter','c-table','c-count');"
        + "bindTableFilter('e-filter','e-table','e-count');</script>"
    )
    return _page_shell(".scene Language", "language.html", body, extra_script=script)


def _build_simulation_and_ai(metrics: dict[str, Any]) -> str:
    svg_rlvr = """
<svg viewBox="0 0 960 280" width="960" height="280" role="img" aria-label="Small-model SFT, RLVR, and MCP self-repair pipeline">
  <defs>
    <marker id="arr-ai" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#6d2869"/>
    </marker>
  </defs>
  <rect x="8" y="8" width="944" height="264" rx="12" fill="#fbfaf7" stroke="#dad3c5"/>

  <!-- Stage 1 -->
  <rect x="24" y="34" width="200" height="148" rx="9" fill="#e6eef7" stroke="#1d4e89" stroke-width="1.5"/>
  <text x="38" y="58" font-size="13.5" font-weight="700" fill="#1d4e89">1. Corpus Export</text>
  <text x="38" y="77" font-size="11" fill="#526071">export_training_data.py</text>
  <text x="38" y="102" font-size="12" fill="#1b222c">&#8226; 469 standalone worlds</text>
  <text x="38" y="120" font-size="12" fill="#1b222c">&#8226; 295 preset explainers</text>
  <text x="38" y="138" font-size="12" fill="#1b222c">&#8226; Live EBNF grammar prompt</text>
  <text x="38" y="156" font-size="12" fill="#1b222c">&#8594; sft_*.jsonl + rlvr_tasks</text>

  <line x1="224" y1="108" x2="254" y2="108" stroke="#6d2869" stroke-width="1.8" marker-end="url(#arr-ai)"/>

  <!-- Stage 2 -->
  <rect x="256" y="34" width="200" height="148" rx="9" fill="#e4f3f1" stroke="#0f766e" stroke-width="1.5"/>
  <text x="270" y="58" font-size="13.5" font-weight="700" fill="#0f766e">2. Small Model SFT</text>
  <text x="270" y="77" font-size="11" fill="#526071">1.5B - 8B coder base + LoRA</text>
  <text x="270" y="102" font-size="12" fill="#1b222c">&#8226; Learns .scene grammar,</text>
  <text x="270" y="120" font-size="12" fill="#1b222c">  SI units, and tier rules</text>
  <text x="270" y="138" font-size="12" fill="#1b222c">&#8226; Augment with parameter</text>
  <text x="270" y="156" font-size="12" fill="#1b222c">  &amp; integrator variations</text>

  <line x1="456" y1="108" x2="486" y2="108" stroke="#6d2869" stroke-width="1.8" marker-end="url(#arr-ai)"/>

  <!-- Stage 3 -->
  <rect x="488" y="34" width="214" height="148" rx="9" fill="#fbf1e1" stroke="#9a5b13" stroke-width="1.5"/>
  <text x="502" y="58" font-size="13.5" font-weight="700" fill="#9a5b13">3. RLVR / GRPO Oracle</text>
  <text x="502" y="77" font-size="11" fill="#526071">score_scene_candidate()</text>
  <text x="502" y="102" font-size="12" fill="#1b222c">+0.20 Lex &amp; parse (E1/E2)</text>
  <text x="502" y="120" font-size="12" fill="#1b222c">+0.30 SI units &amp; tiers</text>
  <text x="502" y="138" font-size="12" fill="#1b222c">+0.25 Run &amp; interval emit</text>
  <text x="502" y="156" font-size="12" fill="#1b222c">+0.25 Conservation &amp; 3&#963;</text>

  <line x1="702" y1="108" x2="732" y2="108" stroke="#6d2869" stroke-width="1.8" marker-end="url(#arr-ai)"/>

  <!-- Stage 4 -->
  <rect x="734" y="34" width="202" height="148" rx="9" fill="#f5ebf4" stroke="#6d2869" stroke-width="1.5"/>
  <text x="748" y="58" font-size="13.5" font-weight="700" fill="#6d2869">4. MCP Self-Repair Loop</text>
  <text x="748" y="77" font-size="11" fill="#526071">physics_verify_candidate</text>
  <text x="748" y="102" font-size="12" fill="#1b222c">&#8226; Small model drafts .scene</text>
  <text x="748" y="120" font-size="12" fill="#1b222c">&#8226; MCP returns exact E-codes</text>
  <text x="748" y="138" font-size="12" fill="#1b222c">&#8226; 1-3 repair turns yield</text>
  <text x="748" y="156" font-size="12" fill="#1b222c">  verified, runnable code</text>

  <!-- Feedback arc -->
  <path d="M 835 182 L 835 232 L 595 232 L 595 184" fill="none" stroke="#6d2869" stroke-width="1.6" stroke-dasharray="5 3" marker-end="url(#arr-ai)"/>
  <text x="715" y="250" text-anchor="middle" font-size="12" fill="#6d2869">Deterministic repair_feedback (code, line, message, help) drives both GRPO rollouts and live MCP repair</text>
</svg>
"""

    body = f"""
    <div class="hero">
      <h1>Practical Simulation, Packaging, MCP &amp; Small-Model Training</h1>
      <p class="lead">
        Using <code>physics-engine</code> as an installable scientific simulation package (sweeps, high-order
        symplectic/adaptive integrators, ParaView VTK and NumPy .npy export) and as a deterministic compiler
        oracle for training small specialized models to generate verified <code>.scene</code> programs.
      </p>
    </div>

    <section class="block">
      <h2>1. Packaging &amp; Installation</h2>
      <p>
        <code>pyproject.toml</code> packages <code>physics_engine</code>, <code>mathematics</code>,
        <code>physics</code>, and <code>simulation</code> (including language tables, pure-Python numerical relativity
        solvers, primary-source datasets, and preset explainers) with zero mandatory runtime dependencies.
      </p>
      <pre><code># Core install (stdlib only, installs `world` and `physics-mcp` commands)
pip install -e .

# Build a standalone wheel
python3 -m pip wheel --no-deps --no-build-isolation -w dist/ .

# Optional extras: desktop PySide6 sandbox and test/format tools
pip install -e ".[viz]"
pip install -e ".[dev]"
pip install -e ".[all]"</code></pre>
    </section>

    <section class="block">
      <h2>2. Practical Scientific Simulation Workflows</h2>
      <div class="grid-2">
        <div class="card">
          <h3>Step-Size Convergence &amp; Parameter Sweeps</h3>
          <pre><code>import physics_engine as pe

src = open("worlds/general/DAMPED_OSCILLATOR.scene").read()
report = pe.sweep_scene(src, "step", ["0.004 s", "0.002 s", "0.001 s"])
print("Richardson order:", report.convergence_order())
report.to_csv("oscillator_convergence.csv")</code></pre>
          <p>Works from the CLI as <code>world sweep FILE.scene --param step --values "0.004 s,0.002 s,0.001 s" --csv out.csv</code>.</p>
        </div>
        <div class="card">
          <h3>ParaView VTK &amp; NumPy <code>.npy</code> Field Export</h3>
          <pre><code>import physics_engine as pe

sim = pe.FluidProjection2D.lid_cavity(32, 32, nu=0.01, u_lid=1.0)
sim.step(dt=0.005, steps=100)
pe.export_vtk(
    "cavity.vtk",
    {{"vorticity": sim.vorticity(), "pressure": sim.pressure_field()}},
    shape=(sim.ny, sim.nx),
    spacing=(sim.dx, sim.dy, 1.0),
)
pe.export_npy("cavity_vorticity.npy", sim.vorticity(), shape=(sim.ny, sim.nx))</code></pre>
          <p>Zero-dependency IEEE-754 binary64 <code>.npy</code> v1.0 and VTK Legacy <code>STRUCTURED_POINTS</code> writers load straight into ParaView, VisIt, or downstream analysis.</p>
        </div>
      </div>
    </section>

    <section class="block">
      <h2>3. MCP Server (<code>physics-mcp</code>)</h2>
      <p>
        Launch the single-threaded stdio JSON-RPC 2.0 server via <code>physics-mcp</code> or <code>world mcp</code>.
        Thirteen tools cover compilation (<code>physics_check</code>), execution (<code>physics_run</code>),
        pure-Python interval emission (<code>physics_emit</code>), symbolic Noether/Hamilton audit (<code>physics_principles</code>),
        regime placement (<code>physics_theory</code>, <code>physics_theory_tree</code>), parameter sweeps
        (<code>physics_sweep</code>), inverse parameter fitting (<code>physics_fit_scene</code>), assumption/dataset queries
        (<code>physics_assumptions</code>, <code>physics_datasets</code>), Assumption-Space Explorer &amp; mid-run universe comparison
        (<code>physics_assumption_space</code>, <code>physics_compare_universe</code>), and candidate grading (<code>physics_verify_candidate</code>).
      </p>
      <pre><code>{{
  "mcpServers": {{
    "physics-engine": {{
      "command": "physics-mcp",
      "args": []
    }}
  }}
}}</code></pre>
    </section>

    <section class="block">
      <h2>4. Training a Small Model (1.5B-8B) to Generate <code>.scene</code> Code</h2>
      <p>
        Generating valid <code>.scene</code> programs from natural-language physics descriptions is well matched
        to a small specialized coder model (such as a 3B or 7B Qwen/Llama/Gemma coder checkpoint) for three
        structural reasons: the grammar is compact and closed ({len(metrics['standalone_worlds'])} existing worlds,
        35 SI units, 114 structured diagnostics); the compiler verifies dimensions, tiers, assumptions, and
        conservation deterministically in milliseconds; and the RLVR reward function gives smooth partial credit
        across syntax, unit typing, execution, and physical agreement.
      </p>
      <div class="figure-box">
        {svg_rlvr}
        <div class="figure-caption">End-to-end SFT, RLVR/GRPO, and MCP self-repair workflow built into this repository.</div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h3>Step A: Export SFT &amp; RLVR Datasets</h3>
          <pre><code># Inspect corpus counts across worlds/ and explainers/
python3 tools/language/export_training_data.py --stats

# Export validated ChatML SFT + RLVR task manifests
python3 tools/language/export_training_data.py \\
  --out /tmp/scene_corpus --validate</code></pre>
          <p>Writes <code>sft_train.jsonl</code>, <code>sft_val.jsonl</code>, <code>rlvr_tasks.jsonl</code>, and <code>grammar_system_prompt.txt</code>. Expand 469 seeds to 3,000-10,000 pairs by sweeping physical parameters, integrators, and problem phrasings, keeping only mutations that score 1.0.</p>
        </div>
        <div class="card">
          <h3>Step B: Grade Rollouts with the Verifier Oracle</h3>
          <pre><code>import physics_engine as pe

score = pe.score_scene_candidate(
    candidate_source,
    expected_keywords=("potential", "yoshida4"),
    require_principles=True,
    require_conservation=True,
)
print(score.reward, score.stages, score.repair_feedback)</code></pre>
          <p>Use <code>score.reward</code> directly in GRPO/RLVR training loops, and expose <code>physics_verify_candidate</code> over MCP at inference time so the small model self-repairs unit or tier errors in 1-3 turns.</p>
        </div>
      </div>

      <h3>Measured Local Fine-Tuning Progression (Apple M1 Pro, MLX 4-bit)</h3>
      <p>
        All seven detached stages of the 7B v2 RSFT pipeline completed cleanly (<code>rc=0</code>), followed by Option B: deterministic <code>E502</code> tier auto-promotion, repair-turn exemplar retention, Master Corpus v3 rebuild (<code>1,051/1,124</code> live-consistent seeds, <code>7,963</code> MLX training rows), and targeted RSFT v3 refinement. Both fused checkpoints remain verified on disk: <code>artifacts/models/scene-coder-7b-hf/</code> (v2, <code>15,231.3 MB</code>) and <code>artifacts/models/scene-coder-7b-v3-hf/</code> (v3 best, <code>15,231.3 MB</code> across three safetensors shards).
      </p>
      <table>
        <thead>
          <tr><th>Model / Stage</th><th>Eval Split</th><th>Compile@1</th><th>Run@1</th><th>Repair2 Run</th><th>Mean Reward</th></tr>
        </thead>
        <tbody>
          <tr><td><code>Qwen2.5-Coder-3B</code> base</td><td><code>n=120</code></td><td><code>0.0%</code></td><td><code>0.0%</code></td><td><code>0.0%</code></td><td><code>0.0075</code></td></tr>
          <tr><td><code>Qwen2.5-Coder-3B</code> SFT</td><td><code>n=120</code></td><td><code>37.5%</code></td><td><code>30.0%</code></td><td><code>30.83%</code></td><td><code>0.4634</code></td></tr>
          <tr><td><code>Qwen2.5-Coder-3B</code> GRPO/RLVR</td><td><code>n=120</code></td><td><code>15.0%</code></td><td><code>14.17%</code></td><td><code>13.33%</code></td><td><code>0.3000</code></td></tr>
          <tr><td><code>Qwen2.5-Coder-7B</code> base</td><td><code>n=60</code></td><td><code>0.0%</code></td><td><code>0.0%</code></td><td><code>0.0%</code></td><td><code>0.0717</code></td></tr>
          <tr><td><code>Qwen2.5-Coder-7B</code> SFT</td><td><code>n=60</code></td><td><code>40.0%</code></td><td><code>38.33%</code></td><td><code>40.0%</code></td><td><code>0.5015</code></td></tr>
          <tr><td><code>Qwen2.5-Coder-7B</code> RSFT v2 (historical)</td><td><code>n=60</code></td><td><code>40.0%</code></td><td><code>38.33%</code></td><td><code>40.0%</code></td><td><code>0.5055</code></td></tr>
          <tr><td><code>Qwen2.5-Coder-7B</code> RSFT v2 (re-scored <code>b97f974f0</code>)</td><td><code>n=60</code></td><td><code>35.0%</code></td><td><code>33.33%</code></td><td><code>35.0%</code></td><td><code>0.4555</code></td></tr>
          <tr><td><code>Qwen2.5-Coder-7B</code> RSFT v3 (best)</td><td><code>n=60</code></td><td><code>46.67%</code></td><td><code>45.0%</code></td><td><code>48.33%</code></td><td><code>0.5559</code></td></tr>
        </tbody>
      </table>
      <p>
        On the 12-prompt stratified round-robin oracle evaluation (<code>max_repairs=3</code>, unconstrained): RSFT v2 scored <code>5/12</code> (<code>41.67%</code>, <code>mean_reward=0.5217</code>) before the <code>E502</code>/exemplar fix and <code>7/12</code> (<code>58.33%</code>, <code>mean_reward=0.6717</code>) after the fix; RSFT v3 reached <code>8/12</code> (<code>66.67%</code>, <code>mean_reward=0.7192</code>) under the matched protocol and <code>6/12</code> compile / <code>5/12</code> run (<code>mean_reward=0.5542</code>) under strict <code>--exclude-self</code> retrieval. Unfixed <code>E502</code> errors after repair dropped from <code>23</code> to <code>0</code>.
      </p>
    </section>
"""
    return _page_shell("Practical & AI", "simulation-and-ai.html", body)


def _build_assumptions_page() -> str:
    graph = assumptions_explorer.assumption_space_graph()
    counts = graph["counts"]
    nodes = graph["nodes"]
    bends = [n for n in nodes if n["bendable"]]
    by_tier = graph["by_tier"]

    # Build a compact tier distribution SVG bar chart
    tier_counts: dict[str, list[int]] = {}
    for n in nodes:
        tname = str(n["tier"])
        pair = tier_counts.setdefault(tname, [0, 0])
        pair[0] += 1
        if n["bendable"]:
            pair[1] += 1
    tier_items = list(tier_counts.items())[:22]
    max_cnt = max((pair[0] for _, pair in tier_items), default=1)
    bar_w = 34
    gap = 8
    chart_w = 60 + len(tier_items) * (bar_w + gap)
    bars_svg = []
    for i, (tname, (tot, bnd)) in enumerate(tier_items):
        x = 46 + i * (bar_w + gap)
        h_tot = int(150 * tot / max_cnt)
        h_bend = int(150 * bnd / max_cnt)
        bars_svg.append(
            f'<rect x="{x}" y="{180 - h_tot}" width="{bar_w}" height="{h_tot}" rx="4" fill="#e6eef7" stroke="#1d4e89"/>'
            f'<rect x="{x}" y="{180 - h_bend}" width="{bar_w}" height="{max(h_bend, 2 if bnd else 0)}" rx="3" fill="#0f766e"/>'
            f'<text x="{x + bar_w // 2}" y="{174 - h_tot}" text-anchor="middle" font-size="10" fill="#1b222c">{tot}</text>'
            f'<text x="{x + bar_w // 2}" y="198" text-anchor="middle" font-size="10" fill="#526071">{escape(tname)}</text>'
        )
    svg_tiers = (
        f'<svg viewBox="0 0 {chart_w} 220" width="{chart_w}" height="220" role="img" aria-label="Assumptions per tier">'
        f'<rect x="4" y="4" width="{chart_w - 8}" height="212" rx="10" fill="#fbfaf7" stroke="#dad3c5"/>'
        f'<line x1="40" y1="180" x2="{chart_w - 18}" y2="180" stroke="#94a3b8"/>'
        f'{"".join(bars_svg)}'
        f'<text x="46" y="22" font-size="11.5" font-weight="600" fill="#1d4e89">Total assumptions per tier (blue) and bendable assumptions (teal)</text>'
        f'</svg>'
    )

    bend_rows = []
    for n in bends:
        opts = ", ".join(str(x) for x in n.get("bend_options", ()))
        mid = "yes" if n.get("mid_run_bendable") else "start only"
        bend_rows.append(
            f"<tr><td><code>{escape(n['id'])}</code></td>"
            f"<td>{escape(n['title'])}</td>"
            f"<td><code>{escape(str(n.get('bend_default', '')))}</code></td>"
            f"<td><code>{escape(opts[:80])}</code></td>"
            f"<td>{escape(mid)}</td></tr>"
        )

    all_rows = []
    for n in nodes:
        tag = "bendable" if n["bendable"] else ("liftable" if n.get("liftable") else "held")
        all_rows.append(
            f"<tr><td><code>{escape(n['id'])}</code></td>"
            f"<td>{escape(str(n['tier']))}</td>"
            f"<td>{escape(n['kind'])}</td>"
            f"<td>{escape(tag)}</td>"
            f"<td>{escape(n['title'])}</td></tr>"
        )

    body = f"""
    <div class="hero">
      <h1>Assumption-Space Explorer &amp; Mid-Run Bending</h1>
      <p class="lead">
        Every physical idealization, domain bound, and sign convention is a first-class registry entry
        enforced on the line of its check. {counts['total']} total engine and simulation assumptions,
        {counts['bendable']} registered bends ({counts['mid_run_bendable']} mid-run bendable,
        {counts['at_any_moment']} continuous at-any-moment), and {counts['edges']} dependency edges.
      </p>
      <div class="stats-bar">
        <div class="stat"><span class="num">{counts['total']}</span><span class="lbl">Registered assumptions</span></div>
        <div class="stat"><span class="num">{counts['bendable']}</span><span class="lbl">Registered bends</span></div>
        <div class="stat"><span class="num">{counts['mid_run_bendable']}</span><span class="lbl">Mid-run bendable</span></div>
        <div class="stat"><span class="num">{counts['at_any_moment']}</span><span class="lbl">Continuous at-any-moment</span></div>
        <div class="stat"><span class="num">{counts['edges']}</span><span class="lbl">Dependency edges</span></div>
      </div>
    </div>

    <section class="block">
      <h2>1. Tier Distribution of Assumptions</h2>
      <div class="figure-box">
        {svg_tiers}
        <div class="figure-caption">Every engine assumption is cited in code; teal overlays mark laws you can bend before or mid-simulation.</div>
      </div>
    </section>

    <section class="block">
      <h2>2. Mid-Run Bending &amp; Universe Comparison</h2>
      <div class="grid-2">
        <div class="card">
          <h3>CLI &amp; Python API</h3>
          <pre><code>world compare-universe worlds/general/SPRING_PAIR.scene \\
  --bend-at "0.4:A10.1=T + U"

import physics_engine as pe
diff = pe.compare_universes(
    open("worlds/general/SPRING_PAIR.scene").read(),
    scheduled_bends=[(0.4, "A10.1", "T + U")],
)
print(diff["answer_deltas"], diff["altered"]["events"])</code></pre>
        </div>
        <div class="card">
          <h3>Natural Lifting with AssumptionLedger</h3>
          <pre><code>scene.lift("A10.1", reason="exploratory creative mode")
scene.schedule_bend(0.4, "A10.1", "T + U")
scene.step(0.01)  # applies scheduled bend at t = 0.4 s
print(scene.assumption_events())
print(scene.assumption_ledger.summary())</code></pre>
        </div>
      </div>
    </section>

    <section class="block">
      <h2>3. All {len(bends)} Registered Bends</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>ID</th><th>Title</th><th>Our Universe</th><th>Bend Options</th><th>Mid-Run</th></tr></thead>
          <tbody>{''.join(bend_rows)}</tbody>
        </table>
      </div>
    </section>

    <section class="block">
      <h2>4. Full Assumption Registry ({len(nodes)} Entries)</h2>
      <div class="filter-bar">
        <input id="aspace-filter" type="search" placeholder="Search by ID (A10.1), tier, kind, or title...">
        <span id="aspace-count" class="count-pill">{len(nodes)} rows</span>
      </div>
      <div class="table-wrap">
        <table id="aspace-table">
          <thead><tr><th>ID</th><th>Tier</th><th>Kind</th><th>Mode</th><th>Title</th></tr></thead>
          <tbody>{''.join(all_rows)}</tbody>
        </table>
      </div>
    </section>
"""
    script = FILTER_JS + "<script>bindTableFilter('aspace-filter','aspace-table','aspace-count');</script>"
    return _page_shell("Assumptions", "assumptions.html", body, extra_script=script)


def _build_gallery_page() -> str:
    showcase_paths = (
        "worlds/general/ROD_PENDULUM.scene",
        "worlds/general/KEPLER_ORBIT.scene",
        "worlds/general/ACOUSTIC_PIPE_MODES.scene",
        "worlds/general/CASIMIR_VACUUM_MODES.scene",
        "worlds/general/EHT_SHADOW_SCALING.scene",
        "worlds/general/QCD_ALPHA_S_RUNNING.scene",
        "worlds/general/GW170817_CHIRP.scene",
        "worlds/general/QUANTUM_HALL_PLATEAUS.scene",
    )
    cards = []
    for rel in showcase_paths:
        p = ROOT / rel
        if not p.exists():
            continue
        res = sdk.run_file(p)
        ans_lines = []
        for a in (res.answers or [])[:4]:
            name = a.get("name") or "ask"
            val = a.get("value")
            if isinstance(val, dict) and val.get("kind") == "evidence":
                verdict = str(val.get("verdict", ""))
                theory = str(val.get("theory", ""))
                ans_lines.append(f"<li><code>evidence</code>: {escape(theory)} &rarr; <code>{escape(verdict)}</code></li>")
            elif isinstance(val, dict) and "value" in val:
                dim = val.get("dimension") or ""
                v = val["value"]
                v_str = f"{v:.4g}" if isinstance(v, (int, float)) else str(v)
                ans_lines.append(f"<li><code>{escape(name)}</code> = <code>{escape(v_str)} {escape(dim)}</code> ({escape(str(a.get('label', '')))})</li>")
            elif isinstance(val, list):
                items = []
                for item in val[:3]:
                    if isinstance(item, dict) and "value" in item:
                        iv = item["value"]
                        items.append(f"{iv:.3g}" if isinstance(iv, (int, float)) else str(iv))
                    else:
                        items.append(str(item))
                dim = val[0].get("dimension", "") if val and isinstance(val[0], dict) else ""
                ans_lines.append(f"<li><code>spectrum</code> = <code>[{escape(', '.join(items))}] {escape(dim)}</code> ({escape(str(a.get('label', '')))})</li>")
            else:
                ans_lines.append(f"<li><code>{escape(name)}</code> = <code>{escape(str(val)[:64])}</code></li>")
        for wname, events in list((res.watches or {}).items())[:2]:
            if events:
                t_val = events[0].get("time", {}).get("value")
                t_str = f"{t_val:.4g} s" if isinstance(t_val, (int, float)) else str(t_val)
                ans_lines.append(f"<li><code>watch {escape(wname)}</code> = <code>{escape(t_str)}</code> ({len(events)} hit)</li>")
        cards.append(
            f'<div class="card">'
            f'<div class="meta">{escape(rel)} &middot; {res.steps} steps &middot; {"OK" if res.ok else "ERR"}</div>'
            f'<h3>{escape(p.stem.replace("_", " ").title())}</h3>'
            f'<ul style="margin:6px 0 0 18px;padding:0;font-size:13.5px">{"".join(ans_lines)}</ul>'
            f'</div>'
        )

    phase_dir = ROOT / "docs" / "assets" / "phase"
    phase_svgs = sorted(phase_dir.rglob("*.svg")) if phase_dir.exists() else []
    phase_cards = []
    for svg_path in phase_svgs[:12]:
        rel_img = Path("..") / svg_path.relative_to(ROOT / "docs")
        phase_cards.append(
            f'<div class="card">'
            f'<div class="meta">{escape(svg_path.parent.name)}</div>'
            f'<h3>{escape(svg_path.stem.replace("_phase", "").replace("_", " ").title())}</h3>'
            f'<img src="{escape(rel_img.as_posix())}" alt="{escape(svg_path.stem)}" style="width:100%;height:auto;border:1px solid var(--line);border-radius:6px;background:#fff"/>'
            f'</div>'
        )
    phase_block = (
        f'<div class="grid-2">{"".join(phase_cards)}</div>'
        if phase_cards
        else "<p>Run <code>python3 tools/figures_cli/phase_gallery.py</code> to generate SVG phase portraits under <code>docs/assets/phase/</code>.</p>"
    )

    body = f"""
    <div class="hero">
      <h1>Live Computed Worlds &amp; Phase-Space Gallery</h1>
      <p class="lead">
        Every numerical reading below was executed live by the pure-Python engine during portal generation,
        paired with directed SVG phase-space portraits showing trajectories, vector fields, fixed points, and watch marks.
      </p>
    </div>

    <section class="block">
      <h2>1. Live Computed Showcase Worlds</h2>
      <div class="grid-2">{''.join(cards)}</div>
    </section>

    <section class="block">
      <h2>2. Directed Phase-Space Portraits ({len(phase_svgs)} SVGs)</h2>
      {phase_block}
    </section>
"""
    return _page_shell("Live Gallery", "gallery.html", body)


def _build_benchmarks_page() -> str:
    return _page_shell("Benchmarks", "benchmarks.html", benchmarks_page.build_benchmarks_body())


def _build_tour_page() -> str:
    body, extra_script = product_tour.build_tour_page()
    return _page_shell("Interactive Product Tour", "tour.html", body, extra_script=extra_script)


def _build_codebase_page() -> str:
    body, extra_script = codebase_explorer.build_codebase_body()
    return _page_shell("Codebase Explorer", "codebase.html", body, extra_script=extra_script)


def render_all() -> dict[Path, str]:
    tables = _load_language_tables()
    metrics = _collect_metrics(tables)
    return {
        OUT_DIR / "index.html": _build_index(metrics),
        OUT_DIR / "tour.html": _build_tour_page(),
        OUT_DIR / "benchmarks.html": _build_benchmarks_page(),
        OUT_DIR / "codebase.html": _build_codebase_page(),
        OUT_DIR / "mathematics.html": _build_mathematics(metrics),
        OUT_DIR / "physics.html": _build_physics(metrics),
        OUT_DIR / "simulation.html": _build_simulation(metrics),
        OUT_DIR / "language.html": _build_language(tables),
        OUT_DIR / "assumptions.html": _build_assumptions_page(),
        OUT_DIR / "gallery.html": _build_gallery_page(),
        OUT_DIR / "simulation-and-ai.html": _build_simulation_and_ai(metrics),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build graphical HTML documentation portal under docs/site/.")
    parser.add_argument("--check", action="store_true", help="Exit 1 if any generated page is missing or stale.")
    args = parser.parse_args(argv)

    pages = render_all()
    if args.check:
        stale = []
        for path, expected in pages.items():
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                stale.append(path.relative_to(ROOT).as_posix())
        if stale:
            print("Stale documentation pages (run `python3 tools/build_docs.py`):", ", ".join(stale), file=sys.stderr)
            return 1
        print(f"docs/site OK ({len(pages)} pages up to date)")
        return 0

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for path, content in pages.items():
        path.write_text(content, encoding="utf-8")
    print(f"Built {len(pages)} documentation pages in {OUT_DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
