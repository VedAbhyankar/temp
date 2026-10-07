"""Tier 11d's wave-bench presets: the patterns of light that rays cannot make, each from a closed
form of the engine, beside the measurements of Newton, Young and Arago.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code. The patterns are steady (A11.82): the clock below only gives the
scene a stop.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier11d_optics.guides import HERTZ
from simulation import wave_bench_readings
from simulation.datasets import find
from simulation.datasets.optics import INCH
from simulation.optics import LIGHT_SPEED
from simulation.presets.preset import Preset


def m(text):
    return decimal(text, METRE)


def d(text):
    return decimal(text, DIMENSIONLESS)


def hz(text):
    return decimal(text, HERTZ)


def at(x, y):
    return Vector2(m(x), m(y))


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


def poissons_spot(scene):
    _clock(scene)
    scene.add_wave_bench("Arago's disc")
    scene.add_disc("Arago's disc", "Disc of 2 mm", m("1e-3"), m("589.3e-9"), m("1"), m("1.5e-3"))


def slit_narrowed(scene):
    _clock(scene)
    scene.add_wave_bench("Slit narrowed")
    for width in ("60", "20", "3"):
        scene.add_slit("Slit narrowed", f"Slit of {width} wavelengths",
                       m(f"{float(width) * 0.5e-6}"), m("0.5e-6"), m("50e-6"),
                       m("100e-6"))  # fmt: skip


def light_tunnels(scene):
    _clock(scene)
    scene.add_wave_bench("Frustrated reflection")
    scene.add_gap("Frustrated reflection", "Two blocks of N-BK7", "N-BK7", "air",
                  d("0.7853981633974483"), m("500e-9"), (m("100e-9"), m("200e-9"), m("500e-9")),
                  m("600e-9"))  # fmt: skip


def waveguide_cutoff(scene):
    _clock(scene)
    scene.add_wave_bench("Plates")
    scene.add_plates("Plates", "Two plates 10 cm apart", m("0.1"),
                     (hz("1e9"), hz("2e9"), hz("2.5e9")), hz("3.5e9"))  # fmt: skip


def soap_film_colours(scene):
    _clock(scene)
    scene.add_wave_bench("Soap film")
    scene.add_film_wedge("Soap film", "Water film in air", "water",
                         (m("450e-9"), m("550e-9"), m("650e-9")), m("300e-9"))  # fmt: skip


def anti_reflection_coating(scene):
    _clock(scene)
    scene.add_wave_bench("Coated glass")
    scene.add_coating("Coated glass", "Ideal coating, n = 1.2316", d("1.2316"), "N-BK7",
                      m("589.3e-9"), m("400e-9"), m("700e-9"))  # fmt: skip
    scene.add_coating("Coated glass", "Magnesium fluoride", "MgF2", "N-BK7", m("589.3e-9"),
                      m("400e-9"), m("700e-9"))  # fmt: skip


def cherenkov_cone(scene):
    _clock(scene)
    scene.add_wave_bench("Cherenkov")
    start = Vector2(m("0"), m("0"))
    along = Vector2(d("1"), d("0"))
    scene.add_charge("Cherenkov", "Charge at 0.8 c", start, 0.8 * LIGHT_SPEED * along, d("2"))
    scene.add_charge("Cherenkov", "Charge at 0.4 c", start, 0.4 * LIGHT_SPEED * along, d("2"))


def lifeguard_fermat(scene):
    _clock(scene)
    scene.add_optical_table("Beach", ambient="vacuum", size=m("60"))
    scene.add_fermat_path("Beach", "Lifeguard to swimmer", at("0", "20"), at("30", "-10"),
                          at("0", "0"), Vector2(d("1"), d("0")), decimal("7", METRE / SECOND),
                          decimal("2", METRE / SECOND))  # fmt: skip


# --- evidence -------------------------------------------------------------------------------


def _rings_evidence(scene):
    facts = _facts(scene, "Newton's rings", "Lens on glass")
    table = find("OPTICS")
    rows = []
    for ring in range(1, 7):
        found = _fact_quantity(facts, f"bright ring {ring} gap")
        rows.append((f"Airy's sum with the half-wave flip: bright ring {ring}'s air gap, in "
                     "1/178000 inch", found,
                     table[f"Newton's ring {2 * ring - 1}, air's thickness in inches"]))
    return rows


def _young_evidence(scene):
    facts = _facts(scene, "Young's slits", "Two slits")
    read = _fact_quantity(facts, "wavelength read from fringe", METRE, 1e9)
    return [("Round trip, no test: Young's yellow put in, read back from the fringes (inches)",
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
    _bench(
        "POISSONS_SPOT",
        "Poisson's refutation: the bright spot in a shadow",
        "Fresnel's wave theory, applied by Poisson in 1818 to a round screen, put a bright spot "
        "at the centre of its shadow, which he took for an absurdity. Arago made the screen, "
        "2 mm across, and saw it. Behind a disc of 1 mm radius lit by 589.3 nm light the "
        "centre of the shadow 1 m away holds the open wave's intensity, 0.999999; the ray "
        "model gives zero.",
        poissons_spot,
        "Arago's disc",
    ),
    _bench(
        "SLIT_NARROWED",
        "A slit narrowed to a few wavelengths",
        "Light through a slit of 60, then 20, then 3 wavelengths, 100 wavelengths behind it. "
        "The ray model's sharp shadow holds the light while the Fresnel number is large and "
        "loses it near 1: the share of the power inside the geometric image falls from 0.94 "
        "to 0.87 to 0.09, and the blur the rays declare, lambda z / a, brings it to 0.90 or more.",
        slit_narrowed,
        "Slit narrowed",
    ),
    _bench(
        "LIGHT_TUNNELS",
        "Light across a gap where no ray can go",
        "Two blocks of N-BK7 with an air gap, s-light at 45 degrees inside the glass, past the "
        "critical angle of 41.11 degrees at 500 nm. No ray crosses, yet 0.610, 0.236 and 0.0116 "
        "of the light pass gaps of 100, 200 and 500 nm: the field in the gap dies away over "
        "201 nm and its tail reaches the second block.",
        light_tunnels,
        "Frustrated reflection",
    ),
    _bench(
        "WAVEGUIDE_CUTOFF",
        "Two metal plates: waves above a cutoff travel, below it they die",
        "Between two perfect conductors 10 cm apart a wave with its electric field along the "
        "plates travels only above c/2a = 1.49896 GHz. At 1 GHz it dies away in 4.27 cm; at "
        "2 GHz it travels along the plates at 0.662 c.",
        waveguide_cutoff,
        "Plates",
    ),
    _bench(
        "SOAP_FILM_COLOURS",
        "A soap film: bands by thickness, a black top",
        "A film of water in air reflects light of 550 nm most where it is 103.02 nm thick, a "
        "quarter wave, and 450 and 650 nm most at 83.98 and 122.03 nm: thickness sorts the "
        "colours into bands. A film far thinner than a quarter wave reflects nothing, "
        "zero within 2e-14 at zero thickness, so a film thinning toward its top goes black. "
        "The what-if without the half-wave flip makes the top reflect 0.0788.",
        soap_film_colours,
        "Soap film",
    ),
    _bench(
        "ANTI_REFLECTION_COATING",
        "A quarter-wave coating on glass",
        "A layer a quarter wave thick on N-BK7 cancels the reflection at its wavelength when its "
        "index is the square root of the glass's, 1.2316. The ideal layer reflects 1e-8 of "
        "589.3 nm light against the bare glass's 0.0421; magnesium fluoride, whose index is "
        "1.3777, leaves 0.0124.",
        anti_reflection_coating,
        "Coated glass",
    ),
    _bench(
        "CHERENKOV_CONE",
        "The optical sonic boom: a charge faster than light in its medium",
        "A charge at 0.8 c through a medium of index 2, where light travels at 0.5 c, leaves "
        "wavelets that add on a cone: the light leaves its path at acos(1 / n beta) = 51.32 "
        "degrees, and each wavelet touches the cone. At 0.4 c, under the medium's 0.5 c, the "
        "wavelets nest and no cone forms.",
        cherenkov_cone,
        "Cherenkov",
    ),
    Preset(
        "LIFEGUARD_FERMAT",
        "The lifeguard's quickest path: Snell's law from least time",
        "A lifeguard 20 m from the waterline runs at 7 m/s on sand and swims at 2 m/s. The "
        "quickest path to a swimmer 10 m out and 30 m along crosses the waterline at 27.62 m "
        "and takes 10.01 s, 1.10 s less than the straight line; sin(theta1) / sin(theta2) "
        "equals the ratio of the speeds, 3.5: the same law that bends light.",
        lifeguard_fermat,
        focus="Beach",
        view="systems",
        tier="11d",
    ),
]
