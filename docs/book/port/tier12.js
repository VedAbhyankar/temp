/*
 * Tier 12's systems small enough to count, and Einstein's count of atoms, ported line for
 * line from Python to JavaScript for the book's applets: the logarithm of a whole number of
 * any size with a proven range, Einstein's solid counted exactly, two solids that trade
 * quanta, Ehrenfest's urns, Kac's ring, and Einstein's relation read backwards.
 *
 * Sources: engine/tier12_thermodynamics/exponential.py (LN2, _log_at, log_of_whole),
 * counting.py (einstein_multiplicity, entropy, pair_table, EinsteinPair, Urns,
 * KacRing), brownian.py (drag_coefficient, diffusion_constant, mean_square without the
 * grain's memory, avogadro).
 *
 * A count is a BigInt, held exactly as Python's int is. The random numbers a hop or a draw
 * takes come from outside, as the engine's come from the simulation's stream (A12.18): an
 * applet passes its own seeded stream, the test passes the engine's.
 *
 * Each operation is the engine's, done in the same order on the same operands, so it gives
 * the same bits. tests/test_book.py holds it to that under Deno.
 *
 * Loads as a classic script after quantity.js, or as a module; it sets
 * globalThis.PhysicsTier12.
 */
"use strict";

(function (root) {
  const Q = root.PhysicsQuantity;
  const { Quantity } = Q;
  // ln 2 to the nearest binary64 number, within its radius 2^-55 of the exact value (A12.61)
  const LN2 = new Quantity(0.6931471805599453, Q.DIMENSIONLESS, 2 ** -55);
  const NEGLIGIBLE = 2 ** -64; // a series stops at the first term below this share
  const SQRT_HALF = 0.7071067811865476;
  const F64 = new Float64Array(1);
  const U32 = new Uint32Array(F64.buffer);
  const HI = new Uint8Array(new Uint16Array([1]).buffer)[0] === 1 ? 1 : 0; // little-endian

  /** math.frexp for a positive normal double: [m, e] with x = m 2^e, m in [0.5, 1). */
  function frexp(x) {
    F64[0] = x;
    const biased = (U32[HI] >>> 20) & 0x7ff;
    U32[HI] = (U32[HI] & 0x800fffff) | (1022 << 20);
    return [F64[0], biased - 1022];
  }

  /** ln a at a positive binary64 number a, as a proven range (A12.61). */
  function logAt(a) {
    let [m, e] = frexp(a);
    if (m < SQRT_HALF) {
      m = 2.0 * m;
      e -= 1;
    }
    const s = new Quantity(m).sub(1.0).div(new Quantity(m).add(1.0)); // |s| < 0.172
    const square = s.mul(s);
    let total = s;
    let oddPower = s;
    let k = 0;
    let term;
    for (;;) {
      k += 1;
      oddPower = oddPower.mul(square);
      term = oddPower.div(2 * k + 1);
      if (term.abs().upper < NEGLIGIBLE) break;
      total = total.add(term);
    }
    // A12.61: the terms left out sum to under twice the first
    return total.widenedBy(term.abs().rmul(2.0)).rmul(2.0).add(LN2.rmul(e));
  }

  function bitLength(n) {
    return n === 0n ? 0 : n.toString(2).length;
  }

  /** ln n for a whole number n >= 1 of any size, a BigInt, with its proven range (A12.61). */
  function logOfWhole(n) {
    if (typeof n !== "bigint" || n < 1n) {
      throw new Q.PyValueError(`a count of arrangements is a whole number from 1, not ${String(n)}`);
    }
    const shift = Math.max(bitLength(n) - 53, 0);
    const top = n >> BigInt(shift); // n = top 2^shift + rest
    if (shift === 0) return logAt(Number(top));
    return Q.between(logAt(Number(top)), logAt(Number(top + 1n))).add(LN2.rmul(shift));
  }

  /** C(n, k) exactly, as Python's math.comb. */
  function comb(n, k) {
    let made = 1n;
    for (let i = 1n; i <= k; i += 1n) made = (made * (n - k + i)) / i;
    return made;
  }

  /** Omega(N, q) = C(q + N - 1, q): the ways N oscillators hold q quanta, exact (A12.77). */
  function einsteinMultiplicity(oscillators, quanta) {
    if (oscillators < 1 || quanta < 0) { // A12.77
      throw new Q.PyValueError(`a solid of ${oscillators} oscillators cannot hold ${quanta} quanta`);
    }
    return comb(BigInt(quanta + oscillators - 1), BigInt(quanta));
  }

  /** S/k = ln Omega, with its proven range. */
  const entropy = (count) => logOfWhole(count);

  /** [[q_A, Omega_A Omega_B]] for every share of the quanta, exact (A12.77). */
  function pairTable(first, second, quanta) {
    const table = [];
    for (let q = 0; q <= quanta; q += 1) {
      table.push([q, einsteinMultiplicity(first, q) * einsteinMultiplicity(second, quanta - q)]);
    }
    return table;
  }

  const pick = (u, count) => Math.min(Math.trunc(u * count), count - 1);

  /** Two Einstein solids in contact; oscillators 0 to N_A - 1 are the first's (A12.77). */
  class EinsteinPair {
    constructor(first, second, quantaFirst, quantaSecond) {
      if (first < 1 || second < 1 || quantaFirst < 0 || quantaSecond < 0) { // A12.77
        throw new Q.PyValueError("each solid has an oscillator and 0 or more quanta");
      }
      this.first = first;
      this.second = second;
      this.levels = new Array(first + second).fill(0);
      for (let k = 0; k < quantaFirst; k += 1) this.levels[k % first] += 1;
      for (let k = 0; k < quantaSecond; k += 1) this.levels[first + (k % second)] += 1;
      this.quanta = quantaFirst + quantaSecond;
      this.quantaFirst = quantaFirst;
    }

    /** One offered hop; uniform: a function giving numbers in [0, 1) (A12.18). */
    hop(uniform) {
      const count = this.levels.length;
      const giver = pick(uniform(), count);
      const taker = pick(uniform(), count);
      if (this.levels[giver] === 0 || giver === taker) return;
      this.levels[giver] -= 1;
      this.levels[taker] += 1;
      this.quantaFirst += (taker < this.first ? 1 : 0) - (giver < this.first ? 1 : 0);
    }

    multiplicity() {
      return einsteinMultiplicity(this.first, this.quantaFirst) *
        einsteinMultiplicity(this.second, this.quanta - this.quantaFirst);
    }
  }

  /** Ehrenfest's two urns: which urn (0 or 1) each ball is in. */
  class Urns {
    constructor(count, inFirst) {
      if (!(inFirst >= 0 && inFirst <= count)) { // A12.77
        throw new Q.PyValueError(`${inFirst} balls in the first urn of ${count}`);
      }
      this.places = new Array(inFirst).fill(0).concat(new Array(count - inFirst).fill(1));
      this.inFirst = inFirst;
    }

    /** One ball, chosen at random, changes urn (A12.18). */
    tick(uniform) {
      const ball = pick(uniform(), this.places.length);
      this.inFirst += this.places[ball] ? 1 : -1;
      this.places[ball] ^= 1;
    }

    multiplicity() {
      return comb(BigInt(this.places.length), BigInt(this.inFirst));
    }
  }

  /** Kac's ring: colours (0 white, 1 black) on N sites; edge k joins site k to k + 1 (A12.78). */
  class KacRing {
    constructor(colours, marked) {
      this.colours = colours.slice();
      this.marked = marked.map(Boolean);
      if (this.colours.length !== this.marked.length || this.colours.length < 2) { // A12.78
        throw new Q.PyValueError("a ring has as many edges as sites, and at least two");
      }
      this.direction = 1;
      this.ticks = 0;
    }

    /** Every ball one site on in the present direction; exact, integer arithmetic. */
    tick() {
      const n = this.colours.length;
      const c = this.colours;
      const m = this.marked;
      const made = new Array(n);
      if (this.direction > 0) {
        for (let k = 0; k < n; k += 1) made[k] = c[(k - 1 + n) % n] ^ m[(k - 1 + n) % n];
      } else {
        for (let k = 0; k < n; k += 1) made[k] = c[(k + 1) % n] ^ m[k];
      }
      this.colours = made;
      this.ticks += this.direction;
    }

    /** Every ball's motion turned round: the next ticks undo the last ones (A12.78). */
    reverse() {
      this.direction = -this.direction;
    }

    /** (black - white) / N. */
    difference() {
      let black = 0;
      for (const c of this.colours) black += c;
      return (2 * black - this.colours.length) / this.colours.length;
    }
  }

  /** zeta = 6 pi eta a: Stokes's drag on a slow sphere (A12.85). */
  function dragCoefficient(viscosity, radius) {
    if (viscosity <= 0.0 || radius <= 0.0) { // A12.85
      throw new Q.PyValueError(
        `a viscosity and a radius above zero, not ${Q.pyRepr(viscosity)}, ${Q.pyRepr(radius)}`,
      );
    }
    return 6.0 * Math.PI * viscosity * radius;
  }

  /** D = k T / zeta: Einstein's relation (A12.86). */
  function diffusionConstant(temperature, drag, boltzmann) {
    if (temperature <= 0.0 || drag <= 0.0) { // A12.86
      throw new Q.PyValueError(
        `a temperature and a drag above zero, not ${Q.pyRepr(temperature)}, ${Q.pyRepr(drag)}`,
      );
    }
    return boltzmann * temperature / drag;
  }

  /** <r^2> = 2 d D t: the walk's mean square in d axes. */
  const meanSquare = (axes, diffusion, time) => 2.0 * axes * diffusion * time;

  /** N_A = R T t / (3 pi eta a <x^2>): Einstein's relation solved for the count (A12.86). */
  function avogadro(gasConstant, temperature, viscosity, radius, time, axisMeanSquare) {
    if (axisMeanSquare <= 0.0) { // A12.86: a grain that moved
      throw new Q.PyValueError(`a mean square above zero, not ${Q.pyRepr(axisMeanSquare)}`);
    }
    return gasConstant * temperature * time / (3.0 * Math.PI * viscosity * radius * axisMeanSquare);
  }

  root.PhysicsTier12 = Object.freeze({
    LN2,
    logOfWhole,
    entropy,
    einsteinMultiplicity,
    pairTable,
    EinsteinPair,
    Urns,
    KacRing,
    dragCoefficient,
    diffusionConstant,
    meanSquare,
    avogadro,
  });
})(globalThis);
