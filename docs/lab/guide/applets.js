/*
 * The guide's instruments. Every number they show is worked out by the port of the
 * engine's arithmetic (quantity.js, globalThis.PhysicsQuantity), and every claim that a
 * range holds an exact answer is checked here in exact fractions: each double decoded
 * into its sign, significand and exponent and rebuilt as a BigInt fraction, the exact
 * answer computed with no rounding at all, and compared with the range's ends.
 */
"use strict";

(function () {
  const Q = globalThis.PhysicsQuantity;
  const { Quantity, METRE, SECOND, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, DIMENSIONLESS } = Q;

  // --- exact fractions -------------------------------------------------------------------

  function gcd(a, b) {
    a = a < 0n ? -a : a;
    b = b < 0n ? -b : b;
    while (b) [a, b] = [b, a % b];
    return a;
  }

  class Rat {
    constructor(n, d = 1n) {
      if (d < 0n) {
        n = -n;
        d = -d;
      }
      const g = gcd(n, d) || 1n;
      this.n = n / g;
      this.d = d / g;
    }

    /** A double, exactly. */
    static of(x) {
      const { negative, mant, exp } = Q.decompose(x);
      const n = negative ? -mant : mant;
      return exp >= 0 ? new Rat(n << BigInt(exp)) : new Rat(n, 1n << BigInt(-exp));
    }

    /** A decimal as written, exactly. */
    static decimal(text) {
      const [significand, place] = Q.parseDecimal(text);
      return place >= 0
        ? new Rat(significand * 10n ** BigInt(place))
        : new Rat(significand, 10n ** BigInt(-place));
    }

    add(o) {
      return new Rat(this.n * o.d + o.n * this.d, this.d * o.d);
    }

    sub(o) {
      return new Rat(this.n * o.d - o.n * this.d, this.d * o.d);
    }

    mul(o) {
      return new Rat(this.n * o.n, this.d * o.d);
    }

    div(o) {
      return new Rat(this.n * o.d, this.d * o.n);
    }

    neg() {
      return new Rat(-this.n, this.d);
    }

    abs() {
      return this.n < 0n ? this.neg() : this;
    }

    cmp(o) {
      const left = this.n * o.d;
      const right = o.n * this.d;
      return left < right ? -1 : left > right ? 1 : 0;
    }

    sign() {
      return this.n < 0n ? -1 : this.n > 0n ? 1 : 0;
    }

    toNumber() {
      return Q.ratioToDouble(this.n < 0n, this.n < 0n ? -this.n : this.n, this.d);
    }

    /** Its decimal expansion: exact when it ends within `significant` digits, else cut with "…". */
    toDecimal(significant = 60) {
      const n = this.n < 0n ? -this.n : this.n;
      const whole = n / this.d;
      let rest = n % this.d;
      let fraction = "";
      let counted = whole === 0n ? 0 : whole.toString().length;
      while (rest !== 0n && counted < significant && fraction.length < 1200) {
        rest *= 10n;
        const digit = rest / this.d;
        rest %= this.d;
        fraction += digit.toString();
        if (counted > 0 || digit !== 0n) counted += 1;
      }
      const sign = this.n < 0n ? "-" : "";
      return `${sign}${whole}${fraction ? "." + fraction : ""}${rest !== 0n ? "…" : ""}`;
    }
  }

  const max = (a, b) => (a.cmp(b) >= 0 ? a : b);

  /** sqrt of a fraction, to about `bits` bits: for showing how wide a spread is, never for a check. */
  function sqrtApprox(r, bits = 160) {
    if (r.sign() <= 0) return new Rat(0n);
    const shift = BigInt(Math.max(0, bits * 2 - (r.n.toString(2).length - r.d.toString(2).length)));
    const scaled = (r.n << (shift + (shift % 2n))) / r.d;
    let x = 1n << BigInt(Math.ceil(scaled.toString(2).length / 2));
    for (;;) {
      const y = (x + scaled / x) >> 1n;
      if (y >= x) break;
      x = y;
    }
    return new Rat(x, 1n << ((shift + (shift % 2n)) / 2n));
  }

  /** Whether the exact fraction lies in [value - radius, value + radius]. */
  function holds(q, exact) {
    return exact.sub(Rat.of(q.value)).abs().cmp(Rat.of(q.radius)) <= 0;
  }

  // --- writing numbers ------------------------------------------------------------------

  const repr = Q.pyRepr;
  const short = (x, digits = 3) => Q.pyFormatG(x, digits);
  const unitText = (dimension) => (dimension.equals(DIMENSIONLESS) ? "" : ` ${dimension}`);

  function quantityText(q) {
    const unit = unitText(q.dimension);
    return q.radius
      ? `${repr(q.value)} ± ${short(q.radius)}${unit}`
      : `${repr(q.value)}${unit}, exact`;
  }

  function el(tag, attributes = {}, children = []) {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(attributes)) {
      if (name === "class") node.className = value;
      else if (name === "text") node.textContent = value;
      else node.setAttribute(name, value);
    }
    for (const child of [].concat(children)) {
      if (child === null || child === undefined || child === false) continue;
      node.append(child instanceof Node ? child : document.createTextNode(String(child)));
    }
    return node;
  }

  function verdict(ok, yes, no) {
    return el("span", { class: `verdict ${ok ? "ok" : "no"}`, text: ok ? `${yes} ✓` : `${no} ✗` });
  }

  function refusal(error) {
    if (!(error instanceof Q.PyError)) throw error;
    return el("p", { class: "refusal" }, [el("b", { text: `${error.name}: ` }), error.message]);
  }

  function readings(pairs) {
    const list = el("dl");
    for (const [term, value] of pairs) {
      if (value === null || value === undefined) continue;
      list.append(el("dt", { text: term }), el("dd", {}, value));
    }
    return list;
  }

  /** Python's float() of typed text, refused with a message when it is not a decimal. */
  function typedFloat(text, name) {
    try {
      return Q.floatFromText(text);
    } catch (error) {
      if (error instanceof Q.PyError) throw new Q.PyValueError(`${name}: ${error.message}`);
      throw error;
    }
  }

  // --- drawing ----------------------------------------------------------------------------

  const SVG = "http://www.w3.org/2000/svg";
  const redraws = [];

  function svg(tag, attributes = {}, text) {
    const node = document.createElementNS(SVG, tag);
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function onResize(draw) {
    redraws.push(draw);
    draw();
  }

  let pending = false;
  globalThis.addEventListener("resize", () => {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      for (const draw of redraws) draw();
    });
  });

  /**
   * A range drawn to scale in units of its radius: the band is value ± r, the ink tick the
   * value, the pink ticks exact values, placed by exact fractions.
   */
  function drawStrip(container, q, marks) {
    container.replaceChildren();
    const width = Math.max(container.clientWidth || 600, 280);
    const height = 86;
    const offsets = marks.map((mark) =>
      q.radius ? mark.at.sub(Rat.of(q.value)).div(Rat.of(q.radius)).toNumber() : 0
    );
    const reach = Math.min(Math.max(1.3, ...offsets.map((o) => Math.abs(o) * 1.12)), 4);
    const pad = 46;
    const x = (u) => pad + ((u + reach) / (2 * reach)) * (width - 2 * pad);
    const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height });
    const axisY = 52;
    root.append(
      svg("line", { class: "axis", x1: pad - 10, x2: width - pad + 10, y1: axisY, y2: axisY }),
    );
    if (q.radius) {
      root.append(
        svg("rect", {
          class: "band",
          x: x(-1),
          y: axisY - 11,
          width: x(1) - x(-1),
          height: 22,
          rx: 3,
        }),
      );
      for (const [u, label] of [[-1, "value − r"], [0, "value"], [1, "value + r"]]) {
        root.append(svg("text", { x: x(u), y: axisY + 28, "text-anchor": "middle" }, label));
      }
    } else {
      root.append(
        svg("text", { x: x(0), y: axisY + 28, "text-anchor": "middle" }, "value, exact: radius 0"),
      );
    }
    root.append(
      svg("line", { class: "value-tick", x1: x(0), x2: x(0), y1: axisY - 15, y2: axisY + 15 }),
    );
    marks.forEach((mark, i) => {
      const u = Math.max(-reach, Math.min(reach, offsets[i]));
      root.append(
        svg("line", { class: "truth-tick", x1: x(u), x2: x(u), y1: axisY - 20, y2: axisY + 11 }),
      );
      if (mark.label) {
        const anchor = u > reach * 0.6 ? "end" : u < -reach * 0.6 ? "start" : "middle";
        root.append(
          svg("text", { class: "label-strong", x: x(u), y: 18, "text-anchor": anchor }, mark.label),
        );
      }
    });
    container.append(root);
  }

  function niceTicks(low, high, count = 5) {
    const span = high - low || Math.abs(high) || 1;
    const raw = span / count;
    const power = 10 ** Math.floor(Math.log10(raw));
    const step = [1, 2, 2.5, 5, 10].map((m) => m * power).find((s) => s >= raw) || power * 10;
    const ticks = [];
    for (let t = Math.ceil(low / step) * step; t <= high + step * 1e-9; t += step) {
      ticks.push(Math.abs(t) < step * 1e-9 ? 0 : t);
    }
    return { ticks, step };
  }

  function tickLabel(t, step) {
    const decimals = Math.max(0, -Math.floor(Math.log10(step) + 1e-9));
    return t.toFixed(Math.min(decimals + 1, 8)).replace(/\.?0+$/, "") || "0";
  }

  /** A plot frame: axes, faint grid and tick labels; returns the scales. */
  function frame(root, box, xs, ys) {
    const { left, right, top, bottom } = box;
    const sx = (t) => left + ((t - xs[0]) / (xs[1] - xs[0])) * (right - left);
    const sy = (v) => bottom - ((v - ys[0]) / (ys[1] - ys[0])) * (bottom - top);
    const xt = niceTicks(xs[0], xs[1], Math.max(3, Math.round((right - left) / 90)));
    const yt = niceTicks(ys[0], ys[1], 4);
    for (const t of yt.ticks) {
      root.append(svg("line", { class: "grid", x1: left, x2: right, y1: sy(t), y2: sy(t) }));
      root.append(
        svg("text", { x: left - 6, y: sy(t) + 4, "text-anchor": "end" }, tickLabel(t, yt.step)),
      );
    }
    for (const t of xt.ticks) {
      root.append(
        svg("text", { x: sx(t), y: bottom + 16, "text-anchor": "middle" }, tickLabel(t, xt.step)),
      );
    }
    root.append(svg("line", { class: "axis", x1: left, x2: right, y1: bottom, y2: bottom }));
    root.append(svg("line", { class: "axis", x1: left, x2: left, y1: top, y2: bottom }));
    return { sx, sy };
  }

  // --- the opening example ------------------------------------------------------------

  function heroStrip() {
    const node = document.getElementById("hero-strip");
    if (!node) return;
    const total = new Quantity(0.1, SECOND).add(new Quantity(0.2, SECOND));
    const exact = Rat.of(0.1).add(Rat.of(0.2));
    onResize(() => drawStrip(node, total, [{ at: exact, label: "the exact sum" }]));
  }

  // --- (a) the dimension calculator -----------------------------------------------------

  const TOKEN =
    /\s*(?:(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|(sqrt|float|agrees)\b|([ms])(?![A-Za-z_])|(==|[-+*/^(),×÷·−]))/y;

  function tokens(text) {
    const found = [];
    TOKEN.lastIndex = 0;
    let at = 0;
    while (at < text.length) {
      if (/^\s*$/.test(text.slice(at))) break;
      TOKEN.lastIndex = at;
      const match = TOKEN.exec(text);
      if (!match) {
        const rest = text.slice(at).trim();
        throw new SyntaxError(
          `cannot read “${rest.slice(0, 12)}”: use numbers, m, s and + − * / ^ ( )`,
        );
      }
      at = TOKEN.lastIndex;
      if (match[1]) found.push({ kind: "number", text: match[1] });
      else if (match[2]) found.push({ kind: "name", text: match[2] });
      else if (match[3]) found.push({ kind: "unit", text: match[3] });
      else {
        const op = { "×": "*", "·": "*", "÷": "/", "−": "-" }[match[4]] || match[4];
        found.push({ kind: "op", text: op });
      }
    }
    found.push({ kind: "end", text: "" });
    return found;
  }

  function parse(text) {
    const list = tokens(text);
    let i = 0;
    const peek = (k = 0) => list[i + k];
    const take = () => list[i++];
    const isOp = (t, op) => t.kind === "op" && t.text === op;
    const expect = (op) => {
      if (!isOp(peek(), op)) {
        throw new SyntaxError(
          `expected “${op}”${peek().text ? ` before “${peek().text}”` : " at the end"}`,
        );
      }
      take();
    };

    function integer() {
      let sign = 1;
      if (isOp(peek(), "-")) {
        take();
        sign = -1;
      } else if (isOp(peek(), "+")) take();
      const t = take();
      if (t.kind !== "number") throw new SyntaxError("a power needs a number after ^");
      return { value: sign * Number(t.text), float: /[.eE]/.test(t.text) };
    }

    function unit() {
      let dimension = DIMENSIONLESS;
      let dividing = false;
      for (;;) {
        const t = take();
        let atom = t.text === "m" ? METRE : SECOND;
        if (isOp(peek(), "^")) {
          take();
          const power = integer();
          if (power.float) throw new SyntaxError("a unit's power is a whole number");
          atom = atom.pow(power.value);
        }
        dimension = dividing ? dimension.div(atom) : dimension.mul(atom);
        if (isOp(peek(), "/") && peek(1).kind === "unit") {
          take();
          dividing = true;
        } else if (peek().kind === "unit") {
          dividing = false;
        } else {
          return dimension;
        }
      }
    }

    function atom() {
      const t = peek();
      if (t.kind === "number") {
        take();
        let dimension = DIMENSIONLESS;
        if (peek().kind === "unit") dimension = unit();
        else if (isOp(peek(), "/") && peek(1).kind === "unit") {
          take();
          dimension = DIMENSIONLESS.div(unit());
        }
        return { type: "number", text: t.text, dimension };
      }
      if (t.kind === "unit") return { type: "number", text: "1", dimension: unit() };
      if (t.kind === "name") {
        take();
        expect("(");
        const args = [expression()];
        while (isOp(peek(), ",")) {
          take();
          args.push(expression());
        }
        expect(")");
        const wanted = t.text === "agrees" ? 2 : 1;
        if (args.length !== wanted) {
          throw new SyntaxError(`${t.text}() takes ${wanted} argument${wanted > 1 ? "s" : ""}`);
        }
        return { type: "call", name: t.text, args };
      }
      if (isOp(t, "(")) {
        take();
        const inside = expression();
        expect(")");
        return inside;
      }
      throw new SyntaxError(
        t.kind === "end" ? "the expression ends too soon" : `unexpected “${t.text}”`,
      );
    }

    function power() {
      const base = atom();
      if (isOp(peek(), "^")) {
        take();
        return { type: "power", base, exponent: integer() };
      }
      return base;
    }

    function unary() {
      if (isOp(peek(), "-")) {
        take();
        return { type: "negate", arg: unary() };
      }
      if (isOp(peek(), "+")) {
        take();
        return unary();
      }
      return power();
    }

    function term() {
      let left = unary();
      while (isOp(peek(), "*") || isOp(peek(), "/")) {
        const op = take().text;
        left = { type: "binary", op, left, right: unary() };
      }
      return left;
    }

    function sum() {
      let left = term();
      while (isOp(peek(), "+") || isOp(peek(), "-")) {
        const op = take().text;
        left = { type: "binary", op, left, right: term() };
      }
      return left;
    }

    function expression() {
      const left = sum();
      if (isOp(peek(), "==")) {
        take();
        return { type: "equals", left, right: sum() };
      }
      return left;
    }

    const tree = expression();
    if (peek().kind !== "end") throw new SyntaxError(`unexpected “${peek().text}”`);
    return tree;
  }

  const isQ = (v) => v instanceof Quantity;
  const noAttribute = (v, name) =>
    new Q.PyError(
      `'${typeof v === "boolean" ? "bool" : "float"}' object has no attribute '${name}'`,
    );

  function evaluate(node) {
    switch (node.type) {
      case "number":
        return Q.decimal(node.text, node.dimension);
      case "negate": {
        const v = evaluate(node.arg);
        return isQ(v) ? v.neg() : -v;
      }
      case "power": {
        const base = evaluate(node.base);
        const { value, float } = node.exponent;
        if (isQ(base)) {
          if (float) {
            throw new Q.PyTypeError(
              "unsupported operand type(s) for ** or pow(): 'Quantity' and 'float'",
            );
          }
          return base.pow(value);
        }
        return base ** value;
      }
      case "binary": {
        const a = evaluate(node.left);
        const b = evaluate(node.right);
        const method = {
          "+": ["add", "radd"],
          "-": ["sub", "rsub"],
          "*": ["mul", "rmul"],
          "/": ["div", "rdiv"],
        }[node.op];
        if (isQ(a)) return a[method[0]](b);
        if (isQ(b)) return b[method[1]](a);
        if (node.op === "/" && b === 0) throw new Q.ZeroDivisionError("float division by zero");
        return { "+": a + b, "-": a - b, "*": a * b, "/": a / b }[node.op];
      }
      case "equals": {
        const a = evaluate(node.left);
        const b = evaluate(node.right);
        if (isQ(a)) return a.equals(b);
        if (isQ(b)) return b.equals(a);
        return a === b;
      }
      case "call": {
        const args = node.args.map(evaluate);
        if (node.name === "float") return isQ(args[0]) ? args[0].toFloat() : args[0];
        for (const arg of args) {
          if (!isQ(arg)) {
            const error = noAttribute(arg, "dimension");
            error.name = "AttributeError";
            throw error;
          }
        }
        return node.name === "sqrt" ? Q.sqrt(args[0]) : Q.agrees(args[0], args[1]);
      }
      default:
        throw new Error(node.type);
    }
  }

  function exponents(dimension) {
    const parts = [];
    if (dimension.length) parts.push(`length ${dimension.length}`);
    if (dimension.time) parts.push(`time ${dimension.time}`);
    return parts.length ? `(${parts.join(", ")})` : "(none: a plain number)";
  }

  function dimensionCalculator() {
    const input = document.getElementById("dim-expr");
    const out = document.getElementById("dim-out");
    if (!input || !out) return;
    const run = () => {
      out.replaceChildren();
      let tree;
      try {
        tree = parse(input.value);
      } catch (error) {
        if (!(error instanceof SyntaxError)) throw error;
        out.append(el("p", { class: "note", text: `Cannot read this: ${error.message}.` }));
        return;
      }
      let value;
      try {
        value = evaluate(tree);
      } catch (error) {
        out.append(
          refusal(error),
          el("p", {
            class: "note",
            text: "Refused by the engine's own rule, as Python would refuse it.",
          }),
        );
        return;
      }
      if (isQ(value)) {
        out.append(
          el("p", { class: "big-result", text: quantityText(value) }),
          readings([
            ["dimension", `${value.dimension} ${exponents(value.dimension)}`],
            ["str()", String(value)],
            ["repr()", value.repr()],
            ["range", `${repr(value.lower)} to ${repr(value.upper)}`],
          ]),
        );
      } else if (typeof value === "boolean") {
        out.append(el("p", { class: "big-result", text: value ? "True" : "False" }));
      } else {
        out.append(
          el("p", { class: "big-result", text: `${repr(value)}` }),
          el("p", {
            class: "note",
            text: "A plain float: the only kind of quantity that becomes one is dimensionless.",
          }),
        );
      }
    };
    input.addEventListener("input", run);
    for (const chip of document.querySelectorAll("#applet-dimensions [data-expr]")) {
      chip.addEventListener("click", () => {
        input.value = chip.dataset.expr;
        run();
        input.focus();
      });
    }
    run();
  }

  // --- (b) TwoSum, step by step ---------------------------------------------------------

  function stepTable(rows) {
    const body = el("tbody");
    for (const [name, how, value, exact] of rows) {
      body.append(
        el("tr", {}, [
          el("th", { scope: "row", text: name }),
          el("td", { text: how }),
          el("td", { text: value }),
          el("td", { text: exact }),
        ]),
      );
    }
    const head = el(
      "thead",
      {},
      el(
        "tr",
        {},
        ["", "computed as", "value", "exactly"].map((h) => el("th", { scope: "col", text: h })),
      ),
    );
    return el("div", { class: "inst-table" }, el("table", {}, [head, body]));
  }

  function twoSumApplet() {
    const inputs = ["twosum-a", "twosum-b"].map((id) => document.getElementById(id));
    const out = document.getElementById("twosum-out");
    const strip = document.getElementById("twosum-strip");
    if (!out || inputs.includes(null)) return;
    let draw = () => {};
    const run = () => {
      out.replaceChildren();
      strip.replaceChildren();
      draw = () => {};
      let a;
      let b;
      try {
        a = typedFloat(inputs[0].value, "a");
        b = typedFloat(inputs[1].value, "b");
        const sum = new Quantity(a, SECOND).add(new Quantity(b, SECOND));
        const s = a + b;
        const t = s - a;
        const [, e] = Q.twoSum(a, b);
        const exact = Rat.of(a).add(Rat.of(b));
        const exactSE = Rat.of(s).add(Rat.of(e));
        const x = (v) => Rat.of(v).toDecimal(70);
        out.append(
          stepTable([
            ["a", "as typed", repr(a), x(a)],
            ["b", "as typed", repr(b), x(b)],
            ["s", "fl(a + b)", repr(s), x(s)],
            ["t", "s − a", repr(t), x(t)],
            ["", "s − t", repr(s - t), x(s - t)],
            ["", "a − (s − t)", repr(a - (s - t)), x(a - (s - t))],
            ["", "b − t", repr(b - t), x(b - t)],
            ["e", "(a − (s − t)) + (b − t)", repr(e), x(e)],
            ["a + b", "exact, in fractions", "", exact.toDecimal(70)],
            ["s + e", "exact, in fractions", "", exactSE.toDecimal(70)],
          ]),
          readings([
            ["s + e = a + b", verdict(exactSE.cmp(exact) === 0, "exactly", "not exactly")],
            ["the engine's sum", `${quantityText(sum)}  (radius = _up(|e|))`],
            ["exact a + b", verdict(holds(sum, exact), "inside the range", "outside the range")],
          ]),
        );
        draw = () => drawStrip(strip, sum, [{ at: exact, label: "exact a + b" }]);
      } catch (error) {
        out.append(refusal(error));
      }
      draw();
    };
    redraws.push(() => draw());
    for (const input of inputs) input.addEventListener("input", run);
    run();
  }

  // --- (c) error propagation -----------------------------------------------------------

  const OPERATIONS = {
    add: { symbol: "+", exact: (p, q) => p.add(q) },
    sub: { symbol: "−", exact: (p, q) => p.sub(q) },
    mul: { symbol: "×", exact: (p, q) => p.mul(q) },
    div: { symbol: "÷", exact: (p, q) => p.div(q) },
  };

  /** The radius formula's terms, recomputed in the engine's order from its primitives. */
  function radiusTerms(op, x, y) {
    const a = x.value;
    const ra = x.radius;
    if (op === "sqrt") {
      const s = Math.sqrt(a);
      const [p, e] = Q.twoProduct(s, s);
      const exact = e !== null && p === a && e === 0;
      let total = exact ? 0 : Q.halfUlp(s);
      const terms = [[exact ? "rounding: s × s = v exactly" : "rounding: _half_ulp(s)", total]];
      if (ra) {
        const spread = s > 0 ? ra / Q.down(s) : Q.nextafter(Math.sqrt(ra), Infinity);
        terms.push([s > 0 ? "r / _down(s)" : "√r, rounded up", spread]);
        total += spread;
      }
      return { terms, total };
    }
    const b = op === "sub" ? -y.value : y.value;
    const rb = y.radius;
    if (op === "add" || op === "sub") {
      const [, e] = Q.twoSum(a, b);
      return {
        terms: [["|e|, from TwoSum", Math.abs(e)], ["r_a", ra], ["r_b", rb]],
        total: Math.abs(e) + ra + rb,
      };
    }
    if (op === "mul") {
      const [p, e] = Q.twoProduct(a, b);
      const parts = [
        [
          e !== null ? "|e|, from TwoProduct" : "_half_ulp(p): outside Dekker's range",
          Q.roundingOfProduct(p, e),
        ],
        ["|a| · r_b", Q.productUp(Math.abs(a), rb)],
        ["|b| · r_a", Q.productUp(Math.abs(b), ra)],
        ["r_a · r_b", Q.productUp(ra, rb)],
      ];
      return { terms: parts, total: parts[0][1] + parts[1][1] + parts[2][1] + parts[3][1] };
    }
    const q = a / b;
    const [p, e] = Q.twoProduct(q, b);
    const exact = e !== null && p === a && e === 0;
    let total = exact ? 0 : Q.halfUlp(q);
    const terms = [[exact ? "rounding: q × b = a exactly" : "rounding: _half_ulp(q)", total]];
    if (ra || rb) {
      const spread = Q.productUp(Math.abs(b), ra) + Q.productUp(Math.abs(a), rb);
      const below = Q.down(Math.abs(b) * Q.down(Math.abs(b) - rb));
      terms.push(["(|b| r_a + |a| r_b) / _down(|b| _down(|b| − r_b))", spread / below]);
      total += spread / below;
    }
    return { terms, total };
  }

  /** The exact answers at the operands' range ends, and at their middles. */
  function corners(op, x, y) {
    const ends = (
      q,
    ) => [Rat.of(q.value).sub(Rat.of(q.radius)), Rat.of(q.value).add(Rat.of(q.radius))];
    if (op === "sqrt") {
      return {
        centre: Rat.of(x.value),
        points: ends(x).map((v, i) => ({ name: i ? "v + r" : "v − r", at: v })),
      };
    }
    const f = OPERATIONS[op].exact;
    const points = [];
    ends(x).forEach((p, i) =>
      ends(y).forEach((q, j) =>
        points.push({ name: `a ${i ? "+" : "−"} r_a, b ${j ? "+" : "−"} r_b`, at: f(p, q) })
      )
    );
    return { centre: f(Rat.of(x.value), Rat.of(y.value)), points };
  }

  /** Whether a root's range holds √v exactly: lower² ≤ v ≤ upper², lower cut at zero. */
  function rootHolds(q, v) {
    let low = Rat.of(q.value).sub(Rat.of(q.radius));
    if (low.sign() < 0) low = new Rat(0n);
    const high = Rat.of(q.value).add(Rat.of(q.radius));
    return low.mul(low).cmp(v) <= 0 && v.cmp(high.mul(high)) <= 0;
  }

  /** Every corner held, the exact spread, and the radius's excess over it in ulps. */
  function check(op, x, y, result) {
    const { centre, points } = corners(op, x, y);
    const value = Rat.of(result.value);
    let spread = new Rat(0n);
    let held = true;
    const rows = [];
    for (const point of [...points, { name: "the middles", at: centre }]) {
      const inside = op === "sqrt" ? rootHolds(result, point.at) : holds(result, point.at);
      held = held && inside;
      const exact = op === "sqrt" ? sqrtApprox(point.at) : point.at;
      if (point.name !== "the middles") {
        const base = op === "sqrt" ? sqrtApprox(centre) : centre;
        spread = max(spread, exact.sub(base).abs());
      }
      rows.push({
        ...point,
        exact,
        inside,
        offset: result.radius ? exact.sub(value).div(Rat.of(result.radius)).toNumber() : 0,
      });
    }
    const radius = Rat.of(result.radius);
    const ulp = Q.ulp(result.value);
    const excess = radius.sub(spread).toNumber() / ulp;
    const allowance = spread.mul(new Rat((1n << 40n) + 1n, 1n << 40n)).add(Rat.of(2 * ulp)).add(
      Rat.of(Q.TINY * 4),
    );
    const rounding = spread.add(Rat.of(Q.halfUlp(result.value)));
    return {
      rows,
      held,
      spread,
      excess,
      withinAllowance: radius.cmp(allowance) <= 0,
      ratio: rounding.sign() ? radius.div(rounding).toNumber() : null,
    };
  }

  function propagationApplet() {
    const ids = ["prop-a", "prop-ra", "prop-b", "prop-rb", "prop-op"];
    const [inA, inRa, inB, inRb, inOp] = ids.map((id) => document.getElementById(id));
    const out = document.getElementById("prop-out");
    const strip = document.getElementById("prop-strip");
    if (!out || !inOp) return;
    let draw = () => {};
    const run = () => {
      out.replaceChildren();
      strip.replaceChildren();
      draw = () => {};
      const op = inOp.value;
      for (const input of [inB, inRb]) input.disabled = op === "sqrt";
      try {
        const a = typedFloat(inA.value, "a");
        const ra = typedFloat(inRa.value, "r_a");
        const x = new Quantity(a, op === "sqrt" ? METRE.pow(2) : METRE, ra);
        let y = null;
        let result;
        if (op === "sqrt") {
          result = Q.sqrt(x);
        } else {
          y = new Quantity(typedFloat(inB.value, "b"), METRE, typedFloat(inRb.value, "r_b"));
          result = {
            add: () => x.add(y),
            sub: () => x.sub(y),
            mul: () => x.mul(y),
            div: () => x.div(y),
          }[op]();
        }
        const { terms, total } = radiusTerms(op, x, y);
        const checked = check(op, x, y, result);
        const termRows = el("tbody");
        for (const [name, value] of terms) {
          termRows.append(
            el("tr", {}, [el("th", { scope: "row", text: name }), el("td", { text: repr(value) })]),
          );
        }
        termRows.append(
          el("tr", {}, [
            el("th", { scope: "row", text: "sum, to nearest" }),
            el("td", { text: repr(total) }),
          ]),
        );
        termRows.append(
          el("tr", {}, [
            el("th", { scope: "row", text: "_up(sum): the radius" }),
            el("td", { text: repr(Q.up(total)) }),
          ]),
        );
        const cornerRows = el("tbody");
        for (const row of checked.rows) {
          cornerRows.append(
            el("tr", {}, [
              el("th", { scope: "row", text: row.name }),
              el("td", { text: (op === "sqrt" ? "≈ " : "") + row.exact.toDecimal(22) }),
              el("td", { text: `${row.offset >= 0 ? "+" : ""}${row.offset.toFixed(4)} r` }),
              el("td", {}, verdict(row.inside, "inside", "outside")),
            ]),
          );
        }
        const head = (cells) =>
          el("thead", {}, el("tr", {}, cells.map((h) => el("th", { scope: "col", text: h }))));
        out.append(
          el("p", { class: "big-result", text: quantityText(result) }),
          el("div", { class: "stack" }, [
            el("div", { class: "pane" }, [
              el("h4", { text: "The radius, term by term" }),
              el(
                "div",
                { class: "inst-table" },
                el("table", {}, [head(["term", "value"]), termRows]),
              ),
            ]),
            el("div", { class: "pane" }, [
              el("h4", { text: "Exact answers at the range ends" }),
              el(
                "div",
                { class: "inst-table" },
                el("table", {}, [head(["operands", "exact result", "from value", ""]), cornerRows]),
              ),
            ]),
          ]),
          readings([
            ["every exact answer", verdict(checked.held, "inside the range", "outside the range")],
            [
              "exact spread",
              `${
                short(checked.spread.toNumber(), 6)
              } (largest distance of a corner from the middles' answer)`,
            ],
            [
              "radius − spread",
              `${checked.excess.toFixed(3)} ulp of the value${
                op === "sqrt" && checked.ratio
                  ? `; the radius is ${
                    checked.ratio.toFixed(3)
                  } × (spread + ½ ulp): r/√v is up to twice the spread (§5)`
                  : ""
              }`,
            ],
            op === "sqrt" ? null : [
              "the engine's test",
              verdict(checked.withinAllowance, "within its allowance", "beyond its allowance"),
            ],
            [
              "recomputed radius",
              Q.up(total) === result.radius ? "matches the port's ✓" : "differs from the port's",
            ],
          ]),
        );
        draw = () =>
          drawStrip(strip, result, checked.rows.map((row) => ({ at: row.exact, label: "" })));
      } catch (error) {
        out.append(refusal(error));
      }
      draw();
    };
    redraws.push(() => draw());
    for (const input of [inA, inRa, inB, inRb]) input.addEventListener("input", run);
    inOp.addEventListener("change", run);
    run();
  }

  // --- (f) the property test, live -------------------------------------------------------

  function mulberry32(seed) {
    let a = seed >>> 0;
    return () => {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function propertyApplet() {
    const count = document.getElementById("propt-count");
    const seed = document.getElementById("propt-seed");
    const button = document.getElementById("propt-run");
    const out = document.getElementById("propt-out");
    if (!out || !button) return;
    let generation = 0;
    const run = () => {
      const mine = ++generation;
      const total = Number(count.value);
      const rng = mulberry32(Math.trunc(Number(seed.value) || 0));
      const draw = () => {
        const value = (rng() < 0.5 ? -1 : 1) * 10 ** (rng() * 60 - 30) * rng();
        const radius = rng() < 0.4 ? 0 : Math.abs(value) * 10 ** (rng() * 16 - 17);
        return [value, radius];
      };
      const names = ["add", "sub", "mul", "div", "sqrt"];
      const stats = Object.fromEntries(
        names.map((
          n,
        ) => [n, {
          cases: 0,
          held: 0,
          allowed: 0,
          refused: 0,
          worst: -Infinity,
          worstCase: null,
          ratio: 0,
        }]),
      );
      let done = 0;
      let failures = 0;
      const started = performance.now();
      const status = el("p", { class: "note", text: "Checking…" });
      out.replaceChildren(status);
      const batch = () => {
        if (mine !== generation) return;
        const stop = Math.min(total, done + 60);
        for (; done < stop; done += 1) {
          const op = names[Math.floor(rng() * names.length)];
          const [a, ra] = draw();
          const [b, rb] = draw();
          let x;
          let y = null;
          let result;
          const s = stats[op];
          try {
            if (op === "sqrt") {
              x = new Quantity(Math.abs(a), METRE.pow(2), ra);
              result = Q.sqrt(x);
            } else {
              x = new Quantity(a, METRE, ra);
              y = new Quantity(b, METRE, rb);
              result = {
                add: () => x.add(y),
                sub: () => x.sub(y),
                mul: () => x.mul(y),
                div: () => x.div(y),
              }[op]();
            }
          } catch (error) {
            if (!(error instanceof Q.PyError)) throw error;
            s.refused += 1; // a divisor that may be zero: the engine's test skips these
            continue;
          }
          const checked = check(op, x, y, result);
          s.cases += 1;
          if (checked.held) s.held += 1;
          else failures += 1;
          if (checked.withinAllowance) s.allowed += 1;
          if (checked.excess > s.worst) {
            s.worst = checked.excess;
            s.worstCase = { x, y, result };
          }
          if (checked.ratio) s.ratio = Math.max(s.ratio, checked.ratio);
        }
        status.textContent = `Checked ${done} of ${total}…`;
        if (done < total) {
          setTimeout(batch, 0);
          return;
        }
        const seconds = ((performance.now() - started) / 1000).toFixed(2);
        const held = names.reduce((n, k) => n + stats[k].held, 0);
        const cases = names.reduce((n, k) => n + stats[k].cases, 0);
        const refused = names.reduce((n, k) => n + stats[k].refused, 0);
        const body = el("tbody");
        for (const name of names) {
          const s = stats[name];
          const symbol = name === "sqrt" ? "√" : OPERATIONS[name].symbol;
          body.append(
            el("tr", {}, [
              el("th", { scope: "row", text: symbol }),
              el("td", { text: String(s.cases) }),
              el("td", {}, verdict(s.held === s.cases, `${s.held}`, `${s.held}`)),
              el("td", {
                text: !s.cases
                  ? ""
                  : name === "sqrt"
                  ? `radius ≤ ${s.ratio.toFixed(2)} × (spread + ½ ulp)`
                  : `${s.worst.toFixed(3)} ulp`,
              }),
              el("td", {
                text: name === "sqrt" ? "not in the test" : `${s.allowed} of ${s.cases}`,
              }),
            ]),
          );
        }
        const head = el(
          "thead",
          {},
          el(
            "tr",
            {},
            [
              "op",
              "cases",
              "ranges hold every exact corner",
              "worst radius − spread",
              "within the test's allowance",
            ].map((h) => el("th", { scope: "col", text: h })),
          ),
        );
        const worst =
          ["add", "sub", "mul", "div"].map((k) => stats[k]).filter((s) => s.worstCase).sort((
            p,
            q,
          ) => q.worst - p.worst)[0];
        out.replaceChildren(
          el("p", { class: "big-result" }, [
            `${held} of ${cases} `,
            verdict(failures === 0, "ranges hold the exact answer", "ranges miss it"),
          ]),
          el("div", { class: "inst-table" }, el("table", {}, [head, body])),
          el("p", {
            class: "note",
            text: "The engine's test allows a radius up to the exact spread times 1 + 2⁻⁴⁰, " +
              "plus two ulps of the result, plus 2⁻¹⁰⁷⁰. Where the spread is many ulps wide, " +
              "the radius formula's own upward rounding, relative to the spread, can pass two " +
              "ulps and stay inside that allowance. √ is not in the engine's test." +
              (refused ? ` ${refused} draws were refused (a divisor that may be zero).` : ""),
          }),
          worst
            ? el("p", {
              class: "note",
              text: `Widest excess over the exact spread among + − × ÷: ${
                quantityText(worst.worstCase.x)
              } and ${quantityText(worst.worstCase.y)} give ${
                quantityText(worst.worstCase.result)
              }. Checked in ${seconds} s.`,
            })
            : null,
        );
      };
      batch();
    };
    button.addEventListener("click", run);
    run();
  }

  // --- (d) decimals or floats ------------------------------------------------------------

  function decimalsApplet() {
    const [num, den, expect] = ["dec-num", "dec-den", "dec-expect"].map((id) =>
      document.getElementById(id)
    );
    const out = document.getElementById("dec-out");
    if (!out || !num) return;
    const pane = (title, children) =>
      el("div", { class: "pane readout" }, [el("h4", { text: title }), ...children]);
    const run = () => {
      out.replaceChildren();
      try {
        const speedText = num.value.trim();
        const rateText = den.value.trim();
        const timeText = expect.value.trim();
        const speed = Q.decimal(speedText, METRE_PER_SECOND);
        const rate = Q.decimal(rateText, METRE_PER_SECOND_SQUARED);
        const expected = Q.decimal(timeText, SECOND);
        const quotient = speed.div(rate);
        const decimalRatio = Rat.decimal(speedText).div(Rat.decimal(rateText));
        const fs = new Quantity(speed.value, METRE_PER_SECOND);
        const fr = new Quantity(rate.value, METRE_PER_SECOND_SQUARED);
        const fq = fs.div(fr);
        const floatRatio = Rat.of(fs.value).div(Rat.of(fr.value));
        const fe = new Quantity(expected.value, SECOND);
        const gap = (text, q) => Rat.decimal(text).sub(Rat.of(q.value)).abs().toDecimal(4);
        out.append(
          pane(`As decimals: decimal("${speedText}") / decimal("${rateText}")`, [
            readings([
              ["speed", `${quantityText(speed)}  (gap to binary: ${gap(speedText, speed)})`],
              ["rate", `${quantityText(rate)}  (gap: ${gap(rateText, rate)})`],
              ["time", quantityText(quotient)],
              ["exact ratio", decimalRatio.toDecimal(30)],
              ["", verdict(holds(quotient, decimalRatio), "inside", "outside")],
              [`agrees with ${timeText} s`, verdict(Q.agrees(quotient, expected), "yes", "no")],
            ]),
          ]),
          pane(
            `As floats: (${speedText} * METRE_PER_SECOND) / (${rateText} * METRE_PER_SECOND_SQUARED)`,
            [
              readings([
                ["speed", quantityText(fs)],
                ["rate", quantityText(fr)],
                ["time", quantityText(fq)],
                ["exact ratio of the floats", floatRatio.toDecimal(30)],
                ["", verdict(holds(fq, floatRatio), "inside", "outside")],
                [`agrees with ${timeText} s`, verdict(Q.agrees(fq, fe), "yes", "no")],
              ]),
              el("p", {
                class: "note",
                text:
                  "The float range is right about the floats: it holds their exact ratio. The floats are not the decimals, so their ratio is a different number.",
              }),
            ],
          ),
        );
      } catch (error) {
        out.append(refusal(error));
      }
    };
    for (const input of [num, den, expect]) input.addEventListener("input", run);
    run();
  }

  // --- (e) the ball drop ------------------------------------------------------------------

  const STEPS = ["0.2", "0.1", "0.05", "0.025", "0.01", "0.005", "0.002", "0.001", "0.0005"];

  function eulerApplet() {
    const slider = document.getElementById("euler-dt");
    const label = document.getElementById("euler-dt-text");
    const heightInput = document.getElementById("euler-height");
    const out = document.getElementById("euler-out");
    const wholeChart = document.getElementById("euler-chart-whole");
    const zoomChart = document.getElementById("euler-chart-zoom");
    const table = document.getElementById("euler-table");
    if (!out || !slider) return;
    let state = null;

    const run = () => {
      const dtText = STEPS[Number(slider.value)] || "0.1";
      label.textContent = `dt = ${dtText} s`;
      out.replaceChildren();
      table.replaceChildren();
      state = null;
      try {
        const heightText = heightInput.value.trim();
        const height = Q.decimal(heightText, METRE);
        if (!(height.value > 0 && height.value <= 1000)) {
          throw new Q.PyValueError("give a height above 0 m and at most 1000 m");
        }
        const g = Q.decimal("-9.8", METRE_PER_SECOND_SQUARED);
        const dt = Q.decimal(dtText, SECOND);
        const fall = Q.watchedFall({
          x0: height,
          v0: new Quantity(0.0, METRE_PER_SECOND),
          a: g,
          dt,
          target: new Quantity(0.0, METRE),
        });
        const { occurrence } = fall;
        const n = fall.steps;
        // Euler's own zero, t* = (dt + sqrt(dt^2 + 8h/|g|)) / 2, in the ported arithmetic.
        const tStar = dt.add(Q.sqrt(dt.mul(dt).add(height.mul(8.0).div(g.abs())))).div(2.0);
        const late = occurrence.noticed.sub(tStar);
        // The exact height at t = n dt, in fractions, against the particle's.
        const t = Rat.decimal(dtText).mul(new Rat(BigInt(n)));
        const exactX = Rat.decimal(heightText).add(
          Rat.decimal("-9.8").mul(t).mul(t).div(new Rat(2n)),
        );
        const x = occurrence.states[0];
        const trueError = Rat.of(x.value).sub(exactX).abs();
        const [xWindow, vWindow] = fall.stateWindow;
        const [xCalc, vCalc] = fall.calculatorState;
        out.append(
          readings([
            ["noticed", `t = ${quantityText(occurrence.noticed)}, at the end of step ${n}`],
            ["height then", quantityText(x)],
            ["proven window", `${repr(fall.window.lower)} s to ${repr(fall.window.upper)} s`],
            ["calculator", `t = ${quantityText(fall.calculator)}`],
            [
              "",
              verdict(
                Q.agrees(fall.window, fall.calculator),
                "inside the window",
                "outside the window",
              ),
            ],
            [
              "calculator's x, v",
              `${short(xCalc.value, 6)} m in ${short(xWindow.lower, 6)} to ${
                short(xWindow.upper, 6)
              } m; ${short(vCalc.value, 6)} m/s in ${short(vWindow.lower, 6)} to ${
                short(vWindow.upper, 6)
              } m/s`,
            ],
            [
              "verdict",
              verdict(fall.validated === true, "validated", fall.reason || "not validated"),
            ],
            [
              "every step",
              verdict(true, `${fall.validatedSteps} steps checked against the calculator`, ""),
            ],
            [
              "Euler's zero t*",
              `${quantityText(tStar)}; noticed ${short(late.value, 4)} s after it`,
            ],
            [
              "",
              verdict(
                late.value >= 0 && late.value < dt.value,
                "within [t*, t* + dt)",
                "outside [t*, t* + dt)",
              ),
            ],
            ["declared error", `${short(x.radius, 6)} m, the height's radius at step ${n}`],
            [
              "true error",
              `${
                short(trueError.toNumber(), 6)
              } m, from the exact height in fractions; ½|a|·t·dt = ${
                short(0.5 * 9.8 * t.toNumber() * dt.value, 6)
              } m`,
            ],
          ]),
        );
        state = { fall, dt: dt.value, h: height.value, n };
        table.append(stepsTable(fall));
      } catch (error) {
        out.append(refusal(error));
      }
      drawCharts();
    };

    const drawCharts = () => {
      wholeChart.replaceChildren();
      zoomChart.replaceChildren();
      if (!state) return;
      const { fall, h } = state;
      const samples = samplesOf(fall);
      const end = samples[samples.length - 1].t;
      const exactX = (t) => h - 4.9 * t * t;
      // the whole fall
      {
        const width = Math.max(wholeChart.clientWidth || 360, 260);
        const height = 240;
        const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height });
        const box = { left: 44, right: width - 10, top: 12, bottom: height - 26 };
        const low = Math.min(...samples.map((s) => s.x), 0);
        const { sx, sy } = frame(root, box, [0, end], [low - h * 0.04, h * 1.04]);
        root.append(
          svg("rect", {
            class: "window-band",
            x: sx(fall.window.lower),
            y: box.top,
            width: Math.max(2, sx(fall.window.upper) - sx(fall.window.lower)),
            height: box.bottom - box.top,
          }),
        );
        root.append(
          svg("line", { class: "ground", x1: box.left, x2: box.right, y1: sy(0), y2: sy(0) }),
        );
        const curve = [];
        for (let i = 0; i <= 120; i += 1) {
          const t = (end * i) / 120;
          curve.push(`${sx(t).toFixed(1)},${sy(exactX(t)).toFixed(1)}`);
        }
        root.append(svg("polyline", { class: "truth-line", points: curve.join(" ") }));
        if (samples.length <= 90) {
          for (const s of samples) {
            root.append(svg("circle", { class: "range-dot", cx: sx(s.t), cy: sy(s.x), r: 4 }));
          }
        } else {
          root.append(
            svg("polyline", {
              class: "range-line",
              points: samples.map((s) => `${sx(s.t).toFixed(1)},${sy(s.x).toFixed(1)}`).join(" "),
            }),
          );
        }
        wholeChart.append(root);
      }
      // at the ground
      {
        const width = Math.max(zoomChart.clientWidth || 360, 260);
        const height = 240;
        const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height });
        const box = { left: 58, right: width - 12, top: 14, bottom: height - 26 };
        const dt = state.dt;
        const t0 = fall.window.lower - dt;
        const t1 = fall.window.upper + dt;
        const near = samples.filter((s) => s.t >= t0 - dt * 1e-6 && s.t <= t1 + dt * 1e-6);
        const lows = near.map((s) => s.x - s.r).concat([exactX(t0), exactX(t1), 0]);
        const highs = near.map((s) => s.x + s.r).concat([exactX(t0), exactX(t1), 0]);
        const lo = Math.min(...lows);
        const hi = Math.max(...highs);
        const pad = (hi - lo) * 0.08 || 1;
        const { sx, sy } = frame(root, box, [t0, t1], [lo - pad, hi + pad]);
        root.append(
          svg("rect", {
            class: "window-band",
            x: sx(fall.window.lower),
            y: box.top,
            width: Math.max(2, sx(fall.window.upper) - sx(fall.window.lower)),
            height: box.bottom - box.top,
          }),
        );
        root.append(
          svg("line", { class: "ground", x1: box.left, x2: box.right, y1: sy(0), y2: sy(0) }),
        );
        const curve = [];
        for (let i = 0; i <= 100; i += 1) {
          const t = t0 + ((t1 - t0) * i) / 100;
          curve.push(`${sx(t).toFixed(1)},${sy(exactX(t)).toFixed(1)}`);
        }
        root.append(svg("polyline", { class: "truth-line", points: curve.join(" ") }));
        for (const s of near) {
          root.append(
            svg("line", {
              class: "error-bar",
              x1: sx(s.t),
              x2: sx(s.t),
              y1: sy(s.x - s.r),
              y2: sy(s.x + s.r),
            }),
          );
          root.append(svg("circle", { class: "range-dot", cx: sx(s.t), cy: sy(s.x), r: 4 }));
        }
        const tc = fall.calculator.value;
        root.append(svg("circle", { class: "truth-dot", cx: sx(tc), cy: sy(0), r: 5 }));
        root.append(
          svg("text", {
            class: "label-strong",
            x: sx(tc),
            y: sy(0) - 10,
            "text-anchor": sx(tc) > (box.left + box.right) / 2 ? "end" : "start",
          }, `calculator ${short(tc, 5)} s`),
        );
        const noticed = fall.occurrence.noticed.value;
        root.append(
          svg("text", { x: sx(noticed), y: box.bottom - 6, "text-anchor": "middle" }, "noticed"),
        );
        // hover: snap to the nearest step
        const cross = svg("line", {
          class: "crosshair",
          x1: 0,
          x2: 0,
          y1: box.top,
          y2: box.bottom,
          visibility: "hidden",
        });
        root.append(cross);
        const hit = svg("rect", {
          x: box.left,
          y: box.top,
          width: box.right - box.left,
          height: box.bottom - box.top,
          fill: "transparent",
          tabindex: 0,
          "aria-label": "Steps around the landing; the table below lists them",
        });
        root.append(hit);
        const tip = el("div", { class: "tooltip", hidden: "" });
        const show = (s) => {
          cross.setAttribute("x1", sx(s.t));
          cross.setAttribute("x2", sx(s.t));
          cross.setAttribute("visibility", "visible");
          tip.replaceChildren(
            el("b", { text: `${short(s.x, 6)} ± ${short(s.r, 2)} m` }),
            el("br"),
            `t = ${short(s.t, 6)} s; calculator ${short(exactX(s.t), 6)} m`,
          );
          tip.hidden = false;
          const left = Math.min(sx(s.t) + 10, width - 190);
          tip.style.left = `${Math.max(0, left)}px`;
          tip.style.top = `${box.top + 4}px`;
        };
        const nearest = (clientX) => {
          const rect = root.getBoundingClientRect();
          const t = t0 + ((clientX - rect.left - box.left) / (box.right - box.left)) * (t1 - t0);
          return near.reduce(
            (best, s) => (Math.abs(s.t - t) < Math.abs(best.t - t) ? s : best),
            near[0],
          );
        };
        hit.addEventListener("pointermove", (event) => show(nearest(event.clientX)));
        hit.addEventListener("pointerleave", () => {
          tip.hidden = true;
          cross.setAttribute("visibility", "hidden");
        });
        let focused = near.findIndex((s) => Math.abs(s.t - noticed) < dt * 1e-6);
        hit.addEventListener("focus", () => show(near[Math.max(0, focused)]));
        hit.addEventListener("blur", () => {
          tip.hidden = true;
          cross.setAttribute("visibility", "hidden");
        });
        hit.addEventListener("keydown", (event) => {
          if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
          event.preventDefault();
          focused = Math.max(
            0,
            Math.min(near.length - 1, focused + (event.key === "ArrowRight" ? 1 : -1)),
          );
          show(near[focused]);
        });
        zoomChart.append(root, tip);
      }
    };

    slider.addEventListener("input", run);
    heightInput.addEventListener("input", run);
    redraws.push(drawCharts);
    run();
  }

  function samplesOf(fall) {
    const samples = fall.trace.time.map((t, i) => ({
      t,
      x: fall.trace.x[i],
      r: fall.trace.x_radius[i],
    }));
    fall.future.forEach(([x], i) =>
      samples.push({ t: fall.futureTimes[i].value, x: x.value, r: x.radius })
    );
    return samples;
  }

  function stepsTable(fall) {
    const samples = samplesOf(fall);
    const start = fall.occurrence.windowStart.value;
    const noticed = fall.occurrence.noticed.value;
    const end = fall.window.upper;
    const body = el("tbody");
    samples.forEach((s, i) => {
      if (s.t < start - 1e-12 || s.t > end + 1e-9) return;
      const q = new Quantity(s.x, METRE, s.r);
      const side = q.lower > 0 ? "surely above" : q.upper < 0 ? "surely below" : "range holds 0";
      const notes = [];
      if (Math.abs(s.t - start) < 1e-12) notes.push("window starts");
      if (Math.abs(s.t - noticed) < 1e-12) notes.push("noticed");
      if (i === samples.length - 1) notes.push("window ends");
      body.append(
        el("tr", {}, [
          el("td", { text: String(i) }),
          el("td", { text: repr(s.t) }),
          el("td", { text: `${repr(s.x)} ± ${short(s.r, 3)}` }),
          el("td", { text: side }),
          el("td", { text: notes.join(", ") }),
        ]),
      );
    });
    const head = el(
      "thead",
      {},
      el(
        "tr",
        {},
        ["step", "t (s)", "height (m)", "against the ground", ""].map((h) =>
          el("th", { scope: "col", text: h })
        ),
      ),
    );
    return el("table", {}, [head, body]);
  }

  // --- the assumptions table's filter ---------------------------------------------------

  function assumptionFilter() {
    const input = document.getElementById("assumption-filter");
    const count = document.getElementById("assumption-count");
    const rows = [...document.querySelectorAll("table.assumptions tbody tr[data-search]")];
    if (!input || !rows.length) return;
    const run = () => {
      const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      for (const row of rows) {
        const match = words.every((w) => row.dataset.search.includes(w));
        row.hidden = !match;
        if (match) shown += 1;
      }
      for (const group of document.querySelectorAll("table.assumptions tr.group")) {
        let next = group.nextElementSibling;
        let any = false;
        while (next && !next.classList.contains("group")) {
          if (!next.hidden) any = true;
          next = next.nextElementSibling;
        }
        group.hidden = !any;
      }
      count.textContent = words.length
        ? `${shown} of ${rows.length} assumptions match.`
        : `${rows.length} assumptions.`;
    };
    input.addEventListener("input", run);
    run();
  }

  function start() {
    for (
      const part of [
        heroStrip,
        dimensionCalculator,
        twoSumApplet,
        propagationApplet,
        propertyApplet,
        decimalsApplet,
        eulerApplet,
        assumptionFilter,
      ]
    ) {
      try {
        part();
      } catch (error) {
        console.error(error);
      }
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
