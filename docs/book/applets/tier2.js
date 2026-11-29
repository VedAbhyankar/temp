/*
 * Chapter 2's applets, on the port of Tier 0's arithmetic (docs/lab/guide/quantity.js):
 * every velocity, place and ratio is worked out with its range by Quantity.
 *
 *   tier2.mass_ratio   Mach's experiment: a standard kilogram and an unknown body pushed
 *                      apart by a spring; their inverse ratio of velocities is the mass
 *   tier2.third_law    a pair of pucks pushed apart, the third law bent by degrees
 *
 * The port's Dimension carries lengths and times alone. A mass therefore enters as its
 * number of kilograms and a force as its number of newtons, dimensionless; the force
 * over the mass is set in m/s² by multiplying by an exact 1 m/s², and a momentum is
 * written in kg m/s by hand. The arithmetic and its ranges are the engine's.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const { Q } = kit;
  const { Quantity, DIMENSIONLESS, METRE, SECOND, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED } = Q;
  const number = (text) => Q.decimal(text, DIMENSIONLESS);
  const PER_SQUARE_SECOND = new Quantity(1.0, METRE_PER_SECOND_SQUARED); // exact 1 m/s²
  const ZERO_X = new Quantity(0.0, METRE);
  const ZERO_V = new Quantity(0.0, METRE_PER_SECOND);

  /** The acceleration a force of `newtons` gives `kilograms`: F (1/m), in m/s². */
  const acceleration = (newtons, kilograms) => newtons.div(kilograms).mul(PER_SQUARE_SECOND);

  /** A body pushed from rest for `lasting`, then coasting: its place and velocity at t. */
  function pushedThenCoasting(x0, a, lasting, t) {
    if (t.value <= lasting.value) return [Q.positionAt(x0, ZERO_V, a, t), Q.velocityAt(ZERO_V, a, t)];
    const x1 = Q.positionAt(x0, ZERO_V, a, lasting);
    const v1 = Q.velocityAt(ZERO_V, a, lasting);
    return [x1.add(v1.mul(t.sub(lasting))), v1];
  }

  const momentumText = (p) =>
    p.radius ? `${kit.short(p.value, 6)} ± ${kit.short(p.radius, 2)} kg m/s` : `${kit.short(p.value, 6)} kg m/s, exact`;

  // --- Mach's experiment ---------------------------------------------------------------------

  const MASSES = ["1.5", "3.7", "7.4", "20"];
  const FORCES = ["5", "10", "25", "40"];
  const LASTING = ["0.25", "0.5", "1"];

  kit.define("tier2.mass_ratio", (root) => {
    const mass = kit.slider(root, { name: "m", label: "the unknown body's mass =", values: MASSES, start: 1, show: (v) => `${v} kg` });
    const force = kit.slider(root, { name: "F", label: "the spring pushes with", values: FORCES, start: 1, show: (v) => `${v} N` });
    const lasting = kit.slider(root, { name: "T", label: "for", values: LASTING, start: 1, show: (v) => `${v} s` });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(
      kit.controls(mass.node, force.node, lasting.node),
      plot,
      kit.legend([["range", "the standard kilogram"], ["truth", "the unknown body"]]),
      out,
    );

    const work = () => {
      const m = number(mass.value);
      const f = number(force.value);
      const push = Q.decimal(lasting.value, SECOND);
      const standard = acceleration(f, number("1"));
      const unknown = acceleration(f.neg(), m);
      const vStandard = Q.velocityAt(ZERO_V, standard, push);
      const vUnknown = Q.velocityAt(ZERO_V, unknown, push);
      const ratio = vStandard.div(vUnknown).neg();
      return { m, push, standard, unknown, vStandard, vUnknown, ratio };
    };

    const draw = () => {
      const { push, standard, unknown, vStandard, vUnknown } = work();
      const c = kit.chart(plot, {
        xs: [0, 2], ys: [Math.min(-1, vUnknown.value * 1.3), Math.max(1, vStandard.value * 1.15)],
        height: 230, xlabel: "time, s", ylabel: "velocity, m/s",
      });
      const times = Array.from({ length: 41 }, (_, i) => Q.decimal((i / 20).toFixed(2), SECOND));
      const at = (a) => times.map((t) => [t.value, pushedThenCoasting(ZERO_X, a, push, t)[1].value]);
      kit.path(c, [[0, 0], [2, 0]], { class: "axis" });
      kit.path(c, at(standard), { class: "range-line" });
      kit.path(c, at(unknown), { class: "truth-line" });
    };

    const update = () => {
      const { m, vStandard, vUnknown, ratio } = work();
      out.replaceChildren(kit.readout([
        ["standard kilogram leaves at", kit.range(vStandard)],
        ["unknown body leaves at", kit.range(vUnknown)],
        ["−v₁ / v₂", kit.range(ratio, 10)],
        ["", kit.verdict(Q.agrees(ratio, m), `the ratio is the mass, ${m.value} kg, whatever the spring`, "the ratio differs from the mass")],
      ]));
      draw();
    };
    for (const control of [mass, force, lasting]) control.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });

  // --- the third law, bent -----------------------------------------------------------------

  const SHARES = ["1", "0.75", "0.5", "0.25", "0"];
  const MOMENTS = Array.from({ length: 31 }, (_, i) => (i / 10).toFixed(1));

  kit.define("tier2.third_law", (root) => {
    const share = kit.slider(root, {
      name: "share", label: "the heavy puck feels this share of −6 N:", values: SHARES, start: 0,
      show: (v) => (v === "1" ? "all of it (the third law)" : v === "0" ? "none of it" : v),
    });
    const moment = kit.slider(root, { name: "t", label: "time t =", values: MOMENTS, start: 30, show: (v) => `${v} s` });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(
      kit.controls(share.node, moment.node),
      plot,
      kit.legend([["range", "light puck, 1 kg"], ["ink", "heavy puck, 2 kg"], ["truth", "centre of mass"]]),
      out,
    );
    const heavyMass = number("2");
    const lightMass = number("1");
    const total = heavyMass.add(lightMass);
    const push = Q.decimal("1", SECOND);
    const lightStart = Q.decimal("1", METRE);

    const work = (t) => {
      const s = number(share.value);
      const light = acceleration(number("6"), lightMass);
      const heavy = acceleration(number("-6").mul(s), heavyMass);
      const [xl, vl] = pushedThenCoasting(lightStart, light, push, t);
      const [xh, vh] = pushedThenCoasting(ZERO_X, heavy, push, t);
      const centre = xh.mul(heavyMass).add(xl.mul(lightMass)).div(total);
      const momentum = vh.mul(heavyMass).add(vl.mul(lightMass));
      return { xl, vl, xh, vh, centre, momentum };
    };

    const draw = () => {
      const times = MOMENTS.map((m) => Q.decimal(m, SECOND));
      const rows = times.map((t) => [t.value, work(t)]);
      const c = kit.chart(plot, { xs: [0, 3], ys: [-9, 17], height: 250, xlabel: "time, s", ylabel: "place along x, m" });
      kit.path(c, rows.map(([t, w]) => [t, w.xl.value]), { class: "range-line" });
      kit.path(c, rows.map(([t, w]) => [t, w.xh.value]), { stroke: "var(--ink-2)", "stroke-width": 2, fill: "none", "stroke-dasharray": "6 4" });
      kit.path(c, rows.map(([t, w]) => [t, w.centre.value]), { class: "truth-line" });
      const now = Q.decimal(moment.value, SECOND);
      const here = work(now);
      kit.path(c, [[now.value, -9], [now.value, 17]], { class: "axis", "stroke-dasharray": "3 3" });
      kit.dot(c, now.value, here.centre.value, 4.5, { class: "truth-dot" });
    };

    const update = () => {
      const now = Q.decimal(moment.value, SECOND);
      const here = work(now);
      const honest = share.value === "1";
      out.replaceChildren(kit.readout([
        ["light puck", `${kit.range(here.xl)}, moving at ${kit.range(here.vl)}`],
        ["heavy puck", `${kit.range(here.xh)}, moving at ${kit.range(here.vh)}`],
        ["centre of mass", kit.range(here.centre)],
        ["momentum of the pair", momentumText(here.momentum)],
        ["", kit.verdict(honest && Math.abs(here.momentum.value) <= here.momentum.radius,
          "momentum kept at zero; the centre stays at ⅓ m", "the pair has pushed itself along")],
      ]));
      draw();
    };
    share.input.addEventListener("input", update);
    moment.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });
})();
