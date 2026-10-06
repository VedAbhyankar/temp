/*
 * Chapter 7's applets, "Universal gravitation". Every number is worked by the ports of
 * the engine's arithmetic: Tier 0's quantities (kit.Q) and Tier 1's vectors
 * (globalThis.PhysicsTier1).
 *
 *   ch07.areas  a planet launched from perihelion at a chosen speed, stepped by velocity
 *               Verlet as engine/tier5_gravitation/integrators.py steps it; the sectors it
 *               sweeps in equal times, their areas, and its period beside Kepler's third law.
 *               The run is the nominal run; its truncation is Chapter 8's subject, and the
 *               readings of the run are shown without a range.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const T1 = globalThis.PhysicsTier1;
  const { METRE, SECOND, METRE_PER_SECOND, KILOGRAM } = Q;

  // G with three of CODATA 2018's standard uncertainties as its range (A5.2), as units.py holds it.
  const G = new Q.Quantity(6.6743e-11, new Q.Dimension(3, -2, -1), 3 * 0.00015e-11);
  const SUN = Q.decimal("1.989e30", KILOGRAM);
  const GM = G.mul(SUN);
  const PERIHELION = Q.decimal("4.6e10", METRE);

  /** a = -G M x / |x|^3, the pull of a fixed Sun at the origin (gravity.acceleration). */
  function pull(x) {
    const r2 = x.dot(x);
    const r3 = r2.mul(Q.sqrt(r2));
    return x.mul(GM.neg().div(r3));
  }

  /** One Verlet step on the nominal run: x + v dt + a dt²/2, then v + (a + a') dt/2. */
  function verlet(x, v, a, dt) {
    const x1 = x.add(v.mul(dt)).add(a.mul(dt.mul(dt).mul(0.5))).nominal();
    const a1 = pull(x1);
    const v1 = v.add(a.add(a1).mul(dt.mul(0.5))).nominal();
    return [x1, v1, a1];
  }

  /** Twice the area swept from x to x1 as seen from the Sun: x × x1 in the plane. */
  function sweep(x, x1) {
    return x.get(0).mul(x1.get(1)).sub(x.get(1).mul(x1.get(0)));
  }

  function run(speedText, dtHours) {
    const dt = Q.decimal(String(dtHours * 3600), SECOND);
    let x = T1.Vector2(PERIHELION, Q.decimal("0", METRE));
    let v = T1.Vector2(Q.decimal("0", METRE_PER_SECOND), Q.decimal(speedText, METRE_PER_SECOND).mul(1000));
    let a = pull(x);
    const points = [x];
    let far = x.magnitude();
    let farSpeed = v.magnitude();
    let period = null;
    for (let k = 1; k <= 20000 && period === null; k += 1) {
      const [x1, v1, a1] = verlet(x, v, a, dt);
      if (k > 2 && x.get(1).value < 0 && x1.get(1).value >= 0) {
        // the crossing of the start's axis, by the straight line between two steps
        const share = x.get(1).neg().div(x1.get(1).sub(x.get(1)));
        period = dt.mul(k - 1).add(dt.mul(share));
      }
      const r1 = x1.magnitude();
      if (r1.value > far.value) [far, farSpeed] = [r1, v1.magnitude()];
      [x, v, a] = [x1, v1, a1];
      points.push(x);
      if (r1.value > 2e12) break; // escaped: no period
    }
    return { points, far, farSpeed, period, dt };
  }

  kit.define("ch07.areas", (root) => {
    const speed = kit.slider(root, {
      name: "speed",
      label: "speed at 46.0 × 10⁹ m, km/s:",
      values: ["45", "50", "53.72", "58.98", "64", "70", "74"],
      start: 3,
    });
    const step = kit.choice(root, {
      name: "step",
      label: "step dt",
      options: [["2", "2 h"], ["12", "12 h"], ["48", "48 h"]],
    });
    const sectors = kit.slider(root, { name: "sectors", label: "sectors per orbit:", values: [4, 6, 8, 12], start: 2 });
    const figure = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(speed.node, step.node, sectors.node), figure, out);

    function draw() {
      const result = run(speed.value, Number(step.value));
      const { points, far, farSpeed, period, dt } = result;
      const s = 1e9;
      const span = Math.min(Math.max(far.value / s, 50) * 1.1, 400);
      const c = kit.chart(figure, {
        xs: [-span * 1.15, span * 0.6], ys: [-span * 0.75, span * 0.75], height: 320,
        xlabel: "x, 10⁹ m", ylabel: "y, 10⁹ m",
      });
      const xy = points.map((p) => [p.get(0).value / s, p.get(1).value / s]);
      const n = sectors.value;
      const areas = [];
      let per = 0;
      if (period) {
        // sectors of equal time: the same count of steps each, the last ending before the orbit closes
        per = Math.floor(period.value / dt.value / n);
        for (let i = 0; i < n && per > 0; i += 1) {
          const slice = points.slice(i * per, (i + 1) * per + 1);
          let twice = Q.decimal("0", METRE.mul(METRE));
          for (let k = 1; k < slice.length; k += 1) twice = twice.add(sweep(slice[k - 1], slice[k]));
          areas.push(twice.mul(0.5));
          if (i % 2 === 0) {
            const poly = [[0, 0], ...slice.map((p) => [p.get(0).value / s, p.get(1).value / s])];
            kit.band(c, poly.map((p) => p[0]), poly.map((p) => p[1]), poly.map((p) => p[1]),
              { style: "fill:var(--range);fill-opacity:0.18;stroke:none" });
          }
        }
      }
      kit.path(c, xy, { class: "range-line" });
      kit.dot(c, 0, 0, 6, { style: "fill:#b06d00" });
      const pairs = [["farthest distance", kit.short(far.value, 7) + " m"], ["speed there", kit.short(farSpeed.value, 7) + " m/s"]];
      if (period) {
        const a = far.add(PERIHELION).mul(0.5);
        const kepler = Q.sqrt(a.mul(a).mul(a).div(GM)).mul(2 * Math.PI);
        const day = Q.decimal("86400", SECOND);
        pairs.push(["period, the nominal run", `${kit.short(period.div(day).value, 7)} days`]);
        pairs.push(["period, 2π √(a³ / G M)", `${kit.range(kepler.div(day))} days`]);
        const sizes = areas.map((q) => q.value);
        const big = Math.max(...sizes);
        const small = Math.min(...sizes);
        pairs.push([`${areas.length} sectors of ${kit.short(per * dt.value / 86400, 4)} days, areas`, `${kit.short(small, 6)} to ${kit.short(big, 6)} m²`]);
        pairs.push(["largest over smallest", kit.short(big / small, 6)]);
        pairs.push(["r v at perihelion, at aphelion",
          `${kit.short(PERIHELION.value * Number(speed.value) * 1000, 6)}, ${kit.short(far.value * farSpeed.value, 6)} m²/s`]);
      } else {
        pairs.push(["period", "none: the planet leaves on an open path"]);
      }
      pairs.push(["step", `${kit.range(dt)}`]);
      out.replaceChildren(kit.readout(pairs));
    }

    for (const control of [speed.input, step.input, sectors.input]) control.addEventListener("input", draw);
    kit.onResize(draw);
  });
})();
