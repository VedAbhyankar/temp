/*
 * Tier 1's arithmetic, ported line for line from Python to JavaScript for the book's
 * applets: a Vector of quantities, forward Euler on every axis, the calculator in
 * vectors, relative velocity, and sines and cosines summed from their series with
 * proven ranges.
 *
 * Sources: engine/tier1_vectors/vector.py (Vector, agrees; dot and cross, the
 * re-openings of Tiers 3 and 6), particle.py (Particle.step), closed_form.py
 * (position_at, velocity_at, times_at, relative_velocity, relative_position) and
 * angles.py (PI, degrees, sin, cos, polar, spherical).
 *
 * Each operation is the engine's, done in the same order on the same operands with
 * the port of Tier 0's arithmetic (docs/guide/quantity.js), so it gives the same bits.
 * tests/test_book.py holds it to that under Deno (tests/book_port_harness.js).
 *
 * Loads as a classic script after quantity.js, or as a module; either way it sets
 * globalThis.PhysicsTier1.
 */
"use strict";

(function (root) {
  const Q = root.PhysicsQuantity;
  const { Quantity, DIMENSIONLESS, METRE, SECOND, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED } = Q;

  /** Vectors with different numbers of axes were combined (A1.2). */
  class AxisCountError extends Q.PyValueError {}
  AxisCountError.pyName = "AxisCountError";

  // Python's max and min return their first argument unless the second is strictly larger or smaller.
  const pyMax = (a, b) => (b > a ? b : a);
  const pyMin = (a, b) => (b < a ? b : a);

  /** The square of a ranged component, its range the squares of its ends (A1.3; the engine's _square). */
  function squareOf(c) {
    const d = c.dimension;
    const first = new Quantity(c.lower, d);
    const last = new Quantity(c.upper, d);
    let low;
    let high;
    if (c.lower >= 0.0) {
      low = first.mul(first).lower;
      high = last.mul(last).upper;
    } else if (c.upper <= 0.0) {
      low = last.mul(last).lower;
      high = first.mul(first).upper;
    } else {
      low = 0.0;
      high = pyMax(first.mul(first).upper, last.mul(last).upper);
    }
    low = pyMax(low, 0.0); // a square is never negative: the product's rounding may reach below
    const value = pyMin(pyMax(c.value * c.value, low), high);
    return Quantity.fromEnds(value, low, high, d.mul(d));
  }

  /** The quantity with its range cut at zero, for a size that is never negative (A1.3). */
  function nonnegative(q) {
    if (q.lower >= 0.0) return q;
    if (q.upper < 0.0) throw new Q.PyValueError(`${q.repr()} is surely below zero, and a size is not (A1.3)`);
    return Quantity.fromEnds(pyMax(q.value, 0.0), 0.0, q.upper, q.dimension);
  }

  const isNumber = (x) => typeof x === "number";
  const describe = (value) =>
    value instanceof Vector ? value.repr() : value instanceof Quantity ? value.repr() : String(value);

  // --- vector.py ---------------------------------------------------------------------------

  /** One quantity per axis, every one of one dimension (A1.4); it never changes (A1.11). */
  class Vector {
    constructor(...components) {
      if (!components.length) throw new Q.PyValueError("a vector has at least one axis");
      for (const component of components) {
        if (!(component instanceof Quantity)) {
          throw new Q.PyTypeError(`a vector's components are quantities, not ${describe(component)}`);
        }
      }
      const dimension = components[0].dimension;
      for (const component of components.slice(1)) {
        if (!component.dimension.equals(dimension)) {
          // A1.4
          throw new Q.DimensionError(
            `a vector's components share one dimension: (${components.map(describe).join(", ")})`,
          );
        }
      }
      this.components = Object.freeze(components.slice());
      Object.freeze(this); // A1.11
    }

    /** How many axes the vector has (A1.2). */
    get axes() {
      return this.components.length;
    }

    get dimension() {
      return this.components[0].dimension;
    }

    get(axis) {
      return this.components[axis];
    }

    /** Refuse a vector with another number of axes (A1.2) or another dimension (A1.4). */
    match(other, verb) {
      if (!(other instanceof Vector)) throw new Q.PyTypeError(`cannot ${verb} a vector and ${describe(other)}`);
      if (other.axes !== this.axes) {
        throw new AxisCountError(`cannot ${verb} a ${this.axes}-axis vector and a ${other.axes}-axis one`);
      }
      if (!other.dimension.equals(this.dimension)) {
        throw new Q.DimensionError(
          `cannot ${verb} ${this} and ${other}: ${this.dimension} is not ${other.dimension}`,
        );
      }
    }

    /** The sum, axis by axis (A1.1). */
    add(other) {
      this.match(other, "add");
      return new Vector(...this.components.map((a, i) => a.add(other.components[i])));
    }

    sub(other) {
      this.match(other, "subtract");
      return new Vector(...this.components.map((a, i) => a.sub(other.components[i])));
    }

    neg() {
      return new Vector(...this.components.map((a) => a.neg()));
    }

    /** The vector scaled by a number or a quantity, axis by axis (A1.1, A1.6). */
    mul(scale) {
      if (scale instanceof Vector) throw new Q.PyTypeError("two vectors multiply by dot() or cross() (A1.6)");
      return new Vector(...this.components.map((a) => a.mul(scale)));
    }

    /** scale * vector: Vector.__rmul__, the same as mul. */
    rmul(scale) {
      return this.mul(scale);
    }

    /** a · b = Σ a_i b_i (A1.6, A3.1). */
    dot(other) {
      if (!(other instanceof Vector)) throw new Q.PyTypeError(`a dot product needs two vectors, not ${describe(other)}`);
      if (other.axes !== this.axes) {
        throw new AxisCountError(`cannot dot a ${this.axes}-axis vector and a ${other.axes}-axis one`);
      }
      let total = this.components[0].mul(other.components[0]);
      for (let i = 1; i < this.axes; i += 1) total = total.add(this.components[i].mul(other.components[i]));
      return total;
    }

    /** a × b = a_x b_y − a_y b_x, for two flat vectors (A1.6, A6.2). */
    cross(other) {
      if (!(other instanceof Vector)) throw new Q.PyTypeError(`a cross product needs two vectors, not ${describe(other)}`);
      if (other.axes !== this.axes) {
        throw new AxisCountError(`cannot cross a ${this.axes}-axis vector and a ${other.axes}-axis one`);
      }
      if (this.axes === 3) {
        // in space, the vector at right angles to both (re-opened at Tier 11a, A1.6)
        const [ax, ay, az] = [0, 1, 2].map((i) => this.get(i));
        const [bx, by, bz] = [0, 1, 2].map((i) => other.get(i));
        return new Vector(ay.mul(bz).sub(az.mul(by)), az.mul(bx).sub(ax.mul(bz)), ax.mul(by).sub(ay.mul(bx)));
      }
      if (this.axes !== 2) {
        throw new Q.PyValueError(`a cross product is taken in two axes or three, not ${this.axes}`);
      }
      return this.get(0).mul(other.get(1)).sub(this.get(1).mul(other.get(0)));
    }

    /**
     * |v| = √(Σ v_i²) (A1.3): each component squared by squareOf, the sum cut at zero, and the root's
     * range the intersection of the root of the whole with the roots of the two ends (the engine's
     * Vector.magnitude, audit D1, which this port now follows bit for bit).
     */
    magnitude() {
      let total = squareOf(this.components[0]);
      for (const component of this.components.slice(1)) total = total.add(squareOf(component));
      total = nonnegative(total);
      const d = total.dimension;
      const whole = Q.sqrt(total);
      const lowEnd = pyMax(Q.sqrt(new Quantity(total.lower, d)).lower, whole.lower);
      const highEnd = pyMin(Q.sqrt(new Quantity(total.upper, d)).upper, whole.upper);
      const value = pyMin(pyMax(whole.value, lowEnd), highEnd);
      return Quantity.fromEnds(value, lowEnd, highEnd, d.root());
    }

    /** The same vector, each component's range grown by that component of `bounds`. */
    widenedBy(bounds) {
      this.match(bounds, "widen");
      return new Vector(...this.components.map((a, i) => a.widenedBy(bounds.components[i])));
    }

    static zero(axes, dimension) {
      return new Vector(...Array.from({ length: axes }, () => new Quantity(0.0, dimension)));
    }

    nominal() {
      return new Vector(...this.components.map((c) => new Quantity(c.value, c.dimension)));
    }

    radii() {
      return new Vector(...this.components.map((c) => new Quantity(c.radius, c.dimension)));
    }

    /** Each component's size |c_i|, its range kept (A1.7). */
    axisSizes() {
      return new Vector(...this.components.map((c) => c.abs()));
    }

    equals() {
      throw new Q.PyTypeError("vectors are never compared with ==: use agrees(), axis by axis"); // A1.11
    }

    repr() {
      return `Vector(${this.components.map((c) => c.repr()).join(", ")})`;
    }

    toString() {
      const parts = this.components.map((c) => Q.pyFormatG(c.value)).join(", ");
      const widest = Math.max(...this.components.map((c) => c.radius));
      const spread = widest ? ` ± ${Q.pyFormatG(widest, 2)}` : "";
      return `(${parts})${spread} ${this.dimension}`;
    }
  }

  const Vector2 = (x, y) => new Vector(x, y);
  const Vector3 = (x, y, z) => new Vector(x, y, z);

  /** Whether two quantities' ranges overlap, or two vectors' do on every axis (A1.11). */
  function agrees(a, b) {
    if (a instanceof Vector || b instanceof Vector) {
      if (a instanceof Vector) a.match(b, "compare");
      else b.match(a, "compare");
      return a.components.every((p, i) => Q.agrees(p, b.components[i]));
    }
    return Q.agrees(a, b);
  }

  // --- particle.py -------------------------------------------------------------------------

  function checkedVector(value, dimension, role) {
    if (!(value instanceof Vector)) {
      throw new Q.PyTypeError(`${role} must be a vector in ${dimension}, not ${describe(value)}`);
    }
    if (!value.dimension.equals(dimension)) {
      throw new Q.DimensionError(`${role} must be in ${dimension}, not ${value.dimension}: ${value}`);
    }
    return value;
  }

  /** A point moving in a space of two or three axes, by kinematics alone. */
  class Particle {
    constructor(x, v, a) {
      this.x = checkedVector(x, METRE, "a position x");
      this.v = checkedVector(v, METRE_PER_SECOND, "a velocity v");
      this.a = checkedVector(a, METRE_PER_SECOND_SQUARED, "an acceleration a");
      if (!(x.axes === v.axes && v.axes === a.axes)) {
        // A1.2
        throw new AxisCountError(`x, v and a must have one number of axes: ${x}, ${v}, ${a}`);
      }
    }

    get axes() {
      return this.x.axes;
    }

    /** Forward Euler, each axis as Tier 0's Particle1D would (A1.5, A1.7). */
    step(dt) {
      Q.require(dt, SECOND, "a time step dt");
      if (dt.lower <= 0.0) {
        throw new Q.PyValueError(`time only steps forward: dt must be surely positive, not ${dt.repr()}`);
      }
      const truncation = this.a.axisSizes().rmul(0.5).mul(dt).mul(dt); // ½ |a_i| dt² (A1.7)
      this.x = this.x.add(this.v.mul(dt)).widenedBy(truncation);
      this.v = this.v.add(this.a.mul(dt));
    }
  }

  // --- closed_form.py ----------------------------------------------------------------------

  function checkStart(x0, v0, a) {
    checkedVector(x0, METRE, "a starting position x0");
    checkedVector(v0, METRE_PER_SECOND, "a starting velocity v0");
    checkedVector(a, METRE_PER_SECOND_SQUARED, "an acceleration a");
    if (!(x0.axes === v0.axes && v0.axes === a.axes)) {
      throw new Q.PyValueError("x0, v0 and a must have one number of axes");
    }
  }

  /** x(t) = x0 + v0 t + ½ a t², a vector. */
  function positionAt(x0, v0, a, t) {
    checkStart(x0, v0, a);
    Q.require(t, SECOND, "a time t");
    return x0.add(v0.mul(t)).add(a.rmul(0.5).mul(t).mul(t));
  }

  /** v(t) = v0 + a t. */
  function velocityAt(v0, a, t) {
    checkedVector(v0, METRE_PER_SECOND, "a starting velocity v0");
    checkedVector(a, METRE_PER_SECOND_SQUARED, "an acceleration a");
    Q.require(t, SECOND, "a time t");
    return v0.add(a.mul(t));
  }

  /** Every moment the position's component on `axis` equals `value`: Tier 0's question. */
  function timesAt(x0, v0, a, axis, value) {
    checkStart(x0, v0, a);
    return Q.timesAtPosition(x0.get(axis), v0.get(axis), a.get(axis), value);
  }

  /** The velocity of `of` seen from a body moving at `seenFrom` (A1.13). */
  function relativeVelocity(of, seenFrom) {
    checkedVector(of, METRE_PER_SECOND, "a velocity");
    checkedVector(seenFrom, METRE_PER_SECOND, "a velocity");
    return of.sub(seenFrom);
  }

  function relativePosition(of, seenFrom) {
    checkedVector(of, METRE, "a position");
    checkedVector(seenFrom, METRE, "a position");
    return of.sub(seenFrom);
  }

  // --- angles.py ---------------------------------------------------------------------------

  const PI = new Quantity(Math.PI, DIMENSIONLESS, 0.5 * Q.ulp(Math.PI)); // its range holds π
  const LARGEST_ANGLE = 8.0; // rad
  const NEGLIGIBLE_TERM = 1e-20;

  /** An angle given in degrees, as radians (A1.9). */
  function degrees(angle) {
    Q.require(angle, DIMENSIONLESS, "an angle in degrees");
    return angle.mul(PI).div(180.0);
  }

  /** sin (firstPower 1) or cos (firstPower 0) by its Taylor series about 0 (A1.8). */
  function series(angle, firstPower) {
    Q.require(angle, DIMENSIONLESS, "an angle");
    if (Math.abs(angle.value) + angle.radius > LARGEST_ANGLE) {
      // A1.9
      throw new Q.PyValueError(`angle ${angle} is beyond ±8.0 rad: reduce it first`);
    }
    const x = new Quantity(angle.value);
    let term = firstPower === 1 ? x : new Quantity(1.0);
    let total = term;
    let power = firstPower;
    for (;;) {
      term = term.neg().mul(x).mul(x).div((power + 1) * (power + 2));
      power += 2;
      if (term.abs().upper < NEGLIGIBLE_TERM) break;
      total = total.add(term);
    }
    return total.widenedBy(term.abs().add(new Quantity(angle.radius)));
  }

  /** Whether a point π (2k + offset), k from -2 to 2, may lie in the angle's interval (A1.8). */
  function mayLieIn(angle, offset) {
    for (let k = -2; k < 3; k += 1) {
      const point = PI.mul(2 * k + offset);
      if (point.lower <= angle.upper && point.upper >= angle.lower) return true;
    }
    return false;
  }

  /** sin over the angle's interval: the ends' enclosures on its monotone pieces, ±1 where an extremum
   * may lie inside, clamped to [-1, 1] and met with the radius rule's enclosure (A1.8). */
  function sin(angle) {
    Q.require(angle, DIMENSIONLESS, "an angle");
    if (pyMax(Math.abs(angle.lower), Math.abs(angle.upper)) > LARGEST_ANGLE) {
      // A1.9
      throw new Q.PyValueError(`angle ${angle} is beyond ±8.0 rad: reduce it first`);
    }
    const lowEnd = series(new Quantity(angle.lower), 1);
    const highEnd = series(new Quantity(angle.upper), 1);
    let lower = pyMin(lowEnd.lower, highEnd.lower);
    let upper = pyMax(lowEnd.upper, highEnd.upper);
    if (mayLieIn(angle, 0.5)) upper = 1.0;
    if (mayLieIn(angle, -0.5)) lower = -1.0;
    lower = pyMax(lower, -1.0);
    upper = pyMin(upper, 1.0);
    const widened = series(angle, 1);
    lower = pyMax(lower, widened.lower);
    upper = pyMin(upper, widened.upper);
    const nominal = pyMin(pyMax(series(new Quantity(angle.value), 1).value, lower), upper);
    return Quantity.fromEnds(nominal, lower, upper, DIMENSIONLESS);
  }
  const cos = (angle) => series(angle, 0);

  /** length (cos θ, sin θ), y up. */
  function polar(length, angle) {
    return Vector2(cos(angle), sin(angle)).rmul(length);
  }

  /** length (cos e cos az, sin e, cos e sin az): y up, the azimuth from x toward z (A1.10). */
  function spherical(length, elevation, azimuth) {
    const level = cos(elevation);
    return Vector3(level.mul(cos(azimuth)), sin(elevation), level.mul(sin(azimuth))).rmul(length);
  }

  root.PhysicsTier1 = Object.freeze({
    AxisCountError,
    Vector,
    Vector2,
    Vector3,
    agrees,
    Particle,
    positionAt,
    velocityAt,
    timesAt,
    relativeVelocity,
    relativePosition,
    PI,
    degrees,
    sin,
    cos,
    polar,
    spherical,
  });
})(globalThis);
