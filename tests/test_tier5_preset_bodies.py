"""The presets give a planet by its G M (A5.43) and its radius from the units (tier5_pass P7 to P10).

Earth, Moon and Sun bodies in simulation/presets/tier5.py, lines 1 to 240 (P7), take their G M from
the records (EARTH_GM, MOON_GM, SUN_GM) and their radii from the units (EARTH_RADIUS, MOON_RADIUS).
A literal mass or radius of one of these bodies, 5.972e24 kg, 6371000 m, 1.989e30 kg, 7.342e22 kg
or 1737400 m, may not appear in those lines.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LITERALS = ("5.972e24", "6371000", "1.989e30", "7.342e22", "1737400", "3.301e23")


def test_the_earth_moon_and_sun_bodies_of_tier5_lines_1_to_240_are_given_by_their_gm():
    lines = (ROOT / "simulation" / "presets" / "tier5.py").read_text(encoding="utf-8").splitlines()
    found = [(number, text.strip()) for number, text in enumerate(lines[:240], start=1)
             if any(literal in text for literal in LITERALS) and "chosen" not in text]
    assert found == [], found


def test_the_planets_of_tier5_lines_240_to_691_are_given_by_their_gm_or_labelled_chosen():
    lines = (ROOT / "simulation" / "presets" / "tier5.py").read_text(encoding="utf-8").splitlines()
    found = [(number, text.strip()) for number, text in enumerate(lines[239:691], start=240)
             if any(literal in text for literal in LITERALS) and "chosen" not in text]
    assert found == [], found


PLANET_LITERALS = ("5.972e24", "6371000", "1.989e30", "1.898e27", "7.342e22", "1737400", "69911000",
                   "3.301e23", "4.867310e24", "6.416910e23", "1.898520e27", "1.898125e27",
                   "5.972168e24", "6.045630e24", "1.988410e30")


def test_the_planets_of_tier5_thought_are_given_by_their_gm_or_labelled_chosen():
    lines = (ROOT / "simulation" / "presets" / "tier5_thought.py").read_text(encoding="utf-8").splitlines()
    found = [(number, text.strip()) for number, text in enumerate(lines, start=1)
             if any(literal in text for literal in PLANET_LITERALS) and "chosen" not in text]
    assert found == [], found
