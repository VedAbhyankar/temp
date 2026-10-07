/*
 * Chapter 22's applets, "Entropy and time's arrow". Every count, logarithm and tick is worked
 * by the port of Tier 12's arithmetic, docs/book/port/tier12.js (engine/tier12_thermodynamics:
 * exponential.log_of_whole, counting), held to the engine bit for bit by tests/test_book.py.
 *
 *   ch22.solids  two Einstein solids sharing their quanta: ln W for every share, counted
 *                exactly, and a run of random hops that starts with every quantum in the first
 *   ch22.ring    Kac's ring, run forward and turned round: the colours' difference tick by
 *                tick beside Boltzmann's count (1 − 2μ)^t, and the return to all white
 *
 * The random numbers a hop takes and the marks of a ring come from a small seeded stream in
 * this file, as the engine's come from the simulation's (A12.18): a run repeats bit for bit
 * on every reload. Boltzmann's curve is drawing, Math.pow on plain numbers.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;

  /** Numbers in [0, 1) from a seed: mulberry32, a stream for drawing, repeatable. */
  function stream(seed) {
    let a = seed >>> 0;
    return () => {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  kit.define("ch22.solids", (root) => {
    const T = globalThis.PhysicsTier12;
    const first = kit.slider(root, { name: "na", label: "oscillators in A =", values: ["3", "10", "30", "100", "300"], start: 4 });
    const second = kit.slider(root, { name: "nb", label: "in B =", values: ["3", "10", "30", "100", "200"], start: 4 });
    const quanta = kit.slider(root, { name: "q", label: "quanta =", values: ["6", "20", "50", "100"], start: 3 });
    const run = kit.button(root, { name: "run", label: "Hop" });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(first.node, second.node, quanta.node, run), picture, out);
    let state = null;

    const draw = () => {
      if (!state) return;
      const { logs, pair, top } = state;
      const chart = kit.chart(picture, { xs: [0, logs.length - 1], ys: [0, top * 1.05], height: 260,
        xlabel: "quanta in A, q_A", ylabel: "ln W" });
      kit.path(chart, logs.map((q, k) => [k, q.value]), { class: "truth-line" });
      const now = pair.quantaFirst;
      kit.dot(chart, now, logs[now].value, 5, { class: "range-dot" });
    };

    const report = () => {
      const { logs, pair, hops, peak } = state;
      const now = pair.quantaFirst;
      out.replaceChildren(kit.readout([
        ["ln W with all quanta in A", kit.range(logs[logs.length - 1])],
        [`ln W at the peak, q_A = ${peak}`, kit.range(logs[peak])],
        ["the peak's ln W less the start's", kit.range(logs[peak].sub(logs[logs.length - 1]))],
        [`after ${hops} hops, q_A`, String(now)],
        ["its ln W", kit.range(T.entropy(pair.multiplicity()))],
      ]));
    };

    const rebuild = () => {
      try {
        const [na, nb, q] = [Number(first.value), Number(second.value), Number(quanta.value)];
        const table = T.pairTable(na, nb, q);
        const logs = table.map(([, w]) => T.entropy(w));
        let peak = 0;
        table.forEach(([k, w]) => { if (w > table[peak][1]) peak = k; });
        state = { logs, peak, top: logs[peak].value, pair: new T.EinsteinPair(na, nb, q, 0),
          hops: 0, draw: stream(1) };
        report();
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
        state = null;
        return;
      }
      draw();
    };

    const loop = kit.animate(() => {
      if (!state) return;
      for (let k = 0; k < 25; k += 1) state.pair.hop(state.draw);
      state.hops += 25;
      report();
      draw();
      if (state.hops >= 5000) loop.stop();
    });
    run.addEventListener("click", () => (loop.running ? loop.stop() : loop.start()));
    for (const control of [first, second, quanta]) control.input.addEventListener("input", () => {
      loop.stop();
      rebuild();
    });
    rebuild();
    kit.onResize(draw);
  });

  kit.define("ch22.ring", (root) => {
    const T = globalThis.PhysicsTier12;
    const sites = kit.slider(root, { name: "n", label: "sites =", values: ["200", "500", "2000"], start: 2 });
    const share = kit.slider(root, { name: "mu", label: "marked share μ =", values: ["0.05", "0.1", "0.2"], start: 1 });
    const turn = kit.slider(root, { name: "turn", label: "turned round at tick", values: ["20", "50", "100", "never"], start: 2 });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(sites.node, share.node, turn.node), picture, out);
    let drawn = null;

    const draw = () => {
      if (!drawn) return;
      const { points, mu, end, at } = drawn;
      const chart = kit.chart(picture, { xs: [0, end], ys: [-1.05, 0.35], height: 260,
        xlabel: "tick", ylabel: "(black − white)/N" });
      const curve = [];
      for (let t = 0; t <= Math.min(end, at); t += 1) curve.push([t, -Math.pow(1 - 2 * mu, t)]);
      kit.path(chart, curve, { class: "truth-line" });
      kit.path(chart, points, { class: "range-line" });
    };

    const update = () => {
      try {
        const n = Number(sites.value);
        const mu = Number(share.value);
        const at = turn.value === "never" ? Infinity : Number(turn.value);
        const draw_ = stream(7);
        const marked = Array.from({ length: n }, () => draw_() < mu);
        const ring = new T.KacRing(new Array(n).fill(0), marked);
        const end = at === Infinity ? 2 * n + 10 : 2 * at + 40;
        const points = [[0, ring.difference()]];
        let back = null;
        for (let k = 0; k < end; k += 1) {
          if (k === at) ring.reverse();
          ring.tick();
          points.push([k + 1, ring.difference()]);
          if (back === null && ring.colours.every((c) => c === 0)) back = k + 1;
        }
        const count = marked.filter(Boolean).length;
        drawn = { points, mu, end, at };
        out.replaceChildren(kit.readout([
          ["marked edges", `${count} of ${n}`],
          ["difference at tick 1, the run", kit.short(points[1][1], 6)],
          ["Boltzmann's count at tick 1, −(1 − 2μ)", kit.short(-(1 - 2 * mu), 6)],
          ["every ball white again at tick", back === null ? "not within the run" : String(back)],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
        drawn = null;
        return;
      }
      draw();
    };

    for (const control of [sites, share, turn]) control.input.addEventListener("input", update);
    update();
    kit.onResize(draw);
  });
})();
