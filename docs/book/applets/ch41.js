/*
 * Chapter 41's applet, "Open quantum systems and decoherence".
 *
 *   ch41.bloch  exact rotating-frame optical Bloch evolution of a driven two-level qubit under
 *               GKSL Lindblad relaxation (T₁) and pure dephasing (γ_φ), enforcing 1/T₂ = 1/(2T₁) + γ_φ:
 *               live 3D-projected Bloch-ball spiral beside time series of inversion s_z(t),
 *               transverse coherence |s_⊥(t)|, purity Tr(ρ²), and von Neumann entropy S(ρ).
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;

  const T1_VALUES = [0.6, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0];
  const GAMMA_PHI = [0.0, 0.1, 0.25, 0.5, 1.0, 2.0];
  const RABI_VALUES = [0.0, 1.0, 2.0, 3.5, 5.0];
  const DETUNING = 1.6;
  const T_MAX = 8.0;
  const DT = 0.02;

  function initialVector(mode) {
    if (mode === "excited") return [0.0, 0.0, 1.0];
    if (mode === "tilted") return [Math.sin(Math.PI / 3), 0.0, Math.cos(Math.PI / 3)];
    return [1.0, 0.0, 0.0]; // |+⟩ on equator
  }

  /** RK4 integration of rotating-frame optical Bloch equations. */
  function integrate(t1, gammaPhi, omega, mode) {
    const g1 = 1.0 / t1;
    const g2 = 0.5 * g1 + gammaPhi;
    const rhs = (s) => [
      -DETUNING * s[1] - g2 * s[0],
      DETUNING * s[0] - omega * s[2] - g2 * s[1],
      omega * s[1] - g1 * (s[2] + 1.0),
    ];
    let s = initialVector(mode);
    const steps = Math.round(T_MAX / DT);
    const rows = [];
    for (let i = 0; i <= steps; i += 1) {
      const t = i * DT;
      const r2 = s[0] * s[0] + s[1] * s[1] + s[2] * s[2];
      const r = Math.sqrt(Math.min(1.0, r2));
      const perp = Math.hypot(s[0], s[1]);
      const purity = 0.5 * (1.0 + r2);
      const lp = Math.max(1e-15, 0.5 * (1.0 + r));
      const lm = Math.max(1e-15, 0.5 * (1.0 - r));
      const entropy = -(lp * Math.log(lp) + (lm > 1e-14 ? lm * Math.log(lm) : 0));
      rows.push({ t, x: s[0], y: s[1], z: s[2], r, perp, purity, entropy });
      if (i === steps) break;
      const k1 = rhs(s);
      const k2 = rhs([s[0] + 0.5 * DT * k1[0], s[1] + 0.5 * DT * k1[1], s[2] + 0.5 * DT * k1[2]]);
      const k3 = rhs([s[0] + 0.5 * DT * k2[0], s[1] + 0.5 * DT * k2[1], s[2] + 0.5 * DT * k2[2]]);
      const k4 = rhs([s[0] + DT * k3[0], s[1] + DT * k3[1], s[2] + DT * k3[2]]);
      s = [
        s[0] + (DT / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
        s[1] + (DT / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
        s[2] + (DT / 6) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]),
      ];
    }
    return { rows, g1, g2, t2: 1.0 / g2 };
  }

  /** Simple orthographic projection of (x, y, z) on the Bloch ball. */
  function project(x, y, z, cx, cy, R) {
    const az = 0.58;
    const el = 0.34;
    const ca = Math.cos(az);
    const sa = Math.sin(az);
    const ce = Math.cos(el);
    const se = Math.sin(el);
    const u = -sa * x + ca * y;
    const v = -se * (ca * x + sa * y) + ce * z;
    return [cx + R * u, cy - R * v];
  }

  kit.define("ch41.bloch", (root) => {
    const t1Slider = kit.slider(root, {
      name: "t1",
      label: "relaxation T₁ =",
      values: T1_VALUES,
      start: 3,
      show: (v) => v.toFixed(1),
    });
    const gpSlider = kit.slider(root, {
      name: "gphi",
      label: "pure dephasing γ_φ =",
      values: GAMMA_PHI,
      start: 2,
      show: (v) => v.toFixed(2),
    });
    const rabiSlider = kit.slider(root, {
      name: "omega",
      label: "Rabi drive Ω =",
      values: RABI_VALUES,
      start: 2,
      show: (v) => v.toFixed(1),
    });
    const stateChoice = kit.choice(root, {
      name: "init",
      label: "initial state ",
      options: [
        ["plus", "|+⟩ (equator)"],
        ["excited", "|0⟩ (north pole)"],
        ["tilted", "60° tilt"],
      ],
      start: 0,
    });
    const play = kit.button(root, { name: "play", label: "Pause" });
    const reset = kit.button(root, { name: "reset", label: "Reset" });

    const stage = kit.el("div", {
      style: "display:grid;grid-template-columns:minmax(220px,260px) 1fr;gap:12px;align-items:center;margin:8px 0;",
    });
    const canvas = kit.el("canvas", {
      style: "width:100%;height:240px;display:block;border:1px solid var(--rule, #d8d4cc);border-radius:4px;background:var(--paper, #fff);",
    });
    const chartBox = kit.el("div", { class: "chart" });
    stage.append(canvas, chartBox);
    const out = kit.el("div");
    root.append(
      kit.controls(t1Slider.node, gpSlider.node, rabiSlider.node, stateChoice.node, play, reset),
      stage,
      out,
    );

    let sim = integrate(t1Slider.value, gpSlider.value, rabiSlider.value, stateChoice.value);
    let cursor = 0;

    function drawSphere() {
      const dpr = Math.max(1, globalThis.devicePixelRatio || 1);
      const cssW = Math.max(canvas.clientWidth || 240, 200);
      const cssH = 240;
      if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
        canvas.width = Math.round(cssW * dpr);
        canvas.height = Math.round(cssH * dpr);
      }
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      ctx.save();
      ctx.scale(dpr, dpr);
      ctx.clearRect(0, 0, cssW, cssH);

      const cx = cssW / 2;
      const cy = cssH / 2 + 4;
      const R = Math.min(cssW, cssH) * 0.39;

      // Outer Bloch sphere silhouette
      ctx.beginPath();
      ctx.arc(cx, cy, R, 0, 2 * Math.PI);
      ctx.strokeStyle = "#9c978d";
      ctx.lineWidth = 1.2;
      ctx.stroke();

      // Equator ellipse
      ctx.beginPath();
      ctx.strokeStyle = "#cfcac0";
      ctx.setLineDash([4, 3]);
      for (let i = 0; i <= 72; i += 1) {
        const phi = (2 * Math.PI * i) / 72;
        const [px, py] = project(Math.cos(phi), Math.sin(phi), 0, cx, cy, R);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.setLineDash([]);

      // Coordinate axes
      ctx.strokeStyle = "#bdb8ae";
      ctx.lineWidth = 1;
      for (const [ax, ay, az, lbl] of [
        [1, 0, 0, "x"],
        [0, 1, 0, "y"],
        [0, 0, 1, "|0⟩"],
        [0, 0, -1, "|1⟩"],
      ]) {
        const [p0x, p0y] = project(0, 0, 0, cx, cy, R);
        const [p1x, p1y] = project(ax, ay, az, cx, cy, R);
        ctx.beginPath();
        ctx.moveTo(p0x, p0y);
        ctx.lineTo(p1x, p1y);
        ctx.stroke();
        const [lx, ly] = project(ax * 1.15, ay * 1.15, az * 1.15, cx, cy, R);
        ctx.fillStyle = "#5a564f";
        ctx.font = "11px system-ui, -apple-system, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(lbl, lx, ly + 4);
      }

      // Trajectory spiral up to cursor
      ctx.beginPath();
      ctx.strokeStyle = "#1d5fc8";
      ctx.lineWidth = 1.8;
      for (let i = 0; i <= cursor; i += 1) {
        const pt = sim.rows[i];
        const [px, py] = project(pt.x, pt.y, pt.z, cx, cy, R);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();

      // Current Bloch vector
      const cur = sim.rows[cursor];
      const [ox, oy] = project(0, 0, 0, cx, cy, R);
      const [hx, hy] = project(cur.x, cur.y, cur.z, cx, cy, R);
      ctx.beginPath();
      ctx.moveTo(ox, oy);
      ctx.lineTo(hx, hy);
      ctx.strokeStyle = "#b8295b";
      ctx.lineWidth = 2.2;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(hx, hy, 4.2, 0, 2 * Math.PI);
      ctx.fillStyle = "#b8295b";
      ctx.fill();
      ctx.restore();
    }

    function drawSeries() {
      const c = kit.chart(chartBox, {
        xs: [0, T_MAX],
        ys: [-1.05, 1.08],
        height: 240,
        xlabel: "time t (dimensionless)",
        ylabel: "s_z, |s_⊥|, Tr(ρ²)",
      });
      kit.path(c, sim.rows.map((r) => [r.t, r.z]), { class: "range-line" });
      kit.path(c, sim.rows.map((r) => [r.t, r.perp]), {
        stroke: "var(--pass, #1a7f37)",
        "stroke-width": "1.8",
      });
      kit.path(c, sim.rows.map((r) => [r.t, r.purity]), {
        class: "truth-line",
        "stroke-dasharray": "5 4",
      });
      const cur = sim.rows[cursor];
      kit.path(c, [[cur.t, -1.05], [cur.t, 1.08]], {
        stroke: "var(--ink-3, #888)",
        "stroke-dasharray": "2 3",
      });
      kit.dot(c, cur.t, cur.z, 3.6, { class: "range-dot" });
      kit.dot(c, cur.t, cur.purity, 3.6, { class: "truth-dot" });
    }

    function updateReadout() {
      const cur = sim.rows[cursor];
      const t1 = t1Slider.value;
      const t2 = sim.t2;
      out.replaceChildren(kit.readout([
        ["coherence time T₂ = 1 / (1/(2 T₁) + γ_φ)", `${kit.short(t2, 4)}  (bound 2 T₁ = ${kit.short(2 * t1, 4)})`],
        ["fundamental bound T₂ ≤ 2 T₁", kit.verdict(t2 <= 2 * t1 + 1e-12, "satisfied", "violated")],
        ["time t / Bloch radius |s(t)|", `t = ${cur.t.toFixed(2)},  |s| = ${kit.short(cur.r, 4)}`],
        ["purity Tr(ρ²) = ½(1 + |s|²)  [pink dashed]", kit.short(cur.purity, 4)],
        ["von Neumann entropy S(ρ) (nats)", `${kit.short(cur.entropy, 4)}  (max ln 2 = 0.6931)`],
      ]));
    }

    function recompute() {
      sim = integrate(t1Slider.value, gpSlider.value, rabiSlider.value, stateChoice.value);
      cursor = Math.min(cursor, sim.rows.length - 1);
      drawSphere();
      drawSeries();
      updateReadout();
    }

    const loop = kit.animate((dt) => {
      const advance = Math.max(1, Math.round((Math.min(dt, 0.05) * 1.4) / DT));
      cursor = (cursor + advance) % sim.rows.length;
      drawSphere();
      drawSeries();
      updateReadout();
    });

    play.addEventListener("click", () => {
      if (loop.running) {
        loop.stop();
        play.textContent = "Run";
      } else {
        loop.start();
        play.textContent = "Pause";
      }
    });

    reset.addEventListener("click", () => {
      cursor = 0;
      drawSphere();
      drawSeries();
      updateReadout();
    });

    for (const ctrl of [t1Slider, gpSlider, rabiSlider, stateChoice]) {
      ctrl.input.addEventListener("input", () => {
        cursor = 0;
        recompute();
      });
    }

    kit.onResize(() => {
      drawSphere();
      drawSeries();
    });
    recompute();
    loop.start();
  });
})();
