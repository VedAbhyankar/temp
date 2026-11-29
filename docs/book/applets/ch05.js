/*
 * Chapter 5's applets, "Work and energy". Every number shown is worked by the port of the
 * engine's arithmetic (docs/lab/guide/quantity.js, kit.Q): Tier 0's particle stepped by forward
 * Euler, each step declaring its truncation in the position's range.
 *
 *   ch05.drift  a 1 kg ball dropped from 490 m in a uniform field of 9.8 m/s², stepped by
 *               forward Euler: its mechanical energy against the m g h it started with
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const { Dimension, SECOND, KILOGRAM } = Q;
  const METRE = new Dimension(1, 0, 0);
  const SPEED = new Dimension(1, -1, 0);
  const ACCELERATION = new Dimension(1, -2, 0);

  /** The ball's energies at every whole second up to `seconds`, stepped every dt: rows of
   *  {t, kinetic, potential, mechanical}, each a quantity with its range, potential zero at
   *  the ground, as the engine's readings give it (A3.8). */
  function drift(dtText, seconds) {
    const mass = Q.decimal("1", KILOGRAM);
    const g = Q.decimal("9.8", ACCELERATION);
    const dt = Q.decimal(dtText, SECOND);
    const particle = new Q.Particle1D(Q.decimal("490", METRE), Q.decimal("0", SPEED), g.neg());
    const energy = (t) => {
      const kinetic = mass.mul(particle.v.mul(particle.v)).mul(0.5);
      const potential = mass.mul(g).mul(particle.x);
      return { t, kinetic, potential, mechanical: kinetic.add(potential) };
    };
    const rows = [energy(0)];
    const perSecond = Math.round(1 / Number(dtText));
    for (let s = 1; s <= seconds; s += 1) {
      for (let k = 0; k < perSecond; k += 1) particle.step(dt);
      rows.push(energy(s));
    }
    return rows;
  }

  kit.define("ch05.drift", (root) => {
    const step = kit.slider(root, { name: "dt", label: "step dt =", values: ["0.2", "0.1", "0.05", "0.01", "0.001"],
      start: 1, show: (v) => `${v} s` });
    const time = kit.slider(root, { name: "t", label: "run for", values: [1, 2, 5, 10], start: 3,
      show: (v) => `${v} s` });
    const out = kit.el("div");
    const chartBox = kit.el("div", { class: "chart" });
    root.append(kit.controls(step.node, time.node), out, chartBox,
      kit.legend([["range", "E − E₀, the energy gained"], ["wash", "its declared range"],
        ["truth", "½ m g² t dt"]]));

    let rows = [];
    function draw() {
      const top = Math.max(1e-6, ...rows.map((r) => r.mechanical.radius + Math.abs(r.mechanical.value - rows[0].mechanical.value)));
      const c = kit.chart(chartBox, { xs: [0, rows[rows.length - 1].t], ys: [-top, top], height: 240,
        xlabel: "t, s", ylabel: "E − E₀, J" });
      const e0 = rows[0].mechanical.value;
      kit.band(c, rows.map((r) => r.t), rows.map((r) => r.mechanical.value - e0 - r.mechanical.radius),
        rows.map((r) => r.mechanical.value - e0 + r.mechanical.radius), { class: "band" });
      kit.path(c, rows.map((r) => [r.t, r.mechanical.value - e0]), { stroke: "var(--range)", "stroke-width": 2 });
      kit.path(c, rows.map((r) => [r.t, 0.5 * 9.8 * 9.8 * r.t * Number(step.value)]),
        { stroke: "var(--truth)", "stroke-width": 1.5, "stroke-dasharray": "5 3" });
    }

    function update() {
      try {
        rows = drift(step.value, time.value);
        const first = rows[0].mechanical;
        const last = rows[rows.length - 1];
        const gained = last.mechanical.sub(first);
        const predicted = Q.decimal(String(time.value), SECOND).mul(Q.decimal(step.value, SECOND))
          .mul(Q.decimal("9.8", ACCELERATION).mul(Q.decimal("9.8", ACCELERATION))).mul(Q.decimal("1", KILOGRAM)).mul(0.5);
        out.replaceChildren(kit.readout([
          ["energy at the start, m g h", kit.range(first, 7)],
          ["kinetic energy now", kit.range(last.kinetic, 7)],
          ["potential energy now", kit.range(last.potential, 7)],
          ["mechanical energy now", kit.range(last.mechanical, 7)],
          ["gained", kit.range(gained, 5)],
          ["½ m g² t dt", kit.range(predicted, 5)],
          ["the range still holds m g h", kit.verdict(last.mechanical.lower <= first.value && first.value <= last.mechanical.upper,
            "holds", "misses")],
        ]));
        kit.onResize(draw);
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
      }
    }
    for (const control of [step, time]) control.input.addEventListener("input", update);
    update();
  });

  globalThis.BookCh05 = Object.freeze({ drift });
})();
