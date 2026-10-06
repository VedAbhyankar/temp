/*
 * Chapter 4's applets, "Force and mass". Every number shown is worked by the port of the
 * engine's arithmetic (docs/guide/quantity.js, kit.Q), each with its range; the Earth's
 * pull is G M / R² from the engine's constants (engine/tier5_gravitation/units.py: G M
 * with three standard uncertainties as its range, R the mean radius).
 *
 *   ch04.pendulums  Newton's test of the two masses: two pendulums whose masses differ by
 *                   a share eta drift out of step; how long until anyone could see it
 *   ch04.elevator   a passenger on a scale in an elevator: the floor's push m (g + a), and
 *                   the same balance seen from the elevator, with its fictitious force
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const { Quantity, Dimension, DIMENSIONLESS, METRE, SECOND, KILOGRAM } = Q;
  const ACCELERATION = new Dimension(1, -2, 0);

  /** The Earth's pull at its mean radius, G M / R², as the engine's constants give it. */
  function earthPull() {
    const gm = new Quantity(3.986004418e14, new Dimension(3, -2, 0), 3 * 8e5);
    const radius = new Quantity(6371008.8, METRE);
    return gm.div(radius.mul(radius));
  }

  /** pi with a range that holds it, as Tier 1's port gives it. */
  const PI = new Quantity(Math.PI, DIMENSIONLESS, 0.5 * Q.ulp(Math.PI));

  /** A time in seconds, written in the unit that reads best. */
  function duration(seconds) {
    const units = [[3.156e7, "years"], [86400, "days"], [3600, "hours"], [60, "minutes"], [1, "s"]];
    for (const [size, name] of units) {
      if (seconds >= size) return `${kit.short(seconds / size, 3)} ${name}`;
    }
    return `${kit.short(seconds, 3)} s`;
  }

  // --- ch04.pendulums ------------------------------------------------------------------------

  /** A pendulum of length L under the pull g whose falling mass exceeds its resisting mass by
   *  the share eta: its period T = 2 pi sqrt(L / g), the second box's T / sqrt(1 + eta), the
   *  difference per swing, and the swings until the two are half a period apart, 1 / eta. */
  function pendulums(lengthText, etaText) {
    const g = earthPull();
    const length = Q.decimal(lengthText, METRE);
    const period = PI.mul(2.0).mul(Q.sqrt(length.div(g)));
    const eta = Q.decimal(etaText, DIMENSIONLESS);
    const root1 = Q.sqrt(eta.add(1.0));
    const other = period.div(root1);
    // T - T / sqrt(1 + eta), written as T eta / (sqrt(1 + eta) (1 + sqrt(1 + eta))): the
    // difference of the two periods' ranges would be as wide as either, and lose eta in it
    const gap = period.mul(eta.div(root1.mul(root1.add(1.0))));
    const swings = eta.rdiv(1.0);
    return { g, period, other, gap, swings, apart: period.mul(swings) };
  }

  kit.define("ch04.pendulums", (root) => {
    const LENGTHS = [["1", "1 m"], ["3.3528", "11 ft = 3.3528 m, Newton's"], ["67", "67 m, Foucault's"]];
    const ETAS = [["1e-2", "10⁻²"], ["1e-3", "10⁻³, Newton's claim"], ["1e-5", "10⁻⁵"],
      ["5e-9", "5 × 10⁻⁹, Eötvös's"], ["2e-13", "2 × 10⁻¹³, Eöt-Wash's"]];
    const length = kit.slider(root, { name: "length", label: "thread", values: LENGTHS, start: 1,
      show: (v) => v[1] });
    const eta = kit.slider(root, { name: "eta", label: "the masses differ by η =", values: ETAS,
      start: 1, show: (v) => v[1] });
    const hours = kit.slider(root, {
      name: "hours", label: "watched for", values: [0.25, 1, 4, 24, 168, 8766],
      start: 1, show: (h) => duration(h * 3600),
    });
    const out = kit.el("div");
    const chartBox = kit.el("div", { class: "chart" });
    root.append(kit.controls(length.node, eta.node, hours.node), out, chartBox,
      kit.legend([["range", "how far out of step, as a share of a swing"],
        ["truth", "half a swing: one box forward as the other comes back"]]));

    let made = null;
    function draw() {
      const c = kit.chart(chartBox, {
        xs: [60, 3.2e9], ys: [1e-16, 1], xlog: true, ylog: true, height: 260,
        xlabel: "time watched, s", ylabel: "out of step, share of a swing",
      });
      const share = (t) => (t / made.period.value) * (made.gap.value / made.period.value);
      const xs = [60, 600, 6e3, 6e4, 6e5, 6e6, 6e7, 6e8, 3.2e9];
      kit.path(c, xs.map((t) => [t, Math.max(share(t), 1e-16)]), { stroke: "var(--range)", "stroke-width": 2 });
      kit.path(c, [[60, 0.5], [3.2e9, 0.5]], { stroke: "var(--truth)", "stroke-width": 1.5 });
      const watched = hours.value * 3600;
      kit.dot(c, watched, Math.max(share(watched), 1e-16), 4, { fill: "var(--range)" });
    }

    function update() {
      try {
        made = pendulums(length.value[0], eta.value[0]);
        const watched = Q.decimal(String(hours.value * 3600), SECOND);
        const slip = watched.div(made.period).mul(made.gap.div(made.period));
        out.replaceChildren(kit.readout([
          ["the Earth's pull g = G M / R²", kit.range(made.g, 7)],
          ["period of the box of wood", kit.range(made.period, 7)],
          ["period of the other box", kit.range(made.other, 13)],
          ["difference per swing", kit.range(made.gap, 3)],
          ["swings until half a swing apart, 1/η", kit.range(made.swings, 4)],
          ["which takes", duration(made.apart.value)],
          ["out of step after the time watched", `${kit.short(slip.value, 3)} of a swing`],
        ]));
        kit.onResize(draw);
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
      }
    }
    for (const control of [length, eta, hours]) control.input.addEventListener("input", update);
    update();
  });

  // --- ch04.elevator -------------------------------------------------------------------------

  /** The floor's push on a passenger of mass m in an elevator accelerating upward at a:
   *  N = m (g + a); in the elevator's frame the same balance, weight, fictitious force and
   *  push summing to zero. With freeFall, a = -g, and N = m (g - g) = 0 exactly. */
  function elevator(massText, accelerationText, freeFall) {
    const g = earthPull();
    const mass = Q.decimal(massText, KILOGRAM);
    const a = freeFall ? g.neg() : Q.decimal(accelerationText, ACCELERATION);
    // in free fall g - g, one number less itself, is zero exactly; g + (-g) would not know it
    const push = freeFall ? mass.mul(g.sub(g)) : mass.mul(g.add(a));
    const weight = mass.mul(g);
    const fictitious = mass.mul(Q.decimal("0", ACCELERATION).sub(a));
    return { g, a, push, weight, fictitious, balance: push.sub(weight).add(fictitious) };
  }

  kit.define("ch04.elevator", (root) => {
    const mass = kit.slider(root, { name: "m", label: "passenger m =", values: ["50", "70", "90"],
      start: 1, show: (v) => `${v} kg` });
    const accel = kit.slider(root, {
      name: "a", label: "elevator's upward acceleration a =",
      values: ["-3", "-1.5", "-0.5", "0", "0.5", "1.5", "3"], start: 3, show: (v) => `${v} m/s²`,
    });
    const fall = kit.check(root, { name: "fall", label: "the cable gone: falling freely, a = −g" });
    const out = kit.el("div");
    root.append(kit.controls(mass.node, accel.node, fall.node), out);

    function update() {
      try {
        const e = elevator(mass.value, accel.value, fall.value);
        out.replaceChildren(kit.readout([
          ["the Earth's pull g", kit.range(e.g, 7)],
          ["the elevator's acceleration a", kit.range(e.a, 7)],
          ["from the ground: the floor pushes N = m (g + a)", kit.range(e.push, 7)],
          ["the weight m g", kit.range(e.weight, 7)],
          ["in the elevator: the fictitious force −m a", kit.range(e.fictitious, 7)],
          ["N − m g − m a, the balance in the elevator", kit.range(e.balance, 3)],
          ["the scale reads nothing", kit.verdict(e.push.lower <= 0 && e.push.upper >= 0,
            "weightless: N's range holds zero", "N is surely not zero")],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
      }
    }
    for (const control of [mass, accel]) control.input.addEventListener("input", update);
    fall.input.addEventListener("change", update);
    update();
  });

  globalThis.BookCh04 = Object.freeze({ earthPull, pendulums, elevator });
})();
