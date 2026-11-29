/*
 * Tier 4's applets, on the port of Tier 0's arithmetic (docs/lab/guide/quantity.js): every
 * velocity, momentum and kinetic energy is worked out with its range by Quantity.
 *
 *   tier4.collision_rules  Newton's three worked cases of two equal balls meeting, by his rule
 *                          (momentum kept, with a restitution of the reader's choice) and by
 *                          Descartes's rules of 1644 (size times speed kept)
 *   tier4.balls_out        Newton's cradle: how many balls may leave, momentum and kinetic
 *                          energy counted for each answer
 *
 * The port's Dimension carries a mass, so momentum is in kg m/s and kinetic energy in
 * kg m²/s², which the readouts write as joules. The arithmetic and its ranges are the engine's.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const { Q } = kit;
  const { DIMENSIONLESS, KILOGRAM, METRE_PER_SECOND } = Q;
  const number = (text) => Q.decimal(text, DIMENSIONLESS);
  const HALF = number("0.5");

  /** A momentum or energy with its range, its unit written by hand. */
  const shown = (q, unit, digits = 6) =>
    q.radius ? `${kit.short(q.value, digits)} ± ${kit.short(q.radius, 2)} ${unit}` : `${kit.short(q.value, digits)} ${unit}, exact`;

  // --- Newton's rule and Descartes's ---------------------------------------------------------

  const CASES = [
    ["1", "case 1: A with 9 parts strikes B at rest", "0.9", "0"],
    ["2", "case 2: A with 12 meets B coming back with 6", "1.2", "-0.6"],
    ["3", "case 3: A with 14 overtakes B with 5", "1.4", "0.5"],
  ];
  const RESTITUTIONS = [
    ["5/9", "balls of wool, 5 to 9 (Newton)"],
    ["15/16", "balls of glass, 15 to 16 (Newton)"],
    ["1", "perfectly elastic, 1"],
    ["0", "sticking, 0"],
  ];

  const fraction = (text) => {
    const [top, bottom = "1"] = text.split("/");
    return number(top).div(number(bottom));
  };

  /** Newton: equal and opposite changes j along the line, j = (1 + e) max(−u, 0) / K. */
  const newton = (va, vb, mass, e) => {
    const closing = vb.sub(va);
    const k = mass.rdiv(1.0).mul(number("2"));
    const push = closing.value < 0 ? closing.neg() : closing.mul(number("0"));
    const j = e.radd(1.0).mul(push).div(k);
    return [va.sub(j.div(mass)), vb.add(j.div(mass))];
  };

  /** Descartes, equal bodies: rule 6 (B at rest), rule 3 (head on), rule 7 (one way). */
  const descartes = (va, vb) => {
    if (vb.value === 0) return [va.mul(number("-0.75")), va.mul(number("0.25")), 6];
    if (va.value * vb.value < 0) {
      const mean = va.abs().add(vb.abs()).mul(HALF);
      const way = Math.abs(va.value) > Math.abs(vb.value) ? mean : mean.neg();
      return [way, way, 3];
    }
    const mean = va.add(vb).mul(HALF);
    return [mean, mean, 7];
  };

  kit.define("tier4.collision_rules", (root) => {
    const which = kit.choice(root, { name: "case", label: "Newton's case", options: CASES.map(([v, w]) => [v, w]) });
    const bounce = kit.choice(root, { name: "e", label: "the balls", options: RESTITUTIONS, start: 0 });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(which.node, bounce.node), plot,
      kit.legend([["range", "before, and after by Descartes's rule"], ["truth", "after by Newton's rule"]]), out);
    const mass = Q.decimal("1", KILOGRAM);

    const update = () => {
      const [, , a, b] = CASES.find(([v]) => v === which.value);
      const va = Q.decimal(a, METRE_PER_SECOND);
      const vb = Q.decimal(b, METRE_PER_SECOND);
      const e = fraction(bounce.value);
      const [na, nb] = newton(va, vb, mass, e);
      const [da, db, rule] = descartes(va, vb);
      const momentum = (x, y) => mass.mul(x).add(mass.mul(y));
      const size = (x, y) => mass.mul(x.abs()).add(mass.mul(y.abs()));
      const energy = (x, y) => mass.mul(x).mul(x).add(mass.mul(y).mul(y)).mul(HALF);
      const before = momentum(va, vb);
      const imbalance = momentum(da, db).sub(before).div(mass.mul(va));
      const c = kit.chart(plot, { xs: [-1.6, 1.6], ys: [-0.5, 2.5], height: 170, xlabel: "velocity along the line, m/s" });
      [[va, vb, 2, "range-dot", "before"], [na, nb, 1, "truth-dot", "Newton"], [da, db, 0, "range-dot", "Descartes"]].forEach(([x, y, row, cls, words]) => {
        kit.label(c, -1.55, row + 0.25, words);
        kit.dot(c, x.value, row, 5, { class: cls });
        kit.dot(c, y.value, row, 3, { class: cls });
      });
      out.replaceChildren(kit.readout([
        ["before, A and B", `${kit.range(va)}, ${kit.range(vb)}`],
        ["Newton, after", `${kit.range(na)}, ${kit.range(nb)}`],
        [`Descartes, rule ${rule}, after`, `${kit.range(da)}, ${kit.range(db)}`],
        ["momentum before", shown(before, "kg m/s")],
        ["momentum after, Newton", shown(momentum(na, nb), "kg m/s")],
        ["momentum after, Descartes", shown(momentum(da, db), "kg m/s")],
        ["size times speed, before and after Descartes", `${shown(size(va, vb), "kg m/s")} → ${shown(size(da, db), "kg m/s")}`],
        ["kinetic energy, before → Newton", `${shown(energy(va, vb), "J")} → ${shown(energy(na, nb), "J")}`],
        ["Descartes's imbalance, (Δp_A + Δp_B)/p_A", `${kit.range(imbalance)}; Newton's pendulums: 0 ± 0.018`],
        ["", kit.verdict(Q.agrees(momentum(na, nb), before), "Newton's rule keeps the momentum", "Newton's rule loses momentum")],
      ]));
    };
    which.input.addEventListener("input", update);
    bounce.input.addEventListener("input", update);
    update();
    kit.onResize(update);
  });

  // --- how many balls leave the cradle -------------------------------------------------------

  kit.define("tier4.balls_out", (root) => {
    const coming = kit.slider(root, { name: "in", label: "balls that come in at 1 m/s", values: ["1", "2", "3"], start: 1 });
    const plot = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(coming.node), plot,
      kit.legend([["range", "kinetic energy leaving, if n balls leave"], ["truth", "kinetic energy that came in"]]), out);
    const mass = Q.decimal("0.1", KILOGRAM);
    const speed = Q.decimal("1", METRE_PER_SECOND);

    const update = () => {
      const k = number(coming.value);
      const p = mass.mul(speed).mul(k);
      const kin = mass.mul(speed).mul(speed).mul(HALF).mul(k);
      const rows = [];
      const points = [];
      for (let n = 1; n <= 5; n += 1) {
        const u = p.div(mass.mul(number(String(n))));
        const leaving = mass.mul(u).mul(u).mul(HALF).mul(number(String(n)));
        points.push([n, leaving.value]);
        rows.push([`${n} ball${n > 1 ? "s" : ""} at ${kit.range(u)}`,
          `${shown(leaving, "J")}; ${Q.agrees(leaving, kin) ? "keeps the energy" : "breaks the energy"}`]);
      }
      const c = kit.chart(plot, { xs: [0.5, 5.5], ys: [0, 0.5], height: 200, xlabel: "balls that leave, n", ylabel: "kinetic energy, J" });
      kit.path(c, [[0.5, kin.value], [5.5, kin.value]], { class: "truth-line", "stroke-dasharray": "4 3" });
      points.forEach(([n, e]) => kit.dot(c, n, e));
      out.replaceChildren(kit.readout([
        ["momentum that came in", shown(p, "kg m/s")],
        ["kinetic energy that came in", shown(kin, "J")],
        ...rows,
      ]));
    };
    coming.input.addEventListener("input", update);
    update();
    kit.onResize(update);
  });
})();
