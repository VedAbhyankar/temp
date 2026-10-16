"""tier5_newton.py gives the solar system's planets by their G M, and their radii from the units (P10).

The planets' masses in the module are the figures of a DE440-based table (A5.43): each planet's
G M from the records, the Earth-Moon barycentre's G M as the sum of the Earth's and the Moon's. A
literal planet mass or radius may remain only on a line marked "chosen" (a thought-experiment
figure) or "unverified" (a figure whose source is not read).
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLANET_LITERALS = ("1.988410e30", "3.301000e23", "4.867310e24", "6.045630e24", "6.416910e23",
                   "1.898520e27", "5.684580e26", "1.898125e27", "5.972168e24", "6371008.8",
                   "893.2e20", "480.0e20", "1481.9e20", "1075.9e20")


def test_the_planets_of_tier5_newton_are_given_by_their_gm_or_labelled():
    lines = (ROOT / "simulation" / "presets" / "tier5_newton.py").read_text(encoding="utf-8").splitlines()
    found = [(number, text.strip()) for number, text in enumerate(lines, start=1)
             if any(literal in text for literal in PLANET_LITERALS)
             and "chosen" not in text and "unverified" not in text]
    assert found == [], found
