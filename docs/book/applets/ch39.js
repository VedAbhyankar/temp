/*
 * Chapter 39's applet, "Plasma physics and magnetohydrodynamics".
 *
 *   ch39.mhd_waves  Friedrichs phase-speed polar diagram of ideal MHD: fast magnetosonic v_f(θ),
 *                   shear Alfvén v_A |cos θ|, and slow magnetosonic v_s(θ) phase speeds against
 *                   propagation angle θ relative to the magnetic field B₀ and acoustic-to-Alfvén
 *                   ratio c_s / v_A (plasma beta β_p = (2/γ) (c_s / v_A)²).
 */
"use strict";

(function () {
  const kit = globalThis.BookApplets;

  const CS_OVER_VA = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0];
  const ANGLES = Array.from({ length: 19 }, (_, i) => i * 5); // 0° to 90°
  const GAMMA = 5 / 3;

  /** Phase speeds normalized by v_A at angle theta (radians) for ratio r = c_s / v_A. */
  function speeds(r, theta) {
    const c = Math.cos(theta);
    const r2 = r * r;
    const sum = 1 + r2;
    const disc = Math.sqrt(Math.max(0, sum * sum - 4 * r2 * c * c));
    const vf = Math.sqrt(0.5 * (sum + disc));
    const vs = Math.sqrt(Math.max(0, 0.5 * (sum - disc)));
    const va = Math.abs(c);
    return { vf, va, vs };
  }

  kit.define("ch39.mhd_waves", (root) => {
    const ratioSlider = kit.slider(root, {
      name: "ratio",
      label: "sound / Alfvén speed c_s / v_A =",
      values: CS_OVER_VA,
      start: 2,
      show: (v) => v.toFixed(2),
    });
    const angleSlider = kit.slider(root, {
      name: "theta",
      label: "wave angle θ to B₀ =",
      values: ANGLES,
      start: 7,
      show: (v) => `${v}°`,
    });

    const canvas = kit.el("canvas", {
      style: "width:100%;height:300px;display:block;margin:8px 0 6px 0;border:1px solid var(--rule, #d8d4cc);border-radius:4px;background:var(--paper, #fff);",
    });
    const out = kit.el("div");
    root.append(kit.controls(ratioSlider.node, angleSlider.node), canvas, out);

    function draw() {
      const r = ratioSlider.value;
      const deg = angleSlider.value;
      const theta = (deg * Math.PI) / 180;
      const betaP = (2 / GAMMA) * r * r;

      const dpr = Math.max(1, globalThis.devicePixelRatio || 1);
      const cssW = Math.max(canvas.clientWidth || 520, 280);
      const cssH = 300;
      if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
        canvas.width = Math.round(cssW * dpr);
        canvas.height = Math.round(cssH * dpr);
      }
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      ctx.save();
      ctx.scale(dpr, dpr);
      ctx.clearRect(0, 0, cssW, cssH);

      const cx = cssW * 0.5;
      const cy = cssH * 0.52;
      const maxSpeed = Math.hypot(1, r) * 1.15;
      const scale = Math.min(cssW * 0.42, cssH * 0.42) / maxSpeed;

      // Polar reference rings
      ctx.strokeStyle = "#e3dfd6";
      ctx.lineWidth = 1;
      for (const ring of [0.5, 1.0, 1.5, 2.0]) {
        if (ring > maxSpeed) continue;
        ctx.beginPath();
        ctx.arc(cx, cy, ring * scale, 0, 2 * Math.PI);
        ctx.stroke();
      }

      // Axes: B₀ horizontal, k_⊥ vertical
      ctx.strokeStyle = "#b5afa3";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(cx - maxSpeed * scale - 8, cy);
      ctx.lineTo(cx + maxSpeed * scale + 8, cy);
      ctx.moveTo(cx, cy - maxSpeed * scale - 8);
      ctx.lineTo(cx, cy + maxSpeed * scale + 8);
      ctx.stroke();

      ctx.fillStyle = "#5a564f";
      ctx.font = "11px system-ui, -apple-system, sans-serif";
      ctx.fillText("B₀ (θ = 0°)", cx + maxSpeed * scale - 46, cy - 8);
      ctx.fillText("⊥ B₀ (θ = 90°)", cx + 6, cy - maxSpeed * scale + 6);

      // Helper to trace polar branch
      const trace = (fn, color, width, dash = []) => {
        ctx.beginPath();
        ctx.strokeStyle = color;
        ctx.lineWidth = width;
        ctx.setLineDash(dash);
        const N = 240;
        for (let i = 0; i <= N; i += 1) {
          const a = (2 * Math.PI * i) / N;
          const v = fn(a);
          const px = cx + v * scale * Math.cos(a);
          const py = cy - v * scale * Math.sin(a);
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.closePath();
        ctx.stroke();
        ctx.setLineDash([]);
      };

      trace((a) => speeds(r, a).vf, "#1d5fc8", 2.2);
      trace((a) => speeds(r, a).va, "#1a7f37", 1.8, [6, 4]);
      trace((a) => speeds(r, a).vs, "#b8295b", 2.0);

      // Active propagation ray at angle theta
      const cur = speeds(r, theta);
      const rayLen = maxSpeed * scale;
      ctx.strokeStyle = "#444038";
      ctx.lineWidth = 1.2;
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + rayLen * Math.cos(theta), cy - rayLen * Math.sin(theta));
      ctx.stroke();
      ctx.setLineDash([]);

      // Intersection markers along ray
      for (const [val, color] of [
        [cur.vf, "#1d5fc8"],
        [cur.va, "#1a7f37"],
        [cur.vs, "#b8295b"],
      ]) {
        const px = cx + val * scale * Math.cos(theta);
        const py = cy - val * scale * Math.sin(theta);
        ctx.beginPath();
        ctx.arc(px, py, 4.2, 0, 2 * Math.PI);
        ctx.fillStyle = color;
        ctx.fill();
      }

      // Legend in upper-left corner
      const legendItems = [
        ["#1d5fc8", "fast magnetosonic v_f(θ)"],
        ["#1a7f37", "shear Alfvén v_A |cos θ|"],
        ["#b8295b", "slow magnetosonic v_s(θ)"],
      ];
      legendItems.forEach(([col, text], idx) => {
        const ly = 20 + idx * 16;
        ctx.fillStyle = col;
        ctx.fillRect(14, ly - 8, 12, 3);
        ctx.fillStyle = "#3a3731";
        ctx.fillText(text, 32, ly - 3);
      });

      ctx.restore();

      const ordered = cur.vs <= cur.va + 1e-12 && cur.va <= cur.vf + 1e-12;
      out.replaceChildren(kit.readout([
        ["plasma beta β_p = (2/γ)(c_s/v_A)² (γ = 5/3)", kit.short(betaP, 4)],
        ["fast magnetosonic phase speed v_f(θ) / v_A", kit.short(cur.vf, 5)],
        ["shear Alfvén phase speed |cos θ|", kit.short(cur.va, 5)],
        ["slow magnetosonic phase speed v_s(θ) / v_A", kit.short(cur.vs, 5)],
        ["phase-speed ordering v_s ≤ v_A |cos θ| ≤ v_f", kit.verdict(ordered, "holds", "broken")],
        ["perpendicular fast speed √(1 + c_s²/v_A²)", kit.short(Math.hypot(1, r), 5)],
      ]));
    }

    ratioSlider.input.addEventListener("input", draw);
    angleSlider.input.addEventListener("input", draw);
    kit.onResize(draw);
    draw();
  });
})();
