"""One test per rule of the migration (language_spec.md section 11, M3), each on one line, and the two named
programs of row B8: LONG_SHOT gives let g0 and TWO_NORMS_AT_ONCE gives body "A"."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import migrate_language as m  # noqa: E402

CORPUS = ROOT / "tests" / "language" / "corpus"


def rewrite(rule, text):
    return m.RULES[rule](text)[0]


def test_m3_1_inserts_the_version_line_first():
    assert rewrite("M3.1", "scene \"x\"\n") == "language 1\nscene \"x\"\n"


def test_m3_2_moves_a_numerator_above_the_slash():
    assert rewrite("M3.2", "let k = 2 kg/m s\n") == "let k = 2 kg s/m\n"


def test_m3_2_brackets_a_second_slash_below_the_line():
    assert rewrite("M3.2", "let c = 4186 J/kg/K\n") == "let c = 4186 J/(kg K)\n"


def test_m3_3_brackets_a_reciprocal_of_a_product():
    assert rewrite("M3.3", "let r = 2 1/m s\n") == "let r = 2 1/(m s)\n"


def test_m3_4_gives_a_reciprocal_with_no_number_the_value_one():
    assert rewrite("M3.4", "rate 1/s\n") == "rate 1 1/s\n"


def test_m3_5_writes_degrees_of_a_number_as_deg():
    assert rewrite("M3.5", "let a = degrees(45)\n") == "let a = 45 deg\n"


def test_m3_6_quotes_a_body_named_by_a_reserved_word_and_its_references():
    assert rewrite("M3.6", "body A\n  x 0 m\nwatch w: A.x reaches 1 m\n") == \
        "body \"A\"\n  x 0 m\nwatch w: \"A\".x reaches 1 m\n"


def test_m3_7_renames_a_let_named_by_a_reserved_word_with_a_0():
    assert rewrite("M3.7", "let g = 2\nlet k = g * 3\n") == "let g0 = 2\nlet k = g0 * 3\n"


def test_m3_7_takes_the_next_digit_where_the_name_is_taken():
    assert rewrite("M3.7", "let g0 = 1\nlet g = 2\n") == "let g0 = 1\nlet g1 = 2\n"


def test_m3_8_writes_a_bend_range_with_to():
    assert rewrite("M3.8", "bend A7.6 (0, 2)\n") == "bend A7.6 0 to 2\n"


def test_m3_9_writes_angle_between_as_a_call():
    assert rewrite("M3.9", "ask angle between A.v and B.v\n") == "ask angle(A.v, B.v)\n"


def test_m3_10_writes_find_where_for_so_that():
    assert rewrite("M3.10", "find P so that E = T within TOL\n") == "find P where E = T within TOL\n"


def test_m3_11_lists_an_ask_of_two_readings_at_one_moment():
    text, notes = m.RULES["M3.11"]("ask A.x + B.x at 1 s\n")
    assert text == "ask A.x + B.x at 1 s\n" and [n.kind for n in notes] == ["by hand"]


def test_m3_12_lists_a_compare_with_a_dataset():
    text, notes = m.RULES["M3.12"]("compare A.x with dataset moon\n")
    assert text == "compare A.x with dataset moon\n" and [n.kind for n in notes] == ["by hand"]


def test_m3_13_writes_the_tonne_the_day_the_dalton_and_the_minute():
    assert rewrite("M3.13", "let p = 2 t\nlet q = 5 min\nlet r = 1 d\nlet s = 2 u\n") == \
        "let p = 2 tonne\nlet q = 5 minute\nlet r = 1 day\nlet s = 2 Da\n"


def test_m3_14_lists_a_program_with_no_stop_and_writes_none():
    text, notes = m.RULES["M3.14"]("scene \"x\"\n")
    assert text == "scene \"x\"\n" and [n.kind for n in notes] == ["no stop"]


def test_m3_15_keeps_a_not_yet_line_as_a_comment():
    text, notes = m.RULES["M3.15"]("# not yet: add_spring(A)\nscene \"x\"\n")
    assert text == "# not yet: add_spring(A)\nscene \"x\"\n" and [n.kind for n in notes] == ["kept"]


def test_m3_16_writes_a_bare_number_in_an_angle_slot_with_rad():
    assert rewrite("M3.16", "  phase 0.0\n") == "  phase 0.0 rad\n"
    assert rewrite("M3.16", "  phase -1.5707963267948966\n") == "  phase -1.5707963267948966 rad\n"
    assert rewrite("M3.16", "  phase 0.1 +- 0.01\n") == "  phase 0.1 rad +- 0.01 rad\n"


def test_m3_16_leaves_an_angle_that_has_its_unit_and_other_slots_alone():
    assert rewrite("M3.16", "  phase 0.5 rad\n") == "  phase 0.5 rad\n"
    assert rewrite("M3.16", "  rate 3.0 rad/s\n") == "  rate 3.0 rad/s\n"


def test_m3_17_writes_the_wavenumber_in_the_rows_unit_one_over_metre():
    assert rewrite("M3.17", "  wavenumber 0.0314 rad/m\n") == "  wavenumber 0.0314 1/m\n"
    assert rewrite("M3.17", "  wavenumber 0.0314 rad/m +- 1e-17 rad/m\n") == "  wavenumber 0.0314 1/m +- 1e-17 1/m\n"


def test_row_b8_long_shot_gives_let_g0_in_the_corpus():
    text = (CORPUS / "tier1" / "LONG_SHOT.scene").read_text(encoding="utf-8")
    assert "let g0 = surface_pull(earth)" in text and "* g0)" in text


def test_row_b8_two_norms_at_once_gives_body_a_quoted_in_the_corpus():
    text = (CORPUS / "tier1" / "TWO_NORMS_AT_ONCE.scene").read_text(encoding="utf-8")
    assert 'body "A"' in text and '"A".x reaches 30.0 m' in text
