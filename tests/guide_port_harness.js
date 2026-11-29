/*
 * Runs the guide's JavaScript port of the engine's arithmetic (docs/lab/guide/quantity.js)
 * on cases read as JSON from standard input, and writes each result as JSON, every
 * float as Python's float.hex() would write it. tests/test_guide.py makes the cases,
 * works out the engine's own answers in Python, runs this under Deno and compares
 * the two bit for bit:
 *
 *     deno run --no-lock tests/guide_port_harness.js < cases.json
 */
import "../docs/lab/guide/quantity.js";

const Q = globalThis.PhysicsQuantity;
const hex = Q.floatHex;

function dimension([length, time]) {
  return new Q.Dimension(length, time);
}

function quantity(spec) {
  return new Q.Quantity(spec.v, dimension(spec.d), spec.r);
}

/** A Quantity, or the plain number a case gives instead. */
function operand(spec) {
  return typeof spec === "number" ? spec : quantity(spec);
}

function figure(q) {
  return [hex(q.value), hex(q.radius), String(q.dimension)];
}

const BINARY = {
  add: (a, b) => (a instanceof Q.Quantity ? a.add(b) : b.radd(a)),
  sub: (a, b) => (a instanceof Q.Quantity ? a.sub(b) : b.rsub(a)),
  mul: (a, b) => (a instanceof Q.Quantity ? a.mul(b) : b.rmul(a)),
  div: (a, b) => (a instanceof Q.Quantity ? a.div(b) : b.rdiv(a)),
};

function fall(spec) {
  const result = Q.watchedFall({
    x0: Q.decimal(spec.x0, Q.METRE),
    v0: Q.decimal(spec.v0, Q.METRE_PER_SECOND),
    a: Q.decimal(spec.a, Q.METRE_PER_SECOND_SQUARED),
    dt: Q.decimal(spec.dt, Q.SECOND),
    target: new Q.Quantity(0.0, Q.METRE),
  });
  const { occurrence } = result;
  const trace = {};
  for (const [name, values] of Object.entries(result.trace)) trace[name] = values.map(hex);
  return {
    noticed: figure(occurrence.noticed),
    states: occurrence.states.map(figure),
    window_start: figure(occurrence.windowStart),
    window: result.window && figure(result.window),
    state_windows: result.stateWindow && result.stateWindow.map(figure),
    calculator: result.calculator && figure(result.calculator),
    calculator_states: result.calculatorState && result.calculatorState.map(figure),
    validated: result.validated,
    reason: result.reason,
    trace,
  };
}

function run(c) {
  switch (c.kind) {
    case "binary":
      return figure(BINARY[c.op](operand(c.a), operand(c.b)));
    case "sqrt":
      return figure(Q.sqrt(quantity(c.a)));
    case "neg":
      return figure(quantity(c.a).neg());
    case "abs":
      return figure(quantity(c.a).abs());
    case "pow":
      return figure(quantity(c.a).pow(c.n));
    case "bounds": {
      const q = quantity(c.a);
      return [hex(q.lower), hex(q.upper)];
    }
    case "widened":
      return figure(quantity(c.a).widenedBy(quantity(c.b)));
    case "text": {
      const q = quantity(c.a);
      return [String(q), q.repr()];
    }
    case "float":
      return hex(quantity(c.a).toFloat());
    case "dimension": {
      let d = dimension(c.d);
      for (const [op, other] of c.steps) {
        if (op === "mul") d = d.mul(dimension(other));
        else if (op === "div") d = d.div(dimension(other));
        else d = d.pow(other);
      }
      let root;
      try {
        root = String(d.root());
      } catch (error) {
        root = error.name;
      }
      return [String(d), root];
    }
    case "decimal":
      return figure(Q.decimal(c.text, dimension(c.d)));
    case "decimal_difference":
      return figure(Q.decimal(c.text, dimension(c.d)).sub(Q.decimal(c.other, dimension(c.d))));
    case "quoted":
      return figure(Q.quoted(c.text, dimension(c.d)));
    case "agrees":
      return Q.agrees(quantity(c.a), quantity(c.b));
    case "between":
      return figure(Q.between(quantity(c.a), quantity(c.b)));
    case "roots":
      return Q.timesAtPosition(quantity(c.x0), quantity(c.v0), quantity(c.a), quantity(c.x)).map(
        figure,
      );
    case "steps": {
      const particle = new Q.Particle1D(quantity(c.x0), quantity(c.v0), quantity(c.a));
      const dt = quantity(c.dt);
      for (let i = 0; i < c.n; i += 1) particle.step(dt);
      return [figure(particle.x), figure(particle.v)];
    }
    case "fall":
      return fall(c);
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
