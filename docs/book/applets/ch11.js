/*
 * Chapter 11's applets, "Contact". Every number is worked by the ports of the engine's
 * arithmetic: Tier 0's quantities (kit.Q), Tier 1's vectors (PhysicsTier1) and Tier 7's
 * impulse at a contact point (PhysicsTier7: boxInertia, turned, leverArm,
 * inverseEffectiveMass, closingSpeed, impulse, applyImpulse, kinetic), each the engine's
 * own operation in the engine's order, held to it bit for bit by tests/test_book.py.
 *
 *   ch11.corner  a 2 kg box, 0.4 m by 0.2 m, tilted and falling onto a static floor, struck
 *                at its lowest corner: the offset, the lever arm r × n, K, the closing
 *                speed, the impulse, the velocity and spin after, the energy lost beside
 *                (1 − e²) u² / 2K, and the far corner's velocity, changed in the same instant
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;
  const V = globalThis.PhysicsTier1;
  const T = globalThis.PhysicsTier7;
  const { METRE, METRE_PER_SECOND, KILOGRAM, DIMENSIONLESS } = Q;
  const RADIAN_PER_SECOND = new Q.Dimension(0, -1, 0);

  const TILTS = ["5", "10", "20", "30", "40", "45"];
  const SPEEDS = ["0.5", "1", "2", "2.48255", "4"];
  const RESTITUTIONS = ["0", "0.25", "0.5", "0.8", "1"];

  const metres = (x, y) => new V.Vector(Q.decimal(x, METRE), Q.decimal(y, METRE));

  kit.define("ch11.corner", (root) => {
    const tilt = kit.slider(root, { name: "tilt", label: "tilt θ =", values: TILTS, start: 3, show: (v) => `${v}°` });
    const speed = kit.slider(root, {
      name: "u", label: "falling at", values: SPEEDS, start: 3, show: (v) => `${v} m/s`,
    });
    const rest = kit.slider(root, { name: "e", label: "restitution e =", values: RESTITUTIONS, start: 2 });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(tilt.node, speed.node, rest.node), picture, out);

    const draw = (corners, low, far, vAfter, omegaAfter) => {
      picture.replaceChildren();
      const width = Math.max(picture.clientWidth || 420, 260);
      const height = 210;
      const svg = kit.svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height, role: "img" });
      const scale = 300;
      const cx = width / 2;
      const ground = 170;
      const lift = -Math.min(...corners.map((c) => c[1]));
      const px = ([x, y]) => [cx + scale * x, ground - scale * (y + lift)];
      svg.append(kit.svg("rect", { x: 0, y: ground, width, height: height - ground, class: "band" }));
      const pts = corners.map(px).map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
      svg.append(kit.svg("polygon", { points: pts, class: "band" }));
      const [lx, ly] = px(low);
      svg.append(kit.svg("circle", { cx: lx, cy: ly, r: 4, class: "truth-dot" }));
      const [fx, fy] = px(far);
      svg.append(kit.svg("circle", { cx: fx, cy: fy, r: 4, class: "range-dot" }));
      // the far corner's velocity after the blow, 20 px per m/s
      svg.append(kit.svg("line", {
        x1: fx, y1: fy, x2: fx + 20 * vAfter[0], y2: fy - 20 * vAfter[1], class: "range-line",
      }));
      svg.append(kit.svg("text", { x: 8, y: 16 }, `spin after: ${kit.short(omegaAfter, 4)} rad/s`));
      svg.append(kit.svg("text", { x: 8, y: 32 }, "blue line: the far corner's velocity after, in the same instant"));
      picture.append(svg);
    };

    const update = () => {
      try {
        const mass = Q.decimal("2", KILOGRAM);
        const width = Q.decimal("0.4", METRE);
        const heightBox = Q.decimal("0.2", METRE);
        const inertia = T.boxInertia(width, heightBox, mass);
        const theta = V.degrees(Q.decimal(tilt.value, DIMENSIONLESS));
        const local = [["0.2", "-0.1"], ["0.2", "0.1"], ["-0.2", "0.1"], ["-0.2", "-0.1"]].map(([x, y]) => metres(x, y));
        const offsets = local.map((r) => T.turned(r, theta));
        let lowest = 0;
        offsets.forEach((r, i) => { if (r.get(1).value < offsets[lowest].get(1).value) lowest = i; });
        const farthest = (lowest + 2) % 4;
        const r = offsets[lowest];
        const normal = new V.Vector(new Q.Quantity(0.0, DIMENSIONLESS), new Q.Quantity(1.0, DIMENSIONLESS));
        const rn = T.leverArm(false, r, normal);
        const box = T.moving(mass, inertia);
        const k = T.inverseEffectiveMass(T.STATIC, box, new Q.Quantity(0.0, METRE), rn);
        const v0 = new V.Vector(new Q.Quantity(0.0, METRE_PER_SECOND), Q.decimal(speed.value, METRE_PER_SECOND).neg());
        const omega0 = new Q.Quantity(0.0, RADIAN_PER_SECOND);
        const state = { box: [v0, omega0, box.inverseMass, box.inverseInertia] };
        const point = { a: "floor", b: "box", normal, rnA: new Q.Quantity(0.0, METRE), rnB: rn };
        const u = T.closingSpeed(state, point);
        const e = Q.decimal(rest.value, DIMENSIONLESS);
        const j = T.impulse(u, k, e);
        const before = T.kinetic(mass, v0);
        T.applyImpulse(state, point, j);
        const [v1, omega1] = state.box;
        const after = T.kinetic(mass, v1).add(inertia.mul(omega1).mul(omega1).mul(0.5));
        const lost = before.sub(after);
        const predicted = e.mul(e).rsub(1.0).mul(u).mul(u).div(k.mul(2.0));
        const rf = offsets[farthest];
        const farVelocity = v1.add(T.perpendicular(rf).mul(omega1));
        const uAfter = T.closingSpeed(state, point);
        out.replaceChildren(kit.readout([
          ["the corner's offset r", `(${kit.short(r.get(0).value, 5)}, ${kit.short(r.get(1).value, 5)}) m`],
          ["lever arm r × n", kit.range(rn)],
          ["K = 1/m + (r × n)² / I", kit.range(k)],
          ["closing speed before, u", kit.range(u)],
          ["impulse j = −(1 + e) u / K", kit.range(j)],
          ["closing speed after, −e u", kit.range(uAfter)],
          ["velocity after", kit.range(v1.get(1))],
          ["spin after, j (r × n) / I", kit.range(omega1)],
          ["kinetic energy lost", kit.range(lost)],
          ["(1 − e²) u² / 2K", kit.range(predicted)],
          ["the far corner's velocity after", `(${kit.short(farVelocity.get(0).value, 4)}, ${kit.short(farVelocity.get(1).value, 4)}) m/s`],
        ]));
        const toXY = (q) => [q.get(0).value, q.get(1).value];
        draw(offsets.map(toXY), toXY(r), toXY(rf), toXY(farVelocity), omega1.value);
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
      }
    };
    for (const control of [tilt, speed, rest]) control.input.addEventListener("input", update);
    update();
    kit.onResize(update);
  });
})();
