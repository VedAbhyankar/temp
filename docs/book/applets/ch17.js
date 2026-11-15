/*
 * Chapter 17's applet, "Charges at rest and in motion". Every number is worked by the ports
 * of the engine's arithmetic: Boris's step, the arctangent with its range and Boris's
 * closed-form errors from docs/book/port/tier11a.js (physics/electromagnetism/charge/lorentz.py,
 * functions.py), the vectors of port/tier1.js and the turn of port/tier7.js.
 *
 *   ch17.boris  a charge stepped by Boris across a uniform B, with or without an E across
 *               it: the polygon of its places beside the exact circle or cycloid, the turn
 *               a step, the lag a step and a turn, the radius too large, the speed after
 *               the steps and the distance from the exact place
 *
 * Units. The run is written in the units of the motion itself: lengths in the exact circle's
 * radius r = m v₀/(q B), speeds in the starting speed v₀, times in 1/Ω, Ω = q B/m. Then
 * Boris's factor k = (q/m)(dt/2) times B is Ω dt/2, and the electric kick per unit k is
 * ε = E/(v₀ B), the drift speed over the starting speed. Every quantity is a number.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const STEPS = ["0.01", "0.1", "0.3", "0.8", "1.5", "2.5"];
  const DRIFTS = ["-0.5", "0", "0.25", "0.5", "1"];
  const TURNS = ["1", "2", "5"];

  kit.define("ch17.boris", (root) => {
    const V = globalThis.PhysicsTier1;
    const C = globalThis.PhysicsTier7;
    const M = globalThis.PhysicsTier11a;
    const step = kit.slider(root, { name: "w", label: "step Ω dt =", values: STEPS, start: 3 });
    const drift = kit.slider(root, { name: "e", label: "E/(v₀ B) =", values: DRIFTS, start: 1 });
    const turns = kit.slider(root, { name: "n", label: "turns =", values: TURNS, start: 0 });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(step.node, drift.node, turns.node), picture, out);
    let drawn = null;

    const draw = () => {
      if (!drawn) return;
      const { places, epsilon, span } = drawn;
      const c = 1 - epsilon;
      const px = places.map(([x]) => x);
      const py = places.map(([, y]) => y);
      const left = Math.min(-1.3, ...px) - 0.1;
      const right = Math.max(1.3, ...px) + 0.1;
      const low = Math.min(-2.3, ...py) - 0.1;
      const high = Math.max(0.3, ...py) + 0.1;
      // equal scales on both axes, so that a circle is drawn round (the chart's box is its width less 72 px by 240 px)
      const boxWidth = Math.max(picture.clientWidth || 520, 260) - 72;
      const per = Math.max((right - left) / boxWidth, (high - low) / 240);
      const [mx, my] = [(left + right) / 2, (low + high) / 2];
      const xs = [mx - (per * boxWidth) / 2, mx + (per * boxWidth) / 2];
      const ys = [my - per * 120, my + per * 120];
      const chart = kit.chart(picture, { xs, ys, height: 300, xlabel: "x / r", ylabel: "y / r" });
      // the exact motion, drawing: x = ε τ + c sin τ, y = c cos τ − c, τ = Ω t
      const exact = [];
      for (let i = 0; i <= 600; i += 1) {
        const tau = (span * i) / 600;
        exact.push([epsilon * tau + c * Math.sin(tau), c * Math.cos(tau) - c]);
      }
      kit.path(chart, exact, { class: "truth-line" });
      kit.path(chart, places, { class: "range-line" });
      for (const [x, y] of places.length < 120 ? places : []) kit.dot(chart, x, y, 2.6);
      kit.dot(chart, places[places.length - 1][0], places[places.length - 1][1], 4, { class: "range-dot" });
    };

    const update = () => {
      try {
        const w = Q.decimal(step.value, Q.DIMENSIONLESS);
        const epsilon = Q.decimal(drift.value, Q.DIMENSIONLESS);
        const k = w.mul(0.5); // (q/m)(dt/2), Ω = 1
        const t = k; // k B, B = 1
        const electric = new V.Vector(new Q.Quantity(0.0), epsilon);
        let x = new V.Vector(new Q.Quantity(0.0), new Q.Quantity(0.0));
        let v = new V.Vector(new Q.Quantity(1.0), new Q.Quantity(0.0));
        const count = Math.ceil((Number(turns.value) * 2 * Math.PI) / Number(step.value)); // steps to run
        const places = [[0, 0]];
        for (let n = 0; n < count; n += 1) {
          [x, v] = M.borisStep(x, v, k, electric, t, w);
          places.push([x.get(0).value, x.get(1).value]);
        }
        const lagStep = M.borisPhaseError(w);
        const turn = w.add(lagStep);
        const lagTurn = lagStep.mul(V.PI.mul(2.0)).div(w);
        const factor = M.borisRadiusFactor(w);
        // the exact place at τ = n Ω dt: (ε τ, −c) + (0, c) turned by −τ, c = 1 − ε
        const tau = w.mul(count);
        const c = epsilon.rsub(1.0);
        const exact = new V.Vector(epsilon.mul(tau), c.neg()).add(C.turned(new V.Vector(new Q.Quantity(0.0), c), tau.neg()));
        const miss = x.sub(exact).magnitude();
        drawn = { places, epsilon: Number(drift.value), span: Number(step.value) * count };
        out.replaceChildren(kit.readout([
          ["steps run", `${count}, to Ω t = ${kit.short(tau.value, 6)}`],
          ["Boris's turn a step, 2 atan(Ω dt/2)", kit.range(turn)],
          ["its lag a step, 2 atan(Ω dt/2) − Ω dt", kit.range(lagStep)],
          ["its lag a turn, in radians", kit.range(lagTurn)],
          ["Boris's circle over the exact one", kit.range(factor)],
          ["speed after the steps, in v₀", kit.range(v.magnitude())],
          ["distance from the exact place, in r", kit.range(miss)],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
        drawn = null;
        return;
      }
      draw();
    };

    for (const control of [step, drift, turns]) control.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });
})();
