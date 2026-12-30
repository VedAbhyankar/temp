/*
 * Chapter 42's applet, "Black-hole thermodynamics and numerical relativity".
 *
 *   ch42.hawking_bssn  Schwarzschild black-hole Hawking temperature T_H, Bekenstein–Hawking
 *                      entropy S_BH, and evaporation lifetime τ(M) across 28 orders of magnitude
 *                      in mass, paired with isotropic Brill–Lindquist and 1+log moving-puncture
 *                      lapse profiles α(r/M) and conformal factor χ(r/M) across the apparent
 *                      horizon throat r_AH = 0.5 M.
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;

  // SI constants (exact CODATA 2022)
  const HBAR = 1.054571817e-34;
  const C = 299792458.0;
  const G = 6.67430e-11;
  const KB = 1.380649e-23;
  const M_SUN = 1.98847e30;
  const YEAR = 365.25 * 86400.0;
  const LP = Math.sqrt((HBAR * G) / (C * C * C));
  const T_CMB = 2.72548;

  const MASS_PRESETS = [
    { logM: -18.3, label: "10¹² kg (primordial)" },
    { logM: -15.0, label: "10⁻¹⁵ M_⊙" },
    { logM: -10.0, label: "10⁻¹⁰ M_⊙" },
    { logM: -7.65, label: "Lunar mass (T_H ≈ T_CMB)" },
    { logM: 0.0, label: "1 M_⊙ (solar)" },
    { logM: 1.80, label: "63 M_⊙ (GW150914)" },
    { logM: 6.63, label: "4.3×10⁶ M_⊙ (Sgr A*)" },
    { logM: 9.81, label: "6.5×10⁹ M_⊙ (M87*)" },
  ];

  function lapseProfile(kind, r) {
    const psi = 1 + 0.5 / r;
    if (kind === "static") return Math.abs((1 - 0.5 / r) / (1 + 0.5 / r));
    if (kind === "trumpet") {
      // Smooth stationary 1+log trumpet approximation matching α → 0 at puncture, α(0.5) ≈ 0.30, α → 1 - M/r at ∞
      const s = r / (r + 0.72);
      return Math.pow(s, 1.09) * (1 - 0.28 / (r + 0.72));
    }
    return 1 / (psi * psi); // moving-puncture pre-collapsed initial lapse α = ψ⁻²
  }

  kit.define("ch42.hawking_bssn", (root) => {
    const massSlider = kit.slider(root, {
      name: "mass",
      label: "black-hole mass =",
      values: MASS_PRESETS,
      start: 4,
      show: (v) => v.label,
    });
    const sliceChoice = kit.choice(root, {
      name: "slice",
      label: "lapse gauge ",
      options: [
        ["precollapsed", "pre-collapsed α = ψ⁻² (BSSN initial)"],
        ["trumpet", "1+log moving-puncture trumpet"],
        ["static", "static Schwarzschild |(1−M/2r)/(1+M/2r)|"],
      ],
      start: 0,
    });

    const chartBox = kit.el("div", { class: "chart" });
    const canvas = kit.el("canvas", {
      style: "width:100%;height:110px;display:block;margin:8px 0 6px 0;border:1px solid var(--rule, #d8d4cc);border-radius:4px;background:var(--paper, #fff);",
    });
    const out = kit.el("div");
    root.append(kit.controls(massSlider.node, sliceChoice.node), chartBox, canvas, out);

    function draw() {
      const preset = massSlider.value;
      const massSolar = 10 ** preset.logM;
      const massKg = massSolar * M_SUN;
      const rs = (2 * G * massKg) / (C * C);
      const area = 4 * Math.PI * rs * rs;
      const tH = (HBAR * C * C * C) / (8 * Math.PI * G * massKg * KB);
      const sOverK = area / (4 * LP * LP);
      const tauYr = (5120 * Math.PI * G * G * massKg * massKg * massKg) / (HBAR * C * C * C * C) / YEAR;

      // Top chart: radial BSSN puncture profile (geometric units G = c = M = 1)
      const c = kit.chart(chartBox, {
        xs: [0, 5.0],
        ys: [0, 1.05],
        height: 220,
        xlabel: "isotropic radius r / M  (apparent horizon throat at r_AH = 0.5 M)",
        ylabel: "α(r), χ(r)",
      });
      const chiPts = [];
      const alphaPts = [];
      for (let i = 1; i <= 250; i += 1) {
        const r = (5.0 * i) / 250;
        const psi = 1 + 0.5 / r;
        chiPts.push([r, 1 / (psi * psi * psi * psi)]);
        alphaPts.push([r, lapseProfile(sliceChoice.value, r)]);
      }
      kit.path(c, [[0.5, 0], [0.5, 1.05]], { stroke: "var(--ink-3, #888)", "stroke-dasharray": "4 3" });
      kit.path(c, chiPts, { class: "range-line" });
      kit.path(c, alphaPts, { stroke: "var(--pass, #1a7f37)", "stroke-width": "2.2" });
      const alphaAH = lapseProfile(sliceChoice.value, 0.5);
      kit.dot(c, 0.5, alphaAH, 4.2, { fill: "var(--pass, #1a7f37)" });

      // Bottom canvas: logarithmic Hawking temperature scale vs CMB 2.725 K
      const dpr = Math.max(1, globalThis.devicePixelRatio || 1);
      const cssW = Math.max(canvas.clientWidth || 520, 260);
      const cssH = 110;
      if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
        canvas.width = Math.round(cssW * dpr);
        canvas.height = Math.round(cssH * dpr);
      }
      const ctx = canvas.getContext("2d");
      if (ctx) {
        ctx.save();
        ctx.scale(dpr, dpr);
        ctx.clearRect(0, 0, cssW, cssH);

        const padL = 24;
        const padR = 24;
        const span = cssW - padL - padR;
        const loLog = -18;
        const hiLog = 12;
        const toX = (logT) => padL + ((Math.max(loLog, Math.min(hiLog, logT)) - loLog) / (hiLog - loLog)) * span;
        const barY = 56;

        ctx.fillStyle = "#5a564f";
        ctx.font = "11px system-ui, -apple-system, sans-serif";
        ctx.fillText("Hawking temperature T_H on log₁₀(T / K) scale against cosmic microwave background (2.725 K)", padL, 20);

        // Background track
        ctx.fillStyle = "#edeae2";
        ctx.fillRect(padL, barY - 6, span, 12);

        // CMB reference line
        const xCmb = toX(Math.log10(T_CMB));
        ctx.strokeStyle = "#b8295b";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(xCmb, barY - 16);
        ctx.lineTo(xCmb, barY + 18);
        ctx.stroke();
        ctx.fillStyle = "#b8295b";
        ctx.textAlign = "center";
        ctx.fillText("CMB 2.725 K", xCmb, barY - 20);

        // Decade ticks
        ctx.fillStyle = "#777268";
        for (let dec = -18; dec <= 12; dec += 6) {
          const tx = toX(dec);
          ctx.fillRect(tx, barY + 6, 1, 5);
          ctx.fillText(`10^${dec}`, tx, barY + 24);
        }

        // Current T_H marker
        const xT = toX(Math.log10(tH));
        ctx.beginPath();
        ctx.arc(xT, barY, 6.5, 0, 2 * Math.PI);
        ctx.fillStyle = tH > T_CMB ? "#c2501a" : "#1d5fc8";
        ctx.fill();
        ctx.fillStyle = "#22201d";
        ctx.fillText(`T_H = ${kit.short(tH, 3)} K`, Math.max(padL + 48, Math.min(cssW - padR - 48, xT)), barY + 40);
        ctx.restore();
      }

      const evaporating = tH > T_CMB;
      out.replaceChildren(kit.readout([
        ["Schwarzschild radius r_s = 2 G M / c²", `${kit.short(rs, 4)} m`],
        ["Hawking temperature T_H = ħ c³ / (8π G M k_B)", `${kit.short(tH, 4)} K`],
        ["radiative balance in the 2.725 K CMB", kit.verdict(evaporating, "net radiator (T_H > T_CMB)", "net absorber (T_H < T_CMB)")],
        ["Bekenstein–Hawking entropy S_BH / k_B = A / (4 ℓ_P²)", kit.short(sOverK, 4)],
        ["evaporation lifetime τ_evap = 5120 π G² M³ / (ħ c⁴)", `${kit.short(tauYr, 3)} yr`],
        ["lapse at apparent horizon throat α(r_AH = 0.5 M)", kit.short(alphaAH, 4)],
      ]));
    }

    massSlider.input.addEventListener("input", draw);
    sliceChoice.input.addEventListener("input", draw);
    kit.onResize(draw);
    draw();
  });
})();
