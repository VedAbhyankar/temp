/*
 * Chapter 9's applet, "Fields and potentials". Every number is worked by the ports of the
 * engine's arithmetic: Tier 0's quantities (kit.Q) and Tier 1's vectors
 * (globalThis.PhysicsTier1).
 *
 *   ch09.loop  the work a force law does per kilogram round a small square, summed side by
 *              side, beside the curl at the square's centre times its area, for Newton's
 *              law, the taxicab force law and the force from the taxicab potential
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const T1 = globalThis.PhysicsTier1;
  const { METRE, SECOND } = Q;

  const GM = Q.decimal("66.743", METRE.mul(METRE).mul(METRE).div(SECOND.mul(SECOND))); // G × 10¹² kg

  const LAWS = {
    /** Newton's law per kilogram: −G M d / |d|³. */
    euclid(d) {
      const r2 = d.dot(d);
      return d.mul(GM.neg().div(r2.mul(Q.sqrt(r2))));
    },
    /** The taxicab force law: G M / |d|₁² along −d / |d|₁. */
    taxicabForce(d) {
      const size = d.get(0).abs().add(d.get(1).abs());
      return d.mul(GM.neg().div(size.mul(size).mul(size)));
    },
    /** −∇φ of φ = −G M / |d|₁: −G M (sgn d_x, sgn d_y) / |d|₁². */
    taxicabPotential(d) {
      const size = d.get(0).abs().add(d.get(1).abs());
      const pull = GM.neg().div(size.mul(size));
      return T1.Vector2(pull.mul(Math.sign(d.get(0).value)), pull.mul(Math.sign(d.get(1).value)));
    },
  };

  /** The curl each law has at d, from the formulas of Section 9.4, 1/s². */
  function curlAt(law, d) {
    if (law !== "taxicabForce") return 0;
    const [x, y] = [d.get(0).value, d.get(1).value];
    const size = Math.abs(x) + Math.abs(y);
    return (3 * GM.value * (y * Math.sign(x) - x * Math.sign(y))) / size ** 4;
  }

  /** ∮ F · dl round the square of side s centred at c, counter-clockwise, by the midpoint
   * rule with n pieces a side, in the engine's arithmetic. */
  function circulation(law, c, side, n) {
    const half = side / 2;
    const corners = [[half, -half], [half, half], [-half, half], [-half, -half], [half, -half]];
    let total = Q.decimal("0", METRE.mul(METRE).div(SECOND.mul(SECOND)));
    for (let k = 0; k < 4; k += 1) {
      const [a, b] = [corners[k], corners[k + 1]];
      const piece = T1.Vector2(new Q.Quantity((b[0] - a[0]) / n, METRE), new Q.Quantity((b[1] - a[1]) / n, METRE));
      for (let i = 0; i < n; i += 1) {
        const t = (i + 0.5) / n;
        const at = T1.Vector2(
          new Q.Quantity(c[0] + a[0] + (b[0] - a[0]) * t, METRE),
          new Q.Quantity(c[1] + a[1] + (b[1] - a[1]) * t, METRE),
        );
        total = total.add(LAWS[law](at).dot(piece));
      }
    }
    return total;
  }

  kit.define("ch09.loop", (root) => {
    const law = kit.choice(root, {
      name: "law", label: "force",
      options: [["euclid", "Newton's law"], ["taxicabForce", "taxicab force law"], ["taxicabPotential", "−∇ of the taxicab potential"]],
    });
    const place = kit.choice(root, {
      name: "place", label: "square centred at",
      options: [["6,8", "(6, 8) m"], ["10,3", "(10, 3) m"], ["-4,9", "(−4, 9) m"], ["7,-7", "(7, −7) m"]],
    });
    const side = kit.slider(root, { name: "side", label: "side:", values: [2, 1, 0.5, 0.25], start: 1, show: (v) => `${v} m` });
    const out = kit.el("div");
    root.append(kit.controls(law.node, place.node, side.node), out);

    function draw() {
      const c = place.value.split(",").map(Number);
      const s = side.value;
      const work = circulation(law.value, c, s, 40);
      const curl = curlAt(law.value, T1.Vector2(new Q.Quantity(c[0], METRE), new Q.Quantity(c[1], METRE)));
      out.replaceChildren(kit.readout([
        ["work per kilogram round the square, ∮ F · dl (midpoint rule, 40 pieces a side)", `${kit.range(work)}`],
        ["curl at the centre × area", `${kit.short(curl * s * s, 6)} J/kg`],
        ["work over (curl × area)", curl === 0 ? "the curl is zero" : kit.short(work.value / (curl * s * s), 6)],
      ]));
    }

    for (const control of [law.input, place.input, side.input]) control.addEventListener("input", draw);
    kit.onResize(draw);
  });
})();
