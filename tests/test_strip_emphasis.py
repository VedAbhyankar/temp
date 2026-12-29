"""tools/book/strip_emphasis.py: the rule that removes emphasis from prose, held on small samples.

The script is imported by its path (tools/ is not a package). Each sample is a few lines; the
expected text is what the rule in the script's docstring produces from it.
"""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def strip(name="docs/x.md"):
    """The script's `strip`, loaded by the path of tools/book/strip_emphasis.py."""
    spec = importlib.util.spec_from_file_location("strip_emphasis", ROOT / "tools" / "strip_emphasis.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return lambda text, file=name: module.strip(file, text)


def test_a_bold_label_opening_a_paragraph_becomes_a_heading_below_the_last_heading():
    text = "## Part\n\n**Why it holds.** The ball falls.\nIt lands.\n\nNext paragraph.\n"
    assert strip()(text) == "## Part\n\n### Why it holds\n\nThe ball falls.\nIt lands.\n\nNext paragraph.\n"


def test_an_explainers_bold_labels_become_third_level_headings_and_a_lone_label_stands_alone():
    text = "**The question.** Two chains.\n\n**Look.**\n\n*t = 0.194.* The third mass moves.\n"
    out = strip()(text, "simulation/presets/explainers/X.md")
    assert out == "### The question\n\nTwo chains.\n\n### Look\n\nAt t = 0.194 s, the third mass moves.\n"


def test_an_italic_moment_becomes_a_sentence_opening_on_its_time():
    explainer = "simulation/presets/explainers/X.md"
    assert strip()("*t = 2.* Ten's mass moves.\n", explainer) == "At t = 2 s, Ten's mass moves.\n"
    assert strip()("*t = 87.9 days.* The planet is out.\n", explainer) == "At t = 87.9 days, the planet is out.\n"
    assert strip()("*t = 1.5, 3.* Both fall.\n", explainer) == "At t = 1.5, 3 s, both fall.\n"
    assert strip()("*1.66782 ns, step 100.* The probe reads 1 V/m.\n", explainer) == (
        "At t = 1.66782 ns, step 100, the probe reads 1 V/m.\n"
    )
    assert strip()("*t = 2e-5.* It turns.\n", explainer) == "At t = 2e-5 s, it turns.\n"
    assert strip()("*t = 10⁻¹⁹ s.* The gas stays.\n", explainer) == "At t = 10⁻¹⁹ s, the gas stays.\n"


def test_a_one_word_italic_label_in_an_explainer_opens_the_sentence():
    out = strip()("*Throughout.* The energy holds.\n", "simulation/presets/explainers/X.md")
    assert out == "Throughout, the energy holds.\n"


def test_labels_in_lists_and_tables_and_bold_inside_a_sentence_lose_their_markers_only():
    text = "- **Steady.** x grows.\n- *Falling:* y falls.\n\n| **A0.1** | One **clock** |\n|---|---|\n"
    assert strip()(text) == "- Steady. x grows.\n- Falling: y falls.\n\n| A0.1 | One clock |\n|---|---|\n"


def test_italics_that_the_style_allows_stay():
    text = "A *range* is the interval a number carries. Galileo's *Two New Sciences* has *dt*, the step.\n"
    assert strip()(text) == text
    assert strip()("The table reads *kept* here.\n") == "The table reads kept here.\n"


def test_code_blocks_code_spans_and_math_stay():
    text = "Use `**kwargs` or `*args`.\n\n```\n**The question.** a**2 and *t = 1.*\n```\n\nx = a**2 + b**2\n"
    assert strip()(text) == text
    rows = "| **A0.1** | 0.5*|a|*dt**2 a step |\n| **A0.2** | by 2**-1074 here |\n"
    assert strip()(rows) == "| A0.1 | 0.5*|a|*dt**2 a step |\n| A0.2 | by 2**-1074 here |\n"


def test_code_inside_a_label_or_a_phrase_is_kept():
    out = strip()("1. **Tier 1's own `Particle`.** A class.\n\nThe **`step` call** ends.\n")
    assert out == "1. Tier 1's own `Particle`. A class.\n\nThe `step` call ends.\n"


def test_the_rule_is_idempotent_and_leaves_the_scan_with_no_hit():
    text = "**Label.** Text with **bold** and *emphasised words* here.\n\n*t = 3.* The ball lands.\n"
    once = strip()(text)
    assert strip()(once) == once
    found = spec_hits("docs/x.md", once)
    assert found == [], found


def spec_hits(name, text):
    """What tools/style.py finds as emphasis in `text`."""
    spec = importlib.util.spec_from_file_location("style", ROOT / "tools" / "style.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module._emphasis(name, text)


def test_strong_in_a_guide_template_becomes_em_or_plain():
    html = "<p>The <strong>divergence</strong> is <strong>g = −∇φ</strong>.</p><ul><li><strong>E</strong>, the third.</li></ul>"
    assert strip()(html, "docs/lab/guide/pages/x.html") == (
        "<p>The <em>divergence</em> is g = −∇φ.</p><ul><li>E, the third.</li></ul>"
    )


def test_no_file_the_scan_reads_holds_emphasis_the_script_would_remove():
    spec = importlib.util.spec_from_file_location("strip_emphasis", ROOT / "tools" / "strip_emphasis.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.main(["strip_emphasis.py", "--check"]) == 0
