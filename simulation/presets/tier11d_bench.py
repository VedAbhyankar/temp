"""Tier 11d's wave-bench presets: the patterns of light that rays cannot make, each from a closed
form of the engine, beside the measurements of Newton, Young and Arago.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code. The patterns are steady (A11.82): the clock below only gives the
scene a stop.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from simulation import wave_bench_readings
from simulation.datasets import find
from simulation.datasets.optics import INCH
from simulation.presets.preset import Preset


def m(text):
    return decimal(text, METRE)


def _clock(scene):
    scene.set_step_size(decimal("1e-3", SECOND))
    scene.stop_at_time(decimal("2e-3", SECOND))


def _facts(scene, bench, experiment):
    [found] = [e for e in wave_bench_readings.bench_row(scene, bench)["experiments"]
               if e["name"] == experiment]  # fmt: skip
    return found["facts"]


def _fact_quantity(facts, start, unit=DIMENSIONLESS, scale=1.0):
    """A bench figure back as a Quantity: its reading divided by the `scale` it was shown in."""
    [found] = [f for f in facts if f["label"].startswith(start)]
    return Quantity(found["value"] / scale, unit, found["radius"] / scale)


# --- builds ---------------------------------------------------------------------------------


def newtons_rings(scene):
    _clock(scene)
    scene.add_wave_bench("Newton's rings")
    scene.add_newtons_rings("Newton's rings", "Lens on glass", m("1"), (m("570.95e-9"),))


def youngs_double_slit(scene):
    _clock(scene)
    scene.add_wave_bench("Young's slits")
    scene.add_double_slit("Young's slits", "Two slits", m("0.2e-3"), m("0.01e-3"),
                          (m("576.58e-9"),), m("1"), m("15e-3"))  # fmt: skip


# --- evidence -------------------------------------------------------------------------------


def _rings_evidence(scene):
    facts = _facts(scene, "Newton's rings", "Lens on glass")
    table = find("OPTICS")
    rows = []
    for ring in range(1, 7):
        found = _fact_quantity(facts, f"bright ring {ring} gap")
        rows.append((f"Airy's sum with the half-wave flip: bright ring {ring}'s air gap, in "
                     "1/178000 inch", found,
                     table[f"Newton's ring {2 * ring - 1}, air's thickness in inches"]))  # fmt: skip
    return rows


def _young_evidence(scene):
    facts = _facts(scene, "Young's slits", "Two slits")
    read = _fact_quantity(facts, "wavelength read from fringe", METRE, 1e9)
    return [("Fresnel's wave theory: the wavelength read from the fringes (inches)",
             read / INCH, find("OPTICS")["Young's undulation, yellow"])]  # fmt: skip


# --- the presets ----------------------------------------------------------------------------


def _bench(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="systems", tier="11d",
                  evidence=evidence)  # fmt: skip


TIER11D_BENCH_PRESETS = [
    _bench(
        "NEWTONS_RINGS",
        "Newton's rings: a dark centre",
        "A lens of 1 m radius of curvature on a flat of N-BK7 in light of 570.95 nm: the film "
        "of air between reflects nothing where the glasses touch, and is brightest where it is "
        "1, 3, 5, 7, 9 and 11 times 1/178 000 inch thick, the figures Newton measured. The "
        "what-if without the half-wave flip makes the centre bright.",
        newtons_rings,
        "Newton's rings",
        _rings_evidence,
    ),
    _bench(
        "YOUNGS_DOUBLE_SLIT",
        "Young's two slits: a wavelength from a screen",
        "Light of Young's yellow, 576.58 nm, through two slits 0.2 mm apart onto a screen 1 m "
        "away: bright fringes 2.883 mm apart. Reading a wavelength back from the fringes, as "
        "Young did, gives it to within the slits' width.",
        youngs_double_slit,
        "Young's slits",
        _young_evidence,
    ),
]
