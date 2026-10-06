/*
 * Chapter 10's applets, "Rotation". Every number is worked by the port of the engine's
 * arithmetic (docs/guide/quantity.js, kit.Q), in the order of the engine's own code:
 * the moments of inertia of engine/tier6_rotation/shapes.py (Disc, Box, Dumbbell), and
 * α = τ / I, ω = ω₀ + α t and θ = θ₀ + ω₀ t + ½ α t² of engine/tier6_rotation/closed_form.py.
 *
 *   ch10.spin_up  one torque on a shape chosen with its mass and size: the moment of
 *                 inertia, the angular acceleration, the spin and the angle after a time,
 *                 the angular momentum, the rotational energy beside the work τ θ, and
 *                 the shape drawn turning through the run
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const { METRE, SECOND, KILOGRAM, DIMENSIONLESS } = Q;
  const NEWTON_METRE = new Q.Dimension(2, -2, 1);
  const RADIAN_PER_SECOND = new Q.Dimension(0, -1, 0);

  const SHAPES = [
    ["disc", "a disc of radius s"],
    ["square", "a square box of side s"],
    ["rod", "a thin rod of length s"],
    ["dumbbell", "a dumbbell of length s"],
  ];
  const MASSES = ["1", "2", "6", "10"];
  const SIZES = ["0.25", "0.5", "1", "2"];
  const TORQUES = ["0.5", "1", "2", "5"];
  const TIMES = ["0.5", "1", "2", "5"];

  /** The moment of inertia about the centre, as the engine's shapes work it (A6.2). */
  function inertia(kind, mass, size) {
    if (kind === "disc") return mass.mul(size).mul(size).mul(0.5);
    if (kind === "square") return mass.mul(size.mul(size).add(size.mul(size))).div(12.0);
    if (kind === "rod") {
      const h = new Q.Quantity(0.0, METRE);
      return mass.mul(size.mul(size).add(h.mul(h))).div(12.0);
    }
    return mass.mul(size).mul(size).mul(0.25);
  }

  /** The shape's outline in its own frame, metres, for the drawing. */
  function outline(kind, s) {
    if (kind === "square") return [[-s / 2, -s / 2], [s / 2, -s / 2], [s / 2, s / 2], [-s / 2, s / 2]];
    if (kind === "rod") return [[-s / 2, -0.02 * s], [s / 2, -0.02 * s], [s / 2, 0.02 * s], [-s / 2, 0.02 * s]];
    return null;
  }

  kit.define("ch10.spin_up", (root) => {
    const shape = kit.choice(root, { name: "shape", label: "shape ", options: SHAPES });
    const mass = kit.slider(root, { name: "m", label: "mass m =", values: MASSES, start: 2, show: (v) => `${v} kg` });
    const size = kit.slider(root, { name: "s", label: "size s =", values: SIZES, start: 2, show: (v) => `${v} m` });
    const torque = kit.slider(root, { name: "tau", label: "torque τ =", values: TORQUES, start: 1, show: (v) => `${v} N m` });
    const time = kit.slider(root, { name: "t", label: "time t =", values: TIMES, start: 2, show: (v) => `${v} s` });
    const play = kit.button(root, { name: "play", label: "Play the run" });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(shape.node, mass.node, size.node, torque.node, time.node, play), picture, out);

    let state = null;
    let shown = 0;

    const drawShape = (angle) => {
      picture.replaceChildren();
      const width = Math.max(picture.clientWidth || 420, 260);
      const height = 220;
      const svg = kit.svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height, role: "img" });
      const cx = width / 2;
      const cy = height / 2;
      const s = Number(state.size);
      const scale = 85 / (state.kind === "disc" ? s : s / 2); // the shape fills the panel at any size
      const turn = ([x, y]) => [cx + scale * (x * Math.cos(angle) - y * Math.sin(angle)),
        cy - scale * (x * Math.sin(angle) + y * Math.cos(angle))];
      const kind = state.kind;
      if (kind === "disc") {
        svg.append(kit.svg("circle", { cx, cy, r: scale * s, class: "band" }));
        const [x, y] = turn([s, 0]);
        svg.append(kit.svg("line", { x1: cx, y1: cy, x2: x, y2: y, class: "range-line" }));
      } else if (kind === "dumbbell") {
        const a = turn([-s / 2, 0]);
        const b = turn([s / 2, 0]);
        svg.append(kit.svg("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: "range-line" }));
        for (const [x, y] of [a, b]) svg.append(kit.svg("circle", { cx: x, cy: y, r: 7, class: "range-dot" }));
      } else {
        const pts = outline(kind, s).map(turn).map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
        svg.append(kit.svg("polygon", { points: pts, class: "band" }));
        const [x, y] = turn([s / 2, 0]);
        svg.append(kit.svg("line", { x1: cx, y1: cy, x2: x, y2: y, class: "range-line" }));
      }
      svg.append(kit.svg("circle", { cx, cy, r: 3, class: "truth-dot" }));
      svg.append(kit.svg("text", { x: 8, y: 16 }, `θ = ${kit.short(angle, 4)} rad, ${kit.short(angle / (2 * Math.PI), 3)} turns`));
      picture.append(svg);
    };

    const update = () => {
      const kind = shape.value;
      const m = Q.decimal(mass.value, KILOGRAM);
      const s = Q.decimal(size.value, METRE);
      const tau = Q.decimal(torque.value, NEWTON_METRE);
      const t = Q.decimal(time.value, SECOND);
      try {
        const I = inertia(kind, m, s);
        const alpha = tau.div(I);
        const omega0 = new Q.Quantity(0.0, RADIAN_PER_SECOND);
        const theta0 = new Q.Quantity(0.0, DIMENSIONLESS);
        const omega = omega0.add(alpha.mul(t));
        const theta = theta0.add(omega0.mul(t)).add(alpha.mul(t).mul(t).mul(0.5));
        const L = I.mul(omega);
        const energy = I.mul(omega).mul(omega).mul(0.5);
        const work = tau.mul(theta);
        state = { kind, size: size.value, theta: theta.value, seconds: Number(time.value) };
        out.replaceChildren(kit.readout([
          ["moment of inertia I", kit.range(I)],
          ["angular acceleration α = τ / I", kit.range(alpha)],
          ["spin after t, ω = α t", kit.range(omega)],
          ["angle after t, θ = ½ α t²", kit.range(theta)],
          ["angular momentum I ω = τ t", kit.range(L)],
          ["rotational energy ½ I ω²", kit.range(energy)],
          ["work of the torque, τ θ", kit.range(work)],
          ["the two agree", kit.verdict(Q.agrees(energy, work), "½ I ω² = τ θ within their ranges", "they differ")],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
        return;
      }
      shown = state.theta;
      drawShape(shown);
    };

    let clock = 0;
    const loop = kit.animate((seconds) => {
      clock = Math.min(clock + seconds, state.seconds);
      const alpha = (2 * state.theta) / (state.seconds * state.seconds); // replays θ = ½ α t² of the readout
      drawShape(0.5 * alpha * clock * clock);
      if (clock >= state.seconds) loop.stop();
    });
    play.addEventListener("click", () => {
      clock = 0;
      loop.start();
    });
    for (const control of [mass, size, torque, time]) control.input.addEventListener("input", update);
    shape.input.addEventListener("change", update);
    update();
    kit.onResize(() => state && drawShape(shown));
  });
})();
