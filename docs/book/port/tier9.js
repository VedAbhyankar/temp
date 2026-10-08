/*
 * Tier 9's arithmetic-geometric mean and the exact periods it gives, ported line for line
 * from Python to JavaScript for the book's applets: Gauss's mean with its bracket as a
 * range, the complete elliptic integral of the first kind, and a pendulum's period over its
 * small-swing period at any amplitude.
 *
 * Sources: engine/tier9_oscillation/elliptic.py (arithmetic_geometric_mean,
 * complete_elliptic_k, period_ratio); engine/tier9_oscillation/closed_form.py
 * (pendulum_period_ratio); engine/tier1_vectors/angles.py (reduced, from the port of
 * Tier 1's cos and PI).
 *
 * Each operation is the engine's, done in the same order on the same operands, so it gives
 * the same bits. tests/test_book.py holds it to that under Deno.
 *
 * Loads as a classic script after quantity.js and tier1.js, or as a module; it sets
 * globalThis.PhysicsTier9.
 */
"use strict";

(function (root) {
  const Q = root.PhysicsQuantity;
  const V = root.PhysicsTier1;
  const { Quantity, DIMENSIONLESS } = Q;
  const STEPS = 12; // the bracket is below rounding within six steps for k up to sin 89.9°

  /** Python's round(): the nearest whole number, a tie to the even one. */
  function pyRound(x) {
    const floor = Math.floor(x);
    const gap = x - floor;
    if (gap > 0.5) return floor + 1;
    if (gap < 0.5) return floor;
    return floor % 2 === 0 ? floor : floor + 1;
  }

  /** The angle brought into (−π, π] by whole turns, 2π's range counted k times (A1.9). */
  function reduced(angle) {
    Q.require(angle, DIMENSIONLESS, "an angle");
    const turns = pyRound(angle.value / (2.0 * V.PI.value));
    return turns ? angle.sub(V.PI.mul(2.0 * turns)) : angle;
  }

  /** M(a, b) of two surely positive quantities of one dimension, its range the bracket
   *  [b_n, a_n] at the last step (A9.23). */
  function arithmeticGeometricMean(a, b) {
    if (a.lower <= 0.0 || b.lower <= 0.0) {
      // A9.23: the mean of two positive numbers
      throw new Q.PyValueError(`the arithmetic-geometric mean takes two positive numbers: ${a}, ${b}`);
    }
    let [high, low] = a.value >= b.value ? [a, b] : [b, a];
    for (let i = 0; i < STEPS; i += 1) {
      const top = Math.max(high.upper, low.upper);
      const bottom = Math.min(high.lower, low.lower);
      if (top - bottom <= 4e-16 * top) break;
      [high, low] = [high.add(low).mul(0.5), Q.sqrt(high.mul(low))];
    }
    const top = Math.max(high.upper, low.upper);
    const bottom = Math.min(high.lower, low.lower);
    const middle = 0.5 * top + 0.5 * bottom;
    const radius = Math.max(top - middle, middle - bottom) * (1.0 + 2.0 ** -50);
    return new Quantity(middle, a.dimension, radius);
  }

  /** K(k) = π / (2 M(1, √(1 − k²))), for a modulus 0 ≤ k < 1 (A9.23). */
  function completeEllipticK(k) {
    Q.require(k, DIMENSIONLESS, "an elliptic modulus");
    const mean = arithmeticGeometricMean(new Quantity(1.0), Q.sqrt(k.mul(k).rsub(1.0)));
    return V.PI.div(mean.rmul(2.0));
  }

  /** T / T₀ for a pendulum swinging to θ₀: 1 / M(1, cos(θ₀ / 2)) (A9.23). */
  function pendulumPeriodRatio(amplitude) {
    Q.require(amplitude, DIMENSIONLESS, "an amplitude in radians");
    const cosine = V.cos(reduced(amplitude.mul(0.5)));
    return arithmeticGeometricMean(new Quantity(1.0), cosine).rdiv(1.0);
  }

  root.PhysicsTier9 = Object.freeze({
    reduced,
    arithmeticGeometricMean,
    completeEllipticK,
    pendulumPeriodRatio,
  });
})(globalThis);
