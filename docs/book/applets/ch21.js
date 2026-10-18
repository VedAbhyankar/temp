/*
 * Chapter 21's applet, "Temperature and pressure". It draws closed forms on plain numbers
 * (Math.exp, Math.sqrt): no engine arithmetic is ported, no range is carried, and no number
 * shown is the engine's output.
 *
 *   ch21.speeds  the density of speeds in a gas at a temperature, on two or three axes, beside
 *                the speeds of the atoms that leave through a slit (weighted by v) and of those
 *                that pass a selector whose window grows as v (weighted by v again)
 *
 * The masses are the presets' (argon 6.6335e-26 kg, thallium 3.3938e-25 kg) and Boltzmann's
 * constant is the SI's exact 1.380649e-23 J/K.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;
  const K = 1.380649e-23;
  const MASSES = { argon: 6.6335e-26, thallium: 3.3938e-25 };

  /** ln Γ(s) for s a whole or half-whole number, by the recurrence from Γ(1) and Γ(1/2). */
  function logGamma(s) {
    let value = s % 1 === 0 ? 0 : 0.5 * Math.log(Math.PI);
    for (let x = s % 1 === 0 ? 1 : 0.5; x < s; x += 1) value += Math.log(x);
    return value;
  }

  /** The density of speeds ∝ v^(d − 1 + w) e^(−m v²/2kT), normalised: d axes, w extra powers. */
  function density(axes, extra, mass, kelvin) {
    const a = mass / (2 * K * kelvin);
    const s = 0.5 * (axes + extra);
    return (v) => (v > 0 ? 2 * Math.exp(s * Math.log(a) + (2 * s - 1) * Math.log(v) - a * v * v - logGamma(s)) : 0);
  }

  kit.define("ch21.speeds", (root) => {
    const gas = kit.choice(root, { name: "gas", label: "atoms ", options: [["argon", "argon"], ["thallium", "thallium"]] });
    const axes = kit.choice(root, { name: "axes", label: "axes ", options: [["3", "three (space)"], ["2", "two (a plane)"]] });
    const kelvin = kit.slider(root, { name: "t", label: "T =", values: ["100", "273.15", "500", "870", "1500"], start: 1, show: (v) => `${v} K` });
    const picture = kit.el("div", { class: "chart" });
    const out = kit.el("div");
    root.append(kit.controls(gas.node, axes.node, kelvin.node), picture, out,
      kit.legend([["truth", "in the gas"], ["range", "through a slit, × v"], ["amber", "behind a selector, × v²"]]));

    const draw = () => {
      const m = MASSES[gas.value];
      const d = Number(axes.value);
      const t = Number(kelvin.value);
      const scale = Math.sqrt(2 * K * t / m);
      const top = 3.2 * scale;
      const curves = [0, 1, 2].map((w) => density(d, w, m, t));
      const peaks = [0, 1, 2].map((w) => Math.sqrt((d - 1 + w) * K * t / m));
      const high = 1.1 * Math.max(...curves.map((f, w) => f(peaks[w])));
      const chart = kit.chart(picture, { xs: [0, top], ys: [0, high], height: 260,
        xlabel: "speed v, m/s", ylabel: "share per m/s" });
      const points = (f) => Array.from({ length: 161 }, (_, i) => [top * i / 160, f(top * i / 160)]);
      kit.path(chart, points(curves[0]), { class: "truth-line" });
      kit.path(chart, points(curves[1]), { class: "range-line" });
      kit.path(chart, points(curves[2]), { style: "stroke:#b06d00;stroke-width:2;stroke-dasharray:6 4" });
      const mean = Math.exp(Math.log(scale) + logGamma(0.5 * (d + 1)) - logGamma(0.5 * d));
      out.replaceChildren(kit.readout([
        ["most probable speed in the gas, √((d − 1)kT/m)", `${kit.short(peaks[0], 5)} m/s`],
        ["mean speed in the gas", `${kit.short(mean, 5)} m/s`],
        ["root-mean-square speed, √(d kT/m)", `${kit.short(Math.sqrt(d * K * t / m), 5)} m/s`],
        ["peak of the flux through a slit, √(d kT/m)", `${kit.short(peaks[1], 5)} m/s`],
        ["peak behind the selector, √((d + 1)kT/m)", `${kit.short(peaks[2], 5)} m/s`],
      ]));
    };

    for (const control of [gas, axes, kelvin]) control.input.addEventListener("input", draw);
    kit.onResize(draw);
  });
})();
