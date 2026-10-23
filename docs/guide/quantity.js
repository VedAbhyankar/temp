/*
 * The engine's arithmetic, ported line for line from Python to JavaScript so the
 * guide's instruments can run it in a browser, where Python cannot load.
 *
 * Sources: engine/tier0_kinematics_scalar/quantity.py (Dimension, with the mass
 * exponent Tier 2 added, Quantity, TwoSum,
 * Dekker's TwoProduct, upward-rounded radii, sqrt, agrees, between, decimal,
 * quoted), particle.py (Particle1D.step), closed_form.py (position_at, velocity_at,
 * times_at_position) and, for one body and one position watch, the parts of
 * simulation/scene.py that notice an event, prove its window and validate it.
 *
 * JavaScript numbers are IEEE 754 binary64 and round to nearest, ties to even,
 * exactly as Python's floats do, and neither language fuses a multiply into an
 * add. So each operation below, done in the same order on the same operands,
 * gives the same bits. tests/test_guide.py holds the port to that: thousands of
 * seeded cases, compared bit for bit with the engine, run under Deno.
 *
 * Where Python reaches outside plain arithmetic the port does the same work with
 * BigInt: reading a decimal (Python's float() rounds correctly at any length;
 * JavaScript promises that only up to 20 digits), the gap between a decimal and
 * its binary value, and 10**place. math.nextafter and math.ulp step through the
 * bit pattern, as C's nextafter does.
 *
 * Differences from the engine, none reachable from the guide: every JavaScript
 * number is a float, so the engine's refusal of integers above 2**53 has no
 * counterpart; a frozen object refuses a change with JavaScript's own TypeError;
 * and trimming whitespace from typed text follows JavaScript's list of spaces.
 *
 * Loads as a classic script (the guide inlines it) or as a module (Deno); either
 * way it sets globalThis.PhysicsQuantity.
 */
"use strict";

(function (root) {
  // --- Python's exception classes, by name ------------------------------------------

  class PyError extends Error {
    constructor(message) {
      super(message);
      this.name = new.target.pyName;
    }
  }
  const errorClass = (pyName, base = PyError) => {
    const made = class extends base {};
    made.pyName = pyName;
    return made;
  };
  const PyTypeError = errorClass("TypeError");
  const PyValueError = errorClass("ValueError");
  const PyArithmeticError = errorClass("ArithmeticError");
  const ZeroDivisionError = errorClass("ZeroDivisionError", PyArithmeticError);
  const OverflowError = errorClass("OverflowError", PyArithmeticError);
  const DimensionError = errorClass("DimensionError", PyTypeError);
  const IndeterminateError = errorClass("IndeterminateError", PyArithmeticError);
  const ValidationError = errorClass("ValidationError");

  // --- binary64, bit by bit -------------------------------------------------------

  const F64 = new Float64Array(1);
  const U32 = new Uint32Array(F64.buffer);
  const LITTLE = new Uint8Array(new Uint16Array([1]).buffer)[0] === 1;
  const LO = LITTLE ? 0 : 1;
  const HI = LITTLE ? 1 : 0;
  const TWO52 = 1n << 52n;
  const TWO53 = 1n << 53n;
  const SMALLEST = 5e-324; // 2**-1074, math.ulp(0.0)

  /** math.nextafter(x, y): the next binary64 number after x toward y. */
  function nextafter(x, y) {
    if (Number.isNaN(x) || Number.isNaN(y)) return NaN;
    if (x === y) return y;
    if (x === 0) return y > 0 ? SMALLEST : -SMALLEST;
    F64[0] = x;
    if (y > x === x > 0) {
      // away from zero: the bit pattern, read as an integer, grows by one
      U32[LO] = (U32[LO] + 1) >>> 0;
      if (U32[LO] === 0) U32[HI] = U32[HI] + 1;
    } else {
      if (U32[LO] === 0) U32[HI] = U32[HI] - 1;
      U32[LO] = (U32[LO] - 1) >>> 0;
    }
    return F64[0];
  }

  /** math.ulp(x): the gap from |x| to the next binary64 number up. */
  function ulp(x) {
    if (Number.isNaN(x)) return x;
    x = Math.abs(x);
    if (x === Infinity) return x;
    if (x === 0) return SMALLEST;
    const up = nextafter(x, Infinity);
    return up === Infinity ? x - nextafter(x, -Infinity) : up - x;
  }

  /** A finite double, exactly: |x| = mant * 2**exp, mant a BigInt. */
  function decompose(x) {
    F64[0] = x;
    const hi = U32[HI];
    const lo = U32[LO];
    const biased = (hi >>> 20) & 0x7ff;
    let mant = (BigInt(hi & 0xfffff) << 32n) | BigInt(lo);
    let exp = -1074;
    if (biased !== 0) {
      mant |= TWO52;
      exp = biased - 1075;
    }
    return { negative: hi >>> 31 === 1, mant, exp };
  }

  /** The double q * 2**e, q < 2**53 a BigInt (normal when q >= 2**52, else e = -1074). */
  function fromParts(negative, q, e) {
    let biased = 0;
    let field = q;
    if (q >= TWO52) {
      biased = e + 1075;
      field = q - TWO52;
    }
    if (biased >= 2047) return negative ? -Infinity : Infinity;
    U32[HI] = ((negative ? 0x80000000 : 0) | (biased << 20) | Number(field >> 32n)) >>> 0;
    U32[LO] = Number(field & 0xffffffffn);
    return F64[0];
  }

  function bitLength(n) {
    if (n === 0n) return 0;
    const hex = n.toString(16);
    return (hex.length - 1) * 4 + Math.clz32(0) - Math.clz32(parseInt(hex[0], 16));
  }

  /** The binary64 number nearest num/den (BigInts, num >= 0, den > 0), ties to even. */
  function ratioToDouble(negative, num, den) {
    if (num === 0n) return negative ? -0 : 0;
    let e = bitLength(num) - bitLength(den) - 53;
    const quotient = (shift) =>
      shift >= 0 ? [num, den << BigInt(shift)] : [num << BigInt(-shift), den];
    let [n, d] = quotient(e);
    if (n / d >= TWO53) [n, d] = quotient(++e);
    if (e < -1074) [n, d] = quotient(e = -1074);
    let q = n / d;
    const twice = 2n * (n - q * d);
    if (twice > d || (twice === d && (q & 1n) === 1n)) q += 1n;
    if (q === TWO53) {
      q = TWO52;
      e += 1;
    }
    if (e > 971) return negative ? -Infinity : Infinity;
    return fromParts(negative, q, e);
  }

  /** x's exact decimal expansion: |x| = 0.digits * 10**point (x finite, nonzero). */
  function exactDecimal(x) {
    const { mant, exp } = decompose(x);
    const whole = exp >= 0 ? mant << BigInt(exp) : mant * 5n ** BigInt(-exp);
    const text = whole.toString();
    return { digits: text.replace(/0+$/, ""), point: text.length + Math.min(exp, 0) };
  }

  /** Python's float.hex(x). */
  function floatHex(x) {
    if (Number.isNaN(x)) return "nan";
    if (x === Infinity) return "inf";
    if (x === -Infinity) return "-inf";
    F64[0] = x;
    const hi = U32[HI];
    const sign = hi >>> 31 ? "-" : "";
    const biased = (hi >>> 20) & 0x7ff;
    const fraction = (hi & 0xfffff).toString(16).padStart(5, "0") +
      U32[LO].toString(16).padStart(8, "0");
    if (biased === 0) {
      return fraction === "0000000000000" ? `${sign}0x0.0p+0` : `${sign}0x0.${fraction}p-1022`;
    }
    const e = biased - 1023;
    return `${sign}0x1.${fraction}p${e >= 0 ? "+" : ""}${e}`;
  }

  // --- Python's ways of writing a float ---------------------------------------------

  function placeDigits(digits, point) {
    if (point <= 0) return "0." + "0".repeat(-point) + digits;
    if (point >= digits.length) return digits + "0".repeat(point - digits.length);
    return digits.slice(0, point) + "." + digits.slice(point);
  }

  function scientific(digits, exponent) {
    const head = digits.length > 1 ? `${digits[0]}.${digits.slice(1)}` : digits;
    return `${head}e${exponent < 0 ? "-" : "+"}${String(Math.abs(exponent)).padStart(2, "0")}`;
  }

  /** repr(x) for a float: the shortest digits that read back as x. */
  function pyRepr(x) {
    if (Number.isNaN(x)) return "nan";
    if (x === Infinity) return "inf";
    if (x === -Infinity) return "-inf";
    if (x === 0) return Object.is(x, -0) ? "-0.0" : "0.0";
    const [mantissa, power = "0"] = String(Math.abs(x)).split("e");
    const [whole, fraction = ""] = mantissa.split(".");
    const all = whole + fraction;
    const digits = all.replace(/^0+/, "");
    const point = whole.length + Number(power) - (all.length - digits.length);
    const shortest = digits.replace(/0+$/, "");
    const exponent = point - 1;
    const sign = x < 0 ? "-" : "";
    if (exponent >= -4 && exponent < 16) {
      const text = placeDigits(shortest, point);
      return sign + (text.includes(".") ? text : text + ".0");
    }
    return sign + scientific(shortest, exponent);
  }

  /** x's exact decimal digits rounded to n significant digits, ties to even. */
  function roundSignificant(x, n) {
    let { digits, point } = exactDecimal(x);
    if (digits.length > n) {
      const rest = digits.slice(n);
      const first = rest.charCodeAt(0) - 48;
      const beyond = /[1-9]/.test(rest.slice(1));
      let head = digits.slice(0, n);
      const odd = (head.charCodeAt(n - 1) - 48) % 2 === 1;
      if (first > 5 || (first === 5 && (beyond || odd))) {
        head = (BigInt(head) + 1n).toString();
        if (head.length > n) {
          head = head.slice(0, n);
          point += 1;
        }
      }
      digits = head.replace(/0+$/, "");
    }
    return { digits, point };
  }

  /** format(x, f".{precision}g"); format(x, "g") is precision 6. */
  function pyFormatG(x, precision = 6) {
    if (Number.isNaN(x)) return "nan";
    if (x === Infinity) return "inf";
    if (x === -Infinity) return "-inf";
    const sign = x < 0 || Object.is(x, -0) ? "-" : "";
    if (x === 0) return sign + "0";
    const p = Math.max(precision, 1);
    const { digits, point } = roundSignificant(x, p);
    const exponent = point - 1;
    if (exponent >= -4 && exponent < p) return sign + placeDigits(digits, point);
    return sign + scientific(digits, exponent);
  }

  function pyReprAny(value) {
    if (typeof value === "number") return pyRepr(value);
    if (value === null || value === undefined) return "None";
    if (typeof value === "string") return `'${value}'`;
    if (typeof value === "boolean") return value ? "True" : "False";
    if (value instanceof Quantity) return value.repr();
    if (value instanceof Dimension) return value.repr();
    return String(value);
  }

  // --- the arithmetic every bound is proven for (A0.7) -------------------------------

  /**
   * 2**k, exactly, by doubling or halving one step at a time: every step is exact for
   * |k| <= 1074, where some engines' Math.pow (and so **) has given 0 for large negative k.
   */
  function pow2(k) {
    let x = 1.0;
    for (let i = 0; i < Math.abs(k); i += 1) x *= k < 0 ? 0.5 : 2.0;
    return x;
  }

  const UNIT_ROUNDOFF = pow2(-53);
  if (
    !(
      1.0 + UNIT_ROUNDOFF === 1.0 &&
      1.0 + 2.0 * UNIT_ROUNDOFF + UNIT_ROUNDOFF === 1.0 + 4.0 * UNIT_ROUNDOFF &&
      pow2(53) + 1.0 === pow2(53) &&
      pow2(52) + 1.0 > pow2(52)
    )
  ) {
    throw new PyArithmeticError(
      "the engine's error bounds need IEEE 754 binary64, rounding to nearest, ties to even",
    );
  }

  const GROWTH = 1.0 + pow2(-50);
  const SHRINK = 1.0 - pow2(-50);
  const TINY = pow2(-1072);
  const SPLITTER = 134217729.0; // 2**27 + 1
  const SAFE_LOW = pow2(-450);
  const SAFE_HIGH = pow2(450);

  const isNumber = (value) => typeof value === "number";

  /** x / y as Python divides floats: by zero it raises, where JavaScript gives Infinity. */
  function divide(x, y) {
    if (y === 0) throw new ZeroDivisionError("float division by zero");
    return x / y;
  }

  // --- dimensions ---------------------------------------------------------------------

  function power(symbol, exponent) {
    if (exponent <= 0) return "";
    return exponent === 1 ? symbol : `${symbol}^${exponent}`;
  }

  class Dimension {
    /** length, time and mass: the exponents of m, s and kg (mass joined at Tier 2). */
    constructor(length = 0, time = 0, mass = 0) {
      for (const exponent of [length, time, mass]) {
        if (!Number.isInteger(exponent)) {
          throw new PyTypeError(
            `dimension exponents are whole numbers, not ${pyReprAny(exponent)}`,
          );
        }
      }
      this.length = length + 0; // never -0
      this.time = time + 0;
      this.mass = mass + 0;
      Object.freeze(this);
    }

    mul(other) {
      if (other instanceof Dimension) {
        return new Dimension(
          this.length + other.length, this.time + other.time, this.mass + other.mass,
        );
      }
      if (isNumber(other)) return new Quantity(other, this);
      if (other instanceof Quantity) return other.mul(this); // Quantity.__rmul__
      throw new PyTypeError("unsupported operand type(s) for *");
    }

    div(other) {
      if (other instanceof Dimension) {
        return new Dimension(
          this.length - other.length, this.time - other.time, this.mass - other.mass,
        );
      }
      throw new PyTypeError("unsupported operand type(s) for /");
    }

    /** number / dimension: Dimension.__rtruediv__ */
    rdiv(other) {
      if (isNumber(other)) {
        return new Quantity(other, new Dimension(-this.length, -this.time, -this.mass));
      }
      throw new PyTypeError("unsupported operand type(s) for /");
    }

    pow(exponent) {
      if (!Number.isInteger(exponent)) {
        throw new PyTypeError(
          "unsupported operand type(s) for ** or pow(): 'Dimension' and 'float'",
        );
      }
      return new Dimension(this.length * exponent, this.time * exponent, this.mass * exponent);
    }

    /** The dimension whose square this is; DimensionError if none is. */
    root() {
      if (this.length % 2 || this.time % 2 || this.mass % 2) {
        throw new DimensionError(`${this} has no square root among dimensions`);
      }
      return new Dimension(this.length / 2, this.time / 2, this.mass / 2);
    }

    equals(other) {
      return (
        other instanceof Dimension &&
        this.length === other.length &&
        this.time === other.time &&
        this.mass === other.mass
      );
    }

    toString() {
      const units = [["kg", this.mass], ["m", this.length], ["s", this.time]];
      const above = units.map(([symbol, exponent]) => power(symbol, exponent)).filter(Boolean);
      const below = units.map(([symbol, exponent]) => power(symbol, -exponent)).filter(Boolean);
      const top = above.join(" ") || "1";
      return below.length ? `${top}/${below.join(" ")}` : top;
    }

    repr() {
      const more = this.mass ? `, mass=${this.mass}` : "";
      return `Dimension(length=${this.length}, time=${this.time}${more})`;
    }
  }

  const DIMENSIONLESS = new Dimension();
  const METRE = new Dimension(1, 0);
  const SECOND = new Dimension(0, 1);
  const METRE_PER_SECOND = METRE.div(SECOND);
  const METRE_PER_SECOND_SQUARED = METRE.div(SECOND.pow(2));
  const KILOGRAM = new Dimension(0, 0, 1);

  // --- exact rounding errors and upward-rounded radii --------------------------------

  /** s = fl(a + b) and the exact error e, with s + e == a + b (Knuth). */
  function twoSum(a, b) {
    const s = a + b;
    const t = s - a;
    return [s, a - (s - t) + (b - t)];
  }

  /** p = fl(a * b) and its exact error e (Dekker), or e = null out of the safe range. */
  function twoProduct(a, b) {
    const p = a * b;
    if (a === 0 || b === 0) return [p, 0.0];
    const inRange = (v) => SAFE_LOW < Math.abs(v) && Math.abs(v) < SAFE_HIGH;
    if (!(inRange(a) && inRange(b))) return [p, null];
    let c = SPLITTER * a;
    const aHigh = c - (c - a);
    const aLow = a - aHigh;
    c = SPLITTER * b;
    const bHigh = c - (c - b);
    const bLow = b - bHigh;
    return [p, aHigh * bHigh - p + aHigh * bLow + aLow * bHigh + aLow * bLow];
  }

  function roundingOfProduct(p, e) {
    return e !== null ? Math.abs(e) : halfUlp(p);
  }

  /** A lower bound on the exact product whose float is p and exact error e (A0.8). */
  function cornerLow(p, e) {
    return e === null || e < 0 ? nextafter(p, -Infinity) : p;
  }

  /** An upper bound on the exact product, the mirror of cornerLow (A0.8). */
  function cornerHigh(p, e) {
    return e === null || e > 0 ? nextafter(p, Infinity) : p;
  }

  /**
   * A bound on the rounding error of a result x rounded to nearest: half an ulp of x, or,
   * where x is subnormal or zero and half an ulp would itself round to zero, 2**-1074.
   */
  function halfUlp(x) {
    const half = 0.5 * ulp(x);
    return SMALLEST > half ? SMALLEST : half; // Python's max(half, _SMALLEST)
  }

  /** An upper bound on a nonnegative radius formula's exact value; zero stays zero. */
  function up(radius) {
    if (radius === 0) return 0.0;
    return nextafter(radius * GROWTH + TINY, Infinity);
  }

  /** A lower bound on a positive quantity's exact value, given its rounded result. */
  function down(positive) {
    return nextafter(positive * SHRINK, 0.0);
  }

  /** first * second, both nonnegative, never rounded down to zero. */
  function productUp(first, second) {
    const p = first * second;
    return p === 0 && first !== 0 && second !== 0 ? ulp(0.0) : p;
  }

  // --- quantities ---------------------------------------------------------------------

  /** The ends value -/+ radius, each rounded outward by the sign of TwoSum's exact error (A0.8). */
  function endsOf(value, radius) {
    const [sl, el] = twoSum(value, -radius);
    const [su, eu] = twoSum(value, radius);
    return [el < 0 ? nextafter(sl, -Infinity) : sl, eu > 0 ? nextafter(su, Infinity) : su];
  }

  function make(value, dimension, radius) {
    const [lower, upper] = endsOf(value, radius);
    // A0.2: an infinite or undefined value or radius, or an end past binary64, leaves an end
    // infinite or undefined, so checking the two ends checks all four
    if (!(Number.isFinite(lower) && Number.isFinite(upper))) {
      throw new OverflowError(
        "a result left the range of binary64: space and time hold no infinite values (A0.2)",
      );
    }
    return makeFromEnds(value, dimension, lower, upper);
  }

  /** A result of arithmetic from its nominal value and proven ends (A0.8). */
  function makeFromEnds(value, dimension, lower, upper) {
    if (!(Number.isFinite(value) && Number.isFinite(lower) && Number.isFinite(upper))) {
      throw new OverflowError(
        "a result left the range of binary64: space and time hold no infinite values (A0.2)",
      );
    }
    const quantity = Object.create(Quantity.prototype);
    quantity.value = value + 0; // A0.20: every zero is +0.0 (owner's item 109)
    quantity.dimension = dimension;
    quantity.lower = lower + 0;
    quantity.upper = upper + 0;
    return Object.freeze(quantity);
  }

  function coerce(other) {
    if (other instanceof Quantity) return other;
    if (isNumber(other)) return new Quantity(other);
    return null;
  }

  function sameDimension(a, b, verb) {
    if (!a.dimension.equals(b.dimension)) {
      throw new DimensionError(
        `cannot ${verb} ${a} and ${b}: ${a.dimension} is not ${b.dimension}`,
      );
    }
  }

  function unsupported(symbol, other) {
    const kind = other instanceof Dimension ? "Dimension" : typeof other;
    return new PyTypeError(`unsupported operand type(s) for ${symbol}: 'Quantity' and '${kind}'`);
  }

  class Quantity {
    constructor(value, dimension = DIMENSIONLESS, radius = 0.0) {
      if (!isNumber(value)) {
        throw new PyTypeError(`a quantity's value is a real number, not ${pyReprAny(value)}`);
      }
      if (!isNumber(radius)) {
        throw new PyTypeError(`a radius is a real number, not ${pyReprAny(radius)}`);
      }
      if (!(dimension instanceof Dimension)) {
        throw new PyTypeError(`a quantity's dimension is a Dimension, not ${pyReprAny(dimension)}`);
      }
      if (!(Number.isFinite(value) && Number.isFinite(radius))) {
        throw new PyValueError(
          "space and time hold no infinite or undefined values (assumption A0.2)",
        );
      }
      if (radius < 0) throw new PyValueError(`a radius cannot be negative: ${pyRepr(radius)}`);
      const [lower, upper] = endsOf(value, radius); // A0.8
      if (!(Number.isFinite(lower) && Number.isFinite(upper))) { // A0.2: an end past binary64
        throw new OverflowError(
          `the range ${pyRepr(value)} ± ${pyRepr(radius)} reaches beyond binary64: space and ` +
          "time hold no infinite values (A0.2)",
        );
      }
      // A0.20: every zero is +0.0 in the value and the ends (owner's item 109); x + 0 is x otherwise
      this.value = value + 0;
      this.dimension = dimension;
      this.lower = lower + 0;
      this.upper = upper + 0;
      Object.freeze(this);
    }

    /** A quantity from its nominal value and proven ends; lower <= value <= upper (A0.8). */
    static fromEnds(value, lower, upper, dimension = DIMENSIONLESS) {
      for (const [x, what] of [[value, "a quantity's value"], [lower, "a lower bound"],
        [upper, "an upper bound"]]) {
        if (!isNumber(x)) throw new PyTypeError(`${what} is a real number, not ${pyReprAny(x)}`);
      }
      if (!(dimension instanceof Dimension)) {
        throw new PyTypeError(`a quantity's dimension is a Dimension, not ${pyReprAny(dimension)}`);
      }
      if (!(Number.isFinite(value) && Number.isFinite(lower) && Number.isFinite(upper))) {
        throw new PyValueError(
          "space and time hold no infinite or undefined values (assumption A0.2)",
        );
      }
      if (!(lower <= value && value <= upper)) { // A0.8
        throw new PyValueError(
          `the nominal value ${value} must lie in its range [${lower}, ${upper}] (A0.8)`,
        );
      }
      return makeFromEnds(value, dimension, lower, upper);
    }

    /** max(value - lower, upper - value), each difference rounded up by its TwoSum error (A0.8). */
    get radius() {
      let [below, eb] = twoSum(this.value, -this.lower);
      if (eb > 0) below = nextafter(below, Infinity);
      let [above, ea] = twoSum(this.upper, -this.value);
      if (ea > 0) above = nextafter(above, Infinity);
      return below > above ? below : above;
    }

    widenedBy(bound) {
      sameDimension(this, bound, "widen");
      if (bound.upper < 0) { // only a bound surely below zero (A0.16)
        throw new PyValueError(`an error bound cannot be negative (A0.16): ${bound.repr()}`);
      }
      // A0.8: each end moves outward by the bound's upper end, rounded outward by TwoSum's error
      let [lower, el] = twoSum(this.lower, -bound.upper);
      if (el < 0) lower = nextafter(lower, -Infinity);
      let [upper, eu] = twoSum(this.upper, bound.upper);
      if (eu > 0) upper = nextafter(upper, Infinity);
      return makeFromEnds(this.value, this.dimension, lower, upper);
    }

    add(other) {
      const that = coerce(other);
      if (that === null) throw unsupported("+", other);
      sameDimension(this, that, "add");
      // A0.8: the ends' sums, each rounded outward by the sign of TwoSum's exact error
      let [lower, el] = twoSum(this.lower, that.lower);
      if (el < 0) lower = nextafter(lower, -Infinity);
      let [upper, eu] = twoSum(this.upper, that.upper);
      if (eu > 0) upper = nextafter(upper, Infinity);
      return makeFromEnds(this.value + that.value, this.dimension, lower, upper);
    }

    /** other + this, other a plain number: Quantity.__radd__ is __add__. */
    radd(other) {
      return this.add(other);
    }

    sub(other) {
      if (other === this) return makeFromEnds(0.0, this.dimension, 0.0, 0.0); // A0.20
      const that = coerce(other);
      if (that === null) throw unsupported("-", other);
      return this.add(that.neg());
    }

    /** other - this, other a plain number. */
    rsub(other) {
      const that = coerce(other);
      if (that === null) throw unsupported("-", other);
      return that.add(this.neg());
    }

    neg() {
      return makeFromEnds(-this.value, this.dimension, -this.upper, -this.lower); // A0.8
    }

    abs() {
      const [a, b] = [Math.abs(this.lower), Math.abs(this.upper)];
      const [lower, upper] = this.lower <= 0 && 0 <= this.upper ? [0.0, Math.max(a, b)]
        : this.lower >= 0 ? [a, b] : [b, a]; // A0.8: abs never rounds
      return makeFromEnds(Math.abs(this.value), this.dimension, lower, upper);
    }

    mul(other) {
      if (other instanceof Dimension) { // A0.8: a unit changes no number; the ends are kept
        return makeFromEnds(this.value, this.dimension.mul(other), this.lower, this.upper);
      }
      const that = coerce(other);
      if (that === null) throw unsupported("*", other);
      // A0.8: x·y is bilinear, so its extremes on the box of the ends lie at the four corners,
      // each rounded outward by the sign of TwoProduct's error, or one step where it is unavailable
      let lower = null;
      let upper = null;
      for (const a of [this.lower, this.upper]) {
        for (const b of [that.lower, that.upper]) {
          const [p, e] = twoProduct(a, b);
          const low = cornerLow(p, e);
          const high = cornerHigh(p, e);
          lower = lower === null ? low : Math.min(lower, low);
          upper = upper === null ? high : Math.max(upper, high);
        }
      }
      return makeFromEnds(
        this.value * that.value, this.dimension.mul(that.dimension), lower, upper,
      );
    }

    /** other * this: Quantity.__rmul__ is __mul__. */
    rmul(other) {
      return this.mul(other);
    }

    div(other) {
      if (other instanceof Dimension) { // A0.8: a unit changes no number; the ends are kept
        return makeFromEnds(this.value, this.dimension.div(other), this.lower, this.upper);
      }
      const that = coerce(other);
      if (that === null) throw unsupported("/", other);
      if (that.lower === 0 && that.upper === 0) {
        throw new ZeroDivisionError(`${this} divided by exactly zero`);
      }
      if (that.lower <= 0 && 0 <= that.upper) { // A0.11
        throw new IndeterminateError(
          `the divisor ${that.repr()} may be zero within its error range (A0.11)`,
        );
      }
      // A0.8: with 0 outside the divisor's range, x / y is monotone in each operand, so its
      // extremes lie at the four corners, each one step outward unless q·b = a exactly
      let lower = null;
      let upper = null;
      for (const a of [this.lower, this.upper]) {
        for (const b of [that.lower, that.upper]) {
          const q = a / b;
          const [p, e] = twoProduct(q, b);
          const exact = e !== null && p === a && e === 0;
          const low = exact ? q : nextafter(q, -Infinity);
          const high = exact ? q : nextafter(q, Infinity);
          lower = lower === null ? low : Math.min(lower, low);
          upper = upper === null ? high : Math.max(upper, high);
        }
      }
      return makeFromEnds(
        divide(this.value, that.value), this.dimension.div(that.dimension), lower, upper,
      );
    }

    /** other / this, other a plain number. */
    rdiv(other) {
      const that = coerce(other);
      if (that === null) throw unsupported("/", other);
      return that.div(this);
    }

    pow(exponent) {
      if (!Number.isInteger(exponent)) {
        throw new PyTypeError(
          "unsupported operand type(s) for ** or pow(): 'Quantity' and 'float'",
        );
      }
      if (exponent < 0) return this.pow(-exponent).rdiv(1.0);
      let result = new Quantity(1.0);
      for (let i = 0; i < exponent; i += 1) result = result.mul(this);
      return result;
    }

    /** True when every member stands in the relation, false when none does, else a refusal
     * naming A0.11 (owner's item 76): the ranges decide, as Quantity._decide does. */
    decide(other, relation) {
      const that = coerce(other);
      if (that === null) {
        throw new PyTypeError(`cannot compare a Quantity with ${pyReprAny(other)} (A0.10)`);
      }
      sameDimension(this, that, "compare");
      let surely;
      let never;
      if (relation === "<") {
        surely = this.upper < that.lower;
        never = this.lower >= that.upper;
      } else if (relation === "<=") {
        surely = this.upper <= that.lower;
        never = this.lower > that.upper;
      } else if (relation === ">") {
        surely = this.lower > that.upper;
        never = this.upper <= that.lower;
      } else {
        surely = this.lower >= that.upper;
        never = this.upper < that.lower;
      }
      if (surely) return true;
      if (never) return false;
      throw new IndeterminateError(
        `${this} ${relation} ${that} cannot be decided: the ranges overlap (A0.11); ` +
          "nominally_below(a, b) compares the nominal values as a labelled estimate (A0.27)",
      );
    }

    lt(other) {
      return this.decide(other, "<");
    }

    le(other) {
      return this.decide(other, "<=");
    }

    gt(other) {
      return this.decide(other, ">");
    }

    ge(other) {
      return this.decide(other, ">=");
    }

    equals() {
      throw new PyTypeError(
        "physical quantities are never compared with ==: " +
          "use agrees(), which counts their error ranges",
      );
    }

    truth() {
      throw new PyTypeError("a quantity has no truth value; compare it with another quantity");
    }

    toFloat() {
      if (!this.dimension.equals(DIMENSIONLESS)) {
        throw new DimensionError(
          `${this} is a quantity of dimension ${this.dimension}; a plain number has none`,
        );
      }
      if (this.lower !== this.upper) { // A0.48: a range has no single number
        throw new PyTypeError(
          `${this} is a range: no single number stands for it; read .value as the nominal ` +
            "midpoint, or .lower and .upper as the proven ends (A0.48)",
        );
      }
      return this.value;
    }

    repr() {
      return `Quantity(${pyRepr(this.value)}, ${this.dimension}, radius=${pyRepr(this.radius)})`;
    }

    toString() {
      const unit = this.dimension.equals(DIMENSIONLESS) ? "" : ` ${this.dimension}`;
      return `${writtenRange(this.value, this.radius, this.lower, this.upper)}${unit}`;
    }
  }

  function require(quantity, dimension, role) {
    if (!(quantity instanceof Quantity)) {
      throw new PyTypeError(
        `${role} must be a quantity in ${dimension}, not ${pyReprAny(quantity)}`,
      );
    }
    if (!quantity.dimension.equals(dimension)) {
      throw new DimensionError(
        `${role} must be in ${dimension}, not ${quantity.dimension}: ${quantity}`,
      );
    }
    return quantity;
  }

  // --- functions of quantities ---------------------------------------------------------

  /** A lower bound on the exact root of x >= 0: Math.sqrt(x) (correctly rounded) or the float below it (A0.8). */
  function rootLow(x) {
    if (x === 0) return 0.0;
    const s = Math.sqrt(x);
    const [p, e] = twoProduct(s, s);
    if (e !== null && p === x && e === 0) return s;
    return nextafter(s, -Infinity);
  }

  /** An upper bound on the exact root of x >= 0, the mirror of rootLow (A0.8). */
  function rootHigh(x) {
    if (x === 0) return 0.0;
    const s = Math.sqrt(x);
    const [p, e] = twoProduct(s, s);
    if (e !== null && p === x && e === 0) return s;
    return nextafter(s, Infinity);
  }

  function sqrt(quantity) {
    const dimension = quantity.dimension.root();
    if (quantity.upper < 0) throw new PyValueError(`${quantity.repr()} has no real square root`);
    if (quantity.lower < 0) {
      throw new IndeterminateError(`${quantity.repr()} may be negative within its error range (A0.11)`);
    }
    // A0.8: the root is increasing, so the root of each end, rounded outward, bounds the range
    return makeFromEnds(
      Math.sqrt(quantity.value), dimension, rootLow(quantity.lower), rootHigh(quantity.upper),
    );
  }

  function agrees(a, b) {
    sameDimension(a, b, "compare");
    const difference = a.sub(b);
    return difference.lower <= 0 && 0 <= difference.upper;
  }

  // Python's min and max keep the first of equals (so min(0.0, -0.0) is 0.0).
  const pyMin = (a, b) => (b < a ? b : a);
  const pyMax = (a, b) => (b > a ? b : a);

  function between(a, b) {
    sameDimension(a, b, "span");
    const low = pyMin(a.lower, b.lower);
    const high = pyMax(a.upper, b.upper);
    const middle = pyMin(pyMax(0.5 * low + 0.5 * high, low), high);
    return makeFromEnds(middle, a.dimension, low, high); // A0.8: the stored ends, unrounded
  }

  // --- ranges as written ----------------------------------------------------------------

  /** The double x as an exact ratio [numerator, denominator], the denominator positive. */
  function asRatio(x) {
    const { negative, mant, exp } = decompose(x);
    const signed = negative ? -mant : mant;
    return exp >= 0 ? [signed << BigInt(exp), 1n] : [signed, 1n << BigInt(-exp)];
  }

  /** The rational a decimal numeral such as '-1.23457' or '1.2e-05' stands for, exactly. */
  function decimalRatio(text) {
    const [mantissa, exponent = "0"] = text.trim().toLowerCase().split("e");
    const [whole, fraction = ""] = mantissa.split(".");
    const numerator = BigInt(whole + fraction);
    const power = parseInt(exponent, 10) - fraction.length;
    return power >= 0 ? [numerator * 10n ** BigInt(power), 1n] : [numerator, 10n ** BigInt(-power)];
  }

  /** The least double at or above the rational [n, d], d > 0, and Infinity above the largest. */
  function floatAtLeast([n, d]) {
    const f = ratioToDouble(n < 0n, n < 0n ? -n : n, d);
    if (f === Infinity || f === -Infinity) return f;
    const [fn, fd] = asRatio(f);
    return fn * d < n * fd ? nextafter(f, Infinity) : f; // A0.8: never below the rational
  }

  /** width to two significant digits, rounded up so that the decimal read back is at least width. */
  function roundedUp(width) {
    if (width <= 0 || !Number.isFinite(width)) return width;
    const exponent = exactDecimal(width).point - 1 - 1; // floor(log10(width)) - digits + 1
    const [n, d] = asRatio(width);
    const scaleUp = 10n ** BigInt(Math.max(exponent, 0));
    const scaleDown = 10n ** BigInt(Math.max(-exponent, 0));
    let steps = (n * scaleDown) / (d * scaleUp);
    while (steps * scaleUp * d < n * scaleDown) steps += 1n; // A0.8: exact, in integers
    return Number(`${steps}e${exponent}`);
  }

  /** Two significant digits whose decimal, read back, is at least the rational ratio = [n, d]. */
  function writtenAtLeast(ratio) {
    let width = floatAtLeast(ratio);
    for (;;) {
      const written = pyFormatG(roundedUp(width), 2);
      if (written === "inf") return written;
      const m = decimalRatio(written);
      if (m[0] * ratio[1] >= ratio[0] * m[1]) return written; // A0.8: holds the rational
      width = nextafter(roundedUp(width), Infinity);
    }
  }

  /**
   * A midpoint and its half-width without a unit: 'v ± r', or 'v' where the range is a point, or
   * '|x| ≤ B' where the half-width exceeds the midpoint's size. The text holds [lower, upper]
   * in exact rationals (A0.8), as Python's written_range does.
   */
  function writtenRange(value, radius, lower, upper) {
    const low = asRatio(lower);
    const high = asRatio(upper);
    if (radius > Math.abs(value)) {
      const a = [low[0] < 0n ? -low[0] : low[0], low[1]];
      const b = [high[0] < 0n ? -high[0] : high[0], high[1]];
      return `|x| ≤ ${writtenAtLeast(a[0] * b[1] >= b[0] * a[1] ? a : b)}`;
    }
    const text = pyFormatG(value);
    if (low[0] * high[1] === high[0] * low[1]) return text;
    const m = decimalRatio(text);
    const below = [m[0] * low[1] - low[0] * m[1], m[1] * low[1]];
    const above = [high[0] * m[1] - m[0] * high[1], high[1] * m[1]];
    return `${text} ± ${writtenAtLeast(below[0] * above[1] >= above[0] * below[1] ? below : above)}`;
  }

  // --- decimals as written -------------------------------------------------------------

  const DIGITS = /^[0-9]+$/;

  /**
   * '-2.25e2' -> [-225n, 0, true]: a whole-number significand, the power of ten of its
   * last digit, and the sign, kept apart so that "-0" stays negative. Text that is no
   * decimal figure, "1e", "+-1", is refused whether or not its number was seen before.
   */
  function parseDecimal(text) {
    const lowered = text.trim().toLowerCase();
    const cut = lowered.indexOf("e");
    const marker = cut >= 0;
    let mantissa = marker ? lowered.slice(0, cut) : lowered;
    const exponent = marker ? lowered.slice(cut + 1) : "";
    const negative = mantissa[0] === "-";
    if (mantissa[0] === "+" || mantissa[0] === "-") mantissa = mantissa.slice(1);
    const dot = mantissa.indexOf(".");
    const whole = dot < 0 ? mantissa : mantissa.slice(0, dot);
    const decimals = dot < 0 ? "" : mantissa.slice(dot + 1);
    const signed = exponent[0] === "+" || exponent[0] === "-";
    const exponentDigits = signed ? exponent.slice(1) : exponent;
    const digits = (part, emptyAllowed) => (emptyAllowed && part === "") || DIGITS.test(part);
    if (
      !(digits(whole, true) && digits(decimals, true) && (whole || decimals) &&
        (!marker || digits(exponentDigits, false)))
    ) {
      throw new PyValueError(`'${text}' is not a decimal figure`);
    }
    const magnitude = BigInt(whole + decimals);
    const place = (marker ? Number(exponent) : 0) - decimals.length;
    return [negative ? -magnitude : magnitude, place, negative];
  }

  /** float(text) of a figure parseDecimal took: correctly rounded, at any number of digits. */
  function pyFloat(text, significand, place, negative) {
    const size = significand < 0n ? -significand : significand;
    if (size === 0n) return negative ? -0 : 0;
    const digits = size.toString().length;
    if (digits + place > 400) return negative ? -Infinity : Infinity;
    if (digits + place < -400) return negative ? -0 : 0;
    return place >= 0
      ? ratioToDouble(negative, size * 10n ** BigInt(place), 1n)
      : ratioToDouble(negative, size, 10n ** BigInt(-place));
  }

  /** 10.0 ** place, correctly rounded (as this machine's C pow gives it). */
  function powerOfTen(place) {
    const beyond = `10**${place} is beyond binary64's largest number`;
    if (place > 400) throw new OverflowError(beyond);
    if (place < -400) return 0.0;
    const value = place >= 0
      ? ratioToDouble(false, 10n ** BigInt(place), 1n)
      : ratioToDouble(false, 1n, 10n ** BigInt(-place));
    if (value === Infinity) throw new OverflowError(beyond);
    return value;
  }

  /** 0 if value equals significand * 10**place exactly, else half an ulp of value. */
  function representationGap(value, significand, place) {
    if (!Number.isFinite(value)) {
      throw new OverflowError("cannot convert Infinity to integer ratio");
    }
    // A0.10: a nonzero decimal that parsed to 0.0 lies within 2^-1075 of it; no power of ten
    if (value === 0 && significand !== 0n) return halfUlp(0.0);
    const { negative, mant, exp } = decompose(value);
    let numerator = negative ? -mant : mant;
    let denominator = 1n;
    if (exp >= 0) numerator <<= BigInt(exp);
    else denominator <<= BigInt(-exp);
    let exact;
    if (numerator === 0n || significand === 0n) {
      exact = numerator === 0n && significand === 0n;
    } else if (Math.abs(place) > 20000) {
      exact = false; // far beyond binary64; Python would take minutes to say the same
    } else if (place >= 0) {
      exact = numerator === significand * 10n ** BigInt(place) * denominator;
    } else {
      exact = numerator * 10n ** BigInt(-place) === significand * denominator;
    }
    return exact ? 0.0 : halfUlp(value);
  }

  /** float(text) for decimal text, as Python's float() reads it. */
  function floatFromText(text) {
    const [significand, place, negative] = parseDecimal(text);
    return pyFloat(text, significand, place, negative);
  }

  /** floatFromText of a figure already parsed, refused when it leaves binary64 (A0.2). */
  function finiteFloat(text, significand, place, negative) {
    const value = pyFloat(text, significand, place, negative);
    if (!Number.isFinite(value)) {
      throw new OverflowError(
        `${pyReprAny(text)} is beyond binary64's largest number: space and time hold no ` +
        "infinite values (A0.2)",
      );
    }
    return significand === 0n ? 0.0 : value; // A0.20: every zero is +0.0
  }

  const DECIMALS = new Map(); // one quantity per decimal and dimension (A0.20)

  function decimal(text, dimension) {
    let [significand, place, negative] = parseDecimal(text);
    while (significand !== 0n && significand % 10n === 0n) {
      significand /= 10n;
      place += 1;
    }
    const key = `${significand}|${
      significand !== 0n ? place : 0
    }|${dimension.length},${dimension.time}`;
    if (!DECIMALS.has(key)) {
      const value = finiteFloat(text, significand, place, negative);
      DECIMALS.set(
        key,
        new Quantity(value, dimension, representationGap(value, significand, place)),
      );
    }
    return DECIMALS.get(key);
  }

  function quoted(text, dimension) {
    const [significand, place, negative] = parseDecimal(text);
    const value = finiteFloat(text, significand, place, negative);
    const halfUnit = nextafter(0.5 * powerOfTen(place), Infinity);
    return new Quantity(
      value,
      dimension,
      up(halfUnit + representationGap(value, significand, place)),
    );
  }

  // --- Particle1D (particle.py) ------------------------------------------------------

  class Particle1D {
    constructor(x, v, a) {
      this.x = x;
      this.v = v;
      this.a = a;
    }

    get x() {
      return this._x;
    }

    set x(value) {
      this._x = require(value, METRE, "a position x");
    }

    get v() {
      return this._v;
    }

    set v(value) {
      this._v = require(value, METRE_PER_SECOND, "a velocity v");
    }

    get a() {
      return this._a;
    }

    set a(value) {
      this._a = require(value, METRE_PER_SECOND_SQUARED, "an acceleration a");
    }

    step(dt) {
      require(dt, SECOND, "a time step dt");
      if (dt.lower <= 0) {
        throw new PyValueError(
          `time only steps forward: dt must be surely positive, not ${dt.repr()}`,
        );
      }
      const truncation = this._a.abs().mul(0.5).mul(dt).mul(dt); // 0.5 * abs(a) * dt * dt
      this._x = this._x.add(this._v.mul(dt)).widenedBy(truncation);
      this._v = this._v.add(this._a.mul(dt));
    }
  }

  // --- the calculator (closed_form.py) --------------------------------------------

  function checkStart(x0, v0, a) {
    require(x0, METRE, "a starting position");
    require(v0, METRE_PER_SECOND, "a starting velocity");
    require(a, METRE_PER_SECOND_SQUARED, "an acceleration");
  }

  function positionAt(x0, v0, a, t) {
    checkStart(x0, v0, a);
    require(t, SECOND, "a time t");
    return x0.add(v0.mul(t)).add(a.mul(0.5).mul(t).mul(t)); // x0 + v0*t + 0.5*a*t*t
  }

  function velocityAt(v0, a, t) {
    require(v0, METRE_PER_SECOND, "a starting velocity v0");
    require(a, METRE_PER_SECOND_SQUARED, "an acceleration a");
    require(t, SECOND, "a time t");
    return v0.add(a.mul(t));
  }

  function timesAtPosition(x0, v0, a, x) {
    checkStart(x0, v0, a);
    require(x, METRE, "a position x");
    return realRoots(a.mul(0.5), v0, x0.sub(x));
  }

  const exactlyZero = (quantity) => quantity.value === 0 && quantity.radius === 0;

  function realRoots(p, q, r) {
    if (exactlyZero(p)) {
      if (exactlyZero(q)) return []; // A0.19
      if (q.lower <= 0 && 0 <= q.upper) {
        throw new IndeterminateError(`the velocity ${q.repr()} may be zero within its error range (A0.11): the ranges cannot decide whether it holds (A0.11)`);
      }
      return [r.neg().div(q)];
    }
    if (p.lower <= 0 && 0 <= p.upper) {
      throw new IndeterminateError(
        `the acceleration ${p.mul(2.0).repr()} may be zero: ` +
          "line or parabola, the calculator cannot tell (A0.11): the ranges cannot decide whether it holds (A0.11)",
      );
    }
    const discriminant = q.mul(q).sub(p.mul(4.0).mul(r));
    if (discriminant.upper < 0) return [];
    if (discriminant.lower < 0 && discriminant.upper >= 0) { // A0.11
      throw new IndeterminateError(
        `the discriminant ${discriminant.repr()} may be negative: ` +
          "the body may never reach the position (A0.11): the ranges cannot decide whether it holds (A0.11)",
      );
    }
    if (discriminant.lower <= 0) {
      const vertex = q.neg().div(p.mul(2.0));
      const reach = sqrt(new Quantity(discriminant.upper, discriminant.dimension)).div(
        new Quantity(2.0 * p.abs().lower, p.dimension),
      );
      return [vertex.widenedBy(reach)];
    }
    const root = sqrt(discriminant);
    const k = q.value >= 0 ? q.add(root).mul(-0.5) : q.sub(root).mul(-0.5);
    return [k.div(p), r.div(k)].sort((m, n) => (m.value > n.value) - (m.value < n.value));
  }

  // --- one body, one position watch: the scene's events (simulation/scene.py) ---------

  const LOOKAHEAD_STEP_LIMIT = 200000;
  const RUN_STEP_LIMIT = 2000000;

  function side(difference) {
    if (difference.lower > 0) return 1;
    if (difference.upper < 0) return -1;
    return 0;
  }

  function hull(quantities) {
    let found = quantities[0];
    for (const quantity of quantities.slice(1)) found = between(found, quantity);
    return found;
  }

  /**
   * Scene(step_size=dt); add_object(x=x0, v=v0, a=a); stop_when(watch_position(target));
   * run(): the body stepped by Particle1D until the step that notices it crossing
   * `target`, then the event proven (_finish, _run_ahead, _state_windows) and judged
   * (_verdict), every step checked against the calculator (_validate).
   */
  function watchedFall({ x0, v0, a, dt, target }) {
    require(dt, SECOND, "a step size");
    if (dt.lower <= 0) {
      throw new PyValueError(`a step size must be a surely positive time, not ${dt.repr()}`);
    }
    const scene = {
      epoch: new Quantity(0.0, SECOND),
      time: new Quantity(0.0, SECOND),
      stepsInEpoch: 0,
      particle: new Particle1D(x0, v0, a),
      moments: [],
      occurrences: [],
      ahead: false,
      validatedSteps: 0,
    };
    const t0 = scene.time;
    const phase = { t0, x0: scene.particle.x, v0: scene.particle.v, a: scene.particle.a };
    const phasePosition = (t) => positionAt(phase.x0, phase.v0, phase.a, t.sub(phase.t0));
    const phaseVelocity = (t) => velocityAt(phase.v0, phase.a, t.sub(phase.t0));
    require(target, METRE, "a position");
    const trace = {
      time: [],
      time_radius: [],
      x: [],
      x_radius: [],
      v: [],
      v_radius: [],
      a: [],
      a_radius: [],
    };
    const record = (s) => {
      for (
        const [name, q] of [["time", s.time], ["x", s.particle.x], ["v", s.particle.v], [
          "a",
          s.particle.a,
        ]]
      ) {
        trace[name].push(q.value);
        trace[`${name}_radius`].push(q.radius);
      }
    };
    record(scene);
    const difference = (s) => s.particle.x.sub(target);
    const first = difference(scene);
    scene.tracker = {
      previous: first,
      began: scene.time,
      lastSure: side(first) ? { [side(first)]: scene.time } : {},
      roots: null,
    };

    const calculatorRoots = (s) => {
      if (s.tracker.roots === null) {
        try {
          s.tracker.roots = timesAtPosition(phase.x0, phase.v0, phase.a, target).map((t) =>
            phase.t0.add(t)
          );
        } catch (error) {
          if (!(error instanceof IndeterminateError)) throw error;
          s.tracker.roots = [];
        }
      }
      return s.tracker.roots;
    };

    const watchStep = (s, before) => {
      const noticed = [];
      for (const root of calculatorRoots(s)) {
        if (before.value < root.value && root.value <= s.time.value) {
          s.moments.push([root, [phasePosition(root), phaseVelocity(root)]]);
        }
      }
      const now = difference(s);
      const previous = s.tracker.previous.value;
      if (previous !== 0 && (now.value === 0 || now.value > 0 !== previous > 0)) {
        const cameFrom = previous > 0 ? 1 : -1;
        const occurrence = {
          number: s.occurrences.length + 1,
          noticed: s.time,
          states: [s.particle.x, s.particle.v],
          cameFrom,
          windowStart: s.tracker.lastSure[cameFrom] ?? s.tracker.began,
        };
        s.occurrences.push(occurrence);
        noticed.push(occurrence);
      }
      s.tracker.previous = now;
      const sure = side(now);
      if (sure) s.tracker.lastSure[sure] = s.time;
      return noticed;
    };

    const validate = (s) => {
      const x = phasePosition(s.time);
      const v = phaseVelocity(s.time);
      if (!(agrees(s.particle.x, x) && agrees(s.particle.v, v))) {
        throw new ValidationError(
          `Ball at t = ${s.time}: simulated x = ${s.particle.x}, v = ${s.particle.v}; ` +
            `calculator x = ${x}, v = ${v}: the declared error ranges do not overlap`,
        );
      }
      s.validatedSteps += 1;
    };

    const step = (s) => {
      const before = s.time;
      s.particle.step(dt);
      s.stepsInEpoch += 1;
      s.time = s.epoch.add(dt.mul(s.stepsInEpoch));
      const noticed = watchStep(s, before);
      validate(s);
      if (!s.ahead) record(s);
      return noticed;
    };

    const copy = (s) => ({
      ...s,
      particle: new Particle1D(s.particle.x, s.particle.v, s.particle.a),
      moments: s.moments.slice(),
      occurrences: s.occurrences.slice(),
      tracker: { ...s.tracker, lastSure: { ...s.tracker.lastSure } },
      ahead: true,
    });

    let occurrence = null;
    for (let i = 0; i < RUN_STEP_LIMIT && occurrence === null; i += 1) {
      const noticed = step(scene);
      if (noticed.length) occurrence = noticed[0];
    }
    if (occurrence === null) throw new PyValueError("the watch was never answered");

    // _finish: the window from the last boundary surely on the side the event came
    // from to the first surely on the other, a copy running ahead to find the second.
    let start = 0;
    for (let i = trace.time.length - 1; i >= 0; i -= 1) {
      if (trace.time[i] <= occurrence.windowStart.value) {
        start = i;
        break;
      }
    }
    const past = [];
    for (let i = start; i < trace.time.length; i += 1) {
      past.push([
        new Quantity(trace.x[i], METRE, trace.x_radius[i]),
        new Quantity(trace.v[i], METRE_PER_SECOND, trace.v_radius[i]),
        new Quantity(trace.a[i], METRE_PER_SECOND_SQUARED, trace.a_radius[i]),
      ]);
    }
    const toward = -occurrence.cameFrom;
    const ahead = copy(scene);
    const future = [];
    const futureTimes = [];
    let endTime = side(difference(scene)) === toward ? scene.time : null;
    for (let i = 0; i < LOOKAHEAD_STEP_LIMIT; i += 1) {
      if (endTime !== null && ahead.moments.length >= occurrence.number) break;
      step(ahead);
      if (endTime === null) {
        future.push([ahead.particle.x, ahead.particle.v, ahead.particle.a]);
        futureTimes.push(ahead.time);
        if (side(difference(ahead)) === toward) endTime = ahead.time;
      }
    }
    const calculator = ahead.moments.length >= occurrence.number
      ? ahead.moments[occurrence.number - 1]
      : null;
    const result = {
      occurrence,
      trace,
      future,
      futureTimes,
      validatedSteps: ahead.validatedSteps, // the copy carries the scene's count forward
      steps: scene.stepsInEpoch,
      window: null,
      stateWindow: null,
      calculator: calculator ? calculator[0] : null,
      calculatorState: calculator ? calculator[1] : null,
      validated: null,
      reason: "",
    };
    if (endTime === null) {
      result.reason = "the window did not close within the lookahead";
    } else {
      result.window = between(occurrence.windowStart, endTime);
      const states = past.concat(future);
      const steepest = hull(states.map(([, , acceleration]) => acceleration.abs())).upper;
      const bulge = new Quantity(steepest, METRE_PER_SECOND_SQUARED).mul(dt).mul(dt).div(8.0);
      result.stateWindow = [
        hull(states.map(([x]) => x)).widenedBy(bulge),
        hull(states.map(([, v]) => v)),
      ];
      result.bulge = bulge;
    }
    // _verdict
    if (result.window === null) {
      result.validated = null;
    } else if (result.calculator === null) {
      [result.validated, result.reason] = [false, "the calculator has no such moment"];
    } else if (!agrees(result.window, result.calculator)) {
      [result.validated, result.reason] = [
        false,
        "the calculator's moment lies outside the proven window",
      ];
    } else if (!agrees(result.stateWindow[0], result.calculatorState[0])) {
      [result.validated, result.reason] = [false, "obj1's position lies outside its range"];
    } else if (!agrees(result.stateWindow[1], result.calculatorState[1])) {
      [result.validated, result.reason] = [false, "obj1's velocity lies outside its range"];
    } else {
      [result.validated, result.reason] = [true, ""];
    }
    return result;
  }

  root.PhysicsQuantity = Object.freeze({
    // errors
    PyError,
    PyTypeError,
    PyValueError,
    PyArithmeticError,
    ZeroDivisionError,
    OverflowError,
    DimensionError,
    IndeterminateError,
    ValidationError,
    // binary64
    UNIT_ROUNDOFF,
    GROWTH,
    SHRINK,
    TINY,
    SPLITTER,
    SAFE_LOW,
    SAFE_HIGH,
    nextafter,
    ulp,
    decompose,
    ratioToDouble,
    exactDecimal,
    floatHex,
    pyRepr,
    pyFormatG,
    // the arithmetic
    twoSum,
    twoProduct,
    roundingOfProduct,
    cornerLow,
    cornerHigh,
    halfUlp,
    up,
    down,
    productUp,
    Dimension,
    DIMENSIONLESS,
    METRE,
    SECOND,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    KILOGRAM,
    Quantity,
    require,
    sqrt,
    agrees,
    between,
    pow2,
    parseDecimal,
    floatFromText,
    representationGap,
    decimal,
    quoted,
    // motion
    Particle1D,
    positionAt,
    velocityAt,
    timesAtPosition,
    realRoots,
    watchedFall,
  });
})(globalThis);
