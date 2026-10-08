/*
 * Chapter 14's applet, "Waves, and the speed of a push". Every number is worked by the ports
 * of the engine's arithmetic: Tier 0's quantities (kit.Q: decimal, sqrt, mul, div) and
 * Tier 1's sines with ranges (PhysicsTier1: PI, sin), in the order of
 * engine/tier9_oscillation/chain.py's normal_modes and A_MILLION_BEADS's chain. The motion
 * drawn is the mode's shape times cos ω t, a picture of the closed form; nothing is stepped.
 *
 *   ch14.beads  a 1 kg steel bar 1 m long as N beads, k a²/m = c² with c = 5200 m/s, free at
 *               both ends: the n-th mode's shape, its frequency with its range, the bar's
 *               n c/(2L), the shortfall and its bound (n π/(2N))²/6
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const V = globalThis.PhysicsTier1;
  const { METRE, METRE_PER_SECOND, KILOGRAM, DIMENSIONLESS } = Q;

  const COUNTS = ["2", "3", "4", "6", "8", "12", "16", "24", "48", "96"];
  const MODES = ["1", "2", "3", "4", "5", "6"];

  /** A_MILLION_BEADS's chain: spacing L/N, bead 1 kg/N, stiffness bead (c/spacing)². */
  function beadChain(count) {
    const spacing = Q.decimal("1", METRE).mul(1.0 / count);
    const bead = Q.decimal("1", KILOGRAM).mul(1.0 / count);
    const speed = Q.decimal("5200", METRE_PER_SECOND);
    const stiffness = bead.mul(speed.div(spacing)).mul(speed.div(spacing));
    return { spacing, bead, stiffness };
  }

  /** chain.normal_modes for free ends: ω_n = 2 √(k/m) sin(n π / (2N)), and the n-th shape. */
  function freeMode(count, n, bead, stiffness) {
    const top = Q.sqrt(stiffness.div(bead)).mul(2.0);
    const angle = V.PI.mul(new Q.Quantity(n, DIMENSIONLESS)).div(2 * count);
    const omega = top.mul(V.sin(angle));
    const shape = [];
    for (let j = 1; j <= count; j += 1) {
      shape.push(Math.cos((n * Math.PI * (2 * j - 1)) / (2 * count))); // drawn only
    }
    return { omega, shape };
  }

  kit.define("ch14.beads", (root) => {
    const beads = kit.slider(root, { name: "count", label: "beads N =", values: COUNTS, start: 3 });
    const mode = kit.slider(root, { name: "mode", label: "mode n =", values: MODES, start: 0 });
    const play = kit.button(root, { name: "play", label: "Play" });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(beads.node, mode.node, play), picture, out);

    let phase = 0;
    let current = null;

    const draw = () => {
      if (!current) return;
      picture.replaceChildren();
      const width = Math.max(picture.clientWidth || 420, 260);
      const height = 150;
      const svg = kit.svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height, role: "img" });
      const left = 24;
      const span = width - 48;
      const count = current.shape.length;
      const swing = Math.cos(phase);
      // each bead at its place along the bar, moved along the bar by its share of the mode,
      // and drawn a second time above, its displacement turned upward for the eye
      const along = 0.35 * (span / Math.max(count, 2));
      const points = [];
      current.shape.forEach((s, i) => {
        const rest = left + (span * (i + 0.5)) / count;
        const x = rest + along * s * swing;
        svg.append(kit.svg("circle", { cx: x, cy: 112, r: count > 40 ? 2 : 4, class: "range-dot" }));
        points.push(`${rest.toFixed(1)},${(62 - 36 * s * swing).toFixed(1)}`);
      });
      svg.append(kit.svg("polyline", { points: points.join(" "), class: "range-line", fill: "none" }));
      svg.append(kit.svg("line", { x1: left, y1: 62, x2: left + span, y2: 62, class: "grid" }));
      svg.append(kit.svg("text", { x: 8, y: 16 }, "above: each bead's displacement, drawn upward"));
      svg.append(kit.svg("text", { x: 8, y: 142 }, "below: the beads as they move, along the bar"));
      picture.append(svg);
    };

    const update = () => {
      try {
        const count = Number(beads.value);
        const n = Math.min(Number(mode.value), count - 1);
        const { bead, stiffness } = beadChain(count);
        const found = freeMode(count, n, bead, stiffness);
        const hertz = found.omega.div(2.0 * Math.PI);
        const bar = Q.decimal("5200", METRE_PER_SECOND).div(Q.decimal("1", METRE).mul(2.0)).mul(n);
        const shortfall = hertz.div(bar).rsub(1.0);
        const x = (n * Math.PI) / (2 * count);
        current = found;
        out.replaceChildren(kit.readout([
          ["mode shown", `n = ${n}${n < Number(mode.value) ? ` (N − 1 is the highest)` : ""}`],
          ["ω_n = 2 √(k/m) sin(n π/2N)", kit.range(found.omega)],
          ["its frequency f_n", kit.range(hertz)],
          ["the continuous bar's n c / 2L", kit.range(bar)],
          ["shortfall 1 − f_n / (n c/2L)", kit.range(shortfall, 4)],
          ["its bound (n π/2N)² / 6", kit.short(x * x / 6, 4)],
        ]));
        draw();
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
      }
    };

    const loop = kit.animate((seconds) => {
      phase += 2.0 * Math.PI * 0.5 * seconds; // one swing every 2 s, for the eye
      draw();
    });
    play.addEventListener("click", () => {
      if (loop.running) {
        loop.stop();
        play.textContent = "Play";
      } else {
        loop.start();
        play.textContent = "Pause";
      }
    });
    for (const control of [beads, mode]) control.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });
})();
