/*
 * Chapter 6's applets, "Momentum and collisions". Every number shown is worked by the port
 * of the engine's arithmetic (docs/lab/guide/quantity.js, kit.Q), each with its range.
 *
 *   ch06.collide  two bodies meeting head on, with a ratio e of the speed of parting to the
 *                 speed of meeting: from sticking (0) through Newton's wool (5/9) and glass
 *                 (15/16) to elastic (1), and past it into a universe where collisions make
 *                 energy. Momentum before and after, kinetic energy before and after.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const { Dimension, DIMENSIONLESS, KILOGRAM } = Q;
  const SPEED = new Dimension(1, -1, 0);

  /** The velocities after a head-on collision with restitution e:
   *    u1' = (p - m2 e (u1 - u2)) / (m1 + m2),  u2' = (p + m1 e (u1 - u2)) / (m1 + m2),
   *  p = m1 u1 + m2 u2; with the momenta and kinetic energies before and after. */
  function collide(m1Text, u1Text, m2Text, u2Text, eNumerator, eDenominator = "1") {
    const m1 = Q.decimal(m1Text, KILOGRAM);
    const m2 = Q.decimal(m2Text, KILOGRAM);
    const u1 = Q.decimal(u1Text, SPEED);
    const u2 = Q.decimal(u2Text, SPEED);
    const e = Q.decimal(eNumerator, DIMENSIONLESS).div(Q.decimal(eDenominator, DIMENSIONLESS)); // 5/9 held in a range
    const p = m1.mul(u1).add(m2.mul(u2));
    const total = m1.add(m2);
    const closing = u1.sub(u2);
    const after1 = p.sub(m2.mul(e).mul(closing)).div(total);
    const after2 = p.add(m1.mul(e).mul(closing)).div(total);
    const kinetic = (a, b) => m1.mul(a.mul(a)).mul(0.5).add(m2.mul(b.mul(b)).mul(0.5));
    return {
      after1, after2,
      pBefore: p, pAfter: m1.mul(after1).add(m2.mul(after2)),
      kBefore: kinetic(u1, u2), kAfter: kinetic(after1, after2),
    };
  }

  const overlaps = (a, b) => a.lower <= b.upper && b.lower <= a.upper;

  kit.define("ch06.collide", (root) => {
    const RESTITUTION = [["0", "1", "0, sticking"], ["5", "9", "5/9, Newton's wool"],
      ["15", "16", "15/16, Newton's glass"], ["1", "1", "1, elastic"], ["6", "5", "6/5, another universe"]];
    const m1 = kit.slider(root, { name: "m1", label: "m₁ =", values: ["0.17", "1", "1.5", "6"], start: 0,
      show: (v) => `${v} kg` });
    const m2 = kit.slider(root, { name: "m2", label: "m₂ =", values: ["0.17", "1", "1.5", "6"], start: 0,
      show: (v) => `${v} kg` });
    const u1 = kit.slider(root, { name: "u1", label: "u₁ =", values: ["1", "2", "5"], start: 1,
      show: (v) => `${v} m/s` });
    const u2 = kit.slider(root, { name: "u2", label: "u₂ =", values: ["-2", "-1", "0", "0.5"], start: 2,
      show: (v) => `${v} m/s` });
    const e = kit.slider(root, { name: "e", label: "e =", values: RESTITUTION, start: 3, show: (v) => v[2] });
    const out = kit.el("div");
    root.append(kit.controls(m1.node, m2.node, u1.node, u2.node, e.node), out);

    function update() {
      try {
        const c = collide(m1.value, u1.value, m2.value, u2.value, e.value[0], e.value[1]);
        const gained = c.kAfter.sub(c.kBefore);
        out.replaceChildren(kit.readout([
          ["u₁′, after", kit.range(c.after1, 7)],
          ["u₂′, after", kit.range(c.after2, 7)],
          ["momentum before", kit.range(c.pBefore, 7)],
          ["momentum after", kit.range(c.pAfter, 7)],
          ["momentum kept", kit.verdict(overlaps(c.pBefore, c.pAfter), "kept", "changed")],
          ["kinetic energy before", kit.range(c.kBefore, 7)],
          ["kinetic energy after", kit.range(c.kAfter, 7)],
          ["after less before", kit.range(gained, 4)],
          ["kinetic energy", gained.upper < 0 ? "lost, to heat and sound"
            : gained.lower > 0 ? "made from nothing: no universe we know" : "kept"],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
      }
    }
    for (const control of [m1, m2, u1, u2, e]) control.input.addEventListener("input", update);
    update();
  });

  globalThis.BookCh06 = Object.freeze({ collide });
})();
