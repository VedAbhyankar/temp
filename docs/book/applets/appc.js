/*
 * Appendix C's applet, on the port of Tier 0's arithmetic (docs/lab/guide/quantity.js),
 * which tests/test_guide.py holds to the engine bit for bit.
 *
 *   appc.verdict   a prediction's range set beside a measurement, judged in standard
 *                  uncertainties as simulation.data.compare judges it (A0.40)
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const { Q } = kit;
  const SIGMAS = 3; // simulation.data.SIGMAS: agreement within 3 sigma (A0.40)
  const DISCOVERY = 5; // simulation.data.DISCOVERY: disagreement beyond 5 sigma (A0.40)

  // The book's measurements with a sigma, as simulation/datasets/ and tools/book_figures/ch07.py
  // give them: [key, words, value, sigma, the predictions offered].
  const MEASUREMENTS = [
    ["cavendish", "Cavendish's density, water = 1 (29 readings, Type A)", "5.4479", "0.0410",
      [["5.5134", "0.0004", "Newton's law, CODATA's G and the IERS's GM"], ["5.48", "0", "Cavendish's published 5.48"]]],
    ["folio107v-32", "folio 107v, power of the time, first read 32 (scatter)", "2.01414", "0.00364769",
      [["2", "0", "the law of squares, b = 2"], ["1", "0", "a uniform speed, b = 1"]]],
    ["folio107v-33", "folio 107v, power of the time, first read 33 (scatter)", "2.00236", "0.0033992",
      [["2", "0", "the law of squares, b = 2"], ["1", "0", "a uniform speed, b = 1"]]],
    ["folio116v", "folio 116v, power of the height (scatter)", "0.515217", "0.0148136",
      [["0.5", "0", "the semi-parabola, b = ½"], ["1", "0", "distance as the height, b = 1"]]],
  ];
  const SHIFTS = [-8, -6, -5, -4, -3, -2, -1, -0.5, 0, 0.5, 1, 2, 3, 4, 5, 6, 8];

  /** compare(theory, prediction, measurement)'s separation, least separation and verdict. */
  function judge(prediction, value, sigma) {
    const ratio = prediction.sub(value).abs().div(sigma);
    const least = Math.max(ratio.lower, 0.0);
    const verdict = least <= SIGMAS ? "agrees" : least > DISCOVERY ? "disagrees" : "in tension";
    return { separation: ratio.value, least, verdict };
  }

  kit.define("appc.verdict", (root) => {
    const which = kit.choice(root, {
      name: "measurement", label: "measurement",
      options: MEASUREMENTS.map(([key, words]) => [key, words]),
    });
    const offered = kit.choice(root, { name: "prediction", label: "prediction", options: [["0", ""]] });
    const shift = kit.slider(root, {
      name: "shift", label: "or move it by", values: SHIFTS, start: 8, show: (v) => `${v}σ`,
    });
    const out = kit.el("div");
    const chartBox = kit.el("div", { class: "chart" });
    root.append(kit.controls(which.node), kit.controls(offered.node, shift.node), out, chartBox,
      kit.legend([["wash", "within 3σ: agrees"], ["range", "the prediction's proven range"],
        ["truth", "the measured value and its normal distribution"]]));

    const current = () => MEASUREMENTS.find(([key]) => key === which.value);
    function fillPredictions() {
      const [, , , , predictions] = current();
      offered.input.replaceChildren(...predictions.map(([v, r, words], i) =>
        kit.el("option", { value: String(i), text: `${words}: ${v}${r === "0" ? "" : ` ± ${r}`}` })));
      offered.input.selectedIndex = 0;
    }

    let state = null;
    function draw() {
      if (!state) return;
      const { m, s, p, verdict } = state;
      const far = Math.max(7, Math.min(12, verdict.least + 2));
      const c = kit.chart(chartBox, {
        xs: [-far, far], ys: [0, 1.1], height: 220, xlabel: "prediction − measured value, in σ",
      });
      kit.band(c, [-SIGMAS, SIGMAS], [0, 0], [1.1, 1.1], { class: "band" });
      const xs = Array.from({ length: 201 }, (_, i) => -far + (2 * far * i) / 200);
      kit.path(c, xs.map((x) => [x, Math.exp(-0.5 * x * x)]), { stroke: "var(--truth)", "stroke-width": 2 });
      for (const t of [-DISCOVERY, DISCOVERY]) {
        kit.path(c, [[t, 0], [t, 1.1]], { stroke: "var(--ink-3)", "stroke-dasharray": "4 3" });
      }
      const low = (p.lower - m.value) / s.value;
      const high = (p.upper - m.value) / s.value;
      kit.path(c, [[low, 0.5], [high, 0.5]], { stroke: "var(--range)", "stroke-width": 6 });
      kit.dot(c, (p.value - m.value) / s.value, 0.5, 4, { fill: "var(--range)" });
    }

    function update() {
      const [, , value, sigma, predictions] = current();
      const [pv, pr, words] = predictions[Number(offered.value) || 0];
      const m = Q.decimal(value, Q.DIMENSIONLESS);
      const s = Q.decimal(sigma, Q.DIMENSIONLESS);
      const moved = Q.decimal(pv, Q.DIMENSIONLESS).add(s.mul(shift.value));
      const p = pr === "0" ? moved : moved.widenedBy(Q.decimal(pr, Q.DIMENSIONLESS));
      const verdict = judge(p, m, s);
      state = { m, s, p, verdict };
      out.replaceChildren(kit.readout([
        ["measured", `${value}, σ = ${sigma}; its range at 3σ ${kit.ends(m.widenedBy(s.mul(SIGMAS)), 6)}`],
        ["prediction", `${kit.range(p, 6)} (${words}${shift.value ? `, moved ${shift.value}σ` : ""})`],
        ["separation at the values", `${kit.short(verdict.separation, 3)}σ`],
        ["least separation the range allows", `${kit.short(verdict.least, 3)}σ`],
        ["verdict, statistical", kit.verdict(verdict.verdict === "agrees", "agrees", verdict.verdict)],
      ]));
      kit.onResize(draw);
    }
    which.input.addEventListener("change", () => { fillPredictions(); update(); });
    offered.input.addEventListener("change", update);
    shift.input.addEventListener("input", update);
    fillPredictions();
    update();
  });
})();
