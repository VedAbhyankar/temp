/*
 * Chapter 31's applet, "Sound and elastic waves".
 *
 *   ch31.dispersion  a one-dimensional monatomic lattice of masses and springs beside its
 *                    continuum wave limit: the exact dispersion curve ω(k) = 2 √(κ/m) |sin(ka/2)|
 *                    against ω = c_s k across the first Brillouin zone, with a live animated chain
 *                    of atoms showing phase velocity v_p and group velocity v_g = c_s cos(ka/2)
 *                    slowing to zero at the zone boundary ka = π.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;

  const KA_OVER_PI = [0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0];
  const ATOM_COUNTS = [16, 24, 32, 48];

  kit.define("ch31.dispersion", (root) => {
    const kSlider = kit.slider(root, {
      name: "ka",
      label: "wavenumber k a / π =",
      values: KA_OVER_PI,
      start: 4,
      show: (v) => v.toFixed(2),
    });
    const nSlider = kit.slider(root, {
      name: "n",
      label: "atoms N =",
      values: ATOM_COUNTS,
      start: 2,
      show: (v) => String(v),
    });
    const play = kit.button(root, { name: "play", label: "Pause" });
    const reset = kit.button(root, { name: "reset", label: "Reset" });

    const chartBox = kit.el("div", { class: "chart" });
    const canvas = kit.el("canvas", {
      style: "width:100%;height:150px;display:block;margin:8px 0 4px 0;border:1px solid var(--rule, #d8d4cc);border-radius:4px;background:var(--paper, #fff);",
    });
    const out = kit.el("div");
    root.append(kit.controls(kSlider.node, nSlider.node, play, reset), chartBox, canvas, out);

    let time = 0;

    function drawDispersion() {
      const xPi = kSlider.value;
      const ka = xPi * Math.PI;
      const omegaNorm = Math.sin(0.5 * ka); // ω / ω_max, where ω_max = 2 c_s / a
      const contNorm = 0.5 * ka; // c_s k / ω_max
      const vgRatio = Math.cos(0.5 * ka); // v_g / c_s
      const vpRatio = ka > 1e-12 ? Math.sin(0.5 * ka) / (0.5 * ka) : 1.0;

      const c = kit.chart(chartBox, {
        xs: [0, 1.02],
        ys: [0, 1.62],
        height: 210,
        xlabel: "dimensionless wavenumber k a / π",
        ylabel: "ω / ω_max",
      });
      const discPts = [];
      const contPts = [];
      for (let i = 0; i <= 100; i += 1) {
        const u = i / 100;
        discPts.push([u, Math.sin(0.5 * Math.PI * u)]);
        contPts.push([u, 0.5 * Math.PI * u]);
      }
      kit.path(c, contPts, { class: "truth-line", "stroke-dasharray": "5 4" });
      kit.path(c, discPts, { class: "range-line" });

      // Tangent segment showing local group velocity slope d(ω/ω_max)/d(ka/π) = (π/2) cos(ka/2)
      const slope = 0.5 * Math.PI * vgRatio;
      const du = 0.14;
      const u0 = Math.max(0, xPi - du);
      const u1 = Math.min(1, xPi + du);
      kit.path(c, [[u0, omegaNorm + slope * (u0 - xPi)], [u1, omegaNorm + slope * (u1 - xPi)]], {
        stroke: "var(--pass, #1a7f37)",
        "stroke-width": "2",
      });
      kit.dot(c, xPi, omegaNorm, 4.5, { class: "range-dot" });
      kit.dot(c, xPi, contNorm, 3.5, { class: "truth-dot" });

      const exactErr = 1 - vpRatio;
      const asympErr = (ka * ka) / 24;
      out.replaceChildren(kit.readout([
        ["wavelength in lattice steps, λ / a = 2 / (k a / π)", kit.short(2 / xPi, 4)],
        ["discrete frequency ω / ω_max = sin(k a / 2)", kit.short(omegaNorm, 5)],
        ["phase velocity v_p / c_s = sin(k a / 2) / (k a / 2)", kit.short(vpRatio, 5)],
        ["group velocity v_g / c_s = cos(k a / 2)", kit.short(vgRatio, 5)],
        ["continuum error 1 − v_p / c_s (leading (k a)²/24)", `${kit.short(exactErr, 4)}  (asymptotic ${kit.short(asympErr, 4)})`],
      ]));
    }

    function drawChain() {
      const dpr = Math.max(1, globalThis.devicePixelRatio || 1);
      const cssW = Math.max(canvas.clientWidth || 520, 260);
      const cssH = 150;
      if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
        canvas.width = Math.round(cssW * dpr);
        canvas.height = Math.round(cssH * dpr);
      }
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      ctx.save();
      ctx.scale(dpr, dpr);
      ctx.clearRect(0, 0, cssW, cssH);

      const N = nSlider.value;
      const ka = kSlider.value * Math.PI;
      const omegaDisc = 2 * Math.sin(0.5 * ka); // units of c_s / a
      const omegaCont = ka;
      const padL = 26;
      const padR = 26;
      const span = cssW - padL - padR;
      const step = span / (N - 1);
      const amp = Math.min(0.36 * step, 14);

      const yCont = 44;
      const yDisc = 104;

      // Labels
      ctx.fillStyle = "#5a564f";
      ctx.font = "11px system-ui, -apple-system, sans-serif";
      ctx.fillText("continuum wave (speed c_s, no dispersion)", padL, 18);
      ctx.fillText("discrete atomic chain (phase speed v_p, group speed v_g)", padL, 78);

      // Continuum transverse wave profile representing displacement u(x, t)
      ctx.beginPath();
      ctx.strokeStyle = "#b8295b";
      ctx.lineWidth = 2;
      for (let px = 0; px <= span; px += 2) {
        const s = (px / span) * (N - 1);
        const u = Math.sin(ka * s - omegaCont * time);
        const x = padL + px;
        const y = yCont - 16 * u;
        if (px === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Equilibrium reference line for discrete chain
      ctx.strokeStyle = "#d4cfc5";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(padL, yDisc);
      ctx.lineTo(padL + span, yDisc);
      ctx.stroke();

      // Discrete atom positions (longitudinal displacement + faint vertical envelope)
      const xs = [];
      const us = [];
      for (let j = 0; j < N; j += 1) {
        const u = Math.sin(ka * j - omegaDisc * time);
        xs.push(padL + j * step + amp * u);
        us.push(u);
      }

      // Springs between neighbouring atoms
      ctx.strokeStyle = "#7a8da6";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      for (let j = 0; j < N - 1; j += 1) {
        ctx.moveTo(xs[j], yDisc);
        ctx.lineTo(xs[j + 1], yDisc);
      }
      ctx.stroke();

      // Atoms
      const radius = Math.max(3.2, Math.min(5.5, 0.28 * step));
      for (let j = 0; j < N; j += 1) {
        ctx.beginPath();
        ctx.arc(xs[j], yDisc, radius, 0, 2 * Math.PI);
        ctx.fillStyle = j % 2 === 0 ? "#1d5fc8" : "#2f78de";
        ctx.fill();
      }

      // Zone-edge standing-wave indicator when ka ≈ π
      if (kSlider.value >= 0.99) {
        ctx.fillStyle = "#1a7f37";
        ctx.fillText("Brillouin zone edge: v_g = 0 (standing wave)", cssW - 238, 138);
      }
      ctx.restore();
    }

    const loop = kit.animate((dt) => {
      time += Math.min(dt, 0.05) * 2.2;
      drawChain();
    });

    play.addEventListener("click", () => {
      if (loop.running) {
        loop.stop();
        play.textContent = "Run";
      } else {
        loop.start();
        play.textContent = "Pause";
      }
    });

    reset.addEventListener("click", () => {
      time = 0;
      drawDispersion();
      drawChain();
    });

    const onControl = () => {
      drawDispersion();
      drawChain();
    };
    kSlider.input.addEventListener("input", onControl);
    nSlider.input.addEventListener("input", onControl);

    kit.onResize(() => {
      drawDispersion();
      drawChain();
    });
    loop.start();
  });
})();
