/*
 * Tier 7's impulse at a contact point, ported line for line from Python to JavaScript
 * for the book's applets, with the few pieces of Tiers 2, 3 and 6 it stands on: a
 * checked mass, kinetic energy, a box's moment of inertia, and a flat vector turned
 * by an angle.
 *
 * Sources: engine/tier7_collision/impulse.py (checked_restitution, push, square,
 * impulse, lever_arm, inverse_effective_mass), solver.py (closing_speed,
 * apply_impulse), rounding.py (up); engine/tier2_dynamics/closed_form.py
 * (checked_mass); engine/tier3_energy/energy.py (kinetic); engine/tier6_rotation/
 * shapes.py (Box.inertia) and body.py (reduced, perpendicular, turned).
 *
 * The reaction λ of A4.3, which inverse_effective_mass and apply_impulse take at a point, is as
 * the engine has it since commit 9071f2d (a work in progress), reviewed in dbda1e8. Our universe's
 * λ is 1, a pair's impulses; a point without a reaction, as the applets make it, takes 1.
 *
 * Each operation is the engine's, done in the same order on the same operands with
 * the ports of Tier 0 (docs/guide/quantity.js) and Tier 1 (port/tier1.js), so it
 * gives the same bits. tests/test_book.py holds it to that under Deno.
 *
 * Loads as a classic script after those two, or as a module; it sets
 * globalThis.PhysicsTier7.
 */
"use strict";

(function (root) {
  const Q = root.PhysicsQuantity;
  const V = root.PhysicsTier1;
  const { Quantity, Dimension, DIMENSIONLESS, METRE, KILOGRAM } = Q;
  const KILOGRAM_METRE_SQUARED = new Dimension(2, 0, 1);
  const ZERO_INVERSE_MASS = KILOGRAM.rdiv(0.0); // 0.0 / KILOGRAM
  const ZERO_INVERSE_INERTIA = KILOGRAM_METRE_SQUARED.rdiv(0.0);

  // --- Tier 2: a mass is a number of kilograms, surely positive (A2.2) ----------------------

  function checkedMass(mass) {
    Q.require(mass, KILOGRAM, "a mass");
    if (mass.lower <= 0.0) throw new Q.PyValueError(`a mass is surely positive, not ${mass.repr()}`);
    return mass;
  }

  // --- Tier 3: ½ m v · v (A3.3) --------------------------------------------------------------

  function kinetic(mass, velocity) {
    return checkedMass(mass).rmul(0.5).mul(velocity.dot(velocity));
  }

  // --- Tier 6: a box's moment of inertia, and a vector turned ---------------------------------

  /** About its centre: m (w² + h²) / 12 (A6.2). */
  function boxInertia(width, height, mass) {
    return checkedMass(mass).mul(width.mul(width).add(height.mul(height))).div(12.0);
  }

  /** Python's round(): to the nearest whole number, a half to the even one. */
  function pyRound(x) {
    const floor = Math.floor(x);
    const part = x - floor;
    if (part < 0.5) return floor;
    if (part > 0.5) return floor + 1;
    return floor % 2 === 0 ? floor : floor + 1;
  }

  /** The angle brought into (−π, π] by whole turns, 2π's range counted each turn. */
  function reduced(angle) {
    Q.require(angle, DIMENSIONLESS, "an angle");
    const turns = pyRound(angle.value / (2.0 * V.PI.value));
    return turns ? angle.sub(V.PI.mul(2.0 * turns)) : angle;
  }

  /** (x, y) → (−y, x): a quarter turn counterclockwise, with no rounding. */
  function perpendicular(vector) {
    if (vector.axes !== 2) {
      throw new Q.PyValueError(
        "a quarter turn is made in a plane, on a vector of two axes; this one has " +
          `${vector.axes} (A6.5)`,
      );
    }
    return new V.Vector(vector.get(1).neg(), vector.get(0));
  }

  /** R(θ) r = r cos θ + r⊥ sin θ. */
  function turned(local, theta) {
    const angle = reduced(theta);
    return local.mul(V.cos(angle)).add(perpendicular(local).mul(V.sin(angle)));
  }

  // --- Tier 7 ----------------------------------------------------------------------------

  /** A float at or above the exact value a float result of one rounding stands for. */
  const up = (value) => (value ? Q.nextafter(value, Infinity) : 0.0);

  /** e, a plain number surely within 0 and 1 (A7.6). */
  function checkedRestitution(e) {
    Q.require(e, DIMENSIONLESS, "a coefficient of restitution");
    if (e.lower < 0.0 || e.upper > 1.0) {
      // A7.6
      throw new Q.PyValueError(`a coefficient of restitution lies within 0 to 1, not ${e.repr()} (A7.6)`);
    }
    return e;
  }

  /** max(−u, 0): how fast a point closes; for a range across zero, zero to its most (A7.6). */
  function push(u) {
    if (u.upper <= 0.0) return u.neg();
    if (u.lower >= 0.0) return new Quantity(0.0, u.dimension);
    const top = -u.lower;
    return new Quantity(0.5 * top, u.dimension, up(0.5 * top));
  }

  /** q², its range never below zero. */
  function square(q) {
    if (q.radius === 0.0) return q.mul(q);
    const low = q.lower;
    const high = q.upper;
    const near = low <= 0.0 && 0.0 <= high ? 0.0 : Math.min(Math.abs(low), Math.abs(high));
    const far = Math.max(Math.abs(low), Math.abs(high));
    const middle = 0.5 * near * near + 0.5 * far * far;
    return new Quantity(middle, q.dimension.mul(q.dimension), up(up(far * far) - middle));
  }

  /** j = (1 + e) max(−u, 0) / K (A7.5, A7.6). */
  function impulse(closing, k, e) {
    checkedRestitution(e);
    return e.radd(1.0).mul(push(closing)).div(k);
  }

  /** r × n, the turning effect of a push along n at the offset r; a disc's is zero (A7.5). */
  function leverArm(isDisc, offset, normal) {
    if (isDisc) return new Quantity(0.0, METRE);
    return offset.cross(normal);
  }

  /**
   * K = 1/m_a + 1/m_b + (r_a × n)² / I_a + (r_b × n)² / I_b (A7.5). Where the reaction λ is bent
   * (A4.3), a's share is λ times as large: K = 1/m_b + (r_b × n)² / I_b + λ (1/m_a + (r_a × n)² / I_a).
   * reaction: λ, a plain number, 1 in our universe (impulse.py, the default since 9071f2d).
   */
  function inverseEffectiveMass(a, b, rnA, rnB, reaction = 1.0) {
    if (reaction !== 1.0) {
      const second = b.inverseMass.add(b.inverseInertia.mul(square(rnB)));
      return second.add(a.inverseMass.add(a.inverseInertia.mul(square(rnA))).rmul(reaction));
    }
    return a.inverseMass
      .add(b.inverseMass)
      .add(a.inverseInertia.mul(square(rnA)))
      .add(b.inverseInertia.mul(square(rnB)));
  }

  /** A moving body's inverses, 1/m and 1/I; a static body's, zero (A7.8). */
  const moving = (mass, inertia) => ({ inverseMass: mass.rdiv(1.0), inverseInertia: inertia.rdiv(1.0) });
  const STATIC = Object.freeze({ inverseMass: ZERO_INVERSE_MASS, inverseInertia: ZERO_INVERSE_INERTIA });

  /**
   * u = n · v_b + (r_b × n) ω_b − n · v_a − (r_a × n) ω_a; a static body adds nothing.
   * state: { key: [v, ω, 1/m, 1/I] } for the moving bodies; point: { a, b, normal, rnA, rnB }.
   */
  function closingSpeed(state, point) {
    let total = null;
    for (const [k, sign, rn] of [[point.b, 1.0, point.rnB], [point.a, -1.0, point.rnA]]) {
      if (!(k in state)) continue;
      const [v, omega] = state[k];
      const part = point.normal.dot(v).add(rn.mul(omega)).rmul(sign);
      total = total === null ? part : total.add(part);
    }
    return total;
  }

  /**
   * An impulse `change` along n at the point, + on b and −λ on a, to velocity and spin (A7.5, A4.3).
   * λ is point.reaction, as solver.py's apply_impulse reads it; a point without one takes 1.
   */
  function applyImpulse(state, point, change) {
    const reaction = point.reaction === undefined ? 1.0 : point.reaction;
    for (const [k, sign, rn] of [[point.b, 1.0, point.rnB], [point.a, -reaction, point.rnA]]) {
      if (!(k in state)) continue;
      const [v, omega, im, ii] = state[k];
      state[k][0] = v.add(point.normal.rmul(change.rmul(sign).mul(im)));
      state[k][1] = omega.add(rn.rmul(sign).mul(change).mul(ii));
    }
  }

  root.PhysicsTier7 = Object.freeze({
    KILOGRAM_METRE_SQUARED,
    ZERO_INVERSE_MASS,
    ZERO_INVERSE_INERTIA,
    checkedMass,
    kinetic,
    boxInertia,
    reduced,
    perpendicular,
    turned,
    up,
    checkedRestitution,
    push,
    square,
    impulse,
    leverArm,
    inverseEffectiveMass,
    moving,
    STATIC,
    closingSpeed,
    applyImpulse,
  });
})(globalThis);
