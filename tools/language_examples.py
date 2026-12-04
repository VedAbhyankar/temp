"""The examples of the scene language's specification, written as test files (B4, Q4).

    python tools/language_examples.py           write the files under tests/language/
    python tools/language_examples.py --check   exit 1 if a file would change, and list it

The specification is docs/project/plans/language_spec.md. Two kinds of example are read from it:

- an accepted program: a program block that the prose after it marks "accepted". It is written to
  tests/language/accepted/RULE.scene, named after the rule whose paragraph holds it (a second one of a rule
  gets the suffix _2).
- a refused program: a program block followed by an error block, the error the checker prints for it. The
  program is written to tests/language/golden/NAME.scene and the error block, with its file name set to the
  program's own name, to NAME.out. NAME is the code and a word or two of its rule (SLUGS below); a code with
  several cases carries a letter after it (E401a to E401d).

A program that begins with "..." stands for the two lines `language 1` and `scene "Example"`, as the
specification says (L1). Running the extraction again changes no file (Q4): the files are written from the
specification's text alone, and the files no example names are removed, except a sprint's own golden cases
(SPRINT_CASES), which the sprint that adds them keeps.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "project" / "plans" / "language_spec.md"
ACCEPTED = ROOT / "tests" / "language" / "accepted"
GOLDEN = ROOT / "tests" / "language" / "golden"

# The golden cases that build sprints add beside the specification's own (B21's params, sweeps and parts, B23b's
# E736, A1's E440 to E447, and the number slot's E401e and E401f, a word and a unit refused): their sprints write them, and this tool neither writes nor removes them (the specification's ruling of B23).
SPRINT_CASES = frozenset(
    f"{stem}.{ext}"
    for stem in (
        "E701_no_part", "E703_parts_cycle", "E704_no_such_param", "E705_no_entry", "E732_member_outside",
        "E733_product_bound", "E735_swept_twice", "E736_swept_find", "E427_ends_backwards",
        "E225_two_word_integrator", "E440_no_such_name", "E441_not_an_energy", "E442_velocity_in_a_potential",
        "E443_no_place", "E444_off_the_rod", "E445_no_rule", "E446_negative_mass", "E447_a_sample",
        "E401e_lenz_sign_word", "E401f_lenz_sign_unit",
    )
    for ext in ("scene", "out")
)

FENCE = "```"
RULE_RE = re.compile(r"^([A-Z]\d+[a-z]?)\. ")
ERROR_RE = re.compile(r"^(\S+\.scene):\d+:\d+(-\d+)?: error (E\d+)")

# (code, rule id) -> the golden case's name. The rule id is the paragraph the example sits in;
# the illustration of section 4.2 (E5) is the last one.
SLUGS = {
    ("E101", "L1"): "E101_version_line",
    ("E102", "L2"): "E102_micro_sign",
    ("E103", "L4"): "E103_tab_indent",
    ("E104", "L5"): "E104_indent_depth",
    ("E105", "L10"): "E105_string_escape",
    ("E106", "L11"): "E106_number_letter",
    ("E401", "L13"): "E401a_omega_rad_s",
    ("E107", "L14"): "E107_beyond_binary64",
    ("E402", "L15"): "E402_literal_dimension",
    ("E201", "G2"): "E201_header_first",
    ("E202", "G3"): "E202_part_stop",
    ("E203", "G5"): "E203_watch_colon",
    ("E204", "G7"): "E204_evidence_value",
    ("E215", "G10"): "E215_number_after_unit",
    ("E214", "G16"): "E214_unit_slash",
    ("E303", "S2"): "E303_unit_symbol_name",
    ("E305", "S3"): "E305_undeclared_name",
    ("E301", "S4"): "E301_declared_twice",
    ("E306", "S5"): "E306_stop_when_body",
    ("E308", "S6"): "E308_no_such_axis",
    ("E309", "S7"): "E309_reading_after_run",
    ("E310", "S8"): "E310_let_cycle",
    ("E403", "S11"): "E403_component_types",
    ("E404", "S13"): "E404_vector_product",
    ("E412", "S14"): "E412_count_decimal",
    ("E413", "S15"): "E413_switch_word",
    ("E713", "S16"): "E713_measurement_no_sigma",
    ("E405", "S17"): "E405_angle_argument",
    ("E401", "S18"): "E401b_restitution_unit",
    ("E406", "S19"): "E406_divide_by_range",
    ("E401", "S20"): "E401c_target_time",
    ("E407", "S21"): "E407_moment_type",
    ("E414", "S24"): "E414_switch_off",
    ("E416", "S27"): "E416_tolerance_unit",
    ("E502", "S30"): "E502_tier_needed",
    ("E423", "S32"): "E423_mass_and_force",
    ("E503", "S33"): "E503_unknown_bend",
    ("E419", "S34"): "E419_vector_counts",
    ("E731", "S40"): "E731_value_outside_range",
    ("E734", "S42"): "E734_sweep_end",
    ("E702", "S45"): "E702_part_hash",
    ("E604", "S52"): "E604_no_stop",
    ("E608", "S56"): "E608_force_set_twice",
    ("E401", "E5"): "E401d_two_faults",
    ("E428", "S60"): "E428_shot_backwards",
    ("E429", "S61"): "E429_shot_before_shot",
    ("E430", "S62"): "E430_film_not_above_zero",
    ("E431", "S63"): "E431_caption_outside",
    ("E611", "S64"): "E611_second_film",
}


class Block:
    def __init__(self, start, end, lang, body):
        self.start = start  # index of the opening fence line
        self.end = end  # index of the closing fence line
        self.lang = lang
        self.body = body

    @property
    def error(self):
        """The code of the error the block holds, or None when the block is no error block."""
        if self.body:
            m = ERROR_RE.match(self.body[0])
            if m:
                return m.group(3)
        return None

    def is_program(self):
        return self.lang == "" and self.error is None and bool(self.body) and not self.body[0].startswith("$")


def read_blocks(lines):
    blocks = []
    i = 0
    while i < len(lines):
        if lines[i].startswith(FENCE):
            j = i + 1
            while j < len(lines) and not lines[j].startswith(FENCE):
                j += 1
            blocks.append(Block(i, j, lines[i][len(FENCE):].strip(), lines[i + 1:j]))
            i = j + 1
        else:
            i += 1
    return blocks


def rule_before(lines, index):
    """The id of the rule whose paragraph holds line `index`."""
    for k in range(index, -1, -1):
        m = RULE_RE.match(lines[k])
        if m:
            return m.group(1)
    raise ValueError(f"no rule above line {index + 1}")


def starts_program(body):
    """A program opens with the version line (L1) or with the '...' that stands for it."""
    return body[0] == "..." or body[0] == "language 1"


def marked_accepted(lines, end):
    """True when the first paragraph after the block's closing fence (line `end`) begins with 'accepted'."""
    k = end + 1
    while k < len(lines) and not lines[k].strip():
        k += 1
    return k < len(lines) and lines[k].startswith("accepted")


def expand(body):
    """The program text, with the leading '...' written out as the two lines every program needs (L1)."""
    if body and body[0] == "...":
        body = ['language 1', 'scene "Example"'] + body[1:]
    return "\n".join(body) + "\n"


def extract(text):
    """Every example of the specification: a dict of path name to text, the names relative to the
    accepted/ or golden/ directory. Raises ValueError on a duplicate name or an error block with no program."""
    lines = text.split("\n")
    blocks = read_blocks(lines)
    examples = {}
    counts = {}

    def put(store, name, value):
        if name in store:
            raise ValueError(f"two examples are named {name}")
        store[name] = value

    accepted = {}
    for n, block in enumerate(blocks):
        if not block.is_program() or not starts_program(block.body):
            continue
        following = blocks[n + 1] if n + 1 < len(blocks) else None
        if following is not None and following.error is not None:
            continue  # a refused program's own text: the golden case below
        if not marked_accepted(lines, block.end):
            continue
        rule = rule_before(lines, block.start)
        counts[rule] = counts.get(rule, 0) + 1
        name = f"{rule}.scene" if counts[rule] == 1 else f"{rule}_{counts[rule]}.scene"
        put(accepted, name, expand(block.body))

    golden = {}
    for n, block in enumerate(blocks):
        if block.error is None:
            continue
        program = None
        for k in range(n - 1, -1, -1):
            if blocks[k].error is not None:
                break
            if blocks[k].is_program():
                program = blocks[k]
                break
        if program is None:
            raise ValueError(f"the error block at line {block.start + 1} has no program before it")
        rule = rule_before(lines, block.start)
        code = block.error
        if (code, rule) not in SLUGS:
            raise ValueError(f"no golden name for {code} under {rule} (line {block.start + 1})")
        slug = SLUGS[(code, rule)]
        put(golden, f"{slug}.scene", expand(program.body))
        out = []
        for line in block.body:
            m = ERROR_RE.match(line)
            if m:
                line = f"{slug}.scene" + line[len(m.group(1)):]
            out.append(line)
        put(golden, f"{slug}.out", "\n".join(out) + "\n")

    examples["accepted"] = accepted
    examples["golden"] = golden
    return examples


def spec_examples():
    return extract(SPEC.read_text(encoding="utf-8"))


def write(examples, accepted_dir=ACCEPTED, golden_dir=GOLDEN):
    """Write the examples; return the paths whose content changed. Files no example names are removed."""
    changed = []
    for directory, store in ((accepted_dir, examples["accepted"]), (golden_dir, examples["golden"])):
        directory.mkdir(parents=True, exist_ok=True)
        for name, text in store.items():
            path = directory / name
            old = path.read_text(encoding="utf-8") if path.exists() else None
            if old != text:
                path.write_text(text, encoding="utf-8", newline="\n")
                changed.append(path)
        for path in sorted(directory.iterdir()):
            if path.name not in store and path.name not in SPRINT_CASES and path.suffix in (".scene", ".out"):
                path.unlink()
                changed.append(path)
    return changed


def stale(examples, accepted_dir=ACCEPTED, golden_dir=GOLDEN):
    """The paths that a write would change, without writing them."""
    out = []
    for directory, store in ((accepted_dir, examples["accepted"]), (golden_dir, examples["golden"])):
        for name, text in store.items():
            path = directory / name
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                out.append(path)
        if directory.exists():
            for path in sorted(directory.iterdir()):
                if path.name not in store and path.name not in SPRINT_CASES and path.suffix in (".scene", ".out"):
                    out.append(path)
    return out


def main(argv):
    examples = spec_examples()
    if "--check" in argv:
        changes = stale(examples)
        for path in changes:
            print(f"would change: {path}")
        return 1 if changes else 0
    for path in write(examples):
        print(f"wrote: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
