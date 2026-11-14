/*
 * Tier 11a's Boris step and its proven errors, ported line for line from Python to
 * JavaScript for the book's applets: the arctangent with a proven range, Boris's lag and
 * radius in closed form, and the step itself in a plane.
 *
 * Sources: engine/tier11a_charge/functions.py (_bound, _atan_series, _atan_unit, atan),
 * lorentz.py (magnetic_part in a plane, boris_velocity, boris_step for fields the same
 * everywhere, boris_phase_error, boris_radius_factor); engine/tier5_gravitation/calculus.py
 * (sqrt, Tier 0's on a quantity); engine/tier6_rotation/body.py (perpendicular, from the
 * port of Tier 7).
 *
 * The ampere. Tier 0's port (docs/guide/quantity.js) counts the metre, the second and the
 * kilogram; a charge's ampere second it cannot write. In the step the charge enters only
 * as q/m, and only in the products (q/m)(dt/2) E, an acceleration times a time, and
 * (q/m)(dt/2) B, a number: the ampere cancels in each. So `borisVelocity` takes the factor
 * k = (q/m)(dt/2) and the turn t = k B already formed, as the engine forms them, and
 * carries k as a time and E as an acceleration. A product's bits depend on the values and
 * the radii alone, never on the dimensions, so every value and radius is the engine's.
 *
 * Each operation is the engine's, done in the same order on the same operands, so it gives
 * the same bits. tests/test_book.py holds it to that under Deno.
 *
 * Loads as a classic script after quantity.js and tier1.js, or as a module; it sets
 * globalThis.PhysicsTier11a, and needs tier7.js loaded before its first step.
 */
"use strict";

(function (root) {
  const Q = root.PhysicsQuantity;
  const V = root.PhysicsTier1;
  // Tier 7's port is looked up when a step is taken: the book loads the ports in the order of
  // their names, tier11a.js before tier7.js.
  const tier7 = () => root.PhysicsTier7;
  const { Quantity, DIMENSIONLESS } = Q;
  const ONE = new Quantity(1.0);
  const SMALL = 1e-18; // a series stops once its next term is below this share of its sum
  const TAN_PI_8 = 0.41421356237309503; // tan(π/8) rounded up

  /** A quantity's largest size, as an exact quantity: |value| + radius, rounded up. */
  function bound(quantity) {
    return new Quantity(quantity.abs().upper);
  }

  /** atan y = y − y³/3 + y⁵/5 − …, for |y| ≤ tan(π/8) (A11.10). */
  function atanSeries(y) {
    const square = y.mul(y);
    let power = y;
    let total = y;
    let n = 1;
    let sign = 1.0;
    let term;
    for (;;) {
      power = power.mul(square);
      n += 2;
      sign = -sign;
      // A11.10: the term is y^n divided by n, the division counting 1/n's rounding (A0.8), then negated
      term = power.div(n);
      if (sign < 0) term = term.neg();
      if (bound(term).value < SMALL * Math.max(Math.abs(total.value), 1e-300)) break;
      total = total.add(term);
    }
    return total.widenedBy(bound(term)); // A11.10: an alternating series' tail
  }

  /** atan y for 0 ≤ y ≤ 1. */
  function atanUnit(y) {
    if (y.value <= TAN_PI_8) return atanSeries(y);
    return V.PI.div(4.0).add(atanSeries(y.sub(1.0).div(y.add(1.0))));
  }

  /** The angle in (−π/2, π/2) whose tangent is x, in radians (A11.10). */
  function atan(x) {
    Q.require(x, DIMENSIONLESS, "a tangent");
    const size = new Quantity(Math.abs(x.value));
    let found = size.value <= 1.0 ? atanUnit(size) : V.PI.div(2.0).sub(atanUnit(ONE.div(size)));
    found = x.value >= 0.0 ? found : found.neg();
    return x.radius ? found.widenedBy(new Quantity(x.radius)) : found; // |d atan| ≤ |d|
  }

  /** Boris's turn a step less the exact one, 2 atan(Ω dt / 2) − Ω dt, in radians (A11.12). */
  function borisPhaseError(omegaDt) {
    return atan(omegaDt.mul(0.5)).mul(2.0).sub(omegaDt);
  }

  /** Boris's circle over the exact one, √(1 + (Ω dt / 2)²) (A11.12). */
  function borisRadiusFactor(omegaDt) {
    const half = omegaDt.mul(0.5);
    return Q.sqrt(half.mul(half).radd(1.0));
  }

  /** v × B in a plane: −B_z (z × v), B_z a number across the plane (A11.6, A11.7). */
  function magneticPart(v, field) {
    return tier7().perpendicular(v).rmul(field.neg());
  }

  /**
   * The velocity a step later: a half kick by E, Boris's turn, a half kick (A11.12).
   * k = (q/m)(dt/2), carried as a time; electric, carried as an acceleration; t = k B.
   */
  function borisVelocity(v, k, electric, t) {
    const kick = electric.rmul(k);
    const before = v.add(kick);
    const s = t.mul(t).radd(1.0).rdiv(2.0).mul(t);
    const middle = before.add(magneticPart(before, t));
    const after = before.add(magneticPart(middle, s));
    return after.add(kick);
  }

  /** x_(n+1) = x_n + v_(n+½) dt, then the velocity half a step on, in fields the same everywhere. */
  function borisStep(x, vHalf, k, electric, t, dt) {
    const moved = x.add(vHalf.rmul(dt));
    return [moved, borisVelocity(vHalf, k, electric, t)];
  }

  root.PhysicsTier11a = Object.freeze({
    atan,
    borisPhaseError,
    borisRadiusFactor,
    magneticPart,
    borisVelocity,
    borisStep,
  });
})(globalThis);
