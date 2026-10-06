/*
 * Chapter 1's applets, "Numbers that know their own error". Every number shown is worked
 * by the port of the engine's arithmetic (docs/guide/quantity.js, kit.Q), and every
 * check against an exact value is made in exact rationals with BigInt.
 *
 *   ch01.clock  a clock counting steps of dt: a float added to itself n times, beside the
 *               engine's n x dt with its range, each against the exact n x dt
 *   ch01.agree  0.1 + 0.2 and 0.3: binary64's == beside the engine's agrees()
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;

  // --- exact rationals ---------------------------------------------------------------------

  /** A decimal text as an exact rational [num, den] of BigInts, den > 0. */
  function rational(text) {
    const [significand, place] = Q.parseDecimal(text);
    const num = BigInt(significand);
    return place >= 0 ? [num * 10n ** BigInt(place), 1n] : [num, 10n ** BigInt(-place)];
  }

  /** A double as an exact rational [num, den]. */
  function exactDouble(x) {
    const { negative, mant, exp } = Q.decompose(x);
    const num = negative ? -mant : mant;
    return exp >= 0 ? [num << BigInt(exp), 1n] : [num, 1n << BigInt(-exp)];
  }

  /** a - b for rationals, as a JS number (to about 15 digits). */
  function difference([an, ad], [bn, bd]) {
    const num = an * bd - bn * ad;
    const den = ad * bd;
    if (num === 0n) return 0;
    const shift = BigInt(Math.max(0, den.toString(2).length - num.toString(2).length + 60));
    return Number((num << shift) / den) / 2 ** Number(shift);
  }

  /** Whether a rational lies in [q.lower, q.upper], compared exactly. */
  function holds(q, [n, d]) {
    const [ln, ld] = exactDouble(q.lower);
    const [un, ud] = exactDouble(q.upper);
    return ln * d <= n * ld && n * ud <= un * d;
  }

  // --- ch01.clock ----------------------------------------------------------------------------

  const STEPS = [10, 100, 1000, 10000, 100000, 1000000];

  /** The clock after each power of ten of steps up to n: [steps, sum, product]. */
  function runClock(dtText, n) {
    const dt = Q.decimal(dtText, Q.SECOND);
    const exactStep = rational(dtText);
    const plain = Number(dtText);
    const rows = [];
    let sum = 0;
    let next = 10;
    for (let k = 1; k <= n; k += 1) {
      sum += plain;
      if (k === next || k === n) {
        const exact = [exactStep[0] * BigInt(k), exactStep[1]];
        const product = dt.mul(k);
        rows.push({
          steps: k,
          sum,
          sumError: difference(exactDouble(sum), exact),
          product,
          productError: difference(exactDouble(product.value), exact),
          held: holds(product, exact),
        });
        next *= 10;
      }
    }
    return rows;
  }

  kit.define("ch01.clock", (root) => {
    const step = kit.choice(root, {
      name: "dt",
      label: "step dt",
      options: [["0.1", "0.1 s"], ["0.01", "0.01 s"], ["0.2", "0.2 s"], ["0.125", "0.125 s = 1/8"],
        ["0.015625", "0.015625 s = 1/64"], ["0.001", "0.001 s"]],
    });
    const count = kit.slider(root, {
      name: "n", label: "steps n =", values: STEPS, start: 5, show: (v) => v.toLocaleString("en"),
    });
    const out = kit.el("div");
    const chartBox = kit.el("div", { class: "chart" });
    root.append(kit.controls(step.node, count.node), out, chartBox,
      kit.legend([["truth", "binary64: dt added n times"], ["wash", "the engine's range for n × dt"],
        ["range", "its error (zero is drawn at the floor)"]]));

    let rows = [];
    function draw() {
      const floor = 1e-18;
      const c = kit.chart(chartBox, {
        xs: [10, 1e6], ys: [floor, 1e-3], xlog: true, ylog: true, height: 300,
        xlabel: "steps counted", ylabel: "|error|, s",
      });
      const xs = rows.map((r) => r.steps);
      kit.band(c, xs, xs.map(() => floor), rows.map((r) => Math.max(r.product.radius, floor)),
        { class: "band" });
      kit.path(c, rows.map((r) => [r.steps, Math.max(Math.abs(r.sumError), floor)]),
        { stroke: "var(--truth)", "stroke-width": 2 });
      for (const r of rows) {
        kit.dot(c, r.steps, Math.max(Math.abs(r.sumError), floor), 3, { fill: "var(--truth)" });
        kit.dot(c, r.steps, Math.max(Math.abs(r.productError), floor), 3, { fill: "var(--range)" });
      }
    }

    function update() {
      const n = count.value;
      rows = runClock(step.value, n);
      const last = rows[rows.length - 1];
      const exactText = `${n.toLocaleString("en")} × ${step.value} s`;
      out.replaceChildren(kit.readout([
        ["exact time", exactText],
        ["dt added n times", `${Q.pyRepr(last.sum)} s, off by ${kit.short(last.sumError, 3)} s`],
        ["engine, n × dt", `${kit.range(last.product, 12)}`],
        ["its value is off by", `${kit.short(last.productError, 3)} s`],
        ["range holds the exact time", kit.verdict(last.held, "holds", "misses")],
      ]));
      kit.onResize(draw);
    }
    step.input.addEventListener("change", update);
    count.input.addEventListener("input", update);
    update();
  });

  // --- ch01.agree ----------------------------------------------------------------------------

  function textInput(root, name, label, value) {
    const id = `${root.id}-${name}`;
    const input = kit.el("input", { type: "text", id, value, spellcheck: "false" });
    return { node: kit.el("label", { for: id }, [label, input]), input };
  }

  kit.define("ch01.agree", (root) => {
    const a = textInput(root, "a", "a", "0.1");
    const b = textInput(root, "b", "b", "0.2");
    const c = textInput(root, "c", "c", "0.3");
    const out = kit.el("div");
    root.append(kit.controls(a.node, b.node, c.node), out);

    function update() {
      try {
        const [x, y, z] = [a, b, c].map((field) => field.input.value.trim());
        const floats = Q.floatFromText(x) + Q.floatFromText(y);
        const target = Q.floatFromText(z);
        const sum = Q.decimal(x, Q.DIMENSIONLESS).add(Q.decimal(y, Q.DIMENSIONLESS));
        const third = Q.decimal(z, Q.DIMENSIONLESS);
        const [xn, xd] = rational(x);
        const [yn, yd] = rational(y);
        const exactSum = [xn * yd + yn * xd, xd * yd];
        out.replaceChildren(kit.readout([
          ["floats: a + b", `${Q.pyRepr(floats)}`],
          ["floats: a + b == c", kit.verdict(floats === target, "True", "False")],
          ["engine: a + b", kit.range(sum, 17)],
          ["engine: c", kit.range(third, 17)],
          ["agrees(a + b, c)", kit.verdict(Q.agrees(sum, third), "they agree", "they do not agree")],
          ["exact a + b in the range", kit.verdict(holds(sum, exactSum), "holds", "misses")],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
      }
    }
    for (const field of [a, b, c]) field.input.addEventListener("input", update);
    update();
  });

  // --- Interlude A: what a sum and a product lost ---------------------------------------------

  /** Knuth's TwoSum, as engine/tier0_kinematics_scalar/quantity.py's _two_sum: s + e == a + b. */
  function twoSum(a, b) {
    const s = a + b;
    const t = s - a;
    return [s, (a - (s - t)) + (b - t)];
  }

  /** Dekker's TwoProduct with Veltkamp's split by 2^27 + 1, as _two_product: p + e == a b. */
  function twoProduct(a, b) {
    const p = a * b;
    const split = (x) => {
      const c = 134217729.0 * x;
      const high = c - (c - x);
      return [high, x - high];
    };
    const [ah, al] = split(a);
    const [bh, bl] = split(b);
    return [p, ((ah * bh - p) + ah * bl + al * bh) + al * bl];
  }

  const add = ([an, ad], [bn, bd]) => [an * bd + bn * ad, ad * bd];
  const times = ([an, ad], [bn, bd]) => [an * bn, ad * bd];
  const same = ([an, ad], [bn, bd]) => an * bd === bn * ad;

  kit.define("ch01.twosum", (root) => {
    const a = textInput(root, "a", "a", "1e16");
    const b = textInput(root, "b", "b", "1");
    const out = kit.el("div");
    root.append(kit.controls(a.node, b.node), out);

    function update() {
      try {
        const x = Q.floatFromText(a.input.value.trim());
        const y = Q.floatFromText(b.input.value.trim());
        const [s, e] = twoSum(x, y);
        const [p, f] = twoProduct(x, y);
        const [ex, ey] = [exactDouble(x), exactDouble(y)];
        const safe = (v) => v === 0 || (Math.abs(v) > 2 ** -450 && Math.abs(v) < 2 ** 450);
        out.replaceChildren(kit.readout([
          ["a and b as stored", `${Q.pyRepr(x)} and ${Q.pyRepr(y)}`],
          ["s = fl(a + b)", Q.pyRepr(s)],
          ["e, from TwoSum", Q.pyRepr(e)],
          ["s + e = a + b, in exact rationals", kit.verdict(same(add(exactDouble(s), exactDouble(e)), add(ex, ey)), "exactly", "not exactly")],
          ["the naive (a + b) − a − b", Q.pyRepr((x + y) - x - y)],
          ["p = fl(a × b)", Q.pyRepr(p)],
          ["f, from Dekker's product", safe(x) && safe(y) ? Q.pyRepr(f) : "outside 2⁻⁴⁵⁰ to 2⁴⁵⁰: the engine bounds it by half an ulp"],
          ["p + f = a × b, in exact rationals", safe(x) && safe(y)
            ? kit.verdict(same(add(exactDouble(p), exactDouble(f)), times(ex, ey)), "exactly", "not exactly") : null],
        ]));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
      }
    }
    for (const field of [a, b]) field.input.addEventListener("input", update);
    update();
  });

  globalThis.BookCh01 = Object.freeze({ rational, exactDouble, difference, holds, runClock, twoSum, twoProduct });
})();
