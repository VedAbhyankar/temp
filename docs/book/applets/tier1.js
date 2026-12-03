/*
 * Chapter 1's applets, on the port of Tier 1's arithmetic (docs/book/port/tier1.js):
 * vectors of quantities, the calculator in vectors, forward Euler axis by axis, and
 * sines and cosines with proven ranges. Every number shown carries its range.
 *
 *   tier1.projectile   a launch at any speed and angle: the calculator, Euler, T, R and H
 *   tier1.mast         the stone let fall from a moving ship's mast, from the shore and the deck
 *   tier1.monkey       the monkey and the hunter, at any speed of the dart
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const { Q } = kit;
  const V = globalThis.PhysicsTier1;
  const { Quantity, METRE, SECOND, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, DIMENSIONLESS } = Q;

  const metres = (x, y) => V.Vector2(Q.decimal(String(x), METRE), Q.decimal(String(y), METRE));
  const speeds = (x, y) => V.Vector2(Q.decimal(String(x), METRE_PER_SECOND), Q.decimal(String(y), METRE_PER_SECOND));
  const ORIGIN = metres(0, 0);
  const ZERO_Y = new Quantity(0.0, METRE);
  const pull = (g) => V.Vector2(new Quantity(0.0, METRE_PER_SECOND_SQUARED), Q.decimal(`-${g}`, METRE_PER_SECOND_SQUARED));
  const seconds = (t) => Q.decimal(String(t), SECOND);
  const xy = (v) => [v.get(0).value, v.get(1).value];
  const pair = (v, digits = 5) => `(${kit.short(v.get(0).value, digits)}, ${kit.short(v.get(1).value, digits)})`;
  const widest = (v) => Math.max(v.get(0).radius, v.get(1).radius);
  const vector = (v, digits = 5) => {
    const spread = widest(v);
    return `${pair(v, digits)}${spread ? ` ± ${kit.short(spread, 2)}` : ""} ${v.dimension}`;
  };

  /** The later of a launch's two moments at y = 0, by the calculator; null if none follows the start. */
  function landing(x0, v0, a) {
    const found = V.timesAt(x0, v0, a, 1, ZERO_Y).filter((t) => t.value > 0);
    return found.length ? found[found.length - 1] : null;
  }

  /** A launch at `speed` m/s and `degrees` above the level: the engine's polar (A1.8, A1.9). */
  function launch(speed, degrees) {
    const angle = V.degrees(Q.decimal(String(degrees), DIMENSIONLESS));
    return { angle, v0: V.polar(Q.decimal(String(speed), METRE_PER_SECOND), angle) };
  }

  /**
   * Forward Euler from x0 at v0 under a, every dt, until the height is surely below zero:
   * the samples, the step that noticed the landing (the first nominal height below zero,
   * A0.27) and the window (A0.21, A0.28) in time and along x.
   */
  function stepped(x0, v0, a, dt, most = 20000) {
    const ball = new V.Particle(x0, v0, a);
    const samples = [[0, ball.x]];
    let noticed = null;
    let lastAbove = 0;
    for (let n = 1; n <= most; n += 1) {
      ball.step(dt);
      const t = dt.mul(n);
      samples.push([t.value, ball.x]);
      const y = ball.x.get(1);
      if (y.lower > 0) lastAbove = samples.length - 1;
      if (noticed === null && y.value < 0) noticed = samples.length - 1;
      if (y.upper < 0) break;
    }
    const first = samples[lastAbove];
    const last = samples[samples.length - 1];
    const along = samples.slice(lastAbove).map(([, x]) => x.get(0));
    return {
      samples,
      noticed: noticed === null ? null : samples[noticed],
      window: [first[0], last[0]],
      xWindow: [Math.min(...along.map((q) => q.lower)), Math.max(...along.map((q) => q.upper))],
    };
  }

  // --- a launch at any speed and angle -------------------------------------------------------------

  const DEGREES = Array.from({ length: 89 }, (_, i) => String(i + 1));
  const SPEEDS = Array.from({ length: 26 }, (_, i) => String(i + 5));
  const STEPS = ["0.1", "0.05", "0.02", "0.01", "0.005", "0.001"];

  kit.define("tier1.projectile", (root) => {
    const speed = kit.slider(root, { name: "v", label: "speed v =", values: SPEEDS, start: 15, show: (v) => `${v} m/s` });
    const angle = kit.slider(root, { name: "theta", label: "angle θ =", values: DEGREES, start: 44, show: (v) => `${v}°` });
    const step = kit.slider(root, { name: "dt", label: "Euler's step dt =", values: STEPS, start: 1, show: (v) => `${v} s` });
    const other = kit.check(root, { name: "other", label: "draw 90° − θ", checked: true });
    const path = kit.el("div", { class: "chart" });
    const ranges = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(
      kit.controls(speed.node, angle.node, step.node, other.node),
      kit.el("div", { class: "charts" }, [
        kit.el("div", {}, [kit.el("p", { class: "chart-title", text: "the path, y against x, m" }), path]),
        kit.el("div", {}, [kit.el("p", { class: "chart-title", text: "the range R against θ, at this speed" }), ranges]),
      ]),
      kit.legend([["truth", "the calculator"], ["range", "Euler's places"], ["faint", "90° − θ, the calculator"]]),
      out,
    );
    const g = pull("9.8");
    const gravity = Q.decimal("9.8", METRE_PER_SECOND_SQUARED);
    let state = null;

    const work = () => {
      const { angle: theta, v0 } = launch(speed.value, angle.value);
      const flight = landing(ORIGIN, v0, g);
      const reach = V.positionAt(ORIGIN, v0, g, flight);
      const v = Q.decimal(speed.value, METRE_PER_SECOND);
      const s = V.sin(theta);
      // T = 2 v sin θ / g, R = v² sin 2θ / g, H = v² sin² θ / (2 g): the formulas, in the port's arithmetic
      const T = v.mul(s).mul(2.0).div(gravity);
      const R = v.mul(v).mul(V.sin(theta.mul(2.0))).div(gravity);
      const H = v.mul(v).mul(s).mul(s).div(gravity.mul(2.0));
      const top = V.positionAt(ORIGIN, v0, g, flight.mul(0.5));
      const euler = stepped(ORIGIN, v0, g, seconds(step.value));
      const twin = launch(speed.value, 90 - Number(angle.value));
      const sweep = DEGREES.map((d) => {
        const each = launch(speed.value, d);
        const t = landing(ORIGIN, each.v0, g);
        return [Number(d), V.positionAt(ORIGIN, each.v0, g, t).get(0).value];
      });
      return { v0, flight, reach, T, R, H, top, euler, twin, sweep };
    };

    const draw = () => {
      const { v0, flight, reach, euler, twin, sweep, top } = state;
      const most = Math.max(...sweep.map(([, r]) => r));
      const span = Math.max(reach.get(0).value, 1) * 1.08;
      const high = Math.max(top.get(1).value, 0.5) * 1.25;
      const c = kit.chart(path, { xs: [0, span], ys: [0, high], height: 260, xlabel: "x, m" });
      const curve = (start, velocity, until) =>
        Array.from({ length: 81 }, (_, k) => xy(V.positionAt(start, velocity, g, until.mul(k / 80))));
      if (other.value && Number(angle.value) !== 45) {
        const t = landing(ORIGIN, twin.v0, g);
        kit.path(c, curve(ORIGIN, twin.v0, t), { stroke: "#9aa5b1", "stroke-width": 1.4, "stroke-dasharray": "5 4", fill: "none" });
      }
      kit.path(c, curve(ORIGIN, v0, flight), { class: "truth-line" });
      const every = Math.max(1, Math.floor(euler.samples.length / 120));
      euler.samples.forEach(([, x], i) => {
        if (i % every === 0 || i === euler.samples.length - 1) kit.dot(c, ...xy(x), 2.6);
      });
      kit.dot(c, reach.get(0).value, 0, 4.5, { class: "truth-dot" });
      const d = kit.chart(ranges, { xs: [0, 90], ys: [0, most * 1.05], height: 260, xlabel: "θ, degrees", yunit: " m" });
      kit.path(d, sweep, { stroke: "var(--ink-2)", "stroke-width": 1.6, fill: "none" });
      if (other.value) kit.dot(d, 90 - Number(angle.value), reach.get(0).value, 4, { fill: "#9aa5b1" });
      kit.dot(d, Number(angle.value), reach.get(0).value, 5, { class: "truth-dot" });
    };

    const update = () => {
      state = work();
      const { flight, reach, T, R, H, top, euler } = state;
      const inWindow = euler.window[0] <= flight.upper && flight.lower <= euler.window[1];
      out.replaceChildren(kit.readout([
        ["launch velocity v₀", vector(state.v0)],
        ["the calculator lands at", `${kit.range(flight)}, x = ${kit.range(reach.get(0))}`],
        ["T = 2 v sin θ / g", [kit.range(T), " ", kit.verdict(Q.agrees(T, flight), "agrees", "differs")]],
        ["R = v² sin 2θ / g", [kit.range(R), " ", kit.verdict(Q.agrees(R, reach.get(0)), "agrees", "differs")]],
        ["H = v² sin² θ / (2g)", [kit.range(H), " ", kit.verdict(Q.agrees(H, top.get(1)), "agrees with y(T/2)", "differs")]],
        ["Euler notices the landing", euler.noticed ? `at ${kit.short(euler.noticed[0], 6)} s` : "not within the run"],
        ["its window", `${kit.short(euler.window[0], 6)} to ${kit.short(euler.window[1], 6)} s, x within ${kit.short(euler.xWindow[0], 6)} to ${kit.short(euler.xWindow[1], 6)} m`],
        ["", kit.verdict(inWindow, "the window holds the calculator's T", "the window misses T")],
      ]));
      draw();
    };
    for (const control of [speed, angle, step]) control.input.addEventListener("input", update);
    other.input.addEventListener("change", draw);
    update();
    kit.onResize(draw);
  });

  // --- the stone from the mast ---------------------------------------------------------------------

  const SHIP_SPEEDS = Array.from({ length: 21 }, (_, i) => (i / 2).toString());
  const MOMENTS = Array.from({ length: 41 }, (_, i) => (i * 0.05).toFixed(2));

  kit.define("tier1.mast", (root) => {
    const speed = kit.slider(root, { name: "u", label: "the ship sails at u =", values: SHIP_SPEEDS, start: 10, show: (v) => `${v} m/s` });
    const view = kit.choice(root, { name: "view", label: "seen from", options: [["shore", "the shore"], ["ship", "the ship"]] });
    const keeps = kit.check(root, { name: "keeps", label: "the stone keeps the ship's velocity", checked: true });
    const moment = kit.slider(root, { name: "t", label: "time t =", values: MOMENTS, start: 40, show: (v) => `${v} s` });
    const play = kit.button(root, { name: "play", label: "Play" });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(
      kit.controls(speed.node, view.node, moment.node, play),
      kit.controls(keeps.node),
      plot,
      kit.legend([["range", "the stone"], ["ink", "the ship and its mast"], ["truth", "where it lands"]]),
      out,
    );
    const g = pull("9.820223");
    const top = metres(0, 20);
    const still = speeds(0, 0);

    const work = () => {
      const u = speeds(speed.value, 0);
      const stoneV = keeps.value ? u : still;
      const fall = landing(top, stoneV, g);
      const zero = V.Vector2(new Quantity(0.0, METRE_PER_SECOND_SQUARED), new Quantity(0.0, METRE_PER_SECOND_SQUARED));
      const foot = (t) => V.positionAt(ORIGIN, u, zero, t); // the mast's foot moves at u
      const stone = (t) => V.positionAt(top, stoneV, g, t);
      const off = V.relativePosition(stone(fall), foot(fall));
      return { u, fall, foot, stone, off };
    };

    const draw = () => {
      const { u, fall, foot, stone } = work();
      const ship = view.value === "ship";
      const seen = (x, t) => (ship ? V.relativePosition(x, foot(t)) : x);
      const t = Q.decimal(moment.value, SECOND);
      const lead = ship ? 0 : u.get(0).value * 2.1;
      const c = kit.chart(plot, {
        xs: [Math.min(-14, lead - 30), Math.max(8, lead + 8)], ys: [-2, 23], height: 280,
        xlabel: ship ? "x on the deck, from the mast's foot, m" : "x along the shore, m",
      });
      const deck = seen(foot(t), t).get(0).value;
      const hull = [[deck - 12, 0], [deck + 6, 0], [deck + 4.5, -1.6], [deck - 10.5, -1.6]];
      c.plot.append(kit.svg("polygon", {
        points: hull.map(([x, y]) => `${c.sx(x).toFixed(1)},${c.sy(y).toFixed(1)}`).join(" "),
        fill: "#e7ecf2", stroke: "var(--ink-2)",
      }));
      kit.path(c, [[deck, 0], [deck, 20.5]], { stroke: "var(--ink)", "stroke-width": 2.5 });
      kit.path(c, [[-1e3, -1.6], [1e3, -1.6]], { stroke: "#9fb3c8", "stroke-width": 1 }); // the water
      const fallen = Array.from({ length: 41 }, (_, k) => {
        const when = fall.mul(k / 40);
        return xy(seen(stone(when), when));
      });
      kit.path(c, fallen, { class: "range-line", "stroke-dasharray": "4 3" });
      const now = t.value <= fall.value ? t : fall;
      kit.dot(c, ...xy(seen(stone(now), now)), 5);
      kit.dot(c, ...xy(seen(stone(fall), fall)), 4.5, { class: "truth-dot" });
    };

    const update = () => {
      const { u, fall, off } = work();
      const behind = off.get(0);
      const words = Q.agrees(behind, new Quantity(0.0, METRE))
        ? "at the foot of the mast"
        : `${kit.short(-behind.value, 5)} m behind the mast's foot`;
      out.replaceChildren(kit.readout([
        ["the fall lasts", `${kit.range(fall)}, the calculator's root of y = 0`],
        ["it lands", `${kit.range(behind)} along the deck: ${words}`],
        ["u √(2h/g)", `${kit.short(u.get(0).value * Math.sqrt(40 / 9.820223), 5)} m: the lag if the stone lost the ship's velocity`],
        ["", kit.verdict(Q.agrees(behind, new Quantity(0.0, METRE)), "no experiment on deck tells the ship's speed",
          "a sailor could measure the ship's speed with a stone")],
      ]));
      draw();
    };

    const runner = kit.animate((dt) => {
      const next = Math.min(MOMENTS.length - 1, moment.index + Math.max(1, Math.round(dt * 20)));
      moment.index = next;
      draw();
      if (next === MOMENTS.length - 1) {
        runner.stop();
        play.textContent = "Play";
      }
    });
    play.addEventListener("click", () => {
      if (runner.running) {
        runner.stop();
        play.textContent = "Play";
        return;
      }
      if (moment.index === MOMENTS.length - 1) moment.index = 0;
      play.textContent = "Pause";
      runner.start();
    });
    speed.input.addEventListener("input", update);
    keeps.input.addEventListener("change", update);
    view.input.addEventListener("change", draw);
    moment.input.addEventListener("input", draw);
    update();
    kit.onResize(draw);
  });

  // --- the monkey and the hunter ---------------------------------------------------------------------

  const DART_SPEEDS = Array.from({ length: 33 }, (_, i) => String(i + 8));
  const TICKS = Array.from({ length: 51 }, (_, i) => (i * 0.05).toFixed(2));

  kit.define("tier1.monkey", (root) => {
    const speed = kit.slider(root, { name: "speed", label: "the dart's speed =", values: DART_SPEEDS, start: 14, show: (v) => `${v} m/s` });
    const view = kit.choice(root, { name: "view", label: "seen from", options: [["ground", "the ground"], ["monkey", "the falling monkey"]] });
    const moment = kit.slider(root, { name: "t", label: "time t =", values: TICKS, start: 20, show: (v) => `${v} s` });
    const play = kit.button(root, { name: "play", label: "Play" });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(
      kit.controls(speed.node, view.node, moment.node, play),
      plot,
      kit.legend([["range", "the dart"], ["pass", "the monkey"], ["faint", "the line of aim"]]),
      out,
    );
    const g = pull("9.8");
    const branch = metres(20, 10);

    const work = () => {
      // aimed straight at the branch: v = speed × (20, 10) m / |(20, 10) m|
      const along = Q.decimal(speed.value, METRE_PER_SECOND).div(branch.magnitude());
      const dartV = branch.mul(along);
      const meet = V.timesAt(ORIGIN, dartV, g, 0, branch.get(0))[0];
      const dart = (t) => V.positionAt(ORIGIN, dartV, g, t);
      const monkey = (t) => V.positionAt(branch, speeds(0, 0), g, t);
      const ground = landing(branch, speeds(0, 0), g);
      return { dartV, meet, dart, monkey, ground };
    };

    const draw = () => {
      const { meet, dart, monkey } = work();
      const fromMonkey = view.value === "monkey";
      const t = Q.decimal(moment.value, SECOND);
      const seen = (x, when) => (fromMonkey ? V.relativePosition(x, monkey(when)) : x);
      const c = fromMonkey
        ? kit.chart(plot, { xs: [-22, 4], ys: [-12, 3], height: 280, xlabel: "x − the monkey's, m" })
        : kit.chart(plot, { xs: [-1, 24], ys: [-10, 12], height: 280, xlabel: "x, m" });
      const aim = fromMonkey ? [[-20, -10], [0, 0]] : [[0, 0], [20, 10]];
      kit.path(c, aim, { stroke: "#9aa5b1", "stroke-width": 1.2, "stroke-dasharray": "5 4" });
      if (!fromMonkey) kit.path(c, [[-1, 0], [24, 0]], { class: "axis" });
      const steps = Array.from({ length: 61 }, (_, k) => meet.mul(k / 60));
      kit.path(c, steps.map((w) => xy(seen(dart(w), w))), { class: "range-line" });
      kit.path(c, steps.map((w) => xy(seen(monkey(w), w))), { stroke: "var(--pass)", "stroke-width": 2, fill: "none" });
      const now = t.value < meet.value ? t : meet;
      kit.dot(c, ...xy(seen(dart(now), now)), 4.5);
      kit.dot(c, ...xy(seen(monkey(now), now)), 6, { fill: "var(--pass)", stroke: "var(--paper)" });
    };

    const update = () => {
      const { dartV, meet, dart, monkey, ground } = work();
      const where = dart(meet);
      const same = V.agrees(where, monkey(meet));
      const above = where.get(1).lower > 0;
      out.replaceChildren(kit.readout([
        ["the dart's velocity", vector(dartV)],
        ["level along x at", `${kit.range(meet)}: t = 20 m / v_x`],
        ["the dart then", vector(where)],
        ["the monkey then", vector(monkey(meet))],
        ["", kit.verdict(same, "they meet: the dart hits", "they pass")],
        ["the monkey falls past y = 0 at", `${kit.range(ground)}`],
        ["", above
          ? kit.verdict(true, "the meeting is above the ground", "")
          : kit.el("span", { class: "refusal", text: "the meeting lies below y = 0: the ground at Tier 1 stops nothing (A0.31)" })],
      ]));
      draw();
    };

    const runner = kit.animate((dt) => {
      const next = Math.min(TICKS.length - 1, moment.index + Math.max(1, Math.round(dt * 20)));
      moment.index = next;
      draw();
      if (next === TICKS.length - 1) {
        runner.stop();
        play.textContent = "Play";
      }
    });
    play.addEventListener("click", () => {
      if (runner.running) {
        runner.stop();
        play.textContent = "Play";
        return;
      }
      if (moment.index === TICKS.length - 1) moment.index = 0;
      play.textContent = "Pause";
      runner.start();
    });
    speed.input.addEventListener("input", update);
    view.input.addEventListener("change", draw);
    moment.input.addEventListener("input", draw);
    update();
    kit.onResize(draw);
  });
})();
