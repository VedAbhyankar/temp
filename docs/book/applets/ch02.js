/*
 * Chapter 2's applets, "Falling". Every number is worked by the port of the engine's
 * arithmetic (docs/lab/guide/quantity.js, kit.Q): Particle1D.step is forward Euler with its
 * declared error, positionAt and realRoots are the calculator, and watchedFall is the
 * scene's watch on a body reaching a place, its window proven and judged.
 *
 *   ch02.landing  a ball let go from rest at a chosen height and stepped at a chosen dt:
 *                 Euler's heights with their ranges, the calculator's parabola, the moment
 *                 the landing is noticed, the window proven for it, and the verdict
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const { METRE, SECOND, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED } = Q;

  const HEIGHTS = ["5", "20", "45", "80"];
  const STEPS = ["0.5", "0.25", "0.1", "0.05", "0.02", "0.01", "0.001"];
  const PULL = "-9.820223"; // m/s², the pull at the Earth's mean radius, g_R, to seven figures (the chapter's §2.11)

  /** The watched fall from `height` stepped at `dtText`, as the scene runs it. */
  function fall(height, dtText) {
    return Q.watchedFall({
      x0: Q.decimal(height, METRE),
      v0: new Q.Quantity(0.0, METRE_PER_SECOND),
      a: Q.decimal(PULL, METRE_PER_SECOND_SQUARED),
      dt: Q.decimal(dtText, SECOND),
      target: new Q.Quantity(0.0, METRE),
    });
  }

  kit.define("ch02.landing", (root) => {
    const height = kit.slider(root, {
      name: "h", label: "height h =", values: HEIGHTS, start: 1, show: (v) => `${v} m`,
    });
    const step = kit.slider(root, {
      name: "dt", label: "step size dt =", values: STEPS, start: 2, show: (v) => `${v} s`,
    });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(
      kit.controls(height.node, step.node),
      plot,
      kit.legend([["truth", "the calculator"], ["range", "Euler's heights"], ["wash", "their ranges, and the window"]]),
      out,
    );

    let run = null;
    let h = 0;
    const draw = () => {
      const { trace } = run;
      const tEnd = Math.max(trace.time[trace.time.length - 1], run.window ? run.window.upper : 0);
      const c = kit.chart(plot, {
        xs: [0, tEnd * 1.04], ys: [-0.25 * h, 1.05 * h], xlabel: "time, s", ylabel: "height, m",
      });
      if (run.window) {
        const w = run.window;
        c.plot.append(kit.svg("rect", {
          class: "window-band", x: c.sx(w.lower), y: c.box.top,
          width: Math.max(1, c.sx(w.upper) - c.sx(w.lower)), height: c.box.bottom - c.box.top,
        }));
      }
      kit.band(c, trace.time, trace.x.map((x, i) => x - trace.x_radius[i]), trace.x.map((x, i) => x + trace.x_radius[i]));
      const x0 = Q.decimal(String(h), METRE);
      const v0 = new Q.Quantity(0.0, METRE_PER_SECOND);
      const g = Q.decimal(PULL, METRE_PER_SECOND_SQUARED);
      const curve = [];
      for (let i = 0; i <= 200; i += 1) {
        const t = (tEnd * 1.04 * i) / 200;
        curve.push([t, Q.positionAt(x0, v0, g, new Q.Quantity(t, SECOND)).value]);
      }
      kit.path(c, curve, { class: "truth-line" });
      kit.path(c, trace.time.map((t, i) => [t, trace.x[i]]), { class: "range-line" });
      if (trace.time.length <= 120) trace.time.forEach((t, i) => kit.dot(c, t, trace.x[i], 2.6));
      kit.path(c, [[0, 0], [tEnd * 1.04, 0]], { class: "axis" });
    };

    const update = () => {
      h = Number(height.value);
      try {
        run = fall(height.value, step.value);
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
        return;
      }
      const dt = Number(step.value);
      const late = (dt + Math.sqrt(dt * dt + (8 * h) / -Number(PULL))) / 2; // where Euler's height reaches zero
      out.replaceChildren(kit.readout([
        ["steps taken", String(run.steps)],
        ["landing noticed at", kit.range(run.occurrence.noticed)],
        ["window proven", run.window ? `${kit.short(run.window.lower, 6)} to ${kit.short(run.window.upper, 6)} s` : run.reason],
        ["the calculator's moment", kit.range(run.calculator)],
        ["Euler's height reaches zero at t* =", `${kit.short(late, 6)} s`],
        ["the event", run.validated === null ? kit.el("span", { text: run.reason })
          : kit.verdict(run.validated, "validated: the window holds the calculator's moment", run.reason)],
      ]));
      draw();
    };
    height.input.addEventListener("input", update);
    step.input.addEventListener("input", update);
    update();
    kit.onResize(() => run && draw());
  });
})();
