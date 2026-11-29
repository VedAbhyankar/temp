/*
 * Appendix A's applets, on the port of Tier 0's arithmetic (docs/lab/guide/quantity.js),
 * which tests/test_guide.py holds to the engine bit for bit.
 *
 *   appa.calculator   two numbers with their units and ranges, combined as the engine combines them
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const { Q } = kit;

  const UNITS = [
    ["1", "no unit", Q.DIMENSIONLESS],
    ["m", "m", Q.METRE],
    ["s", "s", Q.SECOND],
    ["m/s", "m/s", Q.METRE_PER_SECOND],
    ["m/s^2", "m/s²", Q.METRE_PER_SECOND_SQUARED],
  ];
  const unit = (key) => UNITS.find(([k]) => k === key)[2];

  /** A text box, its id made from the panel's. */
  function field(root, { name, label, value }) {
    const id = `${root.id}-${name}`;
    const input = kit.el("input", { type: "text", id, value, inputmode: "decimal", spellcheck: "false" });
    return { node: kit.el("label", { for: id }, [label, input]), input, get value() { return input.value.trim(); } };
  }

  kit.define("appa.calculator", (root) => {
    const a = field(root, { name: "a", label: "a =", value: "9.8" });
    const aUnit = kit.choice(root, { name: "a-unit", label: "a's unit", options: UNITS.map(([k, w]) => [k, w]), start: 4 });
    const b = field(root, { name: "b", label: "b =", value: "2" });
    const bUnit = kit.choice(root, { name: "b-unit", label: "b's unit", options: UNITS.map(([k, w]) => [k, w]), start: 2 });
    const how = kit.choice(root, {
      name: "how", label: "each number enters as",
      options: [["decimal", "a decimal meant exactly"], ["quoted", "a measurement, ± half its last digit"]],
    });
    const op = kit.choice(root, {
      name: "op", label: "the operation",
      options: [["mul", "a × b"], ["add", "a + b"], ["sub", "a − b"], ["div", "a ÷ b"], ["sqrt", "√a"]],
    });
    const out = kit.el("div");
    root.append(kit.controls(a.node, aUnit.node, b.node, bUnit.node), kit.controls(how.node, op.node), out);

    const update = () => {
      const enter = how.value === "decimal" ? Q.decimal : Q.quoted;
      let x;
      let y;
      try {
        x = enter(a.value, unit(aUnit.value));
        y = enter(b.value, unit(bUnit.value));
      } catch (error) {
        out.replaceChildren(kit.refusal(error));
        return;
      }
      let made;
      try {
        made = { mul: () => x.mul(y), add: () => x.add(y), sub: () => x.sub(y), div: () => x.div(y), sqrt: () => Q.sqrt(x) }[op.value]();
      } catch (error) {
        out.replaceChildren(kit.readout([["a", kit.range(x, 17)], ["b", kit.range(y, 17)]]), kit.refusal(error));
        return;
      }
      out.replaceChildren(kit.readout([
        ["a", kit.range(x, 17)],
        ["b", op.value === "sqrt" ? null : kit.range(y, 17)],
        ["the result", kit.range(made, 17)],
        ["its range", kit.ends(made, 17)],
        ["", made.radius === 0
          ? kit.verdict(true, "exact: the operation lost nothing", "")
          : kit.verdict(true, `the range holds every exact result the operands allow, ± ${kit.short(made.radius / Math.abs(made.value || 1), 2)} of the value`, "")],
      ]));
    };
    for (const control of [a, b]) control.input.addEventListener("input", update);
    for (const control of [aUnit, bUnit, how, op]) control.input.addEventListener("change", update);
    update();
  });
})();
