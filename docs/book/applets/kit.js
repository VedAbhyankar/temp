/*
 * The book's applet kit: what every applet in docs/book/applets/tierN.js shares.
 *
 * An applet is defined by name, BookApplets.define("tier0.euler_dt", mount), and a
 * chapter places it with {{applet:tier0.euler_dt}} inside a ::: figure. When the page
 * has loaded, mount(root, kit) is called with the figure's empty panel; it builds its
 * controls and drawings there. Every number an applet shows is worked out by the port
 * of the engine's arithmetic (docs/lab/guide/quantity.js, globalThis.PhysicsQuantity) and
 * the ports of later tiers in docs/book/port/, so it carries its range as the
 * engine's numbers do. Colours are the book's: blue a range the engine computed, pink
 * the exact value or the calculator.
 */
"use strict";

(function () {
  const Q = globalThis.PhysicsQuantity;
  const defined = new Map();
  const SVG = "http://www.w3.org/2000/svg";

  function define(name, mount) {
    if (defined.has(name)) throw new Error(`the applet ${name} is defined twice`);
    defined.set(name, mount);
  }

  // --- writing numbers --------------------------------------------------------------------

  const SUPERSCRIPT = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
  const power = (k) => `10${String(k).split("").map((c) => SUPERSCRIPT[c]).join("")}`;

  /** A number to `digits` figures as a book prints it: −0.01, 2.5 × 10⁻¹⁴. */
  function short(x, digits = 4) {
    const written = Q.pyFormatG(x, digits);
    const [mantissa, exponent] = written.split("e");
    const shown = exponent === undefined ? mantissa : `${mantissa} × ${power(Number(exponent))}`;
    return shown.replace(/-/g, "−");
  }
  /** A dimension as a book prints a unit: "kg m^2/s^2" as kg m²/s². */
  const unit = (dimension) => String(dimension).replace(/\^(-?\d+)/g, (_, k) => k.split("").map((c) => SUPERSCRIPT[c]).join(""));
  const unitOf = (q) => (q.dimension.equals(Q.DIMENSIONLESS) ? "" : ` ${unit(q.dimension)}`);

  /** "99.99 ± 0.01 m": a quantity's value and radius, to `digits` figures. */
  function range(q, digits = 6) {
    if (!q.radius) return `${short(q.value, digits)}${unitOf(q)}, exact`;
    return `${short(q.value, digits)} ± ${short(q.radius, 2)}${unitOf(q)}`;
  }

  /** "[99.98, 100] m": the ends of a quantity's range. */
  function ends(q, digits = 6) {
    return `[${short(q.lower, digits)}, ${short(q.upper, digits)}]${unitOf(q)}`;
  }

  // --- the page -------------------------------------------------------------------------------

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

  function svg(tag, attributes = {}, text) {
    const node = document.createElementNS(SVG, tag);
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function verdict(ok, yes, no) {
    return el("span", { class: `verdict ${ok ? "ok" : "no"}`, text: ok ? `${yes} ✓` : `${no} ✗` });
  }

  function refusal(error) {
    if (!(error instanceof Q.PyError)) throw error;
    return el("p", { class: "refusal" }, [el("b", { text: `${error.name}: ` }), error.message]);
  }

  /** A readout: a list of (term, value) rows; a value may be text or a node. */
  function readout(pairs) {
    const list = el("dl");
    for (const [term, value] of pairs) {
      if (value === null || value === undefined) continue;
      list.append(el("dt", { text: term }), el("dd", {}, value));
    }
    return el("div", { class: "readout" }, list);
  }

  // --- controls -------------------------------------------------------------------------------

  function controlId(root, name) {
    return `${root.id}-${name}`;
  }

  /** A slider whose positions are `values` (numbers or decimal text); shows the value chosen. */
  function slider(root, { name, label, values, start = 0, show = (v) => String(v) }) {
    const id = controlId(root, name);
    const shown = el("span", { class: "value" });
    const input = el("input", {
      type: "range", id, min: "0", max: String(values.length - 1), step: "1", value: String(start),
    });
    const node = el("label", { for: id }, [el("span", {}, [`${label} `, shown]), input]);
    const control = {
      node,
      input,
      get index() {
        return Number(input.value);
      },
      get value() {
        return values[Number(input.value)];
      },
      set index(i) {
        input.value = String(i);
        shown.textContent = show(values[i]);
      },
    };
    shown.textContent = show(values[start]);
    input.addEventListener("input", () => (shown.textContent = show(control.value)));
    return control;
  }

  function check(root, { name, label, checked = false }) {
    const id = controlId(root, name);
    const input = el("input", { type: "checkbox", id });
    input.checked = checked;
    const node = el("label", { class: "check", for: id }, [input, label]);
    return { node, input, get value() { return input.checked; } };
  }

  function choice(root, { name, label, options, start = 0 }) {
    const id = controlId(root, name);
    const select = el("select", { id }, options.map(([value, words]) => el("option", { value, text: words })));
    select.selectedIndex = start;
    const node = el("label", { for: id }, [label, select]);
    return { node, input: select, get value() { return select.value; } };
  }

  function button(root, { name, label }) {
    return el("button", { type: "button", id: controlId(root, name), text: label });
  }

  function controls(...nodes) {
    return el("div", { class: "controls" }, nodes);
  }

  // --- charts --------------------------------------------------------------------------------

  const redraws = [];
  let pending = false;
  globalThis.addEventListener("resize", () => {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      for (const draw of redraws) draw();
    });
  });

  /** Call draw now and again whenever the window's width changes. */
  function onResize(draw) {
    redraws.push(draw);
    draw();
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
    const shown = t.toFixed(Math.min(decimals + 1, 8));
    return (shown.includes(".") ? shown.replace(/\.?0+$/, "") : shown).replace("-", "−") || "0";
  }

  /**
   * A chart in `container`: an SVG as wide as the container, axes with ticks, and
   * scales sx, sy from data to pixels (each logarithmic if asked). Returns
   * { root, sx, sy, box }.
   */
  function chart(container, { xs, ys, height = 250, xlabel = "", ylabel = "", xlog = false, ylog = false,
    xunit = "", yunit = "" }) {
    container.replaceChildren();
    const width = Math.max(container.clientWidth || 520, 260);
    const box = { left: 58, right: width - 14, top: 22, bottom: height - 38 };
    const tx = (v) => (xlog ? Math.log10(v) : v);
    const ty = (v) => (ylog ? Math.log10(v) : v);
    const [x0, x1] = xs.map(tx);
    const [y0, y1] = ys.map(ty);
    const sx = (v) => box.left + ((tx(v) - x0) / (x1 - x0)) * (box.right - box.left);
    const sy = (v) => box.bottom - ((ty(v) - y0) / (y1 - y0)) * (box.bottom - box.top);
    const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height, role: "img" });
    const axisTicks = (low, high, log, count) =>
      log
        ? Array.from({ length: Math.floor(high) - Math.ceil(low) + 1 }, (_, i) => Math.ceil(low) + i)
          .map((k) => [10 ** k, power(k)])
        : (({ ticks, step }) => ticks.map((t) => [t, tickLabel(t, step)]))(niceTicks(low, high, count));
    for (const [t, words] of axisTicks(y0, y1, ylog, 4)) {
      root.append(svg("line", { class: "grid", x1: box.left, x2: box.right, y1: sy(t), y2: sy(t) }));
      root.append(svg("text", { x: box.left - 6, y: sy(t) + 4, "text-anchor": "end" }, words + yunit));
    }
    for (const [t, words] of axisTicks(x0, x1, xlog, Math.max(3, Math.round(width / 110)))) {
      root.append(svg("line", { class: "grid", x1: sx(t), x2: sx(t), y1: box.top, y2: box.bottom }));
      root.append(svg("text", { x: sx(t), y: box.bottom + 16, "text-anchor": "middle" }, words + xunit));
    }
    root.append(svg("line", { class: "axis", x1: box.left, x2: box.right, y1: box.bottom, y2: box.bottom }));
    root.append(svg("line", { class: "axis", x1: box.left, x2: box.left, y1: box.top, y2: box.bottom }));
    if (xlabel) {
      root.append(svg("text", { x: (box.left + box.right) / 2, y: height - 4, "text-anchor": "middle" }, xlabel));
    }
    if (ylabel) root.append(svg("text", { x: box.left, y: 12 }, ylabel));
    const clipId = `clip-${Math.random().toString(36).slice(2)}`;
    const clip = svg("clipPath", { id: clipId });
    clip.append(svg("rect", { x: box.left, y: box.top, width: box.right - box.left, height: box.bottom - box.top }));
    root.append(clip);
    const plot = svg("g", { "clip-path": `url(#${clipId})` });
    root.append(plot);
    container.append(root);
    return { root, plot, sx, sy, box, width, height };
  }

  /** A polyline of (x, y) points in a chart, drawn in its clipped area. */
  function path(c, points, attributes = {}) {
    const d = points.map(([x, y], i) => `${i ? "L" : "M"}${c.sx(x).toFixed(1)},${c.sy(y).toFixed(1)}`).join("");
    const node = svg("path", { d, fill: "none", ...attributes });
    c.plot.append(node);
    return node;
  }

  /** The region between lows and highs over xs: a range drawn as a band. */
  function band(c, xs, lows, highs, attributes = { class: "band" }) {
    const top = xs.map((x, i) => `${c.sx(x).toFixed(1)},${c.sy(highs[i]).toFixed(1)}`);
    const bottom = xs.map((x, i) => `${c.sx(x).toFixed(1)},${c.sy(lows[i]).toFixed(1)}`).reverse();
    const node = svg("polygon", { points: top.concat(bottom).join(" "), ...attributes });
    c.plot.append(node);
    return node;
  }

  function dot(c, x, y, r = 3.5, attributes = { class: "range-dot" }) {
    const node = svg("circle", { cx: c.sx(x), cy: c.sy(y), r, ...attributes });
    c.plot.append(node);
    return node;
  }

  function label(c, x, y, words, attributes = {}) {
    const node = svg("text", { x: c.sx(x), y: c.sy(y), ...attributes }, words);
    c.root.append(node);
    return node;
  }

  function legend(entries) {
    return el(
      "p",
      { class: "legend" },
      entries.map(([kind, words]) => el("span", {}, [el("i", { class: `key ${kind}` }), words])),
    );
  }

  /** A loop of animation frames: while running, tick(the seconds since the last frame). */
  function animate(tick) {
    let last = null;
    let running = false;
    const frame = (now) => {
      if (!running) return;
      if (last !== null) tick((now - last) / 1000);
      last = now;
      requestAnimationFrame(frame);
    };
    return {
      start() {
        if (running) return;
        running = true;
        last = null;
        requestAnimationFrame(frame);
      },
      stop() {
        running = false;
      },
      get running() {
        return running;
      },
    };
  }

  // --- starting every applet on the page ---------------------------------------------------

  function start() {
    for (const root of document.querySelectorAll("[data-applet]")) {
      const name = root.dataset.applet;
      const mount = defined.get(name);
      root.replaceChildren();
      if (!mount) {
        root.append(el("p", { class: "refusal", text: `No applet ${name} is defined on this page.` }));
        continue;
      }
      try {
        mount(root, kit);
      } catch (error) {
        console.error(error);
        root.append(el("p", { class: "refusal", text: `The applet ${name} stopped: ${error.message}` }));
      }
    }
  }

  const kit = Object.freeze({
    Q,
    define,
    short,
    unit,
    range,
    ends,
    el,
    svg,
    verdict,
    refusal,
    readout,
    slider,
    check,
    choice,
    button,
    controls,
    onResize,
    chart,
    path,
    band,
    dot,
    label,
    legend,
    animate,
    niceTicks,
  });
  globalThis.BookApplets = kit;

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else queueMicrotask(start);
})();
