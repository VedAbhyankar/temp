/*
 * Chapter 19's applet, "Maxwell's equations and light". Every field is worked by the port of
 * the engine's retarded field, docs/book/port/tier11c.js (physics/electromagnetism/fields_that_move/
 * retarded.py): the retarded time with its proven bracket, Liénard and Wiechert's field,
 * Heaviside's field and Coulomb's.
 *
 *   ch19.kink  a charge of 1 nC that moved at β c along x and slowed uniformly to rest in τ
 *              from the origin at t = 0: the direction of E on a grid at the time chosen,
 *              each arrow coloured by the news that has reached it, the spheres of light
 *              from the start and the end of the stop, and at the probe 1 m across the start
 *              the retarded time and E beside Heaviside's and Coulomb's fields
 *
 * Units. SI throughout, as the engine computes it: metres, seconds, coulombs, V/m.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const BETAS = ["0.1", "0.3", "0.5", "0.7", "0.9"];
  const STOPS = ["0.25", "0.5", "1", "2"]; // ns
  const TIMES = ["1", "2", "3", "3.5", "4", "4.5", "5", "6"]; // ns
  const CHARGE = 1e-9; // C
  const PROBE = [0.0, 1.0, 0.0]; // m

  kit.define("ch19.kink", (root) => {
    const F = globalThis.PhysicsTier11c;
    const c = F.LIGHT;
    const beta = kit.slider(root, { name: "b", label: "speed β =", values: BETAS, start: 2 });
    const stop = kit.slider(root, { name: "s", label: "stop takes, ns =", values: STOPS, start: 2 });
    const when = kit.slider(root, { name: "t", label: "read at t, ns =", values: TIMES, start: 4 });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(beta.node, stop.node, when.node), picture, out);
    let drawn = null;

    const vector = (E) => `(${kit.range(E[0])}, ${kit.range(E[1])}) V/m`;

    const draw = () => {
      if (!drawn) return;
      const { arrows, outer, inner, rest, moving } = drawn;
      // equal scales on both axes, so that a sphere is drawn round
      const boxWidth = Math.max(picture.clientWidth || 520, 260) - 72;
      const per = Math.max(3.6 / boxWidth, 3.2 / 260);
      const xs = [0.1 - (per * boxWidth) / 2, 0.1 + (per * boxWidth) / 2];
      const ys = [-per * 130, per * 130];
      const chart = kit.chart(picture, { xs, ys, height: 320, xlabel: "x, m", ylabel: "y, m" });
      const circle = (cx, radius) => {
        const points = [];
        for (let i = 0; i <= 120; i += 1) {
          const a = (2 * Math.PI * i) / 120;
          points.push([cx + radius * Math.cos(a), radius * Math.sin(a)]);
        }
        kit.path(chart, points, { stroke: "var(--ink-3, #888)", "stroke-dasharray": "4 3" });
      };
      if (outer > 0) circle(0.0, outer);
      if (inner > 0) circle(rest, inner);
      const size = 0.075;
      for (const { x, y, ux, uy, news } of arrows) {
        const style = news === "moving" ? { class: "range-line" } : news === "kink" ? { class: "truth-line" } : { stroke: "var(--ink-2, #555)" };
        const [tx, ty] = [x - size * ux, y - size * uy];
        const [hx, hy] = [x + size * ux, y + size * uy];
        kit.path(chart, [[tx, ty], [hx, hy]], style);
        const back = 0.4 * size;
        kit.path(chart, [
          [hx - back * (ux - 0.6 * uy), hy - back * (uy + 0.6 * ux)],
          [hx, hy],
          [hx - back * (ux + 0.6 * uy), hy - back * (uy - 0.6 * ux)],
        ], style);
      }
      kit.dot(chart, rest, 0.0, 4, { class: "truth-dot" });
      kit.dot(chart, moving, 0.0, 4, { class: "range-dot" });
      kit.dot(chart, PROBE[0], PROBE[1], 3);
    };

    const update = () => {
      try {
        const b = Number(beta.value);
        const tau = Number(stop.value) * 1e-9;
        const t = Number(when.value) * 1e-9;
        const v = [b * c, 0.0, 0.0];
        const path = F.Stopping([0.0, 0.0, 0.0], v, tau);
        const rest = 0.5 * b * c * tau; // where it stops, m
        const moving = b * c * t; // where it would be, m
        const outer = c * t;
        const inner = t > tau ? c * (t - tau) : 0.0;
        const arrows = [];
        for (let i = -8; i <= 9; i += 1) {
          for (let j = -6; j <= 6; j += 1) {
            const x = 0.2 * i;
            const y = 0.24 * j;
            if (Math.hypot(x - rest, y) < 0.1 || Math.hypot(x - moving, y) < 0.1) continue;
            const [E] = F.lienardWiechert(CHARGE, path, [x, y, 0.0], t);
            const size = Math.hypot(E[0].value, E[1].value);
            const r = Math.hypot(x, y);
            const news = r >= outer ? "moving" : Math.hypot(x - rest, y) <= inner ? "rest" : "kink";
            arrows.push({ x, y, ux: E[0].value / size, uy: E[1].value / size, news });
          }
        }
        const [E, , tr] = F.lienardWiechert(CHARGE, path, PROBE, t);
        const ahead = F.heavisideField(CHARGE, [moving, 0.0, 0.0], v, PROBE);
        const still = F.coulombField(CHARGE, [rest, 0.0, 0.0], PROBE);
        const start = Math.hypot(...PROBE) / c; // news of the stop's start, s
        const end = tau + Math.hypot(PROBE[0] - rest, PROBE[1]) / c; // news of its end
        const region = t < start ? "the charge's motion: Heaviside's" : t < end ? "the stop itself: the kink" : "the rest: Coulomb's";
        drawn = { arrows, outer, inner, rest, moving };
        out.replaceChildren(kit.readout([
          ["retarded time at the probe, ns", kit.range(tr.mul(1e9))],
          ["the probe has news of", region],
          ["E, Liénard and Wiechert", vector(E)],
          ["Heaviside's, from where it would be", vector(ahead)],
          ["Coulomb's, from where it stopped", vector(still)],
          ["news of the stop arrives, ns", `${kit.short(start * 1e9, 5)} to ${kit.short(end * 1e9, 5)}`],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
        drawn = null;
        return;
      }
      draw();
    };

    for (const control of [beta, stop, when]) control.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });
})();
