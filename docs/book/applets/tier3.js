/*
 * Tier 3's applets, on the port of Tier 0's arithmetic (docs/lab/guide/quantity.js): every
 * displacement, speed, work and kinetic energy is worked out with its range by Quantity.
 *
 *   tier3.work_frames       one push on a ball riding a train, its work and the kinetic
 *                           energy it gains seen from a frame of the reader's choice
 *   tier3.pull_switched_on  a ball thrown up with the pull off and the pull switched on at a
 *                           chosen moment: the speed it comes back with
 *
 * The port's Dimension carries lengths and times alone. A mass therefore enters as its
 * number of kilograms and a force as its number of newtons, dimensionless; an energy is
 * worked out per kilogram, in m²/s², and multiplied by the number of kilograms, so its
 * unit is written in joules by hand. The arithmetic and its ranges are the engine's.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const { Q } = kit;
  const { Quantity, DIMENSIONLESS, METRE, SECOND, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED } = Q;
  const number = (text) => Q.decimal(text, DIMENSIONLESS);
  const PER_SQUARE_SECOND = new Quantity(1.0, METRE_PER_SECOND_SQUARED); // exact 1 m/s²
  const ZERO_X = new Quantity(0.0, METRE);
  const HALF = number("0.5");

  /** The acceleration a force of `newtons` gives `kilograms`: F (1/m), in m/s². */
  const acceleration = (newtons, kilograms) => newtons.div(kilograms).mul(PER_SQUARE_SECOND);

  /** A quantity of m²/s² times a number of kilograms, written in joules. */
  const joules = (perKilogram, kilograms, digits = 7) => {
    const q = perKilogram.mul(kilograms);
    const shown = (x, d) => kit.short(x, d);
    return q.radius ? `${shown(q.value, digits)} ± ${shown(q.radius, 2)} J` : `${shown(q.value, digits)} J, exact`;
  };

  // --- work in two frames --------------------------------------------------------------------

  const FRAMES = ["-30", "-10", "0", "10", "30", "60"];

  kit.define("tier3.work_frames", (root) => {
    const frame = kit.slider(root, {
      name: "u", label: "the train moves, seen from where you stand, at", values: FRAMES, start: 4,
      show: (v) => (v === "0" ? "0 m/s: you ride the train" : `${v.replace("-", "−")} m/s`),
    });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(frame.node), plot,
      kit.legend([["range", "the ball's kinetic energy"], ["truth", "the push acts"]]), out);
    const mass = number("2");
    const force = number("100");
    const push = Q.decimal("0.2", SECOND);
    const a = acceleration(force, mass);

    const work = () => {
      const u = Q.decimal(frame.value, METRE_PER_SECOND);
      const after = Q.velocityAt(u, a, push);
      const moved = Q.positionAt(ZERO_X, u, a, push); // the displacement during the push
      const done = a.mul(moved); // the work per kilogram, F d / m
      const gained = after.mul(after).sub(u.mul(u)).mul(HALF); // ½ (v₁² − v₀²)
      const shift = u.mul(a.mul(push)); // u · Δp per kilogram
      return { u, after, moved, done, gained, shift };
    };

    const draw = () => {
      const { u } = work();
      const times = Array.from({ length: 41 }, (_, i) => Q.decimal((i / 100).toFixed(2), SECOND));
      const energy = (t) => {
        const v = t.value <= push.value ? Q.velocityAt(u, a, t) : Q.velocityAt(u, a, push);
        return v.mul(v).mul(HALF).mul(mass).value;
      };
      const points = times.map((t) => [t.value, energy(t)]);
      const top = Math.max(...points.map(([, e]) => e));
      const c = kit.chart(plot, { xs: [0, 0.4], ys: [0, Math.max(150, top * 1.1)], height: 220,
        xlabel: "time, s", ylabel: "kinetic energy, J" });
      kit.path(c, [[0.2, 0], [0.2, Math.max(150, top * 1.1)]], { class: "truth-line", "stroke-dasharray": "4 3" });
      kit.path(c, points, { class: "range-line" });
    };

    const update = () => {
      const { after, moved, done, gained, shift } = work();
      out.replaceChildren(kit.readout([
        ["the ball's velocity", `${kit.range(Q.decimal(frame.value, METRE_PER_SECOND))} → ${kit.range(after)}`],
        ["it moves during the push", kit.range(moved)],
        ["work done, F × that", joules(done, mass)],
        ["kinetic energy gained", joules(gained, mass)],
        ["u · Δp, the difference from the train's frame", joules(shift, mass)],
        ["", kit.verdict(Q.agrees(done, gained), "the work done is the kinetic energy gained, in this frame too",
          "the work and the kinetic energy disagree")],
      ]));
      draw();
    };
    frame.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });

  // --- the pull switched on ------------------------------------------------------------------

  const MOMENTS = ["0", "0.25", "0.5", "0.75", "1", "1.25", "1.5"];
  const THROWS = ["5", "10", "15"];
  const G = Q.decimal("9.82022", METRE_PER_SECOND_SQUARED); // the Earth's pull at the ground

  kit.define("tier3.pull_switched_on", (root) => {
    const moment = kit.slider(root, { name: "t", label: "the pull comes on at", values: MOMENTS, start: 4, show: (v) => `${v} s` });
    const speed = kit.slider(root, { name: "v", label: "thrown up at", values: THROWS, start: 1, show: (v) => `${v} m/s` });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(moment.node, speed.node), plot,
      kit.legend([["ink", "climbing with no pull"], ["range", "under the pull"]]), out);
    const kilogram = number("1");

    const work = () => {
      const on = Q.decimal(moment.value, SECOND);
      const v0 = Q.decimal(speed.value, METRE_PER_SECOND);
      const height = v0.mul(on); // climbed at a steady v₀ while the pull is off
      const back = Q.sqrt(v0.mul(v0).add(G.mul(height).mul(number("2")))); // √(v₀² + 2 g h)
      const top = height.add(v0.mul(v0).div(G.mul(number("2"))));
      const falling = v0.add(back).div(G); // from the switch to the ground
      const gained = G.mul(height); // per kilogram: the potential energy the switch made
      return { on, v0, height, back, top, falling, gained };
    };

    const draw = () => {
      const { on, v0, height, falling } = work();
      const end = on.value + falling.value;
      const c = kit.chart(plot, { xs: [0, Math.max(4, end * 1.05)], ys: [0, 30], height: 230,
        xlabel: "time, s", ylabel: "height, m" });
      const climb = [[0, 0], [on.value, height.value]];
      const under = Array.from({ length: 61 }, (_, i) => {
        const tau = Q.decimal(((falling.value * i) / 60).toFixed(6), SECOND);
        return [on.value + tau.value, Q.positionAt(height, v0, G.neg(), tau).value];
      });
      kit.path(c, climb, { stroke: "var(--ink-2)", "stroke-width": 2, fill: "none", "stroke-dasharray": "6 4" });
      kit.path(c, under, { class: "range-line" });
      kit.dot(c, on.value, height.value, 4, { class: "truth-dot" });
    };

    const update = () => {
      const { v0, height, back, top, gained } = work();
      out.replaceChildren(kit.readout([
        ["height when the pull comes on", kit.range(height)],
        ["the top", kit.range(top)],
        ["back at its start, moving at", kit.range(back)],
        ["energy made by the switch, g h × 1 kg", joules(gained, kilogram)],
        ["", kit.verdict(Q.agrees(back, v0), "energy kept: it returns at the speed it was thrown",
          "the law changed with time: it returns faster than it was thrown")],
      ]));
      draw();
    };
    moment.input.addEventListener("input", update);
    speed.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });
})();
