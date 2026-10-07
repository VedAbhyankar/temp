/*
 * Interlude E's applet, "Fields on a grid".
 *
 *   inte.courant  a Gaussian pulse on a periodic line of 200 cells, stepped by the Yee grid's two
 *                 half-steps at a Courant number S the reader chooses, up to and past 1, beside
 *                 nature's two halves running each way
 *
 * The grid holds plain floats, as the engine's YeeGrid does (decision D11); the half-steps are
 * written in YeeGrid.half_step's own operations, the same as tools/book_figures/inte.py's
 * line_run, which the build holds to YeeGrid bit for bit at S = 0.99. The engine refuses S > 1
 * on a line (A11.36); the applet steps past it to show why.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;

  const CELLS = 200;
  const CENTRE = 100;
  const WIDTH = 4; // cells
  const COURANTS = [0.25, 0.5, 0.75, 0.9, 0.99, 1, 1.001, 1.005, 1.01, 1.02, 1.05, 1.1, 1.2];

  /** The painted pulse, E_y = e^(−(x − 100)² / (2 · 4²)) V/m, x in cells. */
  const gaussian = (x) => Math.exp(-((x - CENTRE) ** 2) / (2 * WIDTH * WIDTH));

  /** Nature's E_y at x after the halves have run d cells each way, repeated with the line's period. */
  function nature(x, d) {
    let sum = 0;
    for (let m = -2; m <= 2; m += 1) sum += gaussian(x - d + m * CELLS) + gaussian(x + d + m * CELLS);
    return 0.5 * sum;
  }

  /** The grid's growth a step for the fastest wave on a line: 1 up to S = 1, (S + √(S² − 1))² past it. */
  const growth = (s) => (s <= 1 ? 1 : (s + Math.sqrt(s * s - 1)) ** 2);

  /** A line released from rest: E_y painted, c B_z half a step back set to (S/2)(E(i + 1) − E(i)). */
  function start(s) {
    const e = Array.from({ length: CELLS }, (_, i) => gaussian(i));
    const half = 0.5 * s;
    const cb = e.map((x, i) => 0 + half * (e[(i + 1) % CELLS] - x));
    return { s, e, cb, steps: 0 };
  }

  /** One whole step: Faraday's half-step, then Ampère–Maxwell's. */
  function step(state) {
    const { e, cb } = state;
    const k = -state.s;
    for (let i = 0; i < CELLS; i += 1) cb[i] = cb[i] + k * (e[(i + 1) % CELLS] - e[i]);
    for (let i = 0; i < CELLS; i += 1) e[i] = e[i] + k * (cb[i] - cb[(i + CELLS - 1) % CELLS]);
    state.steps += 1;
  }

  kit.define("inte.courant", (root) => {
    const courant = kit.slider(root, {
      name: "S", label: "Courant number S =", values: COURANTS, start: 1, show: (v) => String(v),
    });
    const play = kit.button(root, { name: "play", label: "Run" });
    const reset = kit.button(root, { name: "reset", label: "Start again" });
    const plot = kit.el("div");
    const out = kit.el("div");
    root.append(kit.controls(courant.node, play, reset), plot, out);

    let state = start(courant.value);

    function draw() {
      const c = kit.chart(plot, {
        xs: [0, CELLS], ys: [-0.6, 1.1], xlabel: "x, cells", ylabel: "E_y, V/m", height: 240,
      });
      const d = state.s * state.steps;
      const truth = [];
      for (let x = 0; x <= CELLS; x += 0.5) truth.push([x, nature(x, d)]);
      kit.path(c, truth, { class: "truth-line" });
      const shown = state.e.map((v, i) => [i, Math.max(-0.6, Math.min(1.1, v))]);
      kit.path(c, shown, { class: "range-line" });
      const largest = state.e.reduce((m, v) => Math.max(m, Math.abs(v)), 0);
      const g = growth(state.s);
      out.replaceChildren(kit.readout([
        ["steps taken", String(state.steps)],
        ["distance light has run each way, c t = S × steps", `${kit.short(d, 5)} cells`],
        ["largest |E_y| on the grid", Number.isFinite(largest) ? `${kit.short(largest, 4)} V/m` : "overflowed binary64"],
        ["growth a step of the fastest wave, from the dispersion relation", g === 1 ? "1: no wave grows" : kit.short(g, 5)],
        ["the engine's verdict on this S (A11.36)", kit.verdict(state.s <= 1, "accepted", "refused: CourantError")],
      ]));
    }

    const loop = kit.animate(() => {
      for (let k = 0; k < 2; k += 1) step(state);
      draw();
      const largest = state.e.reduce((m, v) => Math.max(m, Math.abs(v)), 0);
      if (state.steps >= 2000 || !(largest < 1e300)) loop.stop();
    });
    play.addEventListener("click", () => (loop.running ? loop.stop() : loop.start()));
    const restart = () => {
      loop.stop();
      state = start(courant.value);
      draw();
    };
    reset.addEventListener("click", restart);
    courant.input.addEventListener("input", restart);
    kit.onResize(draw);
    draw();
  });
})();
