/*
 * Chapter 13's applet, "Oscillators". Every number is worked by the port of the engine's
 * arithmetic-geometric mean, docs/book/port/tier9.js (engine/tier9_oscillation/elliptic.py,
 * closed_form.py), on Tier 0's quantities and Tier 1's cosine with ranges.
 *
 *   ch13.period  a pendulum let go at the amplitude θ₀: Gauss's two sequences a_n and b_n
 *                from a₀ = 1, b₀ = cos(θ₀/2), step by step with the bracket between them,
 *                the period over the small-swing period T/T₀ = 1/M with its range, and the
 *                period of a 1 m pendulum in the Earth's pull, g = 9.82022 m/s², beside the
 *                small-swing 2.00502 s, with the curve of T/T₀ against θ₀ and the point read
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const AMPLITUDES = ["2", "10", "30", "45", "60", "80", "90", "120", "150", "170", "179"];
  const T0 = 2.0 * Math.PI * Math.sqrt(1.0 / 9.82022); // drawing: the small-swing period of 1 m

  kit.define("ch13.period", (root) => {
    const V = globalThis.PhysicsTier1;
    const N = globalThis.PhysicsTier9;
    const amplitude = kit.slider(root, { name: "a", label: "amplitude θ₀ (degrees) =", values: AMPLITUDES, start: 5 });
    const picture = kit.el("div", { class: "chart" });
    const steps = kit.el("div");
    const out = kit.el("div");
    root.append(kit.controls(amplitude.node), picture, steps, out);
    let point = null;

    const draw = () => {
      const chart = kit.chart(picture, { xs: [0, 180], ys: [1, 4], height: 240, xlabel: "θ₀, degrees", ylabel: "T / T₀" });
      const curve = [];
      for (let d = 1; d <= 178; d += 1) {
        curve.push([d, N.pendulumPeriodRatio(new Q.Quantity((d * Math.PI) / 180)).value]);
      }
      kit.path(chart, curve, { class: "truth-line" });
      if (point) kit.dot(chart, point[0], Math.min(point[1], 4), 4.5, { class: "range-dot" });
    };

    const update = () => {
      try {
        const degrees = Q.decimal(amplitude.value, Q.DIMENSIONLESS);
        const theta = V.degrees(degrees);
        const cosine = V.cos(N.reduced(theta.mul(0.5)));
        // Gauss's steps, the engine's own arithmetic: a ← (a + b)/2, b ← √(a b)
        let [high, low] = [new Q.Quantity(1.0), cosine];
        const rows = [["n", "a", "b", "gap"]];
        for (let n = 0; n < 12; n += 1) {
          rows.push([String(n), kit.short(high.value, 16), kit.short(low.value, 16), (high.value - low.value).toExponential(2)]);
          // shown until the two values meet; the engine's own loop then stops on the ranges
          if (high.value === low.value) break;
          [high, low] = [high.add(low).mul(0.5), Q.sqrt(high.mul(low))];
        }
        const ratio = N.pendulumPeriodRatio(theta);
        const period = ratio.mul(T0);
        point = [Number(amplitude.value), ratio.value];
        const sub = (n) => String(n).replace(/\d/g, (d) => "₀₁₂₃₄₅₆₇₈₉"[Number(d)]);
        steps.replaceChildren(kit.readout(rows.slice(1).map((r) => [`a${sub(r[0])}, b${sub(r[0])}`, `${r[1]}, ${r[2]} (gap ${r[3]})`])));
        out.replaceChildren(kit.readout([
          ["b₀ = cos(θ₀/2)", kit.range(cosine)],
          ["T / T₀ = 1 / M(1, cos(θ₀/2))", kit.range(ratio)],
          ["the series 1 + θ₀²/16", kit.short(1 + (theta.value * theta.value) / 16, 6)],
          ["T of 1 m in g = 9.82022 m/s², s", `${kit.short(period.value, 6)} (T₀ = ${kit.short(T0, 6)} s)`],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
        point = null;
      }
      draw();
    };

    amplitude.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });
})();
