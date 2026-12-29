"""The guide to dimensions and error ranges, docs/lab/guide/correctness.html.

The guide is built; nobody writes it by hand: tools/build_guide.py fills a template
with code cut from the engine's own files, an assumptions table read from the
registries, and example results the engine works out as the page is built. Its
instruments run in the reader's browser, on a JavaScript port of the engine's
arithmetic, docs/lab/guide/quantity.js.

These tests keep all of that honest. The page on disk is the page a fresh
build makes, so it is never stale. Every piece of code it shows is its source
file's own text, at the lines the page names. Every instrument is on the page.
And the port gives the engine's answers bit for bit: thousands of seeded cases
of addition, subtraction, multiplication, division, square roots, decimals,
quoted figures, agreement, the calculator's roots and the dropped ball's whole
run, each worked out by the engine in Python and by the port under Deno, every
value and radius compared as float.hex() writes it, every refusal by its class
and message. Without Deno the port's test is skipped.
"""

import html
import importlib.util
import json
import math
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from physics.kinematics.line_particle import Particle1D
from physics.kinematics import line_closed_form as closed_form
from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Dimension,
    Quantity,
    agrees,
    between,
    decimal,
    quoted,
    sqrt,
)
from simulation.observables import readings
from simulation.scene import Scene

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "lab" / "guide" / "correctness.html"
HARNESS = ROOT / "tests" / "guide_port_harness.js"
DENO = shutil.which("deno") or next(
    (path for path in ("/opt/homebrew/bin/deno", "/usr/local/bin/deno") if Path(path).exists()),
    None,
)
INSTRUMENTS = (
    "applet-dimensions",
    "applet-twosum",
    "applet-propagation",
    "applet-property",
    "applet-decimals",
    "applet-euler",
)
SNIPPET = re.compile(
    r'<code class="src" data-path="([^"]+)" data-first="(\d+)" data-last="(\d+)">(.*?)</code>',
    re.DOTALL,
)


def build_guide():
    """tools/build_guide.py, loaded by its path: tools/ is not a package."""
    spec = importlib.util.spec_from_file_location("build_guide", ROOT / "tools" / "build_guide.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def page():
    return PAGE.read_text(encoding="utf-8")


# --- the page --------------------------------------------------------------------------


def test_the_guide_on_disk_is_what_a_fresh_build_makes():
    # A change to the engine, the template, the port or the instruments without a rebuild
    # (python tools/build_guide.py) fails here.
    assert page() == build_guide().render()


def test_every_guide_page_on_disk_is_what_a_fresh_build_makes():
    # each tier's walkthrough of its hardest parts, and the index of every page
    built = build_guide().render_all()
    assert len(built) >= 3
    for out, made in built.items():
        assert out.read_text(encoding="utf-8") == made, f"rebuild {out.name}"


def test_every_piece_of_code_on_the_page_is_its_files_own_text_at_the_lines_it_names():
    snippets = SNIPPET.findall(page())
    assert len(snippets) >= 40
    for path, first, last, shown in snippets:
        text = html.unescape(re.sub(r"<[^>]+>", "", shown))
        source = (ROOT / path).read_text(encoding="utf-8")
        assert text in source, path
        lines = source.splitlines()[int(first) - 1 : int(last)]
        assert text == "\n".join(lines), f"{path} lines {first}-{last}"


def test_every_instrument_is_on_the_page_and_every_control_has_an_id():
    text = page()
    for instrument in INSTRUMENTS + ("hero-strip",):
        assert f'id="{instrument}"' in text, instrument
    for control in re.findall(r"<(?:input|select|button|textarea)\b[^>]*>", text):
        assert re.search(r'\bid="[\w-]+"', control), control
    # the instruments run on the port, inlined with them
    for script in ("quantity.js", "applets.js"):
        assert (ROOT / "docs" / "lab" / "guide" / script).read_text(encoding="utf-8") in text


def test_every_assumption_in_the_registries_has_a_row_in_the_guide():
    text = page()
    registered = readings.assumptions_held()
    assert {(a["layer"], a["tier"]) for a in registered} >= {
        ("engine", 0),
        ("engine", 1),
        ("simulation", 0),
        ("simulation", 1),
    }
    for assumption in registered:
        assert f'<tr id="assumption-{assumption["id"]}"' in text, assumption["id"]
        assert html.escape(assumption["statement"]) in text, assumption["id"]


def test_the_page_keeps_to_what_its_host_allows():
    # The host wraps the page in its own document, allows scripts from a few CDNs and
    # stylesheets from Google Fonts only, and shows no dialogs or downloads.
    text = page()
    assert text.startswith("<title>Dimensions and Error Ranges</title>\n<style>")
    lowered = text.lower()
    for forbidden in (
        r"<!doctype",
        r"<html\b",
        r"<head\b",
        r"<body\b",
        r"<script\s+src",
        r"<link\b",
    ):
        assert not re.search(forbidden, lowered), forbidden
    for call in (
        "fetch(",
        "xmlhttprequest",
        "alert(",
        "confirm(",
        "prompt(",
        ".print(",
        "download=",
    ):
        assert call not in lowered, call
    assert set(re.findall(r"https://[\w.-]+", text)) == {"https://fonts.googleapis.com"}
    assert set(re.findall(r"http://[\w./-]+", text)) <= {"http://www.w3.org/2000/svg"}


# --- the cases: drawn from a seeded generator, the same every run ----------------------

DIMENSIONS = [(0, 0), (1, 0), (0, 1), (1, -1), (1, -2), (2, 0), (0, 2), (-1, 0)]
NOTABLE = [
    0.0, -0.0, 0.1, 0.2, 0.3, 1.0, 2.0, 3.0, 0.5, 9.8, -9.8, 14.7, 2.0203050891044216,
    1e-310, 5e-324, -5e-324, 2.0**-1022, 1e300, -1e300, 1e154, 2.0**-450, 2.0**450,
    2.0**-449, 1.7976931348623157e308, 134217729.0, 1e-200, 1e200,
]  # fmt: skip


def draw_value(rng):
    roll = rng.random()
    if roll < 0.6:  # as the engine's own property test draws them
        return rng.choice([-1, 1]) * 10.0 ** rng.uniform(-30, 30) * rng.random()
    if roll < 0.72:
        return rng.choice(NOTABLE)
    if roll < 0.86:
        return rng.choice([-1, 1]) * 10.0 ** rng.uniform(-320, 308) * rng.random()
    return rng.randint(-200, 200) / rng.choice([1, 2, 4, 8, 10, 3, 7, 1000])


def draw_radius(rng, value):
    roll = rng.random()
    if roll < 0.4:
        return 0.0
    if roll < 0.8:
        return abs(value) * 10.0 ** rng.uniform(-17, -1)
    if roll < 0.9:
        wide = abs(value) * rng.uniform(0.5, 3.0)  # a range that may hold zero
        return wide if math.isfinite(wide) else abs(value)
    return rng.choice([5e-324, 1e-320, 1e-300, 1e-17, 0.1, 1.0])


def draw_quantity(rng, dimension=None):
    value = draw_value(rng)
    return {
        "v": value,
        "r": draw_radius(rng, value),
        "d": dimension or rng.choice(DIMENSIONS),
    }


def decimal_text(rng, junk=False):
    if junk and rng.random() < 0.15:
        return rng.choice(
            ["", ".", "-", "1e", "5e", "1.2.3", "--5", "abc", "1e+", "e5", "1_0", "+-5e2", "1e--5"]
        )
    digits = "".join(rng.choice("0123456789") for _ in range(rng.randint(1, 22)))
    if digits.strip("0") == "":
        digits = digits[:-1] + str(rng.randint(1, 9))  # a zero's sign depends on history
    roll = rng.random()
    if roll < 0.3:
        text = digits
    else:
        cut = rng.randint(0, len(digits))
        text = digits[:cut] + "." + digits[cut:]
    if rng.random() < 0.35:
        reach = 330 if rng.random() < 0.1 else 30
        text += rng.choice("eE") + rng.choice(["", "+", "-"]) + str(rng.randint(0, reach))
    sign = rng.random()
    text = ("-" if sign < 0.3 else "+" if sign < 0.35 else "") + text
    return f" {text} " if rng.random() < 0.05 else text


def same_number_written_twice(rng):
    whole, fraction = str(rng.randint(0, 999)), str(rng.randint(1, 999))
    text = f"{whole}.{fraction}"
    return text, rng.choice([text + "000", f"{whole}{fraction}e-{len(fraction)}", "0" + text])


def touching(rng):
    """Two ranges that touch, or nearly: agrees() decided at its very edge."""
    a = draw_quantity(rng, [1, 0])
    a["r"] = abs(a["v"]) * 10.0 ** rng.uniform(-16, -2)
    b_radius = abs(a["v"]) * 10.0 ** rng.uniform(-16, -2)
    q = Quantity(a["v"], METRE, a["r"])
    edge = q.upper + b_radius if rng.random() < 0.5 else q.lower - b_radius
    for _ in range(rng.randint(0, 3)):
        edge = math.nextafter(edge, rng.choice([math.inf, -math.inf]))
    return a, {"v": edge, "r": b_radius, "d": [1, 0]}


def motion(rng):
    x0, v0 = rng.uniform(-100, 100), rng.uniform(-50, 50)
    a, x = rng.choice([-1, 1]) * rng.uniform(0.1, 20), rng.uniform(-100, 100)
    roll = rng.random()
    if roll < 0.1:
        a = 0.0  # a line, or a body at rest
        v0 = rng.choice([v0, 0.0])
    elif roll < 0.2:
        x = x0 - v0 * v0 / (2 * a)  # the top of the arc: a tangency
    radius = (lambda v: abs(v) * 10.0 ** rng.uniform(-16, -3)) if rng.random() < 0.3 else None
    spec = {}
    for name, value, dimension in (
        ("x0", x0, [1, 0]),
        ("v0", v0, [1, -1]),
        ("a", a, [1, -2]),
        ("x", x, [1, 0]),
    ):
        spec[name] = {"v": value, "r": radius(value) if radius else 0.0, "d": dimension}
    if rng.random() < 0.05:
        spec["a"]["r"] = abs(spec["a"]["v"]) * 2 + 0.01  # an acceleration that may be zero
    return spec


def tiny(rng, low, high):
    """A number between 2**-high and 2**-(low - 1), of either sign: below Dekker's range."""
    return rng.choice([-1, 1]) * rng.uniform(1, 2) * 2.0 ** -rng.randint(low, high)


def subnormal_cases(rng):
    """Results below 2**-1022, where half an ulp would itself round to zero: products
    outside Dekker's range, quotients by large numbers, results that underflow to zero,
    square roots of subnormal numbers, and decimals that binary64 holds only as subnormals."""
    cases = []
    for _ in range(150):
        a = {"v": tiny(rng, 480, 560), "r": 0.0, "d": [1, 0]}
        b = {"v": tiny(rng, 480, 560), "r": 0.0, "d": [1, 0]}
        if rng.random() < 0.3:
            a["r"] = abs(a["v"]) * 10.0 ** rng.uniform(-16, -2)
        cases.append({"kind": "binary", "op": "mul", "a": a, "b": b})
    for _ in range(150):
        a = {"v": tiny(rng, 1000, 1070), "r": 0.0, "d": [1, 0]}
        b = {"v": rng.choice([-1, 1]) * 2.0 ** rng.uniform(1, 80), "r": 0.0, "d": [0, 1]}
        if rng.random() < 0.3:
            b["r"] = abs(b["v"]) * 10.0 ** rng.uniform(-16, -2)
        cases.append({"kind": "binary", "op": "div", "a": a, "b": b})
    for _ in range(40):
        v = abs(tiny(rng, 1023, 1074))
        cases.append({"kind": "sqrt", "a": {"v": v, "r": 0.0, "d": [2, 0]}})
    for text in (
        "1e-320", "3e-324", "2e-324", "2.4703282292062327e-324", "2.4703282292062328e-324",
        "4.9e-324", "5e-324", "1e-310", "-1e-320", "7e-325", "2.2250738585072011e-308",
        "2.2250738585072014e-308", "1.5e-323",
    ):  # fmt: skip
        cases.append({"kind": "decimal", "text": text, "d": [1, 0]})
        cases.append({"kind": "quoted", "text": text, "d": [1, 0]})
    return cases


def malformed_after_known_cases():
    """Each number written correctly first, so that decimal() knows it, then written
    wrongly: the wrong figure is refused all the same."""
    cases = []
    for number in ("1", "2.5", "-3", "10", "0.001", "7e2"):
        cases.append({"kind": "decimal", "text": number, "d": [1, 0]})
        for wrong in (
            f"{number}e", f"+-{number}", f"{number}e+-2", f"--{number}", f"{number}.5.",
            f"{number}e1.5", f"{number}ee2", f"{number} e2", f"{number}_0", f"++{number}",
        ):  # fmt: skip
            cases.append({"kind": "decimal", "text": wrong, "d": [1, 0]})
            cases.append({"kind": "quoted", "text": wrong, "d": [1, 0]})
    for text in ("+.5", "-.5e-3", "5.", ".5", "e5", ".", "-", " 7 ", "1E5", "+1e+05", "1e-0"):
        cases.append({"kind": "decimal", "text": text, "d": [0, 1]})
    return cases


def port_cases():
    rng = random.Random(20261006)
    cases = []
    for _ in range(1600):
        op = rng.choice(["add", "sub", "mul", "div"])
        a, b = draw_quantity(rng), draw_quantity(rng)
        if op in ("add", "sub") and rng.random() < 0.92:
            b["d"] = a["d"]
        roll = rng.random()
        if roll < 0.08:
            a = a["v"]  # a plain number on the left
        elif roll < 0.16:
            b = b["v"]
        cases.append({"kind": "binary", "op": op, "a": a, "b": b})
    for _ in range(350):
        a = draw_quantity(rng, rng.choice([(2, 0), (0, 2), (2, -2), (1, 0)]))
        if rng.random() < 0.8:
            a["v"] = abs(a["v"])
        cases.append({"kind": "sqrt", "a": a})
    for kind in ("neg", "abs", "bounds", "text", "float"):
        for _ in range(60):
            cases.append({"kind": kind, "a": draw_quantity(rng)})
    for _ in range(60):
        cases.append({"kind": "pow", "a": draw_quantity(rng), "n": rng.randint(-3, 4)})
        a = draw_quantity(rng)
        cases.append({"kind": "widened", "a": a, "b": draw_quantity(rng, a["d"])})
    for _ in range(40):
        steps = []
        for _ in range(rng.randint(1, 4)):
            op = rng.choice(["mul", "div", "pow"])
            steps.append([op, rng.randint(-3, 3) if op == "pow" else list(rng.choice(DIMENSIONS))])
        cases.append({"kind": "dimension", "d": list(rng.choice(DIMENSIONS)), "steps": steps})
    for _ in range(600):
        cases.append(
            {"kind": "decimal", "text": decimal_text(rng), "d": list(rng.choice(DIMENSIONS))}
        )
    for _ in range(100):
        text, other = same_number_written_twice(rng)
        if rng.random() < 0.3:
            other = decimal_text(rng)
        cases.append({"kind": "decimal_difference", "text": text, "other": other, "d": [1, -2]})
    for _ in range(350):
        text = decimal_text(rng, junk=True)
        cases.append({"kind": "quoted", "text": text, "d": list(rng.choice(DIMENSIONS))})
    for _ in range(300):
        if rng.random() < 0.5:
            a, b = touching(rng)
        else:
            a = draw_quantity(rng)
            b = draw_quantity(rng, a["d"] if rng.random() < 0.95 else None)
        cases.append({"kind": "agrees", "a": a, "b": b})
    for _ in range(200):
        a = draw_quantity(rng)
        cases.append({"kind": "between", "a": a, "b": draw_quantity(rng, a["d"])})
    for _ in range(300):
        cases.append({"kind": "roots", **motion(rng)})
    for _ in range(30):
        start = motion(rng)
        dt = {"v": rng.choice([0.1, 0.01, 0.001, 0.05]), "r": 0.0, "d": [0, 1]}
        if rng.random() < 0.2:
            dt["r"] = dt["v"] * 1e-3
        cases.append(
            {"kind": "steps", "x0": start["x0"], "v0": start["v0"], "a": start["a"], "dt": dt}
            | {"n": rng.randint(1, 300)}
        )
    cases += subnormal_cases(rng) + malformed_after_known_cases()
    for x0, v0, a, dt in (
        ("20", "0", "-9.8", "0.001"),
        ("20", "0", "-9.8", "0.1"),
        ("20", "0", "-9.8", "0.05"),
        ("20", "0", "-9.8", "0.0125"),
        ("20", "0", "-9.8", "0.3"),
        ("0", "14.7", "-9.8", "0.01"),
        ("-100", "0", "2", "0.01"),
        ("44.1", "0", "-9.8", "0.002"),
    ):
        cases.append({"kind": "fall", "x0": x0, "v0": v0, "a": a, "dt": dt})
    return cases


# --- the engine's answers ----------------------------------------------------------------


def quantity(spec):
    return Quantity(spec["v"], Dimension(*spec["d"]), spec["r"])


def operand(spec):
    return spec if isinstance(spec, float) else quantity(spec)


def figure(q):
    return [q.value.hex(), q.radius.hex(), str(q.dimension)]


def falling(case):
    scene = Scene(step_size=decimal(case["dt"], SECOND))
    ball = scene.add_object(
        "Ball",
        x=decimal(case["x0"], METRE),
        v=decimal(case["v0"], METRE_PER_SECOND),
        a=decimal(case["a"], METRE_PER_SECOND_SQUARED),
    )
    watch = scene.watch_position(ball.id, 0.0 * METRE)
    scene.stop_when(watch)
    scene.run()
    occurrence = scene.occurrences(watch)[0]
    trace = scene.trace(ball.id)
    windows = occurrence.state_windows.get(ball.id)
    states = occurrence.calculator_states.get(ball.id)
    return {
        "noticed": figure(occurrence.noticed),
        "states": [figure(q) for q in occurrence.states[ball.id]],
        "window_start": figure(occurrence.window_start),
        "window": None if occurrence.window is None else figure(occurrence.window),
        "state_windows": None if windows is None else [figure(q) for q in windows],
        "calculator": None if occurrence.calculator is None else figure(occurrence.calculator),
        "calculator_states": None if states is None else [figure(q) for q in states],
        "validated": occurrence.validated,
        "reason": occurrence.reason,
        "trace": {
            name: [value.hex() for value in getattr(trace, name)]
            for name in ("time", "time_radius", "x", "x_radius", "v", "v_radius", "a", "a_radius")
        },
    }


def engine_answer(case):
    kind = case["kind"]
    if kind == "binary":
        a, b = operand(case["a"]), operand(case["b"])
        operations = {
            "add": lambda: a + b,
            "sub": lambda: a - b,
            "mul": lambda: a * b,
            "div": lambda: a / b,
        }
        return figure(operations[case["op"]]())
    if kind == "sqrt":
        return figure(sqrt(quantity(case["a"])))
    if kind in ("neg", "abs"):
        q = quantity(case["a"])
        return figure(-q if kind == "neg" else abs(q))
    if kind == "pow":
        return figure(quantity(case["a"]) ** case["n"])
    if kind == "bounds":
        q = quantity(case["a"])
        return [q.lower.hex(), q.upper.hex()]
    if kind == "widened":
        return figure(quantity(case["a"]).widened_by(quantity(case["b"])))
    if kind == "text":
        q = quantity(case["a"])
        return [str(q), repr(q)]
    if kind == "float":
        return float(quantity(case["a"])).hex()
    if kind == "dimension":
        d = Dimension(*case["d"])
        for op, other in case["steps"]:
            d = (
                d * Dimension(*other)
                if op == "mul"
                else d / Dimension(*other) if op == "div" else d**other
            )
        try:
            root = str(d.root())
        except TypeError as error:  # DimensionError: the class's name is the answer
            root = type(error).__name__
        return [str(d), root]
    if kind == "decimal":
        return figure(decimal(case["text"], Dimension(*case["d"])))
    if kind == "decimal_difference":
        unit = Dimension(*case["d"])
        return figure(decimal(case["text"], unit) - decimal(case["other"], unit))
    if kind == "quoted":
        return figure(quoted(case["text"], Dimension(*case["d"])))
    if kind == "agrees":
        return agrees(quantity(case["a"]), quantity(case["b"]))
    if kind == "between":
        return figure(between(quantity(case["a"]), quantity(case["b"])))
    if kind == "roots":
        found = closed_form.times_at_position(
            quantity(case["x0"]), quantity(case["v0"]), quantity(case["a"]), quantity(case["x"])
        )
        return [figure(root) for root in found]
    if kind == "steps":
        particle = Particle1D(quantity(case["x0"]), quantity(case["v0"]), quantity(case["a"]))
        dt = quantity(case["dt"])
        for _ in range(case["n"]):
            particle.step(dt)
        return [figure(particle.x), figure(particle.v)]
    if kind == "fall":
        return falling(case)
    raise ValueError(kind)


def engine_result(case):
    try:
        return {"ok": engine_answer(case)}
    except (TypeError, ValueError, ArithmeticError) as error:
        return {"error": type(error).__name__, "message": str(error)}


@pytest.mark.skipif(DENO is None, reason="Deno runs the guide's JavaScript; it is not installed")
def test_the_browser_arithmetic_gives_the_engines_answers_bit_for_bit():
    cases = port_cases()
    expected = [engine_result(case) for case in cases]
    run = subprocess.run(
        [DENO, "run", "--no-lock", "--quiet", str(HARNESS)],
        input=json.dumps(cases),
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
        cwd=ROOT,
    )
    assert run.returncode == 0, run.stderr
    actual = json.loads(run.stdout)

    assert len(actual) == len(cases) > 4000
    mismatches = [
        (case, want, got) for case, want, got in zip(cases, expected, actual) if want != got
    ]
    shown = "\n\n".join(
        f"{json.dumps(case)[:400]}\n  engine: {json.dumps(want)[:400]}\n  port:   "
        f"{json.dumps(got)[:400]}"
        for case, want, got in mismatches[:8]
    )
    assert not mismatches, f"{len(mismatches)} of {len(cases)} cases differ:\n{shown}"
    # Every branch was reached: results, refusals of each kind, and a validated landing.
    refusals = {result["error"] for result in expected if "error" in result}
    assert {"DimensionError", "IndeterminateError", "ZeroDivisionError", "ValueError"} <= refusals
    assert "OverflowError" in refusals
    falls = [want["ok"] for case, want in zip(cases, expected) if case["kind"] == "fall"]
    assert all(fall["validated"] for fall in falls)
