/*
 * Runs the book's ports of later tiers' arithmetic (docs/book/port/tier1.js,
 * tier7.js, tier9.js, tier11a.js, tier11c.js and tier12.js, on docs/lab/guide/quantity.js) on cases read as JSON from standard input,
 * and writes each result as JSON, every float as Python's float.hex() would write it.
 * tests/test_book.py makes the cases, works out the engine's own answers in Python,
 * runs this under Deno and compares the two bit for bit:
 *
 *     deno run --no-lock tests/book_port_harness.js < cases.json
 */
import "../docs/lab/guide/quantity.js";
import "../docs/book/port/tier1.js";
import "../docs/book/port/tier7.js";
import "../docs/book/port/tier9.js";
import "../docs/book/port/tier11a.js";
import "../docs/book/port/tier11c.js";
import "../docs/book/port/tier12.js";

const Q = globalThis.PhysicsQuantity;
const V = globalThis.PhysicsTier1;
const C = globalThis.PhysicsTier7;
const N = globalThis.PhysicsTier9;
const M = globalThis.PhysicsTier11a;
const T = globalThis.PhysicsTier12;
const F = globalThis.PhysicsTier11c;
const hex = Q.floatHex;

const dimension = ([length, time, mass = 0]) => new Q.Dimension(length, time, mass);
// A spec with "lo" and "hi" carries its exact ends (test_book.spec_ends); otherwise value and radius.
const quantity = (spec) => (spec.lo === undefined
  ? new Q.Quantity(spec.v, dimension(spec.d), spec.r)
  : Q.Quantity.fromEnds(spec.v, spec.lo, spec.hi, dimension(spec.d)));
const vector = (specs) => new V.Vector(...specs.map(quantity));
const figure = (q) => [hex(q.value), hex(q.radius), String(q.dimension)];
const arrow = (v) => v.components.map(figure);

/** A moving body's inverses from its mass and moment of inertia, or a static body's. */
const body = (spec) => (spec === null ? C.STATIC : C.moving(quantity(spec.m), quantity(spec.i)));

function contact(c) {
  // a: the first body (static or moving), b: the second, moving; one point, normal n
  const state = { b: [vector(c.vb), quantity(c.wb), null, null] };
  const a = body(c.a);
  const b = body(c.b);
  state.b[2] = b.inverseMass;
  state.b[3] = b.inverseInertia;
  if (c.a !== null) state.a = [vector(c.va), quantity(c.wa), a.inverseMass, a.inverseInertia];
  const normal = vector(c.n);
  const rnA = C.leverArm(false, vector(c.ra), normal);
  const rnB = C.leverArm(c.disc, vector(c.rb), normal);
  const point = { a: "a", b: "b", normal, rnA, rnB, reaction: c.reaction };  // λ, as _points gives it (A4.3)
  const k = C.inverseEffectiveMass(a, b, rnA, rnB, point.reaction);
  const before = C.closingSpeed(state, point);
  const j = C.impulse(before, k, quantity(c.e));
  C.applyImpulse(state, point, j);
  const after = C.closingSpeed(state, point);
  const out = { k: figure(k), rn: [figure(rnA), figure(rnB)], before: figure(before), j: figure(j) };
  out.after = figure(after);
  out.vb = arrow(state.b[0]);
  out.wb = figure(state.b[1]);
  if (state.a) {
    out.va = arrow(state.a[0]);
    out.wa = figure(state.a[1]);
  }
  out.kinetic = figure(C.kinetic(quantity(c.b.m), state.b[0]));
  return out;
}

/** A charge's path from its JSON: at rest, uniform, stopping or starting (port/tier11c.js). */
function path(p) {
  if (p.kind === "rest") return F.Rest(p.place);
  if (p.kind === "uniform") return F.Uniform(p.place, p.v, p.t0);
  if (p.kind === "stopping") return F.Stopping(p.place, p.v, p.duration);
  return F.Starting(p.place, p.v, p.duration);
}

function run(c) {
  switch (c.kind) {
    case "log_whole":
      return figure(T.logOfWhole(BigInt(c.n)));
    case "multiplicity":
      return String(T.einsteinMultiplicity(c.oscillators, c.quanta));
    case "pair_table":
      return T.pairTable(c.first, c.second, c.quanta).map(([q, w]) => [q, String(w)]);
    case "hops": {
      const pair = new T.EinsteinPair(c.first, c.second, c.qa, c.qb);
      const draws = c.uniforms.slice();
      const uniform = () => draws.shift();
      const states = [];
      for (let k = 0; k < c.n; k += 1) {
        pair.hop(uniform);
        states.push(pair.quantaFirst);
      }
      return [states, pair.levels, String(pair.multiplicity())];
    }
    case "urns": {
      const urns = new T.Urns(c.count, c.in_first);
      const draws = c.uniforms.slice();
      const states = [];
      for (let k = 0; k < c.n; k += 1) {
        urns.tick(() => draws.shift());
        states.push(urns.inFirst);
      }
      return [states, String(urns.multiplicity())];
    }
    case "kac": {
      const ring = new T.KacRing(c.colours, c.marked);
      const out = [];
      for (let k = 0; k < c.n; k += 1) {
        if (c.reverse_at === k) ring.reverse();
        ring.tick();
        out.push(hex(ring.difference()));
      }
      return [out, ring.colours, ring.ticks];
    }
    case "brownian": {
      const drag = T.dragCoefficient(c.eta, c.a);
      const d = T.diffusionConstant(c.T, drag, c.k);
      return [hex(drag), hex(d), hex(T.meanSquare(c.axes, d, c.t)),
        hex(T.avogadro(c.R, c.T, c.eta, c.a, c.t, c.x2))];
    }
    case "lienard_wiechert": {
      const [E, B, tr] = F.lienardWiechert(c.q, path(c.path), c.x, c.t);
      return [E.map(figure), B.map(figure), figure(tr)];
    }
    case "heaviside":
      return F.heavisideField(c.q, c.present, c.v, c.x).map(figure);
    case "coulomb":
      return F.coulombField(c.q, c.present, c.x).map(figure);
    case "fsum":
      return hex(F.fsum(c.values));
    case "vector": {
      const a = vector(c.a);
      const b = c.b && vector(c.b);
      const ops = {
        add: () => arrow(a.add(b)),
        sub: () => arrow(a.sub(b)),
        neg: () => arrow(a.neg()),
        scale: () => arrow(a.mul(typeof c.s === "number" ? c.s : quantity(c.s))),
        rscale: () => arrow(a.rmul(typeof c.s === "number" ? c.s : quantity(c.s))),
        dot: () => figure(a.dot(b)),
        cross: () => { const made = a.cross(b); return made instanceof V.Vector ? arrow(made) : figure(made); },
        magnitude: () => figure(a.magnitude()),
        sizes: () => arrow(a.axisSizes()),
        widened: () => arrow(a.widenedBy(b)),
        agrees: () => V.agrees(a, b),
        text: () => [String(a), a.repr()],
        times_vector: () => arrow(a.mul(b)),
      };
      return ops[c.op]();
    }
    case "steps": {
      const p = new V.Particle(vector(c.x0), vector(c.v0), vector(c.a));
      const dt = quantity(c.dt);
      for (let i = 0; i < c.n; i += 1) p.step(dt);
      return [arrow(p.x), arrow(p.v)];
    }
    case "calculator": {
      const [x0, v0, a, t] = [vector(c.x0), vector(c.v0), vector(c.a), quantity(c.t)];
      return {
        x: arrow(V.positionAt(x0, v0, a, t)),
        v: arrow(V.velocityAt(v0, a, t)),
        times: V.timesAt(x0, v0, a, c.axis, quantity(c.value)).map(figure),
        relative: arrow(V.relativeVelocity(v0, V.velocityAt(v0, a, t))),
      };
    }
    case "agm":
      return figure(N.arithmeticGeometricMean(quantity(c.a), quantity(c.b)));
    case "elliptic_k":
      return figure(N.completeEllipticK(quantity(c.k)));
    case "pendulum_ratio":
      return figure(N.pendulumPeriodRatio(quantity(c.a)));
    case "angle": {
      const angle = quantity(c.a);
      return { sin: figure(V.sin(angle)), cos: figure(V.cos(angle)) };
    }
    case "degrees":
      return figure(V.degrees(quantity(c.a)));
    case "polar":
      return arrow(V.polar(quantity(c.l), quantity(c.a)));
    case "spherical":
      return arrow(V.spherical(quantity(c.l), quantity(c.e), quantity(c.az)));
    case "turned":
      return arrow(C.turned(vector(c.r), quantity(c.a)));
    case "inertia":
      return figure(C.boxInertia(quantity(c.w), quantity(c.h), quantity(c.m)));
    case "square":
      return figure(C.square(quantity(c.a)));
    case "push":
      return figure(C.push(quantity(c.a)));
    case "impulse":
      return figure(C.impulse(quantity(c.u), quantity(c.k), quantity(c.e)));
    case "contact":
      return contact(c);
    case "atan":
      return figure(M.atan(quantity(c.a)));
    case "boris_errors":
      return [figure(M.borisPhaseError(quantity(c.w))), figure(M.borisRadiusFactor(quantity(c.w)))];
    case "boris": {
      // k = (q/m)(dt/2) as a time, E as an acceleration, t = k B: the ampere cancels (port/tier11a.js)
      let x = vector(c.x);
      let v = vector(c.v);
      for (let n = 0; n < c.n; n += 1) [x, v] = M.borisStep(x, v, quantity(c.k), vector(c.e), quantity(c.t), quantity(c.dt));
      return [arrow(x), arrow(v)];
    }
    default:
      throw new Error(`no such case: ${c.kind}`);
  }
}

const cases = JSON.parse(await new Response(Deno.stdin.readable).text());
const results = cases.map((c) => {
  try {
    return { ok: run(c) };
  } catch (error) {
    if (!(error instanceof Q.PyError)) throw error;
    return { error: error.name, message: error.message };
  }
});
console.log(JSON.stringify(results));
