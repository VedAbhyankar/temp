/*
 * Interlude A's applet, "How a computer adds". Every number is a binary64 double, as
 * JavaScript holds it; every check against an exact value is made in exact rationals with
 * BigInt, through the port of Tier 0's arithmetic (docs/lab/guide/quantity.js, kit.Q).
 *
 *   inta.twosum  two numbers typed: the rounded sum and product, TwoSum's error and the
 *                error of Dekker's product, each checked exactly
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const Q = kit.Q;

  /** A double as an exact rational [num, den] of BigInts. */
  function exactDouble(x) {
    const { negative, mant, exp } = Q.decompose(x);
    const num = negative ? -mant : mant;
    return exp >= 0 ? [num << BigInt(exp), 1n] : [num, 1n << BigInt(-exp)];
  }

  const add = ([an, ad], [bn, bd]) => [an * bd + bn * ad, ad * bd];
  const times = ([an, ad], [bn, bd]) => [an * bn, ad * bd];
  const same = ([an, ad], [bn, bd]) => an * bd === bn * ad;

  /** TwoSum (Møller 1965, Knuth 1969): s = fl(a + b) and e with s + e == a + b. */
  function twoSum(a, b) {
    const s = a + b;
    const t = s - a;
    return [s, (a - (s - t)) + (b - t)];
  }

  /** The split by 2^27 + 1 and Dekker's product: p = fl(a b) and e with p + e == a b. */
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

  function textInput(root, name, label, value) {
    const id = `${root.id}-${name}`;
    const input = kit.el("input", { type: "text", id, value, spellcheck: "false" });
    return { node: kit.el("label", { for: id }, [label, input]), input };
  }

  kit.define("inta.twosum", (root) => {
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
          ["f, from Dekker's product", safe(x) && safe(y) ? Q.pyRepr(f) : "outside 2⁻⁴⁵⁰ to 2⁴⁵⁰, where the split may overflow or a part underflow"],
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
})();
