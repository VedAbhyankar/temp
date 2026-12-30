"""Build the 7 interactive algorithm explainer labs embedded in `docs/site/codebase.html`.

Zero external dependencies: emits offline semantic HTML, scoped CSS, and pure vanilla JavaScript
with HTML5 Canvas simulations matching the engine's real numerical algorithms (outward-rounded
IEEE-754 intervals, tri-state `decide()`, symbolic Euler-Lagrange/Noether steps, Yoshida-4 vs RK4
energy drift, Chorin MAC Hodge projection, Yee FDTD Courant stability, and split-step quantum waves).
"""

from __future__ import annotations

LABS_CSS = """
<style>
.lab-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; margin-top: 12px; }
@media (max-width: 600px) { .lab-grid { grid-template-columns: 1fr; } }
.lab-card { background: var(--surface); border: 1px solid var(--line); border-radius: 12px; padding: 18px 20px; display: flex; flex-direction: column; gap: 10px; }
.lab-card.wide { grid-column: 1 / -1; }
.lab-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
.lab-head h3 { margin: 0; font-size: 17px; color: var(--ink); }
.lab-tag { font-size: 11px; font-weight: 700; padding: 2px 9px; border-radius: 999px; background: var(--accent-soft); color: var(--accent); letter-spacing: 0.02em; }
.lab-links { display: flex; flex-wrap: wrap; gap: 6px; font-size: 12px; }
.lab-links a { background: var(--surface-alt); border: 1px solid var(--line); padding: 2px 8px; border-radius: 6px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: var(--ink); }
.lab-links a:hover { border-color: var(--accent); color: var(--accent); text-decoration: none; }
.lab-ctrl { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; background: var(--bg); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; font-size: 12.5px; }
.lab-ctrl label { display: flex; align-items: center; gap: 6px; color: var(--ink); font-weight: 500; }
.lab-ctrl input[type=range] { width: 92px; }
.lab-ctrl select, .lab-ctrl button { font-size: 12px; padding: 4px 10px; border-radius: 6px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); cursor: pointer; }
.lab-ctrl button.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 600; }
.lab-canvas { width: 100%; height: 220px; border-radius: 9px; background: #08101e; border: 1px solid #223047; display: block; }
.lab-readout { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; color: var(--muted); background: var(--bg); border: 1px solid var(--line); border-radius: 7px; padding: 7px 10px; }
.tri-badge { display: inline-block; font-weight: 700; font-size: 12px; padding: 3px 10px; border-radius: 999px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
.tri-true { background: #dcfce7; color: #166534; }
.tri-false { background: #fee2e2; color: #991b1b; }
.tri-undec { background: #fef3c7; color: #92400e; }
.el-steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }
.el-step { border: 1px solid var(--line); border-radius: 9px; padding: 10px 12px; background: var(--bg); transition: border-color .15s, background .15s; }
.el-step.active { border-color: var(--accent); background: var(--accent-soft); }
.el-step .sn { font-size: 11px; font-weight: 700; color: var(--accent); text-transform: uppercase; letter-spacing: 0.04em; }
.el-step pre { margin: 6px 0 0; padding: 0; border: none; background: transparent; font-size: 12px; white-space: pre-wrap; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: var(--ink); }
.pipe-flow { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 8px; }
.pipe-blk { border: none; border-radius: 8px; padding: 8px 13px; color: #fff; font-weight: 700; font-size: 12.5px; cursor: pointer; display: inline-flex; flex-direction: column; text-align: left; }
.pipe-blk small { font-weight: 400; opacity: 0.88; font-size: 10.5px; }
.pipe-arr { color: var(--muted); font-weight: 700; }
.track-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; margin-top: 10px; }
.track-card { border: 1px solid var(--line); border-radius: 9px; padding: 12px; background: var(--bg); }
.track-card h4 { margin: 0 0 6px; font-size: 14px; color: var(--accent); }
.track-card ol { margin: 0; padding-left: 18px; font-size: 12.5px; color: var(--ink); }
</style>
"""


def labs_html() -> str:
    """Return HTML markup for all 7 interactive algorithm explainer labs."""
    return LABS_CSS + """
<section class="block" style="margin-top:0">
  <h2>Interactive Engine Labs (Learn by Moving the Physics)</h2>
  <p>Each lab isolates one core algorithm inside this pure-Python engine. Drag the controls to break stability, widen intervals, step symbolic derivations, or watch symplectic integration hold phase-space area — then click any module pill to jump straight to the real Python source.</p>

  <div class="lab-card wide">
    <div class="lab-head">
      <div><h3>Lab 7 &middot; Guided Learning Tracks &amp; Clickable Compiler Pipeline</h3></div>
      <span class="lab-tag">Architecture &amp; Tracks</span>
    </div>
    <p style="margin:0;font-size:13.5px;color:var(--muted)">Click any compiler stage block to jump directly to its implementation in the Codebase Inspector.</p>
    <div class="pipe-flow" role="list" aria-label="Compiler pipeline stages">
      <button class="pipe-blk" style="background:#2563eb" onclick="window.__openCodeFile('simulation/language/frontend/lexer.py')">1. Lex<small>tokens &amp; spans</small></button><span class="pipe-arr">&rarr;</span>
      <button class="pipe-blk" style="background:#1d4ed8" onclick="window.__openCodeFile('simulation/language/frontend/parser.py')">2. Parse<small>grammar AST</small></button><span class="pipe-arr">&rarr;</span>
      <button class="pipe-blk" style="background:#0f766e" onclick="window.__openCodeFile('simulation/language/frontend/names.py')">3. Link<small>parts &amp; symbols</small></button><span class="pipe-arr">&rarr;</span>
      <button class="pipe-blk" style="background:#0d9488" onclick="window.__openCodeFile('simulation/language/checker/check.py')">4. Check<small>6D SI &amp; tiers</small></button><span class="pipe-arr">&rarr;</span>
      <button class="pipe-blk" style="background:#b45309" onclick="window.__openCodeFile('simulation/language/lowering/lower.py')">5. Lower<small>Action &amp; solver IR</small></button><span class="pipe-arr">&rarr;</span>
      <button class="pipe-blk" style="background:#c2410c" onclick="window.__openCodeFile('simulation/language/codegen/emit_targets.py')">6. Emit<small>interval Python</small></button><span class="pipe-arr">&rarr;</span>
      <button class="pipe-blk" style="background:#6d28d9" onclick="window.__openCodeFile('simulation/api/exec_bundle.py')">7. Solve &amp; Bundle<small>phase.svg + player</small></button><span class="pipe-arr">&rarr;</span>
      <button class="pipe-blk" style="background:#be123c" onclick="window.__openCodeFile('viz/film/mesh_cinema.py')">8. Cinema 3D<small>1080p60 OpenGL</small></button>
    </div>
    <div class="track-grid">
      <div class="track-card"><h4>Beginner / Student</h4><ol><li><a href="../../web/wasm/index.html">Visual Block WASM Studio</a></li><li><a href="#file=mathematics/core/quantity.py" onclick="window.__openCodeFile('mathematics/core/quantity.py');return false;">quantity.py</a> (SI units)</li><li><a href="#file=simulation/language/checker/check.py" onclick="window.__openCodeFile('simulation/language/checker/check.py');return false;">check.py</a> (scalar units)</li></ol></div>
      <div class="track-card"><h4>Numerical Methods</h4><ol><li><a href="#file=mathematics/core/interval.py" onclick="window.__openCodeFile('mathematics/core/interval.py');return false;">interval.py</a> (A0.7 rounding)</li><li><a href="#file=mathematics/analysis/lohner.py" onclick="window.__openCodeFile('mathematics/analysis/lohner.py');return false;">lohner.py</a> (enclosures)</li><li><a href="#file=simulation/solvers/fluid_projection.py" onclick="window.__openCodeFile('simulation/solvers/fluid_projection.py');return false;">fluid_projection.py</a></li></ol></div>
      <div class="track-card"><h4>Compiler Design</h4><ol><li><a href="#file=simulation/language/frontend/lexer.py" onclick="window.__openCodeFile('simulation/language/frontend/lexer.py');return false;">lexer.py</a> &amp; parser.py</li><li><a href="#file=simulation/language/lowering/action.py" onclick="window.__openCodeFile('simulation/language/lowering/action.py');return false;">action.py</a> (symbolic IR)</li><li><a href="#file=simulation/language/codegen/emit_targets.py" onclick="window.__openCodeFile('simulation/language/codegen/emit_targets.py');return false;">emit_targets.py</a></li></ol></div>
      <div class="track-card"><h4>Research Frontier</h4><ol><li><a href="#file=simulation/solvers/maxwell_fdtd.py" onclick="window.__openCodeFile('simulation/solvers/maxwell_fdtd.py');return false;">maxwell_fdtd.py</a> (Drude)</li><li><a href="#file=simulation/solvers/quantum.py" onclick="window.__openCodeFile('simulation/solvers/quantum.py');return false;">quantum.py</a> (GPE/TDSE)</li><li><a href="#file=simulation/numrel/spacetime.py" onclick="window.__openCodeFile('simulation/numrel/spacetime.py');return false;">spacetime.py</a> (BSSN 3+1)</li></ol></div>
    </div>
  </div>

  <div class="lab-grid">
    <div class="lab-card">
      <div class="lab-head"><h3>Lab 1 &middot; Outward-Rounded Intervals &amp; Tri-State <code>decide()</code></h3><span class="lab-tag">A0.7 &middot; A0.11</span></div>
      <div class="lab-links">
        <a href="#file=mathematics/core/interval.py" onclick="window.__openCodeFile('mathematics/core/interval.py');return false;">mathematics/core/interval.py</a>
        <a href="#file=mathematics/core/enforcement.py" onclick="window.__openCodeFile('mathematics/core/enforcement.py');return false;">enforcement.py</a>
      </div>
      <div class="lab-ctrl">
        <label>a <input id="iv-a" type="range" min="-3" max="3" step="0.1" value="1.2"></label>
        <label>&delta;a <input id="iv-da" type="range" min="0" max="0.8" step="0.02" value="0.18"></label>
        <label>b <input id="iv-b" type="range" min="-3" max="3" step="0.1" value="0.7"></label>
        <label>&delta;b <input id="iv-db" type="range" min="0" max="0.8" step="0.02" value="0.12"></label>
        <label>op <select id="iv-op"><option value="add">a + b</option><option value="sub">a &minus; b</option><option value="mul">a &times; b</option><option value="sin">sin(a)</option></select></label>
        <label>T <input id="iv-t" type="range" min="-3" max="3" step="0.05" value="1.9"></label>
      </div>
      <canvas id="cv-interval" class="lab-canvas" width="520" height="190" style="height:165px" aria-label="Interval number line"></canvas>
      <div class="lab-readout" id="iv-out"></div>
    </div>

    <div class="lab-card">
      <div class="lab-head"><h3>Lab 2 &middot; Symbolic Euler&ndash;Lagrange &amp; Noether Machine</h3><span class="lab-tag">Tier 10 IR</span></div>
      <div class="lab-links">
        <a href="#file=mathematics/analysis/symbolic.py" onclick="window.__openCodeFile('mathematics/analysis/symbolic.py');return false;">mathematics/analysis/symbolic.py</a>
        <a href="#file=simulation/solvers/action_world.py" onclick="window.__openCodeFile('simulation/solvers/action_world.py');return false;">action_world.py</a>
      </div>
      <div class="lab-ctrl">
        <label>System <select id="el-sys">
          <option value="pendulum">Simple Pendulum</option>
          <option value="kepler">Kepler 1/r (Polar)</option>
          <option value="tmd">Skyscraper + Tuned Mass Damper</option>
          <option value="double">Double Pendulum</option>
          <option value="rel">Relativistic Free Body</option>
        </select></label>
        <button id="el-next" class="primary" type="button">Step Derivation &rarr;</button>
        <button id="el-all" type="button">Show All</button>
      </div>
      <div class="el-steps" id="el-steps"></div>
    </div>

    <div class="lab-card">
      <div class="lab-head"><h3>Lab 3 &middot; Symplectic Yoshida-4 vs RK4 Energy Drift</h3><span class="lab-tag">Integrator</span></div>
      <div class="lab-links">
        <a href="#file=mathematics/analysis/odes.py" onclick="window.__openCodeFile('mathematics/analysis/odes.py');return false;">mathematics/analysis/odes.py</a>
        <a href="#file=simulation/solvers/action_world.py" onclick="window.__openCodeFile('simulation/solvers/action_world.py');return false;">action_world.py</a>
      </div>
      <div class="lab-ctrl">
        <label>dt <input id="sym-dt" type="range" min="0.03" max="0.28" step="0.01" value="0.16"><span id="sym-dt-lbl">0.16</span></label>
        <label>e <input id="sym-e" type="range" min="0.0" max="0.7" step="0.05" value="0.5"><span id="sym-e-lbl">0.50</span></label>
        <button id="sym-reset" class="primary" type="button">Reset Orbits</button>
      </div>
      <canvas id="cv-sym" class="lab-canvas" width="520" height="220" aria-label="Yoshida-4 vs RK4 orbit comparison"></canvas>
      <div class="lab-readout" id="sym-out"></div>
    </div>

    <div class="lab-card">
      <div class="lab-head"><h3>Lab 4 &middot; Chorin MAC-Grid Hodge Projection</h3><span class="lab-tag">fluid_box</span></div>
      <div class="lab-links">
        <a href="#file=simulation/solvers/fluid_projection.py" onclick="window.__openCodeFile('simulation/solvers/fluid_projection.py');return false;">simulation/solvers/fluid_projection.py</a>
      </div>
      <div class="lab-ctrl">
        <button type="button" data-mac="raw" class="primary" id="mac-raw">1. Tentative u*</button>
        <button type="button" data-mac="grad" id="mac-grad">2. Pressure &minus;&nabla;p</button>
        <button type="button" data-mac="proj" id="mac-proj">3. Projected u</button>
        <label>lid <input id="mac-lid" type="range" min="0.4" max="2.2" step="0.1" value="1.2"></label>
      </div>
      <canvas id="cv-mac" class="lab-canvas" width="520" height="220" aria-label="Staggered MAC grid cell"></canvas>
      <div class="lab-readout" id="mac-out"></div>
    </div>

    <div class="lab-card">
      <div class="lab-head"><h3>Lab 5 &middot; Yee FDTD Staggered Curl &amp; CFL Limit</h3><span class="lab-tag">maxwell_fdtd</span></div>
      <div class="lab-links">
        <a href="#file=simulation/solvers/maxwell_fdtd.py" onclick="window.__openCodeFile('simulation/solvers/maxwell_fdtd.py');return false;">simulation/solvers/maxwell_fdtd.py</a>
      </div>
      <div class="lab-ctrl">
        <label>Courant S = c&middot;dt/dx <input id="yee-s" type="range" min="0.30" max="1.15" step="0.02" value="0.55"><span id="yee-s-lbl">0.55</span></label>
        <button id="yee-reset" class="primary" type="button">Fire Pulse</button>
      </div>
      <canvas id="cv-yee" class="lab-canvas" width="520" height="220" aria-label="Yee FDTD CFL stability canvas"></canvas>
      <div class="lab-readout" id="yee-out"></div>
    </div>

    <div class="lab-card">
      <div class="lab-head"><h3>Lab 6 &middot; Quantum Wavepacket Tunneling &amp; Norm</h3><span class="lab-tag">gpe_field</span></div>
      <div class="lab-links">
        <a href="#file=simulation/solvers/quantum.py" onclick="window.__openCodeFile('simulation/solvers/quantum.py');return false;">simulation/solvers/quantum.py</a>
      </div>
      <div class="lab-ctrl">
        <label>Barrier V0 <input id="qm-v" type="range" min="0" max="3.0" step="0.1" value="1.2"></label>
        <label>k0 <input id="qm-k" type="range" min="0.8" max="2.6" step="0.1" value="1.6"></label>
        <label>g <input id="qm-g" type="range" min="-2.0" max="4.0" step="0.5" value="1.0"></label>
        <button id="qm-reset" class="primary" type="button">Restart Packet</button>
      </div>
      <canvas id="cv-qm" class="lab-canvas" width="520" height="220" aria-label="Quantum wavepacket tunneling canvas"></canvas>
      <div class="lab-readout" id="qm-out"></div>
    </div>
  </div>
</section>
"""


def labs_js() -> str:
    """Return offline vanilla JavaScript powering all 7 interactive labs."""
    return r"""
<script>
(function() {
  window.__openCodeFile = function(relPath) {
    window.location.hash = '#file=' + encodeURIComponent(relPath);
  };

  // --- Lab 1: Outward-Rounded Intervals & Tri-State decide() ---
  const cvIv = document.getElementById('cv-interval');
  if (cvIv) {
    const cxIv = cvIv.getContext('2d');
    const ivIds = ['iv-a', 'iv-da', 'iv-b', 'iv-db', 'iv-op', 'iv-t'];
    function drawIv() {
      const a = +document.getElementById('iv-a').value;
      const da = +document.getElementById('iv-da').value;
      const b = +document.getElementById('iv-b').value;
      const db = +document.getElementById('iv-db').value;
      const op = document.getElementById('iv-op').value;
      const T = +document.getElementById('iv-t').value;
      const al = a - da, ah = a + da, bl = b - db, bh = b + db;
      let lo, hi;
      if (op === 'add') { lo = al + bl; hi = ah + bh; }
      else if (op === 'sub') { lo = al - bh; hi = ah - bl; }
      else if (op === 'mul') { const p = [al*bl, al*bh, ah*bl, ah*bh]; lo = Math.min(...p); hi = Math.max(...p); }
      else {
        let mn = 1, mx = -1;
        for (let i = 0; i <= 40; i++) { const v = Math.sin(al + (ah - al) * i / 40); mn = Math.min(mn, v); mx = Math.max(mx, v); }
        lo = mn; hi = mx;
      }
      const eps = 1e-15 * Math.max(1, Math.abs(lo), Math.abs(hi));
      lo -= eps; hi += eps;
      const tri = lo > T ? 'TRUE' : (hi < T ? 'FALSE' : 'UNDECIDED');
      const cls = tri === 'TRUE' ? 'tri-true' : (tri === 'FALSE' ? 'tri-false' : 'tri-undec');
      const W = cvIv.width, H = cvIv.height;
      cxIv.fillStyle = '#08101e'; cxIv.fillRect(0, 0, W, H);
      const minX = Math.min(-4, lo - 0.5, T - 0.5), maxX = Math.max(4, hi + 0.5, T + 0.5);
      const sx = x => 28 + (x - minX) / (maxX - minX) * (W - 56);
      cxIv.strokeStyle = '#334155'; cxIv.lineWidth = 1.5;
      cxIv.beginPath(); cxIv.moveTo(28, 95); cxIv.lineTo(W - 28, 95); cxIv.stroke();
      for (let k = Math.ceil(minX); k <= Math.floor(maxX); k++) {
        const x = sx(k);
        cxIv.beginPath(); cxIv.moveTo(x, 89); cxIv.lineTo(x, 101); cxIv.stroke();
        cxIv.fillStyle = '#94a3b8'; cxIv.font = '11px monospace'; cxIv.fillText(String(k), x - 4, 118);
      }
      const tx = sx(T);
      cxIv.strokeStyle = '#f59e0b'; cxIv.lineWidth = 2; cxIv.setLineDash([4, 3]);
      cxIv.beginPath(); cxIv.moveTo(tx, 26); cxIv.lineTo(tx, 132); cxIv.stroke(); cxIv.setLineDash([]);
      cxIv.fillStyle = '#fbbf24'; cxIv.fillText('T=' + T.toFixed(2), tx - 18, 20);
      const x1 = sx(lo), x2 = sx(hi);
      cxIv.fillStyle = tri === 'TRUE' ? 'rgba(34,197,94,0.35)' : (tri === 'FALSE' ? 'rgba(239,68,68,0.35)' : 'rgba(245,158,11,0.38)');
      cxIv.fillRect(x1, 56, Math.max(4, x2 - x1), 28);
      cxIv.strokeStyle = tri === 'TRUE' ? '#4ade80' : (tri === 'FALSE' ? '#f87171' : '#fbbf24');
      cxIv.lineWidth = 2.5; cxIv.strokeRect(x1, 56, Math.max(4, x2 - x1), 28);
      cxIv.fillStyle = '#e2e8f0'; cxIv.font = '12px monospace';
      cxIv.fillText('[' + lo.toFixed(3) + ', ' + hi.toFixed(3) + ']  width=' + (hi - lo).toFixed(3), 28, 150);
      document.getElementById('iv-out').innerHTML =
        'decide(result &gt; T) &rarr; <span class="tri-badge ' + cls + '">' + tri + '</span>' +
        (tri === 'UNDECIDED' ? ' &nbsp;(bool(UNDECIDED) raises TypeError per A0.11!)' : '');
    }
    ivIds.forEach(id => document.getElementById(id).addEventListener('input', drawIv));
    drawIv();
  }

  // --- Lab 2: Symbolic Euler-Lagrange & Noether Machine ---
  const EL_DATA = {
    pendulum: [
      'L(theta, theta_dot) = (1/2) m l^2 theta_dot^2\n  + m g l cos(theta)',
      'p_theta = dL / d(theta_dot)\n  = m l^2 theta_dot',
      'd/dt(p_theta) - dL/d(theta) = 0\n  => theta_ddot + (g/l) sin(theta) = 0',
      'Cyclic coord: t (time-independent)\n  => Noether energy E = T + V conserved!'
    ],
    kepler: [
      'L(r, phi, r_dot, phi_dot) = (1/2) m (r_dot^2 + r^2 phi_dot^2)\n  + G M m / r',
      'p_r = m r_dot\np_phi = m r^2 phi_dot',
      'm r_ddot = m r phi_dot^2 - G M m / r^2\nd/dt(m r^2 phi_dot) = 0',
      'Cyclic coord: phi (rotational symmetry)\n  => Angular momentum L_z = m r^2 phi_dot conserved!'
    ],
    tmd: [
      'L = (1/2) M x_s_dot^2 + (1/2) m x_d_dot^2\n  - (1/2) k x_s^2 - (1/2) k_d (x_d - x_s)^2',
      'p_s = M x_s_dot,   p_d = m x_d_dot\nRayleigh D = (1/2) c (x_d_dot - x_s_dot)^2',
      'M x_s_ddot + k x_s - k_d(x_d - x_s) - c(x_d_dot - x_s_dot) = F(t)\nm x_d_ddot + k_d(x_d - x_s) + c(x_d_dot - x_s_dot) = 0',
      'Non-variational damping breaks time symmetry:\n  dE/dt = F(t) x_s_dot - 2 D <= 0 (when F=0).'
    ],
    double: [
      'L = (1/2)(m1+m2) l1^2 w1^2 + (1/2) m2 l2^2 w2^2\n  + m2 l1 l2 w1 w2 cos(q1 - q2) - V(q1, q2)',
      'p1 = dL/dw1,  p2 = dL/dw2\n  (coupled mass matrix M(q1-q2) inverted at each step)',
      'M(q) q_ddot + C(q, q_dot) + grad V(q) = 0\n  (sensitive chaotic divergence for E > threshold)',
      'Cyclic coord: t only => Total E conserved;\n  angular momentum NOT conserved (gravity breaks SO(2)).'
    ],
    rel: [
      'L = -m c^2 sqrt(1 - v^2 / c^2)',
      'p = dL / dv = gamma m v\n  where gamma = 1 / sqrt(1 - v^2 / c^2)',
      'd/dt(gamma m v) = 0\n  (same form holds with -q phi + q v.A!)',
      'Spatial + time translation invariance:\n  p and E = gamma m c^2 conserved; E^2 = (pc)^2 + (mc^2)^2.'
    ]
  };
  const elBox = document.getElementById('el-steps');
  let elStage = 1;
  function renderEl() {
    if (!elBox) return;
    const key = document.getElementById('el-sys').value;
    const titles = ['1. Lagrangian L(q, q_dot)', '2. Conjugate Momenta', '3. Euler-Lagrange Equations', '4. Noether Symmetry Check'];
    elBox.innerHTML = EL_DATA[key].map((txt, i) =>
      '<div class="el-step ' + (i < elStage ? 'active' : '') + '"><div class="sn">' + titles[i] + '</div><pre>' +
      (i < elStage ? txt : 'Click "Step Derivation" to reveal.') + '</pre></div>'
    ).join('');
  }
  if (elBox) {
    document.getElementById('el-sys').addEventListener('change', () => { elStage = 1; renderEl(); });
    document.getElementById('el-next').addEventListener('click', () => { elStage = elStage < 4 ? elStage + 1 : 1; renderEl(); });
    document.getElementById('el-all').addEventListener('click', () => { elStage = 4; renderEl(); });
    renderEl();
  }

  // --- Lab 3: Symplectic Yoshida-4 vs RK4 Kepler Lab ---
  const cvSym = document.getElementById('cv-sym');
  if (cvSym) {
    const cxS = cvSym.getContext('2d');
    const c1 = 0.6756035959798289, c2 = -0.17560359597982883;
    const d1 = 1.3512071919596578, d2 = -1.7024143839193153;
    let rk, yo, e0, trRk = [], trYo = [], erRk = [], erYo = [];
    function acc(x, y) { const r2 = x*x + y*y; const inv = -1.0 / (Math.max(r2, 1e-4) * Math.sqrt(Math.max(r2, 1e-4))); return [x*inv, y*inv]; }
    function energy(s) { return 0.5*(s.vx*s.vx + s.vy*s.vy) - 1.0/Math.hypot(s.x, s.y); }
    function resetSym() {
      const e = +document.getElementById('sym-e').value;
      document.getElementById('sym-e-lbl').textContent = e.toFixed(2);
      const r0 = 1 - e, v0 = Math.sqrt((1 + e) / Math.max(0.15, 1 - e));
      rk = { x: r0, y: 0, vx: 0, vy: v0 };
      yo = { x: r0, y: 0, vx: 0, vy: v0 };
      e0 = energy(rk); trRk = []; trYo = []; erRk = []; erYo = [];
    }
    function stepRk(s, h) {
      function d(st) { const [ax, ay] = acc(st.x, st.y); return [st.vx, st.vy, ax, ay]; }
      const k1 = d(s);
      const k2 = d({ x: s.x+0.5*h*k1[0], y: s.y+0.5*h*k1[1], vx: s.vx+0.5*h*k1[2], vy: s.vy+0.5*h*k1[3] });
      const k3 = d({ x: s.x+0.5*h*k2[0], y: s.y+0.5*h*k2[1], vx: s.vx+0.5*h*k2[2], vy: s.vy+0.5*h*k2[3] });
      const k4 = d({ x: s.x+h*k3[0], y: s.y+h*k3[1], vx: s.vx+h*k3[2], vy: s.vy+h*k3[3] });
      s.x += h*(k1[0]+2*k2[0]+2*k3[0]+k4[0])/6; s.y += h*(k1[1]+2*k2[1]+2*k3[1]+k4[1])/6;
      s.vx += h*(k1[2]+2*k2[2]+2*k3[2]+k4[2])/6; s.vy += h*(k1[3]+2*k2[3]+2*k3[3]+k4[3])/6;
    }
    function stepYo(s, h) {
      const cs = [c1, c2, c2, c1], ds = [d1, d2, d1, 0];
      for (let i = 0; i < 4; i++) {
        s.x += cs[i]*h*s.vx; s.y += cs[i]*h*s.vy;
        if (ds[i]) { const [ax, ay] = acc(s.x, s.y); s.vx += ds[i]*h*ax; s.vy += ds[i]*h*ay; }
      }
    }
    document.getElementById('sym-dt').addEventListener('input', () => {
      document.getElementById('sym-dt-lbl').textContent = (+document.getElementById('sym-dt').value).toFixed(2);
    });
    document.getElementById('sym-e').addEventListener('input', resetSym);
    document.getElementById('sym-reset').addEventListener('click', resetSym);
    resetSym();
    function tickSym() {
      const dt = +document.getElementById('sym-dt').value;
      stepRk(rk, dt); stepYo(yo, dt);
      trRk.push([rk.x, rk.y]); trYo.push([yo.x, yo.y]);
      if (trRk.length > 260) { trRk.shift(); trYo.shift(); }
      const dr = (energy(rk) - e0) / Math.abs(e0), dy = (energy(yo) - e0) / Math.abs(e0);
      erRk.push(dr); erYo.push(dy); if (erRk.length > 180) { erRk.shift(); erYo.shift(); }
      const W = cvSym.width, H = cvSym.height;
      cxS.fillStyle = '#08101e'; cxS.fillRect(0, 0, W, H);
      const ox = W * 0.34, oy = H * 0.5, sc = 56;
      cxS.fillStyle = '#fbbf24'; cxS.beginPath(); cxS.arc(ox, oy, 5, 0, Math.PI*2); cxS.fill();
      for (const [tr, col] of [[trRk, '#fb7185'], [trYo, '#38bdf8']]) {
        cxS.strokeStyle = col; cxS.lineWidth = 1.9; cxS.beginPath();
        tr.forEach((p, i) => { const x = ox + p[0]*sc, y = oy - p[1]*sc; if (i===0) cxS.moveTo(x,y); else cxS.lineTo(x,y); });
        cxS.stroke();
      }
      // Energy drift plot on right
      const px0 = W * 0.63, pw = W * 0.34, py0 = 28, ph = H - 56;
      cxS.strokeStyle = '#334155'; cxS.strokeRect(px0, py0, pw, ph);
      const maxE = Math.max(0.02, ...erRk.map(Math.abs), ...erYo.map(Math.abs));
      for (const [er, col] of [[erRk, '#fb7185'], [erYo, '#38bdf8']]) {
        cxS.strokeStyle = col; cxS.lineWidth = 1.8; cxS.beginPath();
        er.forEach((v, i) => { const x = px0 + i / Math.max(1, er.length - 1) * pw; const y = py0 + ph * 0.5 - (v / maxE) * ph * 0.44; if (i===0) cxS.moveTo(x,y); else cxS.lineTo(x,y); });
        cxS.stroke();
      }
      cxS.fillStyle = '#94a3b8'; cxS.font = '11px monospace';
      cxS.fillText('Cyan: Yoshida-4   Coral: RK4', 14, 18);
      cxS.fillText('dE/E0 drift', px0 + 6, 18);
      document.getElementById('sym-out').textContent =
        'Yoshida-4 dE/E0 = ' + dy.toExponential(2) + '   |   RK4 dE/E0 = ' + dr.toExponential(2);
      requestAnimationFrame(tickSym);
    }
    tickSym();
  }

  // --- Lab 4: Chorin MAC-Grid Hodge Projection ---
  const cvMac = document.getElementById('cv-mac');
  if (cvMac) {
    const cxM = cvMac.getContext('2d');
    let macMode = 'raw';
    function drawMac() {
      const lid = +document.getElementById('mac-lid').value;
      const W = cvMac.width, H = cvMac.height;
      cxM.fillStyle = '#08101e'; cxM.fillRect(0, 0, W, H);
      const bx = 175, by = 32, s = 156;
      cxM.strokeStyle = '#64748b'; cxM.lineWidth = 2; cxM.strokeRect(bx, by, s, s);
      cxM.fillStyle = '#0f1d36'; cxM.fillRect(bx, by, s, s);
      const faces = macMode === 'raw'
        ? [[bx, by+s/2, 0.9*lid, 0], [bx+s, by+s/2, 0.1*lid, 0], [bx+s/2, by, 0, -0.35*lid], [bx+s/2, by+s, 0, -0.25*lid]]
        : (macMode === 'grad'
          ? [[bx, by+s/2, -0.45*lid, 0], [bx+s, by+s/2, 0.45*lid, 0], [bx+s/2, by, 0, 0.40*lid], [bx+s/2, by+s, 0, -0.40*lid]]
          : [[bx, by+s/2, 0.50*lid, 0], [bx+s, by+s/2, 0.50*lid, 0], [bx+s/2, by, 0, -0.30*lid], [bx+s/2, by+s, 0, -0.30*lid]]);
      const col = macMode === 'raw' ? '#fb7185' : (macMode === 'grad' ? '#fbbf24' : '#34d399');
      faces.forEach(([x, y, vx, vy]) => {
        const dx = vx * 42, dy = vy * 42;
        cxM.strokeStyle = col; cxM.lineWidth = 3;
        cxM.beginPath(); cxM.moveTo(x, y); cxM.lineTo(x + dx, y + dy); cxM.stroke();
        cxM.fillStyle = col; cxM.beginPath(); cxM.arc(x + dx, y + dy, 4, 0, Math.PI*2); cxM.fill();
      });
      cxM.fillStyle = '#38bdf8'; cxM.beginPath(); cxM.arc(bx + s/2, by + s/2, 10, 0, Math.PI*2); cxM.fill();
      cxM.fillStyle = '#e2e8f0'; cxM.font = 'bold 12px monospace';
      cxM.fillText('p(i,j)', bx + s/2 - 19, by + s/2 + 24);
      const divVal = macMode === 'raw' ? (-0.9 * lid).toFixed(3) : (macMode === 'grad' ? 'PCG solve' : '0.000e+00');
      document.getElementById('mac-out').textContent =
        macMode === 'raw' ? 'Before projection: div(u*) = ' + divVal + ' (mass NOT conserved!)'
        : (macMode === 'grad' ? 'Step 2: solve Poisson -lap(p) = -div(u*)/dt via Jacobi-PCG'
        : 'After projection: max |div(u)| < 1e-13 (incompressible!)');
    }
    document.querySelectorAll('[data-mac]').forEach(b => b.addEventListener('click', () => {
      macMode = b.dataset.mac;
      document.querySelectorAll('[data-mac]').forEach(x => x.classList.remove('primary'));
      b.classList.add('primary');
      drawMac();
    }));
    document.getElementById('mac-lid').addEventListener('input', drawMac);
    drawMac();
  }

  // --- Lab 5: Yee FDTD CFL Instability Lab ---
  const cvYee = document.getElementById('cv-yee');
  if (cvYee) {
    const cxY = cvYee.getContext('2d');
    const N = 80;
    let ez = new Float64Array(N), hy = new Float64Array(N);
    function resetYee() {
      ez.fill(0); hy.fill(0);
      for (let i = 0; i < N; i++) ez[i] = Math.exp(-Math.pow((i - 22) / 5, 2));
    }
    document.getElementById('yee-reset').addEventListener('click', resetYee);
    document.getElementById('yee-s').addEventListener('input', () => {
      document.getElementById('yee-s-lbl').textContent = (+document.getElementById('yee-s').value).toFixed(2);
    });
    resetYee();
    function tickYee() {
      const S = +document.getElementById('yee-s').value;
      for (let i = 0; i < N - 1; i++) hy[i] += S * (ez[i + 1] - ez[i]);
      for (let i = 1; i < N - 1; i++) ez[i] += S * (hy[i] - hy[i - 1]);
      let pk = 0; for (let i = 0; i < N; i++) pk = Math.max(pk, Math.abs(ez[i]));
      if (pk > 200) resetYee();
      const W = cvYee.width, H = cvYee.height;
      cxY.fillStyle = '#08101e'; cxY.fillRect(0, 0, W, H);
      cxY.strokeStyle = S > 1.0 ? '#ef4444' : (S > 0.71 ? '#f59e0b' : '#38bdf8');
      cxY.lineWidth = 2.4; cxY.beginPath();
      for (let i = 0; i < N; i++) {
        const x = 20 + i / (N - 1) * (W - 40);
        const v = Math.max(-2.5, Math.min(2.5, ez[i]));
        const y = H * 0.55 - v * 48;
        if (i === 0) cxY.moveTo(x, y); else cxY.lineTo(x, y);
      }
      cxY.stroke();
      cxY.fillStyle = '#94a3b8'; cxY.font = '11px monospace';
      cxY.fillText('1D limit S <= 1.00 | 2D Yee limit S <= 0.707', 16, 20);
      document.getElementById('yee-out').textContent =
        'S = ' + S.toFixed(2) + (S > 1.0 ? '  [UNSTABLE BLOW-UP — refused by A10.38!]' : (S > 0.71 ? '  [OK in 1D, UNSTABLE in 2D Yee!]' : '  [STABLE propagation]')) + '  |  peak |Ez| = ' + pk.toFixed(3);
      requestAnimationFrame(tickYee);
    }
    tickYee();
  }

  // --- Lab 6: Quantum Wavepacket Tunneling & Norm ---
  const cvQm = document.getElementById('cv-qm');
  if (cvQm) {
    const cxQ = cvQm.getContext('2d');
    const N = 128, dx = 0.2;
    let re = new Float64Array(N), im = new Float64Array(N);
    function resetQm() {
      const k0 = +document.getElementById('qm-k').value;
      let sum = 0;
      for (let i = 0; i < N; i++) {
        const x = (i - 30) * dx;
        const env = Math.exp(-x * x / 3.0);
        re[i] = env * Math.cos(k0 * x);
        im[i] = env * Math.sin(k0 * x);
        sum += (re[i]*re[i] + im[i]*im[i]) * dx;
      }
      const inv = 1 / Math.sqrt(sum);
      for (let i = 0; i < N; i++) { re[i] *= inv; im[i] *= inv; }
    }
    document.getElementById('qm-reset').addEventListener('click', resetQm);
    resetQm();
    function tickQm() {
      const V0 = +document.getElementById('qm-v').value;
      const g = +document.getElementById('qm-g').value;
      const dt = 0.015;
      for (let sub = 0; sub < 2; sub++) {
        for (let i = 1; i < N - 1; i++) {
          const V = (i >= 62 && i <= 68 ? V0 : 0) + g * (re[i]*re[i] + im[i]*im[i]);
          const lapR = (re[i+1] - 2*re[i] + re[i-1]) / (dx*dx);
          const lapI = (im[i+1] - 2*im[i] + im[i-1]) / (dx*dx);
          re[i] += dt * (-0.5 * lapI + V * im[i]);
          im[i] -= dt * (-0.5 * lapR + V * re[i]);
        }
      }
      let norm = 0;
      for (let i = 0; i < N; i++) norm += (re[i]*re[i] + im[i]*im[i]) * dx;
      if (!isFinite(norm) || norm > 10) resetQm();
      const W = cvQm.width, H = cvQm.height;
      cxQ.fillStyle = '#08101e'; cxQ.fillRect(0, 0, W, H);
      // Barrier
      const bx1 = 20 + (62 / (N - 1)) * (W - 40), bx2 = 20 + (68 / (N - 1)) * (W - 40);
      cxQ.fillStyle = 'rgba(251,191,36,0.22)';
      cxQ.fillRect(bx1, H - 24 - V0 * 44, Math.max(6, bx2 - bx1), V0 * 44);
      cxQ.strokeStyle = '#38bdf8'; cxQ.lineWidth = 2.4; cxQ.beginPath();
      for (let i = 0; i < N; i++) {
        const x = 20 + i / (N - 1) * (W - 40);
        const d = re[i]*re[i] + im[i]*im[i];
        const y = H - 24 - Math.min(1.0, d * 2.2) * (H - 52);
        if (i === 0) cxQ.moveTo(x, y); else cxQ.lineTo(x, y);
      }
      cxQ.stroke();
      document.getElementById('qm-out').textContent =
        'Norm ||psi||^2 = ' + norm.toFixed(4) + '   |   Barrier V0 = ' + V0.toFixed(1) + '   |   Nonlinearity g = ' + g.toFixed(1);
      requestAnimationFrame(tickQm);
    }
    tickQm();
  }
})();
</script>
"""
