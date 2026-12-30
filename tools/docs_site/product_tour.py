"""Build the interactive Scratch/Brilliant-style Product Tour page (`docs/site/tour.html`).

Zero external dependencies; all Canvas physics and DOM interactions run offline and pass `deno check`.
"""

from __future__ import annotations


def build_tour_page() -> tuple[str, str]:
    """Return `(body_html, extra_script)` for `docs/site/tour.html`."""
    body = """
<style>
  .tour-hero { background: linear-gradient(135deg, #0f172a 0%, #1d4e89 62%, #0f766e 100%); color: #f8fafc; border-radius: 14px; padding: 28px 30px; margin-bottom: 22px; }
  .tour-hero h1 { margin: 0 0 8px 0; font-size: 30px; letter-spacing: -0.02em; color: #fff; }
  .tour-hero p { margin: 0 0 16px 0; max-width: 780px; color: #dbeafe; font-size: 16px; }
  .tour-cta { display: flex; flex-wrap: wrap; gap: 10px; }
  .tour-btn { display: inline-block; padding: 9px 16px; border-radius: 8px; font-weight: 600; font-size: 14px; text-decoration: none; }
  .tour-btn.primary { background: #38bdf8; color: #082f49; }
  .tour-btn.ghost { background: rgba(255,255,255,0.14); color: #fff; border: 1px solid rgba(255,255,255,0.32); }
  .tour-grid { display: grid; grid-template-columns: 1.05fr 1fr; gap: 18px; align-items: start; }
  @media (max-width: 920px) { .tour-grid { grid-template-columns: 1fr; } }
  .blk-stack { display: flex; flex-direction: column; gap: 8px; }
  .sblk { text-align: left; width: 100%; border: none; border-radius: 10px; padding: 11px 14px; color: #fff; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; cursor: pointer; display: flex; justify-content: space-between; align-items: center; transition: transform .12s ease, box-shadow .12s ease; }
  .sblk:hover { transform: translateX(4px); }
  .sblk.active { box-shadow: 0 0 0 3px #0f172a, 0 0 0 5px #38bdf8; }
  .sblk small { font-family: -apple-system, sans-serif; opacity: 0.9; font-size: 11.5px; }
  .c-setup { background: #2563eb; } .c-param { background: #0d9488; } .c-body { background: #059669; }
  .c-law { background: #d97706; } .c-field { background: #0284c7; } .c-couple { background: #b45309; }
  .c-bend { background: #be123c; } .c-ask { background: #6d28d9; }
  .explain-panel { background: #ffffff; border: 1px solid var(--line); border-radius: 12px; padding: 18px 20px; min-height: 310px; }
  .explain-panel h3 { margin: 0 0 8px 0; color: var(--accent); font-size: 19px; }
  .explain-eq { background: #0f172a; color: #bae6fd; padding: 10px 12px; border-radius: 8px; font-family: ui-monospace, Menlo, monospace; font-size: 13px; margin: 10px 0; overflow-x: auto; }
  .tag-row { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 12px 0; }
  .chip { background: var(--accent-soft); color: var(--accent); font-size: 12px; font-weight: 600; padding: 3px 9px; border-radius: 999px; }
  .orbit-wrap { background: #070d19; border-radius: 12px; padding: 14px; border: 1px solid #1e293b; color: #e2e8f0; }
  .orbit-controls { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; align-items: center; }
  .obtn { border: 1px solid #334155; background: #1e293b; color: #e2e8f0; padding: 6px 12px; border-radius: 7px; font-size: 12.5px; font-weight: 600; cursor: pointer; }
  .obtn.active { background: #0284c7; border-color: #38bdf8; color: #fff; }
  .obtn.bend.active { background: #be123c; border-color: #fb7185; }
  canvas#orbitCv { width: 100%; height: 290px; display: block; background: #040812; border-radius: 8px; }
  .persona-tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
  .ptab { border: 1px solid var(--line); background: #fff; color: var(--ink); padding: 8px 14px; border-radius: 8px; font-weight: 600; font-size: 13.5px; cursor: pointer; }
  .ptab.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .persona-card { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 20px; }
  .arch-row { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }
  @media (max-width: 900px) { .arch-row { grid-template-columns: 1fr; } }
  .arch-box { border: 1px solid var(--line); background: #fff; border-radius: 10px; padding: 12px; cursor: pointer; transition: border-color .15s; }
  .arch-box.active { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-soft); }
  .arch-box h4 { margin: 0 0 4px 0; font-size: 14px; }
  .arch-box code { font-size: 11.5px; color: var(--muted); }
</style>

<div class="tour-hero">
  <h1>Interactive Product Tour</h1>
  <p>Physics Engine From Scratch turns human-readable physical laws into interval-checked simulations, phase-space portraits, acoustic WAV sound, C99/WGSL kernels, FMU co-sim bundles, and cinema videos. Explore every block, bend gravity live, and pick the workflow built for you.</p>
  <div class="tour-cta">
    <a class="tour-btn primary" href="../../web/wasm/index.html">Launch Browser Studio (Zero Install)</a>
    <a class="tour-btn ghost" href="codebase.html#tab=labs">Open 7 Interactive Engine Labs</a>
    <a class="tour-btn ghost" href="../book/index.html">Read the 42-Chapter Monograph</a>
  </div>
</div>

<section class="block">
  <h2>1. Scratch-Style Anatomy of a .scene Program</h2>
  <p>Click any color-coded block below to see its plain-English meaning, SI unit checking, exact compiled mathematics, and where it runs.</p>
  <div class="tour-grid">
    <div class="blk-stack" id="tourBlocks" role="listbox" aria-label=".scene language blocks"></div>
    <div class="explain-panel" id="tourExplain"></div>
  </div>
</section>

<section class="block">
  <h2>2. Live Assumption-Bending Playground (Interactive Canvas)</h2>
  <p>The engine tracks physical assumptions as registered IDs (such as <code>A5.3</code> for inverse-square gravity). Toggle a bend below to watch a live symplectic Verlet orbit transform in real time.</p>
  <div class="orbit-wrap">
    <div class="orbit-controls">
      <button class="obtn active" id="modeNewton" type="button">Our Universe (1/r&sup2;)</button>
      <button class="obtn bend" id="modeCube" type="button">bend A5.3 = 3 (1/r&sup3;)</button>
      <button class="obtn" id="modeDrag" type="button">Add Linear Drag</button>
      <button class="obtn" id="modeReset" type="button">Reset Orbit</button>
      <span id="orbitStats" style="margin-left:auto;font-family:monospace;font-size:12px;color:#93c5fd;"></span>
    </div>
    <canvas id="orbitCv" width="880" height="300" aria-label="Live orbital assumption bending canvas"></canvas>
  </div>
</section>

<section class="block">
  <h2>3. Pick Your Workflow (4 Personas)</h2>
  <div class="persona-tabs" id="personaTabs" role="tablist"></div>
  <div class="persona-card" id="personaCard"></div>
</section>

<section class="block">
  <h2>4. Where Everything Lives (5-Second Architecture Map)</h2>
  <p>Strict one-way imports keep every layer clean and verifiable (<code>tests/test_architecture.py</code> checks AST imports). Click a layer to see its exact directories and public entry points.</p>
  <div class="arch-row" id="archRow"></div>
  <div class="explain-panel" id="archDetail" style="min-height:110px;margin-top:12px;"></div>
</section>
"""

    script = r"""
<script>
(function() {
  const BLOCKS = [
    { id: "tier", cls: "c-setup", code: "tier 10  |  axes 2  |  step 0.01 s", tag: "Setup",
      title: "Setup & Precision Contract",
      plain: "Chooses how many spatial dimensions exist, which solver tier applies, and the fixed or adaptive step size. The compiler checks CFL stability and time units before running a single step.",
      chips: ["SI Dimensions", "CFL Guard", "Reproducible"],
      eq: "t_{n+1} = t_n + dt,   dt in [s],   axes in {1, 2, 3, 4}",
      link: "../../web/wasm/index.html" },
    { id: "let", cls: "c-param", code: "let k = 4 N/m   let mass0 = 1 kg", tag: "Parameters",
      title: "Named Parameters with Live Units",
      plain: "Declares physical constants once. Because every parameter has an explicit name, world sweep, world fit, world optimize, world uq, and the Browser Studio sliders automatically discover and vary them.",
      chips: ["Auto-Sliders", "Inverse Fitting", "Sobol UQ"],
      eq: "dim(k) = M T^{-2},   dim(mass0) = M",
      link: "../../web/wasm/index.html?example=Harmonic" },
    { id: "body", cls: "c-body", code: "coordinate q  |  body Bob  mass mass0", tag: "Matter",
      title: "Coordinates & Massive Bodies",
      plain: "Defines generalized coordinates (position, angle, radius) and bodies attached to them. No manual force-splitting needed: the compiler builds kinetic energy T automatically.",
      chips: ["Generalized Coords", "Auto Kinetic T", "Symplectic"],
      eq: "T = 1/2 * mass0 * (dq/dt)^2",
      link: "../../web/wasm/index.html" },
    { id: "potential", cls: "c-law", code: "potential spring = 1 / 2 * k * q^2", tag: "Action / Law",
      title: "Symbolic Potential & Euler-Lagrange",
      plain: "Write the energy expression directly. The engine differentiates L = T - V symbolically (and with dual AD) to derive equations of motion and Noether conservation laws.",
      chips: ["Symbolic AD", "Noether Currents", "Energy Bound"],
      eq: "d/dt (dL/dq') - dL/dq = 0   =>   mass0 * q'' = -k * q",
      link: "codebase.html#tab=labs" },
    { id: "field", cls: "c-field", code: "acoustic_box Room  sound_speed 343 m/s", tag: "Continuum PDE",
      title: "2D/3D Field Solvers & Virtual Microphones",
      plain: "Drop in Navier-Stokes fluids, 2D/3D acoustics with rigid/open/absorbing walls and virtual microphones (.wav audio), Maxwell FDTD with Drude dispersion, quantum TDSE/GPE, elasticity, or plasma MHD.",
      chips: ["SI Units Optional", "SDF/STL Obstacles", "WAV Audio"],
      eq: "d^2 p / dt^2 = c^2 grad^2 p   (with rigid baffle mask)",
      link: "../../web/wasm/index.html" },
    { id: "couple", cls: "c-couple", code: "couple Plate <-> Room   |   bridge Chain", tag: "Coupling",
      title: "Two-Way Coupling & Discrete <-> Continuous",
      plain: "Matter and fields exchange momentum and energy both ways by default. Bridge blocks run discrete lattices and continuum PDEs side by side to quantify dispersion error.",
      chips: ["Strang Splitting", "Two-Way Default", "Dispersion Audit"],
      eq: "Phi(dt/2, A) o Phi(dt, B) o Phi(dt/2, A)",
      link: "../../web/wasm/index.html" },
    { id: "bend", cls: "c-bend", code: "bend A5.3 = 3   (or bend ... at 2 s)", tag: "Universe Bend",
      title: "Explicit Counterfactual Assumption Bending",
      plain: "Every physical simplification is registered with an ID. Bend gravity from 1/r^2 to 1/r^3 before or mid-run, and compare Our Universe against the Bent Universe with exact deltas.",
      chips: ["500+ Assumptions", "Mid-Run Bends", "Audit Ledger"],
      eq: "F(r) = -G M m / r^p,   p = 2 (ours) vs p = 3 (bent A5.3)",
      link: "assumptions.html" },
    { id: "ask", cls: "c-ask", code: "ask final_x = Bob.x   |   stop at 4 s", tag: "Verification",
      title: "Questions, Intervals & Mandatory Phase SVG",
      plain: "Every run returns named answers labeled proven (outward-rounded A0.7 interval) or estimated, checks 3sigma/5sigma against 122 cited datasets, and renders a phase-space SVG even when a program fails.",
      chips: ["A0.7 Intervals", "3s/5s Datasets", "Fault SVGs"],
      eq: "x_exact in [x_lo, x_hi],   decide(a < b) in {YES, NO, UNDECIDED}",
      link: "gallery.html" },
  ];

  const blocksEl = document.getElementById("tourBlocks");
  const explainEl = document.getElementById("tourExplain");
  function showBlock(id) {
    const b = BLOCKS.find(x => x.id === id) || BLOCKS[0];
    document.querySelectorAll(".sblk").forEach(el => el.classList.toggle("active", el.dataset.id === b.id));
    explainEl.innerHTML =
      `<div class="tag-row">${b.chips.map(c => `<span class="chip">${c}</span>`).join("")}</div>` +
      `<h3>${b.title}</h3>` +
      `<p>${b.plain}</p>` +
      `<div class="explain-eq">${b.eq}</div>` +
      `<p><a class="tour-btn primary" style="background:#1d4e89;color:#fff;padding:7px 13px;font-size:13px;" href="${b.link}">Try it live &rarr;</a></p>`;
  }
  BLOCKS.forEach(b => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `sblk ${b.cls}`;
    btn.dataset.id = b.id;
    btn.innerHTML = `<span>${b.code}</span><small>${b.tag}</small>`;
    btn.onclick = () => showBlock(b.id);
    blocksEl.appendChild(btn);
  });
  showBlock("tier");

  // Live Assumption-Bending Orbit Canvas (Symplectic Velocity Verlet)
  const cv = document.getElementById("orbitCv");
  const ctx = cv.getContext("2d");
  const statsEl = document.getElementById("orbitStats");
  let oMode = "newton";
  let st = { x: 1.0, y: 0.0, vx: 0.0, vy: 0.82, trail: [], e0: 0 };
  function energyOf(s, mode) {
    const r = Math.hypot(s.x, s.y);
    const v2 = s.vx * s.vx + s.vy * s.vy;
    const pot = mode === "cube" ? -0.5 / (r * r) : -1.0 / r;
    return 0.5 * v2 + pot;
  }
  function resetOrbit() {
    st = { x: 1.0, y: 0.0, vx: 0.0, vy: oMode === "cube" ? 0.96 : 0.80, trail: [], e0: 0 };
    st.e0 = energyOf(st, oMode);
  }
  function accel(x, y, vx, vy) {
    const r2 = Math.max(0.06, x * x + y * y);
    const r = Math.sqrt(r2);
    const p = oMode === "cube" ? 3.0 : 2.0;
    const invRp1 = 1.0 / Math.pow(r, p + 1.0);
    let ax = -x * invRp1, ay = -y * invRp1;
    if (oMode === "drag") { ax -= 0.055 * vx; ay -= 0.055 * vy; }
    return [ax, ay];
  }
  function stepOrbit(dt) {
    const [ax0, ay0] = accel(st.x, st.y, st.vx, st.vy);
    const nx = st.x + st.vx * dt + 0.5 * ax0 * dt * dt;
    const ny = st.y + st.vy * dt + 0.5 * ay0 * dt * dt;
    const [ax1, ay1] = accel(nx, ny, st.vx + ax0 * dt, st.vy + ay0 * dt);
    st.x = nx; st.y = ny;
    st.vx += 0.5 * (ax0 + ax1) * dt;
    st.vy += 0.5 * (ay0 + ay1) * dt;
    st.trail.push([st.x, st.y]);
    if (st.trail.length > 520) st.trail.shift();
    if (Math.hypot(st.x, st.y) > 3.2 || Math.hypot(st.x, st.y) < 0.25) resetOrbit();
  }
  function setMode(m) {
    oMode = m;
    document.getElementById("modeNewton").classList.toggle("active", m === "newton");
    document.getElementById("modeCube").classList.toggle("active", m === "cube");
    document.getElementById("modeDrag").classList.toggle("active", m === "drag");
    resetOrbit();
  }
  document.getElementById("modeNewton").onclick = () => setMode("newton");
  document.getElementById("modeCube").onclick = () => setMode("cube");
  document.getElementById("modeDrag").onclick = () => setMode("drag");
  document.getElementById("modeReset").onclick = resetOrbit;
  resetOrbit();
  function drawOrbit() {
    for (let i = 0; i < 4; i++) stepOrbit(0.012);
    ctx.fillStyle = "#040812"; ctx.fillRect(0, 0, cv.width, cv.height);
    const cx = cv.width * 0.5, cy = cv.height * 0.5, sc = 108;
    ctx.strokeStyle = "#162033"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(cx, cy, sc, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = "#fbbf24"; ctx.beginPath(); ctx.arc(cx, cy, 10, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = oMode === "cube" ? "#fb7185" : (oMode === "drag" ? "#f59e0b" : "#38bdf8");
    ctx.lineWidth = 2.2; ctx.beginPath();
    st.trail.forEach((p, idx) => {
      const px = cx + p[0] * sc, py = cy - p[1] * sc;
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();
    ctx.fillStyle = "#e0f2fe";
    ctx.beginPath(); ctx.arc(cx + st.x * sc, cy - st.y * sc, 5.5, 0, Math.PI * 2); ctx.fill();
    const eNow = energyOf(st, oMode);
    const drift = ((eNow - st.e0) / Math.max(1e-6, Math.abs(st.e0))) * 100;
    statsEl.textContent = `r = ${Math.hypot(st.x, st.y).toFixed(3)}   dE/E0 = ${drift >= 0 ? "+" : ""}${drift.toFixed(2)}%`;
    requestAnimationFrame(drawOrbit);
  }
  drawOrbit();

  // 4-Persona Tabs
  const PERSONAS = [
    { id: "student", label: "Students & Self-Learners",
      title: "Learn physics by building and breaking real worlds",
      body: "Start in the zero-install Browser Studio with Scratch-style blocks, live sliders, colorblind-safe plots, plain-English error tips, and the 42-chapter monograph.",
      cmd: "Open web/wasm/index.html  |  docs/site/codebase.html#tab=labs  |  docs/book/index.html",
      surfaces: ["Browser Studio (WASM)", "7 Interactive Labs", "42-Chapter Monograph", "Flagship 1080p Films"] },
    { id: "teacher", label: "Teachers & Course Authors",
      title: "Anti-cheating variants and instant Canvas/Moodle grading",
      body: "Generate deterministic per-student parameter variants via SHA-256, auto-grade folders of student .scene submissions with partial credit, and export ready-to-upload CSV gradebooks.",
      cmd: "world grade worlds/pilots/university_lab/ --batch --rubric worlds/pilots/university_lab/lab01_rubric.json --csv grades.csv",
      surfaces: ["Batch Auto-Grader", "SHA-256 Variants", "Rubric JSON", "Classroom Pilots"] },
    { id: "engineer", label: "Engineers & Researchers",
      title: "CSG/SDF/STL geometry, Sobol UQ, V&V certificates, C99/WGSL/FMU",
      body: "Voxelize curved obstacles into acoustics, fluids, and Maxwell FDTD; look up 10 cited materials; run coordinate optimization and Sobol sensitivity; emit C99, WGSL, and FMI 2.0 FMU bundles; ship HTML audit certificates.",
      cmd: "world certify model.scene --report cert.html\nworld uq model.scene --uncertain k=4:0.4 --method sobol\nworld fmu model.scene --out out/fmu_bundle",
      surfaces: ["Pure-Python SDK", "C99 / WGSL / FMU", "Materials & SDF/STL", "HTML V&V Certificates"] },
    { id: "ai", label: "AI & RL Developers",
      title: "Hallucination-proof physics compiler, MCP server & Gym env",
      body: "Wrap any .scene world as a deterministic Gymnasium-compatible PhysicsGymEnv, verify LLM outputs on [0, 1] with compiler diagnostics via physics-mcp, or invoke world ask with CSV lab calibration.",
      cmd: "physics-mcp\nworld ask \"1 kg damped oscillator\" --csv lab.csv --no-video",
      surfaces: ["MCP Tool Server", "RLVR Verifier", "PhysicsGymEnv", "Hybrid world ask"] },
  ];
  const pTabs = document.getElementById("personaTabs");
  const pCard = document.getElementById("personaCard");
  function showPersona(id) {
    const p = PERSONAS.find(x => x.id === id) || PERSONAS[0];
    document.querySelectorAll(".ptab").forEach(el => el.classList.toggle("active", el.dataset.id === p.id));
    pCard.innerHTML =
      `<div class="tag-row">${p.surfaces.map(s => `<span class="chip">${s}</span>`).join("")}</div>` +
      `<h3 style="margin:4px 0 8px 0;">${p.title}</h3><p>${p.body}</p>` +
      `<pre style="background:#0f172a;color:#e2e8f0;padding:12px;border-radius:8px;overflow:auto;font-size:12.5px;">${p.cmd}</pre>`;
  }
  PERSONAS.forEach(p => {
    const b = document.createElement("button");
    b.type = "button"; b.className = "ptab"; b.dataset.id = p.id; b.textContent = p.label;
    b.onclick = () => showPersona(p.id);
    pTabs.appendChild(b);
  });
  showPersona("student");

  // 5-Layer Architecture Map
  const ARCH = [
    { id: "math", name: "1. Mathematics", path: "mathematics/", desc: "Outward-rounded binary64 intervals (A0.7), 6D SI dimensions, tri-state decide() (A0.11), enforce() (A0.49), dual AD, symbolic algebra, Radau IIA, Lohner boxes, FFT, and Monte Carlo. Imports only math and itself." },
    { id: "phys", name: "2. Physics Laws", path: "physics/", desc: "20 domain packages (Tiers 0-19), registered A<tier>.<n> assumptions, and the two-axis theory tree. Imports only math, mathematics, and itself." },
    { id: "sim", name: "3. Simulation & Language", path: "simulation/", desc: "8-stage .scene compiler, C99/WGSL/Python emitters, 23 general solvers, SDF/STL geometry, 122 empirical datasets, 10 engineering materials, optimize/UQ/certify/grade/Gym, HTTP server, and MCP server." },
    { id: "sdk", name: "4. Public Facade", path: "physics_engine/", desc: "Single zero-dependency pip wheel exporting the entire compiler, SDK, solvers, geometry, materials, exporters (CSV/NPY/VTK/WAV/FMU), and RL/engineering APIs." },
    { id: "ui", name: "5. Surfaces", path: "viz/ · web/ · editors/", desc: "PySide6 desktop sandbox, OpenGL 4.1 HDR cinema renderer (viz/film/), Pyodide WASM Studio (web/wasm/), HTTP Workbench (web/workbench/), and VS Code extension (editors/vscode-scene/)." },
  ];
  const archRow = document.getElementById("archRow");
  const archDetail = document.getElementById("archDetail");
  function showArch(id) {
    const a = ARCH.find(x => x.id === id) || ARCH[0];
    document.querySelectorAll(".arch-box").forEach(el => el.classList.toggle("active", el.dataset.id === a.id));
    archDetail.innerHTML = `<h3 style="margin:0 0 6px 0;">${a.name} &mdash; <code>${a.path}</code></h3><p style="margin:0;">${a.desc}</p>`;
  }
  ARCH.forEach(a => {
    const d = document.createElement("div");
    d.className = "arch-box"; d.dataset.id = a.id;
    d.innerHTML = `<h4>${a.name}</h4><code>${a.path}</code>`;
    d.onclick = () => showArch(a.id);
    archRow.appendChild(d);
  });
  showArch("math");
})();
</script>
"""
    return body, script
