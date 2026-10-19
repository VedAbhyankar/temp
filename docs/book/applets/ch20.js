/*
 * Chapter 20's applet, "Optics". The curve is equation (20.18), the far-field pattern of N
 * slits, evaluated in the page's own double-precision arithmetic: no port of the engine, no
 * ranges, as its caption states; the engine's own pattern is interference.grating, drawn in
 * Figure 20.4.
 *
 *   ch20.slits  N slits a distance d apart, each a wide, lit by light of wavelength λ, seen
 *               on a screen 1 m away: the intensity across the screen over its central value,
 *               the single slit's envelope, and the strips a ray model would light
 *
 * Units. Millimetres on the screen, nanometres and micrometres as labelled.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const COUNTS = ["2", "3", "5", "10"];
  const SEPARATIONS = ["0.1", "0.2", "0.5"]; // mm
  const WIDTHS = ["5", "10", "20", "50"]; // μm
  const WAVELENGTHS = ["400", "450", "500", "550", "576.6", "600", "650", "700"]; // nm
  const SCREEN = 1.0; // m
  const REACH = 12.0; // mm either side of the centre

  const sinc = (x) => (Math.abs(x) < 1e-12 ? 1.0 : Math.sin(x) / x);

  // (sin Nψ / (N sin ψ))² sinc²(π a sin θ / λ), with the array factor's limit 1 at sin ψ = 0
  const pattern = (count, d, a, lambda, theta) => {
    const s = Math.sin(theta);
    const psi = (Math.PI * d * s) / lambda;
    const sp = Math.sin(psi);
    const array = Math.abs(sp) < 1e-12 ? 1.0 : Math.sin(count * psi) / (count * sp);
    const env = sinc((Math.PI * a * s) / lambda);
    return [array * array * env * env, env * env];
  };

  kit.define("ch20.slits", (root) => {
    const count = kit.slider(root, { name: "n", label: "slits N =", values: COUNTS, start: 0 });
    const sep = kit.slider(root, { name: "d", label: "spacing d, mm =", values: SEPARATIONS, start: 1 });
    const width = kit.slider(root, { name: "a", label: "width a, μm =", values: WIDTHS, start: 1 });
    const wave = kit.slider(root, { name: "l", label: "wavelength λ, nm =", values: WAVELENGTHS, start: 4 });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(count.node, sep.node, width.node, wave.node), picture, out);
    let drawn = null;

    const draw = () => {
      if (!drawn) return;
      const chart = kit.chart(picture, { xs: [-REACH, REACH], ys: [0, 1.05], height: 240, xlabel: "y on the screen, mm", ylabel: "I / I₀" });
      kit.path(chart, drawn.envelope, { class: "truth-line", "stroke-dasharray": "5 4" });
      kit.path(chart, drawn.curve, { class: "range-line" });
      for (const x of drawn.strips) kit.path(chart, [[x, 0], [x, 1.0]], { stroke: "var(--ink-3, #888)" });
    };

    const update = () => {
      const N = Number(count.value);
      const d = Number(sep.value) * 1e-3;
      const a = Number(width.value) * 1e-6;
      const lambda = Number(wave.value) * 1e-9;
      if (a >= d) {
        out.replaceChildren(kit.refusal(new Error("each slit must be narrower than the spacing")));
        drawn = null;
        return;
      }
      const curve = [];
      const envelope = [];
      for (let k = 0; k <= 960; k += 1) {
        const y = -REACH + (2 * REACH * k) / 960;
        const theta = Math.atan((y * 1e-3) / SCREEN);
        const [both, one] = pattern(N, d, a, lambda, theta);
        curve.push([y, both]);
        envelope.push([y, one]);
      }
      const strips = [];
      for (let j = 0; j < N; j += 1) strips.push((j - (N - 1) / 2) * d * 1e3);
      drawn = { curve, envelope, strips };
      out.replaceChildren(kit.readout([
        ["fringe spacing λL/d, mm", kit.short((lambda * SCREEN) / d * 1e3, 5)],
        ["envelope's first zero λL/a, mm", kit.short((lambda * SCREEN) / a * 1e3, 5)],
        ["zeros between two orders", String(N - 1)],
        ["one slit's Fresnel number (a/2)²/(λL)", kit.short(((a / 2) ** 2) / (lambda * SCREEN), 3)],
        ["what rays give", `${N} strips ${width.value} μm wide at the slits' places`],
      ]));
      draw();
    };

    for (const control of [count, sep, width, wave]) control.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });
})();
