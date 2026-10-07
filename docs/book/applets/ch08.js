/*
 * Chapter 8's applets, "The long run", and Interlude B's. Every number is worked by the
 * ports of the engine's arithmetic: Tier 0's quantities (kit.Q) and Tier 1's vectors
 * (globalThis.PhysicsTier1).
 *
 *   ch08.integrators  a body on a 10 m circle about 10¹² kg, stepped by forward Euler,
 *                     symplectic Euler or velocity Verlet as integrators.py steps it, with
 *                     a shadow at half the step: the miss from the circle, the energy, and
 *                     Richardson's estimate of the miss beside the miss itself
 *   ch08.quotient     the slope of φ = −G M / r at 10 m by a forward difference quotient
 *                     in the engine's arithmetic: its error, the truncation bound, and the
 *                     range the arithmetic proves for its rounding
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const T1 = globalThis.PhysicsTier1;
  const { METRE, SECOND, METRE_PER_SECOND } = Q;

  const GM_UNIT = METRE.mul(METRE).mul(METRE).div(SECOND.mul(SECOND));
  const GM = Q.decimal("66.743", GM_UNIT); // G times 10¹² kg, G's middle
  const R = Q.decimal("10", METRE);
  const SPEED = Q.sqrt(GM.div(R));
  const PERIOD = Q.sqrt(R.mul(R).mul(R).div(GM)).mul(2 * Math.PI);
  const ORDER = { "explicit euler": 1, "symplectic euler": 1, "velocity verlet": 2 };

  function pull(x) {
    const r2 = x.dot(x);
    return x.mul(GM.neg().div(r2.mul(Q.sqrt(r2))));
  }

  /** One step of the method, as World._advance takes it; the state kept at its middles. */
  function step(method, x, v, h) {
    const a = pull(x);
    if (method === "explicit euler") return [x.add(v.mul(h)).nominal(), v.add(a.mul(h)).nominal()];
    if (method === "symplectic euler") {
      const v1 = v.add(a.mul(h)).nominal();
      return [x.add(v1.mul(h)).nominal(), v1];
    }
    const x1 = x.add(v.mul(h)).add(a.mul(h.mul(h).mul(0.5))).nominal();
    return [x1, v.add(a.add(pull(x1)).mul(h.mul(0.5))).nominal()];
  }

  /** Energy per kilogram, ½ v·v − G M / r. */
  function energy(x, v) {
    return v.dot(v).mul(0.5).sub(GM.div(Q.sqrt(x.dot(x))));
  }

  function run(method, perPeriod, periods) {
    const middle = (q) => new Q.Quantity(q.value, q.dimension);
    const h = middle(PERIOD.div(perPeriod));
    const half = middle(h.mul(0.5));
    let x = T1.Vector2(R, Q.decimal("0", METRE));
    let v = T1.Vector2(Q.decimal("0", METRE_PER_SECOND), SPEED).nominal();
    let xs = x;
    let vs = v;
    const e0 = energy(x, v).value;
    const path = [[x.get(0).value, x.get(1).value]];
    const drift = [];
    const n = perPeriod * periods;
    for (let k = 1; k <= n; k += 1) {
      [x, v] = step(method, x, v, h);
      [xs, vs] = step(method, xs, vs, half);
      [xs, vs] = step(method, xs, vs, half);
      path.push([x.get(0).value, x.get(1).value]);
      drift.push([k * h.value, Math.max(Math.abs(energy(x, v).value - e0) / Math.abs(e0), 1e-12)]);
    }
    const p = ORDER[method];
    const miss = x.sub(T1.Vector2(R, Q.decimal("0", METRE))).magnitude();
    const estimate = x.sub(xs).magnitude().mul(2 ** p / (2 ** p - 1));
    return { path, drift, miss, estimate, h, end: drift[drift.length - 1][1] };
  }

  kit.define("ch08.integrators", (root) => {
    const method = kit.choice(root, {
      name: "method", label: "integrator",
      options: [["explicit euler", "forward Euler"], ["symplectic euler", "symplectic Euler"], ["velocity verlet", "velocity Verlet"]],
    });
    const steps = kit.slider(root, { name: "steps", label: "steps per period:", values: [25, 50, 100, 200, 400], start: 2 });
    const turns = kit.slider(root, { name: "turns", label: "periods:", values: [1, 3, 10], start: 0 });
    const orbit = kit.el("div", { class: "chart" });
    const drift = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(method.node, steps.node, turns.node), orbit, drift, out);

    function draw() {
      const r = run(method.value, steps.value, turns.value);
      const span = Math.max(14, ...r.path.map(([a, b]) => Math.hypot(a, b) * 1.1));
      const c = kit.chart(orbit, { xs: [-span, span], ys: [-span * 0.7, span * 0.7], height: 300, xlabel: "x, m", ylabel: "y, m" });
      const circle = Array.from({ length: 121 }, (_, i) => [10 * Math.cos((i * Math.PI) / 60), 10 * Math.sin((i * Math.PI) / 60)]);
      kit.path(c, circle, { class: "truth-line" });
      kit.path(c, r.path, { class: "range-line" });
      kit.dot(c, 0, 0, 5, { style: "fill:#b06d00" });
      const t = r.drift.map((d) => d[0]);
      const d = kit.chart(drift, {
        xs: [0, t[t.length - 1]], ys: [1e-10, 1], ylog: true, height: 200, xlabel: "time, s", ylabel: "|E − E₀| / |E₀|",
      });
      kit.path(d, r.drift, { class: "range-line" });
      out.replaceChildren(kit.readout([
        ["step h", `${kit.short(r.h.value, 6)} s`],
        ["miss from the start after the run", `${kit.short(r.miss.value, 5)} m`],
        ["Richardson's estimate of it, |x_h − x_{h/2}| 2ᵖ/(2ᵖ − 1)", `${kit.short(r.estimate.value, 5)} m`],
        ["estimate over miss", kit.short(r.estimate.value / r.miss.value, 4)],
        ["energy change at the end", kit.short(r.end, 3)],
      ]));
    }

    for (const control of [method.input, steps.input, turns.input]) control.addEventListener("input", draw);
    kit.onResize(draw);
  });

  // --- ch08.quotient -------------------------------------------------------------------------

  kit.define("ch08.quotient", (root) => {
    const powers = Array.from({ length: 33 }, (_, k) => k / 2);
    const h = kit.slider(root, {
      name: "h", label: "step h = 10^", values: powers, start: 14, show: (p) => `−${p} m`,
    });
    const out = kit.el("div");
    root.append(kit.controls(h.node), out);

    function draw() {
      const step = new Q.Quantity(10 ** -h.value, METRE);
      const phi = (r) => GM.neg().div(r);
      const quotient = phi(R.add(step)).sub(phi(R)).div(step);
      const exact = 66.743 / 100;
      const error = Math.abs(quotient.value - exact);
      const truncation = (66.743 * step.value) / 1000;
      out.replaceChildren(kit.readout([
        ["(φ(r + h) − φ(r)) / h", kit.range(quotient)],
        ["exact slope G M / r²", `${exact} m/s²`],
        ["error", `${kit.short(error, 3)} m/s²`],
        ["truncation bound G M h / r³", `${kit.short(truncation, 3)} m/s²`],
        ["rounding, the range's radius", `${kit.short(quotient.radius, 3)} m/s²`],
        ["the range holds G M / r²", kit.verdict(quotient.lower <= exact + truncation && exact - truncation <= quotient.upper,
          "yes, once widened by the truncation bound", "no")],
      ]));
    }

    h.input.addEventListener("input", draw);
    kit.onResize(draw);
  });
})();
