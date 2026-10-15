"""tools/rigor_audit.py's rules, each held on small synthetic sources: what each flags, and what it leaves alone.

The snippets are parsed by the tool and are not run. The paths name the package a rule reads: engine/ for the
engine's rules, simulation/presets/ for the data rule, simulation/datasets/ for the rule that leaves figures alone.
"""

import importlib.util
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    """tools/rigor_audit.py, loaded by its path: tools/ is not a package."""
    spec = importlib.util.spec_from_file_location("rigor_audit", ROOT / "tools" / "rigor_audit.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit = _load()
TIER2 = "engine/tier2_dynamics/a.py"


def flagged(rule, files):
    """The (path, line) of each finding of one rule over a set of {path: source} snippets."""
    texts = {path: textwrap.dedent(text) for path, text in files.items()}
    findings, skipped = audit.analyse(texts)
    assert skipped == []
    return [(item.path, item.line) for item in findings if item.rule == rule]


# R1: bare floats


def test_r1_flags_the_builtin_complex_and_a_complex_literal_in_simulation():
    files = {"simulation/scene.py": "z = complex(1.0, 0.0)\nw = 2j\n"}
    assert flagged("R1", files) == [("simulation/scene.py", 1), ("simulation/scene.py", 2)]


def test_r1_flags_a_math_call_in_engine():
    files = {TIER2: "import math\n\ndef f(x):\n    return math.sin(x)\n"}
    assert flagged("R1", files) == [(TIER2, 4)]


def test_r1_flags_a_math_function_imported_under_another_name():
    files = {TIER2: "from math import sqrt as root\n\ndef f(x):\n    return root(x)\n"}
    assert flagged("R1", files) == [(TIER2, 4)]


def test_r1_flags_a_math_call_in_simulation_and_an_unwidened_one_in_an_enclosure_module():
    quantity = "engine/tier0_kinematics_scalar/quantity.py"
    files = {
        quantity: (
            "import math\n\ndef f(x):\n    return math.sqrt(x)\n\n"
            "def g(x):\n    return math.nextafter(math.sqrt(x), math.inf)\n\n"
            "def h(x):\n    return _up(math.exp(x))\n"
        ),
        "simulation/scene.py": "import math\n\ndef g(x):\n    return math.exp(x)\n",
    }
    assert flagged("R1", files) == [(quantity, 4), ("simulation/scene.py", 4)]


def test_r1_ignores_the_constants_of_math():
    files = {TIER2: "import math\n\nTWO_PI = 2 * math.pi\n"}
    assert flagged("R1", files) == []


def test_r1_flags_a_float_literal_return_and_arithmetic_on_a_value_attribute():
    files = {
        TIER2: (
            "def energy():\n"
            "    return 9.81\n"
            "\n"
            "class Box:\n"
            "    def width(self):\n"
            "        return self.hi.value * 2\n"
        )
    }
    assert flagged("R1", files) == [(TIER2, 2), (TIER2, 6)]


def test_r1_flags_a_return_of_a_name_bound_to_a_bare_float_of_float_and_in_a_tuple():
    files = {
        TIER2: (
            "import math\n"
            "def f(x):\n"
            "    y = math.sqrt(x)\n"
            "    return y\n"
            "\n"
            "def g(q):\n"
            "    return float(q)\n"
            "\n"
            "def h(q):\n"
            "    w = q.upper - q.lower\n"
            "    return q, w\n"
        )
    }
    assert flagged("R1", files) == [(TIER2, 3), (TIER2, 4), (TIER2, 7), (TIER2, 11)]


def test_r1_ignores_a_return_of_a_name_or_of_a_call():
    files = {
        TIER2: (
            "def f(x):\n"
            "    y = x\n"
            "    return y\n"
            "\n"
            "def g(q):\n"
            "    return Q(q.value * 2)\n"
        )
    }
    assert flagged("R1", files) == []


# R2: tolerances


def test_r2_flags_a_tolerance_in_a_comparison_with_no_derivation():
    files = {TIER2: "def close(a, b):\n    return abs(a - b) < 1e-9\n"}
    assert flagged("R2", files) == [(TIER2, 2)]


def test_r2_accepts_a_comment_naming_a_derivation_or_an_assumption():
    files = {
        TIER2: (
            "def close(a, b):\n"
            "    return abs(a - b) < 1e-9  # bound: 2 ulp of a, derived in the notes\n"
            "\n"
            "def small(x):\n"
            "    if x < 1e-6:  # A2.4 keeps the step under it\n"
            "        return True\n"
        )
    }
    assert flagged("R2", files) == []


def test_r2_flags_a_power_of_ten_form_and_a_size_below_1e_minus_6():
    files = {TIER2: "def f(x, y):\n    ok = x < 1e-3\n    tiny = y < 0.5e-7\n    return ok, tiny\n"}
    assert flagged("R2", files) == [(TIER2, 2), (TIER2, 3)]


def test_r2_ignores_equality_and_sizes_of_one_or_more():
    files = {TIER2: "def f(x):\n    return x < 2.5 and x == 1e-9 and x > 10\n"}
    assert flagged("R2", files) == []


def test_r2_flags_a_tolerance_assigned_given_as_a_keyword_or_a_default_and_a_size_below_one():
    files = {
        TIER2: (
            "TOL = 1e-9\n"
            "def f(x, tol=1e-12):\n"
            "    return g(x, rel_tol=0.001) and x < 0.01\n"
            "MARGIN = 1.0 + 2.0**-40\n"
            "ok = math.isclose(a, b, 1e-7)\n"
        )
    }
    assert flagged("R2", files) == [(TIER2, 1), (TIER2, 2), (TIER2, 3), (TIER2, 3), (TIER2, 4), (TIER2, 5)]


def test_r2_a_comment_that_says_only_bound_or_estimate_names_no_derivation():
    files = {
        TIER2: (
            "def f(x):\n"
            "    return x < 1e-9  # a bound\n"
            "def g(x):\n"
            "    return x < 1e-9  # estimate\n"
            "def h(x):\n"
            "    return x < 1e-9  # derived from 4 unit roundoff, docs/tier_notes/tier2.md\n"
        )
    }
    assert flagged("R2", files) == [(TIER2, 2), (TIER2, 4)]


# R3: data


def test_r3_flags_a_figure_in_engine():
    files = {TIER2: "G = 6.674e-11\n\ng = 9.81\n"}
    assert flagged("R3", files) == [(TIER2, 1), (TIER2, 3)]


def test_r3_flags_a_two_digit_figure_and_an_exponent_form_but_not_an_eighth():
    files = {TIER2: "g = 9.8\nc = 3e8\nhalf = 1.5\nquarter = 0.25\ntol = 1e-9\n"}
    assert flagged("R3", files) == [(TIER2, 1), (TIER2, 2)]


def test_r3_ignores_counts_exponents_and_indices():
    files = {
        TIER2: (
            "def f(data):\n"
            "    for i in range(100):\n"
            "        x = 2 ** 10\n"
            "        y = [0, 1, 2][0]\n"
            "        z = data[300]\n"
            "    return x, y, z\n"
        )
    }
    assert flagged("R3", files) == []


def test_r3_ignores_the_datasets_and_reads_the_presets_but_not_other_simulation_modules():
    files = {
        "simulation/datasets/moon.py": "RADIUS = 1737.4e3\n",
        "simulation/presets/moon.py": "G = 6.674e-11\n",
        "simulation/scene.py": "G = 6.674e-11\n",
    }
    assert flagged("R3", files) == [("simulation/presets/moon.py", 1)]


# R4: assumptions


def test_r4_flags_a_citation_with_no_enforcing_line():
    files = {TIER2: "def step(x):\n    y = x + 1  # A2.3: the step keeps x finite\n    return y\n"}
    assert flagged("R4", files) == [(TIER2, 2)]


def test_r4_accepts_a_citation_on_a_raise_line_or_before_one_that_names_the_id():
    files = {
        TIER2: (
            "def f(x):\n"
            "    if x < 0:\n"
            "        raise ValueError(f'negative mass {x} (A2.3)')  # A2.3: negative mass\n"
            "\n"
            "def g(x):\n"
            "    if x < 0:  # A2.3: x is a mass\n"
            "        raise ValueError('A2.3: a mass is positive')\n"
        )
    }
    assert flagged("R4", files) == []


def test_r4_flags_a_raise_or_assert_whose_failure_does_not_name_the_id():
    files = {
        TIER2: (
            "def f(x):\n"
            "    if x < 0:  # A2.3\n"
            "        raise ValueError(x)\n"
            "    assert x < 9  # A2.4\n"
        )
    }
    assert flagged("R4", files) == [(TIER2, 2), (TIER2, 4)]


def test_r4_accepts_a_require_call_naming_the_id_or_a_helper_that_raises_it():
    files = {
        TIER2: (
            "def check_finite(x):\n"
            "    if x != x:\n"
            "        raise ValueError('A2.5: finite')\n"
            "def f(x):\n"
            "    require_positive(x, 'A2.3')  # A2.3\n"
            "    check_finite(x)  # A2.5\n"
            "    require_positive(x)  # A2.6\n"
            "    checkpoint(x)  # A2.5\n"
        )
    }
    assert flagged("R4", files) == [(TIER2, 7), (TIER2, 8)]


def test_r4_flags_a_registry_id_that_no_enforcing_citation_names():
    registry = (
        "engine/tier2_dynamics/assumptions.py",
        'ASSUMPTIONS = (\n    Assumption("A2.1", "a mass is fixed", "statement", ("x",), ("y",)),\n'
        '    Assumption("A2.2", "a step is small", "statement", ("x",), ("y",)),\n)\n',
    )
    files = {
        registry[0]: registry[1],
        TIER2: "def f(h):\n    if h > 1:  # A2.2\n        raise ValueError(f'{h} (A2.2)')\n",
    }
    assert flagged("R4", files) == [(registry[0], 2)]


# R5: duplicates


def test_r5_flags_one_operation_defined_in_two_modules():
    files = {
        "engine/tier1_vectors/a.py": "def dft(xs):\n    return xs\n",
        "engine/tier9_oscillation/b.py": "def dft(samples):\n    return samples\n",
    }
    assert flagged("R5", files) == [("engine/tier1_vectors/a.py", 1), ("engine/tier9_oscillation/b.py", 1)]


def test_r5_reads_word_forms_and_leaves_words_that_only_contain_a_name():
    files = {
        "engine/tier1_vectors/a.py": "def trapezoidal_rule(f):\n    return f\n\ndef newtonian_gravity(m):\n    return m\n",
        "engine/tier9_oscillation/b.py": "def trapezoidal_rule(g):\n    return g\n\ndef newtonian_gravity(n):\n    return n\n",
        "engine/tier5_gravitation/c.py": "def fourier_transform(h):\n    return h\n\ndef integrate(k):\n    return k\n",
    }
    assert flagged("R5", files) == [
        ("engine/tier1_vectors/a.py", 1),
        ("engine/tier9_oscillation/b.py", 1),
    ]


def test_r5_groups_one_operation_under_different_names_and_reads_the_elementary_functions():
    files = {
        "engine/tier0_kinematics_scalar/a.py": "def exp(q):\n    return q\n",
        "engine/tier12_thermodynamics/b.py": "def exp_upper(x):\n    return x\n",
        "engine/tier5_gravitation/c.py": "def central_difference(f):\n    return f\n",
        "engine/tier9_oscillation/d.py": "def difference_quotient(f):\n    return f\n",
    }
    assert flagged("R5", files) == [
        ("engine/tier0_kinematics_scalar/a.py", 1),
        ("engine/tier12_thermodynamics/b.py", 1),
        ("engine/tier5_gravitation/c.py", 1),
        ("engine/tier9_oscillation/d.py", 1),
    ]


# R6: units


def test_r6_flags_a_plain_float_parameter_for_a_physical_quantity():
    files = {TIER2: "def push(mass: float, speed: float):\n    return mass * speed\n"}
    assert flagged("R6", files) == [(TIER2, 1), (TIER2, 1)]


def test_r6_ignores_a_docstring_float_when_the_body_names_quantity_a_private_function_and_a_non_physical_name():
    files = {
        TIER2: (
            'def push(mass) -> Quantity:\n    """mass: a float in kilograms."""\n'
            "    return Quantity(mass, MASS)\n"
            "\n"
            "def _push(mass: float):\n"
            "    return mass\n"
            "\n"
            "def scale(factor: float):\n"
            "    return factor\n"
        )
    }
    assert flagged("R6", files) == []


def test_r6_reads_a_docstring_that_gives_the_parameter_a_plain_float():
    files = {TIER2: 'def weigh(mass):\n    """The weight of a body.\n\n    mass: a float in kilograms.\n    """\n    return mass\n'}
    assert flagged("R6", files) == [(TIER2, 1)]


def test_r6_flags_an_annotated_float_beside_quantity_a_numeric_default_and_simulation():
    files = {
        TIER2: "def push(mass: float) -> Quantity:\n    return Quantity(mass, MASS)\n",
        "simulation/scene.py": "def place(position=0.0, angle=-1.5):\n    return position\n",
    }
    assert flagged("R6", files) == [(TIER2, 1), ("simulation/scene.py", 1), ("simulation/scene.py", 1)]


def test_r6_flags_a_plain_return_for_a_physical_name():
    files = {TIER2: "def kinetic_energy(m: float, v: float) -> float:\n    return 0.5 * m * v * v\n"}
    assert flagged("R6", files) == [(TIER2, 1)]


def test_r6_flags_a_dimensioned_parameter_passed_to_math_functions():
    files = {TIER2: "import math\ndef f(time):\n    return math.sqrt(time)\n\ndef g(x):\n    return math.sqrt(x)\n"}
    assert flagged("R6", files) == [(TIER2, 2)]


def test_r6_flags_a_dimensioned_parameter_whose_value_attribute_is_accessed():
    files = {TIER2: "def f(mass):\n    return mass.value * 2\n\ndef g(x):\n    return x.value\n\ndef speed_of(time):\n    return time.value\n"}
    assert flagged("R6", files) == [(TIER2, 1), (TIER2, 7)]


# R5: operation shapes


def test_r5_operation_shapes_central_difference():
    files = {
        "engine/tier5_gravitation/a.py": "def deriv_1(f, x, h):\n    return (f(x + h) - f(x - h)) / (2 * h)\n",
        "engine/tier9_oscillation/b.py": "def numerical_derivative(func, val, step):\n    return (func(val + step) - func(val - step)) / (2 * step)\n",
    }
    assert flagged("R5", files) == [("engine/tier5_gravitation/a.py", 1), ("engine/tier9_oscillation/b.py", 1)]


def test_r5_operation_shapes_simpson_weights():
    files = {
        "engine/tier5_gravitation/a.py": "def simpson(samples):\n    s = samples[0] + 4 * samples[1] + samples[2]\n    return s / 3\n",
        "engine/tier9_oscillation/b.py": "def integrate_simpson(vals):\n    return (vals[0] + 4 * vals[1] + vals[2]) / 3\n",
    }
    assert flagged("R5", files) == [("engine/tier5_gravitation/a.py", 1), ("engine/tier9_oscillation/b.py", 1)]


def test_r5_operation_shapes_newton_update():
    files = {
        "engine/tier5_gravitation/a.py": "def newton_method(f, df, x0):\n    x = x0\n    for _ in range(10):\n        x = x - f(x) / df(x)\n    return x\n",
        "engine/tier9_oscillation/b.py": "def find_root(func, deriv, guess):\n    x = guess\n    while True:\n        x = x - func(x) / deriv(x)\n        if x > 100: break\n    return x\n",
    }
    assert flagged("R5", files) == [("engine/tier5_gravitation/a.py", 1), ("engine/tier9_oscillation/b.py", 1)]


def test_r5_operation_shapes_richardson_extrapolation():
    files = {
        "engine/tier5_gravitation/a.py": "def richardson(a, b, p):\n    return (2**p * a - b) / (2**p - 1)\n",
        "engine/tier9_oscillation/b.py": "def extrapolate(val1, val2):\n    return (4 * val1 - val2) / 3\n",
    }
    assert flagged("R5", files) == [("engine/tier5_gravitation/a.py", 1), ("engine/tier9_oscillation/b.py", 1)]


def test_r5_operation_shapes_complex_multiply():
    files = {
        "engine/tier11d_optics/a.py": "def cmul(a, b, c, d):\n    real = a * c - b * d\n    imag = a * d + b * c\n    return real, imag\n",
        "engine/tier1_vectors/b.py": "def multiply_complex(a_re, a_im, b_re, b_im):\n    res_re = a_re * b_re - a_im * b_im\n    res_im = a_re * b_im + a_im * b_re\n    return res_re, res_im\n",
    }
    assert flagged("R5", files) == [("engine/tier11d_optics/a.py", 1), ("engine/tier1_vectors/b.py", 1)]


def test_r5_operation_shapes_matrix_product():
    files = {
        "engine/tier7_rotation/a.py": "def matmul(A, B):\n    result = []\n    for i in range(len(A)):\n        for j in range(len(B[0])):\n            for k in range(len(B)):\n                result[i][j] += A[i][k] * B[k][j]\n    return result\n",
        "engine/tier8_rigid_bodies/b.py": "def mult_matrices(X, Y):\n    res = []\n    for row in range(len(X)):\n        for col in range(len(Y[0])):\n            for mid in range(len(Y)):\n                res[row][col] += X[row][mid] * Y[mid][col]\n    return res\n",
    }
    assert flagged("R5", files) == [("engine/tier7_rotation/a.py", 1), ("engine/tier8_rigid_bodies/b.py", 1)]


def test_r5_operation_shapes_no_false_positives():
    files = {
        "engine/tier5_gravitation/a.py": "def plain_sum(a, b):\n    return a + b\n",
        "engine/tier9_oscillation/b.py": "def other_sum(x, y):\n    return x + y\n",
    }
    assert flagged("R5", files) == []


# The scan as a whole


def test_the_findings_are_sorted_and_the_scan_is_repeatable():
    files = {
        TIER2: "G = 9.81\nx = 1j\ndef close(a, b):\n    return abs(a - b) < 1e-9\n",
        "engine/tier1_vectors/a.py": "def dft(xs):\n    return xs\n",
        "engine/tier9_oscillation/b.py": "def dft(samples):\n    return samples\n",
    }
    texts = {path: textwrap.dedent(text) for path, text in files.items()}
    first, _ = audit.analyse(texts)
    second, _ = audit.analyse(texts)
    assert first == second
    assert first == sorted(first, key=audit.sort_key)
    assert [item.rule for item in first] == sorted(item.rule for item in first)


def test_the_report_of_the_working_tree_renders_with_its_counts():
    texts = audit.collect()
    findings, skipped = audit.analyse(texts)
    report = audit.render(findings, texts, skipped)
    assert report.startswith("# The rigour audit")
    assert "## Counts" in report and "### By package" in report
    assert f"Findings: {len(findings)}." in report


def test_the_report_of_several_refs_counts_each_and_lists_a_branch_s_own_findings():
    main_texts = {TIER2: "g = 9.81\n"}
    branch_texts = {TIER2: "\ng = 9.81\nc = 2.998e8\n"}
    results = []
    for ref, texts in (("origin/main", main_texts), ("origin/wip/tier2", branch_texts)):
        findings, skipped = audit.analyse(texts)
        results.append((ref, findings, texts, skipped))
    report = audit.render_refs(results)
    assert "| `origin/main` | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 |" in report
    assert "| `origin/wip/tier2` | 1 | 0 | 0 | 2 | 0 | 0 | 0 | 2 | 1 |" in report
    assert "### `origin/wip/tier2` (1)" in report and "2.998e8" in report


def test_a_ref_is_read_through_git_without_a_checkout():
    texts = audit.collect("HEAD")
    assert "engine/tier0_kinematics_scalar/quantity.py" in texts
    assert texts["engine/tier0_kinematics_scalar/quantity.py"].startswith('"""')


def test_assumption_ids_of_lettered_tiers_are_found():
    # Tiers 11a to 19 carry letters in their ids (A14d.1); the pattern missed them (Tier 14d audit, G7).
    import importlib.util, pathlib

    spec = importlib.util.spec_from_file_location(
        "rigor_audit_ids", pathlib.Path(__file__).parent.parent / "tools" / "rigor_audit.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.ASSUMPTION_ID.search("# A14d.1, refused") is not None
    assert module.ASSUMPTION_ID.search("# A11.38") is not None
    assert module.ASSUMPTION_ID.search("# A14d.") is None
