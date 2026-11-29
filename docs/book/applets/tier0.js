/*
 * Chapter 0's applets, on the port of Tier 0's arithmetic (docs/lab/guide/quantity.js):
 * Particle1D.step is forward Euler with its declared error, positionAt and realRoots
 * are the calculator, and every number shown carries its range.
 *
 *   tier0.euler_dt   forward Euler's error at every step size, in proportion to dt
 *   tier0.frames     one chase seen from the quay and from a deck at any speed
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const { Q } = kit;
  const { Quantity, METRE, SECOND, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED } = Q;
  const ZERO_X = new Quantity(0.0, METRE);
  const ZERO_V = new Quantity(0.0, METRE_PER_SECOND);
  const ZERO_A = new Quantity(0.0, METRE_PER_SECOND_SQUARED);

  // --- forward Euler's error, step size by step size -------------------------------------------

  const STEPS = ["0.5", "0.2", "0.1", "0.05", "0.02", "0.01", "0.005", "0.002", "0.001"];
  const UNTIL = 10; // seconds
  const PUSH = "2"; // m/s², the car from rest (CAR_FROM_REST)

  /**
   * The car from rest stepped by forward Euler to 10 s, every step checked against the
   * calculator. declared: Particle1D.step, which adds ½|a|dt² to the place's range;
   * otherwise the same arithmetic with nothing declared.
   */
  function drive(dtText, declared) {
    const a = Q.decimal(PUSH, METRE_PER_SECOND_SQUARED);
    const dt = Q.decimal(dtText, SECOND);
    const car = new Q.Particle1D(ZERO_X, ZERO_V, a);
    const count = Math.round(UNTIL / dt.value);
    const rows = [[0, 0, 0]];
    let failed = null;
    let calculator = ZERO_X;
    for (let n = 1; n <= count; n += 1) {
      if (declared) {
        car.step(dt);
      } else {
        car.x = car.x.add(car.v.mul(dt));
        car.v = car.v.add(car.a.mul(dt));
      }
      calculator = Q.positionAt(ZERO_X, ZERO_V, a, dt.mul(n));
      if (failed === null && !Q.agrees(car.x, calculator)) failed = n;
      rows.push([dt.value * n, car.x.sub(calculator).value, car.x.radius]);
    }
    return { rows, count, dt, x: car.x, calculator, error: car.x.sub(calculator), failed };
  }

  kit.define("tier0.euler_dt", (root) => {
    const step = kit.slider(root, {
      name: "dt", label: "step size dt =", values: STEPS, start: 2, show: (v) => `${v} s`,
    });
    const declared = kit.check(root, { name: "declared", label: "Euler declares its error", checked: true });
    const out = kit.el("div");
    const left = kit.el("div", { class: "chart" });
    const right = kit.el("div", { class: "chart" });
    root.append(
      kit.controls(step.node, declared.node),
      kit.el("div", { class: "charts" }, [
        kit.el("div", {}, [kit.el("p", { class: "chart-title", text: "Euler's place − the calculator's, m" }), left]),
        kit.el("div", {}, [kit.el("p", { class: "chart-title", text: "|error| at 10 s against dt" }), right]),
      ]),
      kit.legend([["truth", "the calculator"], ["range", "Euler's error"], ["wash", "its declared range"]]),
      out,
    );
    const every = STEPS.map((text) => drive(text, true)); // the nine runs, for the log-log chart
    let run = null;

    const draw = () => {
      const scale = 0.5 * Number(PUSH) * UNTIL * run.dt.value; // ½ a t dt, the lag at 10 s
      const c = kit.chart(left, { xs: [0, UNTIL], ys: [-2.3 * scale, 0.4 * scale], xlabel: "time, s" });
      const stride = Math.max(1, Math.floor(run.rows.length / 400));
      const shown = run.rows.filter((_, i) => i % stride === 0 || i === run.rows.length - 1);
      if (declared.value) {
        kit.band(c, shown.map((r) => r[0]), shown.map((r) => r[1] - r[2]), shown.map((r) => r[1] + r[2]));
      }
      kit.path(c, [[0, 0], [UNTIL, 0]], { class: "truth-line" });
      kit.path(c, shown.map((r) => [r[0], r[1]]), { class: "range-line" });
      const last = run.rows[run.rows.length - 1];
      kit.dot(c, last[0], last[1], 4);
      const d = kit.chart(right, {
        xs: [5e-4, 1], ys: [5e-3, 10], xlog: true, ylog: true, xlabel: "dt, s",
      });
      kit.path(d, [[5e-4, 5e-3], [1, 10]], { class: "truth-line", "stroke-dasharray": "5 4" });
      every.forEach((each, i) => {
        const here = i === step.index;
        kit.dot(d, each.dt.value, Math.abs(each.error.value), here ? 6 : 3.5,
          here ? { class: "truth-dot" } : { class: "range-dot" });
      });
    };

    const update = () => {
      run = drive(step.value, declared.value);
      out.replaceChildren(kit.readout([
        ["steps", `${run.count} steps of ${step.value} s`],
        ["Euler's place at 10 s", kit.range(run.x)],
        ["the calculator's", kit.range(run.calculator)],
        ["error", `${kit.short(run.error.value, 5)} m; the steps declared ± ${kit.short(run.x.radius, 4)} m`],
        ["error ÷ dt", `${kit.short(run.error.value / run.dt.value, 6)} m/s at this dt; −½ a t = −10 m/s at every dt`],
        [
          "every step",
          kit.verdict(
            run.failed === null,
            `all ${run.count} steps agree with the calculator`,
            `step ${run.failed} fails its check: ValidationError (A0.29)`,
          ),
        ],
      ]));
      draw();
    };
    step.input.addEventListener("input", update);
    declared.input.addEventListener("change", update);
    update();
    kit.onResize(draw);
  });

  // --- one chase, from the quay and from a moving deck --------------------------------------------

  const SPEEDS = Array.from({ length: 21 }, (_, i) => String(i - 10));
  const MOMENTS = Array.from({ length: 51 }, (_, i) => (i / 10).toFixed(1));

  kit.define("tier0.frames", (root) => {
    const speed = kit.slider(root, {
      name: "u", label: "the deck moves at u =", values: SPEEDS, start: 15, show: (v) => `${v} m/s`,
    });
    const view = kit.choice(root, {
      name: "view", label: "seen from", options: [["quay", "the quay"], ["deck", "the deck"]],
    });
    const moment = kit.slider(root, {
      name: "t", label: "time t =", values: MOMENTS, start: 0, show: (v) => `${v} s`,
    });
    const play = kit.button(root, { name: "play", label: "Play" });
    const strip = kit.el("div", { class: "chart" });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(
      kit.controls(speed.node, view.node, moment.node, play),
      strip,
      plot,
      kit.legend([["range", "cat, from rest at 1 m/s² on the deck"], ["truth", "mouse, 2 m/s on the deck"],
        ["faint", "the other frame's fixed places"]]),
      out,
    );
    const one = Q.decimal("1", METRE_PER_SECOND_SQUARED);
    const two = Q.decimal("2", METRE_PER_SECOND);

    const state = () => {
      const u = Q.decimal(speed.value, METRE_PER_SECOND);
      const mouseV = u.add(two); // the mouse over the quay: 2 m/s on the deck plus the deck's u
      const at = (v0, a, t) => Q.positionAt(ZERO_X, v0, a, t);
      const p = one.sub(ZERO_A).mul(0.5);
      const q = u.sub(mouseV);
      const roots = Q.realRoots(p, q, ZERO_X.sub(ZERO_X));
      const meeting = roots.find((r) => r.value > 0);
      return { u, mouseV, at, meeting };
    };

    const draw = () => {
      const { u, mouseV, at, meeting } = state();
      const deck = view.value === "deck";
      const t = Q.decimal(moment.value, SECOND);
      const seen = (x, when) => (deck ? x.sub(at(u, ZERO_A, when)) : x); // x′ = x − u t
      const times = MOMENTS.map((m) => Q.decimal(m, SECOND));
      const cat = times.map((s) => [s.value, seen(at(u, one, s), s).value]);
      const mouse = times.map((s) => [s.value, seen(at(mouseV, ZERO_A, s), s).value]);
      const values = cat.concat(mouse).map((pt) => pt[1]).concat([0]);
      const low = Math.min(...values) - 3;
      const high = Math.max(...values) + 3;
      const c = kit.chart(plot, {
        xs: [0, 5], ys: [low, high], height: 260, xlabel: "time, s",
        ylabel: deck ? "place on the deck x′, m" : "place on the quay x, m",
      });
      const shift = deck ? -u.value : u.value; // the other frame's places lean at this speed
      for (let fixed = Math.floor((low - Math.abs(shift) * 5) / 5) * 5; fixed <= high + Math.abs(shift) * 5; fixed += 5) {
        kit.path(c, [[0, fixed], [5, fixed + 5 * shift]], { stroke: "#c3ccd5", "stroke-width": 0.9 });
      }
      kit.path(c, cat, { class: "range-line" });
      kit.path(c, mouse, { class: "truth-line" });
      kit.path(c, [[t.value, low], [t.value, high]], { class: "axis", "stroke-dasharray": "3 3" });
      const met = seen(at(u, one, meeting), meeting);
      kit.dot(c, meeting.value, met.value, 5, { fill: "none", stroke: "var(--ink)", "stroke-width": 1.6 });
      kit.dot(c, t.value, seen(at(u, one, t), t).value, 4.5, { class: "range-dot" });
      kit.dot(c, t.value, seen(at(mouseV, ZERO_A, t), t).value, 4.5, { class: "truth-dot" });
      drawStrip(t, u, mouseV, at, seen, deck);
      out.replaceChildren(kit.readout([
        ["they meet at", kit.range(meeting)],
        ["on the quay", kit.range(at(u, one, meeting))],
        ["on the deck", kit.range(at(u, one, meeting).sub(at(u, ZERO_A, meeting)))],
        ["", kit.verdict(Q.agrees(meeting, Q.decimal("4", SECOND)), "the moment agrees with 4 s, at every u", "the moment moved")],
      ]));
    };

    // the track at time t: the quay's ruler and the deck, the cat and the mouse on it
    const drawStrip = (t, u, mouseV, at, seen, deck) => {
      strip.replaceChildren();
      const width = Math.max(strip.clientWidth || 520, 260);
      const height = 84;
      const svgRoot = kit.svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height, style: "overflow:hidden" });
      const deckAt = at(u, ZERO_A, t).value; // the mast, the deck's origin, on the quay
      const centre = deck ? 0 : deckAt;
      const sx = (x) => width / 2 + (x - centre - 6) * (width / 60);
      for (let mark = Math.floor((centre - 40) / 5) * 5; mark <= centre + 40; mark += 5) {
        const x = sx(deck ? mark - deckAt : mark);
        svgRoot.append(kit.svg("line", { class: "axis", x1: x, x2: x, y1: 58, y2: mark % 10 ? 62 : 66 }));
        if (mark % 10 === 0) {
          svgRoot.append(kit.svg("text", { x, y: 80, "text-anchor": "middle" }, `${mark}`.replace("-", "−")));
        }
      }
      svgRoot.append(kit.svg("line", { class: "axis", x1: 0, x2: width, y1: 58, y2: 58 }));
      const left = sx(deck ? -4 : deckAt - 4);
      const right = sx(deck ? 30 : deckAt + 30);
      svgRoot.append(kit.svg("rect", {
        x: left, y: 14, width: right - left, height: 26, rx: 4, fill: "#eef3fb", stroke: "#9fb3c8",
      }));
      svgRoot.append(kit.svg("text", { x: left + 6, y: 10 }, "the deck"));
      svgRoot.append(kit.svg("text", { x: 4, y: 52 }, "the quay, m"));
      const catX = seen(at(u, one, t), t).value;
      const mouseX = seen(at(mouseV, ZERO_A, t), t).value;
      svgRoot.append(kit.svg("circle", { cx: sx(catX), cy: 27, r: 6, class: "range-dot" }));
      svgRoot.append(kit.svg("circle", { cx: sx(mouseX), cy: 27, r: 4.5, class: "truth-dot" }));
      strip.append(svgRoot);
    };

    const runner = kit.animate((seconds) => {
      const next = Math.min(MOMENTS.length - 1, moment.index + Math.max(1, Math.round(seconds * 10)));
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
    for (const control of [speed.input, moment.input]) control.addEventListener("input", draw);
    view.input.addEventListener("change", draw);
    kit.onResize(draw);
  });
})();
