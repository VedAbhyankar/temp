/*
 * Tier 11c's field of a charge from its past, ported line for line from Python to
 * JavaScript for the book's applets: the retarded time with its proven bracket, Liénard and
 * Wiechert's field, Heaviside's field of a charge in uniform motion and Coulomb's from a
 * place, and the paths a charge can take (at rest, uniform, stopping, starting).
 *
 * Source: physics/electromagnetism/fields_that_move/retarded.py (Path and its kinds, _g,
 * retarded_time, lienard_wiechert, heaviside_field, coulomb_field), with math.fsum for a
 * path's fastest speed, and Tier 0's square root on a quantity, which numbers.sqrt and
 * calculus.sqrt call.
 *
 * Two arithmetics. The engine runs a path with floats while it bisects for the retarded time,
 * and with its quantities while it proves the bracket and computes the field; a path's
 * numbers stay floats where Python's do (a velocity before a stop is a tuple of floats). The
 * helpers add, sub, mul and div dispatch as Python's operators do: two floats as floats, a
 * float and a quantity through the quantity's own method or its reflected one (radd, rsub,
 * rmul, rdiv). Every number is in SI units, as dimensionless quantities, as in the engine.
 *
 * Each operation is the engine's, done in the same order on the same operands, so it gives
 * the same bits. tests/test_book.py holds it to that under Deno.
 *
 * Loads as a classic script after quantity.js, or as a module; it sets
 * globalThis.PhysicsTier11c.
 */
"use strict";

(function (root) {
  const Q = root.PhysicsQuantity;
  const { Quantity } = Q;
  const LIGHT = 299792458.0; // units.C, m/s
  // units.COULOMB_CONSTANT, CODATA 2022 (the engine's record since re-opening 20, 81e5fee4): value, radius
  const K_RANGE = [8987551786.181526, 4.29124641418457];

  const isNumber = (x) => typeof x === "number";
  const add = (a, b) => (isNumber(a) ? (isNumber(b) ? a + b : b.radd(a)) : a.add(b));
  const sub = (a, b) => (isNumber(a) ? (isNumber(b) ? a - b : b.rsub(a)) : a.sub(b));
  const mul = (a, b) => (isNumber(a) ? (isNumber(b) ? a * b : b.rmul(a)) : a.mul(b));
  const div = (a, b) => (isNumber(a) ? (isNumber(b) ? a / b : b.rdiv(a)) : a.div(b));
  const value = (x) => (isNumber(x) ? x : x.value);
  /** numbers.sqrt: math.sqrt on a float, Tier 0's on a quantity. */
  const root2 = (x) => (isNumber(x) ? Math.sqrt(x) : Q.sqrt(x));

  const subV = (a, b) => a.map((x, i) => sub(x, b[i]));
  const addV = (a, b) => a.map((x, i) => add(x, b[i]));
  const scale = (s, a) => a.map((x) => mul(s, x));
  function dot(a, b) {
    let total = mul(a[0], b[0]);
    for (let i = 1; i < a.length; i += 1) total = add(total, mul(a[i], b[i]));
    return total;
  }
  const cross = (a, b) => [
    sub(mul(a[1], b[2]), mul(a[2], b[1])),
    sub(mul(a[2], b[0]), mul(a[0], b[2])),
    sub(mul(a[0], b[1]), mul(a[1], b[0])),
  ];
  const three = (a) => a.concat([0.0, 0.0, 0.0]).slice(0, 3);

  /** math.fsum: the correctly rounded sum of floats (CPython's algorithm). */
  function fsum(values) {
    const partials = [];
    for (let x of values) {
      let i = 0;
      for (let y of partials) {
        if (Math.abs(x) < Math.abs(y)) [x, y] = [y, x];
        const hi = x + y;
        const lo = y - (hi - x);
        if (lo) partials[i++] = lo;
        x = hi;
      }
      partials.length = i;
      partials.push(x);
    }
    let n = partials.length;
    let hi = 0.0;
    if (n > 0) {
      n -= 1;
      hi = partials[n];
      let lo = 0.0;
      while (n > 0) {
        const x = hi;
        n -= 1;
        const y = partials[n];
        hi = x + y;
        const yr = hi - x;
        lo = y - yr;
        if (lo !== 0.0) break;
      }
      if (n > 0 && ((lo < 0.0 && partials[n - 1] < 0.0) || (lo > 0.0 && partials[n - 1] > 0.0))) {
        const y = lo * 2.0;
        const x = hi + y;
        const yr = x - hi;
        if (y === yr) hi = x;
      }
    }
    return hi;
  }
  const fastestOf = (v, grow) => Math.sqrt(fsum(v.map((x) => x * x))) * (1.0 + grow);

  /** A path's check: the retarded time is unique below c (A11.43). */
  function check(path, speed = LIGHT) {
    if (!(path.fastest < speed)) {
      throw new Q.PyValueError(
        `a charge as fast as ${Q.pyRepr(path.fastest)} m/s is not slower than light (${Q.pyRepr(speed)} m/s): ` +
          "its retarded time need not be unique (A11.43)",
      );
    }
  }

  /** A charge at rest at `place`. */
  function Rest(place) {
    const at = three(place);
    const still = [0.0, 0.0, 0.0];
    return { fastest: 0.0, position: () => at, velocity: () => still, acceleration: () => still };
  }

  /** A charge at `place` at time `t0`, moving at the constant `velocity` for all time. */
  function Uniform(place, velocity, t0 = 0.0) {
    const at = three(place);
    const v = three(velocity);
    const still = [0.0, 0.0, 0.0];
    return {
      fastest: fastestOf(v, 2 ** -50),
      position: (t) => addV(at, scale(sub(t, t0), v)),
      velocity: () => v,
      acceleration: () => still,
    };
  }

  /** A charge moving at `velocity` that slows uniformly to rest between t = 0 and `duration`. */
  function Stopping(place, velocity, duration) {
    const at = three(place);
    const v = three(velocity);
    const still = [0.0, 0.0, 0.0];
    const part = (t) => (value(t) <= 0.0 ? "before" : value(t) < duration ? "slowing" : "after");
    return {
      fastest: fastestOf(v, 2 ** -50),
      position(t) {
        const p = part(t);
        if (p === "before") return addV(at, scale(t, v));
        if (p === "slowing") return addV(at, scale(sub(t, div(mul(t, t), 2.0 * duration)), v));
        return addV(at, scale(0.5 * duration, v));
      },
      velocity(t) {
        const p = part(t);
        if (p === "before") return v;
        if (p === "slowing") return scale(sub(1.0, div(t, duration)), v);
        return still;
      },
      acceleration(t) {
        return part(t) === "slowing" ? scale(-1.0 / duration, v) : still;
      },
    };
  }

  /** A charge at rest until t = 0 that speeds up uniformly to `velocity` by `duration`. */
  function Starting(place, velocity, duration) {
    const at = three(place);
    const v = three(velocity);
    const still = [0.0, 0.0, 0.0];
    const part = (t) => (value(t) <= 0.0 ? "before" : value(t) < duration ? "speeding" : "after");
    return {
      fastest: fastestOf(v, 2 ** -50),
      position(t) {
        const p = part(t);
        if (p === "before") return at;
        if (p === "speeding") return addV(at, scale(div(mul(t, t), 2.0 * duration), v));
        return addV(at, scale(sub(t, 0.5 * duration), v));
      },
      velocity(t) {
        const p = part(t);
        if (p === "before") return still;
        return p === "speeding" ? scale(div(t, duration), v) : v;
      },
      acceleration(t) {
        return part(t) === "speeding" ? scale(1.0 / duration, v) : still;
      },
    };
  }

  /** g(t_r) = c (t − t_r) − |x − r(t_r)|: news leaves at c, no sooner (A11.34). */
  function g(path, x, t, tr, c) {
    const d = subV(x, path.position(tr));
    return sub(mul(c, sub(t, tr)), root2(dot(d, d)));
  }

  /** The retarded time at x and t as a proven range: bisection, then a proven bracket (A11.43). */
  function retardedTime(path, x0, t, c = LIGHT) {
    check(path, c);
    const x = three(x0);
    const d0 = subV(x, path.position(t));
    let high = t;
    let low = t - Math.sqrt(dot(d0, d0)) / (c - path.fastest) - 1e-30;
    for (let i = 0; i < 200; i += 1) {
      const middle = 0.5 * (low + high);
      if (middle === low || middle === high) break;
      if (g(path, x, t, middle, c) > 0.0) low = middle;
      else high = middle;
    }
    let width = 4.0 * Q.ulp(Math.abs(t) + Math.abs(low) + 1e-300);
    for (let i = 0; i < 60; i += 1) {
      const a = low - width;
      const b = high + width;
      if (
        g(path, x, new Quantity(t), new Quantity(a), c).lower >= 0.0 &&
        g(path, x, new Quantity(t), new Quantity(b), c).upper <= 0.0
      ) {
        const middle = 0.5 * a + 0.5 * b;
        return new Quantity(middle, Q.DIMENSIONLESS, Q.nextafter(Math.max(b - middle, middle - a), Infinity));
      }
      width *= 4.0;
    }
    throw new Q.PyArithmeticError(`the retarded time at ${x}, ${t} could not be bracketed (A11.43)`);
  }

  const coulombK = () => new Quantity(K_RANGE[0], Q.DIMENSIONLESS, K_RANGE[1]);

  /** (E, B) of a point charge q on `path` at x and t, from its retarded place (A11.43). */
  function lienardWiechert(q, path, x0, t, c = LIGHT, k = null) {
    if (k === null) k = coulombK();
    const tr = retardedTime(path, x0, t, c);
    const x = three(x0).map((v) => new Quantity(v));
    const r = path.position(tr);
    const v = path.velocity(tr);
    const a = path.acceleration(tr);
    const d = subV(x, r);
    const R = root2(dot(d, d));
    const n = scale(div(1.0, R), d);
    const beta = scale(1.0 / c, v);
    const accel = scale(1.0 / c, a);
    const kappa = sub(1.0, dot(n, beta));
    const nBeta = subV(n, beta);
    const k3 = mul(mul(kappa, kappa), kappa);
    const near = scale(div(sub(1.0, dot(beta, beta)), mul(mul(k3, R), R)), nBeta);
    const far = scale(div(1.0, mul(mul(k3, R), c)), cross(n, cross(nBeta, accel)));
    const E = scale(mul(k, q), addV(near, far));
    const B = scale(1.0 / c, cross(n, E));
    return [E, B, tr];
  }

  /** E of a charge q in uniform motion from its present place (A11.43, A11.48). */
  function heavisideField(q, present, velocity, x0, c = LIGHT, k = null) {
    if (k === null) k = coulombK();
    const d = three(x0).map((a, i) => new Quantity(a).sub(new Quantity(three(present)[i])));
    const beta = three(velocity).map((u) => new Quantity(u / c));
    const b2 = dot(beta, beta);
    const R2 = dot(d, d);
    const across = cross(d, beta);
    const sin2b2 = div(dot(across, across), R2);
    const squash = sub(1.0, sin2b2);
    const factor = div(mul(mul(k, q), sub(1.0, b2)), mul(mul(mul(R2, root2(R2)), squash), root2(squash)));
    return scale(factor, d);
  }

  /** E of a charge q at `place`, as if its news arrived at once (A11.48). */
  function coulombField(q, place, x0, k = null) {
    return heavisideField(q, place, [0.0, 0.0, 0.0], x0, LIGHT, k);
  }

  root.PhysicsTier11c = Object.freeze({
    LIGHT,
    fsum,
    Rest,
    Uniform,
    Stopping,
    Starting,
    retardedTime,
    lienardWiechert,
    heavisideField,
    coulombField,
  });
})(globalThis);
