"""Tier 11d's presets: optical tables of glass, water and air, each ray traced by Snell's law
and Fresnel's weights, each element beside its closed forms, and the measurements of
Ptolemy, Newton, Descartes, Brewster, Foucault and Michelson set beside them.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from mathematics.geometry.vector import Vector2
from physics.electromagnetism.optics import fresnel, interference
from mathematics.special import trigonometric as functions
from simulation.datasets import find
from simulation.datasets.optics import PTOLEMY_INCIDENCE, descartes_index
from simulation.presets.preset import Preset

WHITE = ("400e-9", "450e-9", "500e-9", "550e-9", "589.3e-9", "650e-9", "700e-9")


def m(text):
    return decimal(text, METRE)


def at(x, y):
    return Vector2(m(x), m(y))


def heading(degrees):
    """A direction at `degrees` above the x axis, as cos and sin of the angle; exact along
    the axes."""
    exact = {"0": (1, 0), "90": (0, 1), "180": (-1, 0), "270": (0, -1)}
    if degrees in exact:
        return Vector2(*(decimal(str(c), DIMENSIONLESS) for c in exact[degrees]))
    angle = decimal(degrees, DIMENSIONLESS) * (functions.PI / 180.0)
    return Vector2(functions.cos(angle), functions.sin(angle))


def degrees(text):
    """An angle typed in degrees, in radians."""
    return decimal(text, DIMENSIONLESS) * (functions.PI / 180.0)


def colours(*texts):
    return tuple(m(t) for t in texts)


def _clock(scene, step, stop):
    scene.set_step_size(decimal(step, SECOND))
    scene.stop_at_time(decimal(stop, SECOND))


# --- builds ---------------------------------------------------------------------------------


def newtons_prism(scene):
    _clock(scene, "1e-11", "6e-10")
    scene.add_optical_table("Newton's prism", size=m("0.09"))
    scene.add_prism("Newton's prism", "Prism", at("0", "0"), m("0.03"), degrees("64"))
    scene.add_ray("Newton's prism", "Sunlight", at("-0.0545", "-0.0056"), heading("21.47"),
                  colours(*WHITE))  # fmt: skip


def rainbow(scene):
    _clock(scene, "1e-13", "3e-11")
    scene.add_optical_table("Raindrop", size=m("0.004"))
    scene.add_drop("Raindrop", "Drop", at("0", "0"), m("0.001"))
    for k, height in enumerate(("0.00080", "0.00086", "0.00092")):
        scene.add_ray("Raindrop", f"Sunlight {k + 1}", at("-0.0035", height), heading("0"),
                      colours("400e-9", "589.3e-9", "700e-9"), split=True)  # fmt: skip


def colourless_rainbow(scene):
    rainbow(scene)
    scene.set_optics_what_if("Raindrop", "colourless")


def mirage(scene):
    _clock(scene, "1e-8", "1.4e-6")
    scene.add_optical_table("Hot road")
    scene.add_hot_road("Hot road", "Air over the road", decimal("50", DIMENSIONLESS),
                       decimal("30", DIMENSIONLESS), m("0.1"), m("3"), m("400"))  # fmt: skip
    for slope in ("-0.0050", "-0.0054", "-0.0058", "-0.0060"):
        scene.add_ray("Hot road", f"Eye, slope {slope}", at("0", "1.5"),
                      Vector2(decimal("1", DIMENSIONLESS), decimal(slope, DIMENSIONLESS)))  # fmt: skip


def telescope(scene):
    _clock(scene, "1e-10", "2.6e-9")
    scene.add_optical_table("Kepler's telescope", size=m("0.75"))
    scene.add_lens("Kepler's telescope", "Objective", at("0", "0"), m("0.5168"), m("0.5168"),
                   m("0.004"), m("0.03"))  # fmt: skip
    scene.add_lens("Kepler's telescope", "Eyepiece", at("0.5522", "0"), m("0.05168"),
                   m("0.05168"), m("0.006"), m("0.012"))  # fmt: skip
    scene.add_beam("Kepler's telescope", "Starlight", at("-0.2", "0.0"), heading("0.5"),
                   m("0.03"), 5)  # fmt: skip


def microscope(scene):
    _clock(scene, "1e-11", "1e-9")
    scene.add_optical_table("Microscope", size=m("0.25"))
    scene.add_lens("Microscope", "Objective", at("0", "0"), m("0.010336"), m("0.010336"),
                   m("0.004"), m("0.003"))  # fmt: skip
    scene.add_lens("Microscope", "Eyepiece", at("0.1011", "0"), m("0.02584"), m("0.02584"),
                   m("0.006"), m("0.0075"))  # fmt: skip
    for k, slope in enumerate(("-2", "-1", "1", "2")):
        scene.add_ray("Microscope", f"From the specimen {k + 1}", at("-0.0125", "0.0002"),
                      heading(slope))  # fmt: skip


def fibre(scene):
    _clock(scene, "1e-11", "1.4e-9")
    scene.add_optical_table("Fibre in air", size=m("0.15"))
    scene.add_optical_table("Fibre in water", ambient="water", size=m("0.15"))
    for table in ("Fibre in air", "Fibre in water"):
        scene.add_slab(table, "Glass rod", at("-0.03", "0"), m("0.12"), m("0.004"))
        for angle in ("20", "45"):
            scene.add_ray(table, f"Entering at {angle} degrees", at("-0.0915", "0"),
                          heading(angle))  # fmt: skip


def brewster(scene):
    _clock(scene, "1e-11", "6e-10")
    scene.add_optical_table("Pool", size=m("0.2"))
    scene.add_slab("Pool", "Water", at("0", "-0.03"), m("0.16"), m("0.06"), "water")
    for angle in ("40", "53.12", "70"):
        theta = decimal(angle, DIMENSIONLESS) * (functions.PI / 180.0)
        start = Vector2(-0.05 * functions.tan(theta) * METRE, m("0.05"))
        scene.add_ray("Pool", f"Incidence {angle} degrees", start,
                      Vector2(functions.sin(theta), -functions.cos(theta)), split=True)  # fmt: skip


def ptolemy(scene):
    _clock(scene, "1e-11", "5e-10")
    scene.add_optical_table("Ptolemy's basin", size=m("0.15"))
    scene.add_slab("Ptolemy's basin", "Water", at("0", "-0.04"), m("0.18"), m("0.08"), "water")
    for angle in PTOLEMY_INCIDENCE:
        theta = decimal(angle, DIMENSIONLESS) * (functions.PI / 180.0)
        start = Vector2(-0.02 * functions.tan(theta) * METRE, m("0.02"))
        scene.add_ray("Ptolemy's basin", f"Incidence {angle} degrees", start,
                      Vector2(functions.sin(theta), -functions.cos(theta)))  # fmt: skip


def negative_index(scene):
    _clock(scene, "1e-10", "1.6e-8")
    for table, index in (("Glass, n = 1.517", "N-BK7"),
                         ("A what-if glass, n = -1", decimal("-1", DIMENSIONLESS))):  # fmt: skip
        scene.add_optical_table(table, ambient="vacuum", size=m("2.4"))
        scene.add_slab(table, "Slab", at("0", "0"), m("2"), m("3"), index)
        for slope in ("10", "25", "40"):
            scene.add_ray(table, f"From the point, {slope} degrees", at("-2", "0"),
                          heading(slope))  # fmt: skip
    scene.set_optics_what_if("A what-if glass, n = -1", "negative index")


def foucault(scene):
    _clock(scene, "2e-10", "1.5e-8")
    scene.add_optical_table("Foucault's tube", size=m("2.2"))
    scene.add_slab("Foucault's tube", "Water", at("0", "-0.1"), m("3"), m("0.1"), "water")
    scene.add_ray("Foucault's tube", "Through the water", at("-1.7", "-0.1"), heading("0"))
    scene.add_ray("Foucault's tube", "Through the air", at("-1.7", "0.1"), heading("0"))


def foucault_line(scene):
    _clock(scene, "1e-9", "1.5e-7")
    scene.add_optical_table("Foucault's line", size=m("22"))
    scene.add_mirror(
        "Foucault's line",
        "Far mirror",
        at("20", "0"),
        Vector2(decimal("-1", DIMENSIONLESS), decimal("0", DIMENSIONLESS)),
        m("0.05"),
    )
    scene.add_ray("Foucault's line", "Out and back", at("0", "0"), heading("0"),
                  colours("589.3e-9"))  # fmt: skip


def michelson(scene):
    _clock(scene, "1e-9", "8e-8")
    scene.add_optical_table("Michelson's arms", size=m("12"))
    scene.add_mirror(
        "Michelson's arms",
        "Mirror along the motion",
        at("11", "0"),
        Vector2(decimal("-1", DIMENSIONLESS), decimal("0", DIMENSIONLESS)),
        m("0.05"),
    )
    scene.add_mirror(
        "Michelson's arms",
        "Mirror across the motion",
        at("0", "11"),
        Vector2(decimal("0", DIMENSIONLESS), decimal("-1", DIMENSIONLESS)),
        m("0.05"),
    )
    scene.add_ray("Michelson's arms", "Along the Earth's motion", at("0.5", "0"), heading("0"),
                  colours("550e-9"))  # fmt: skip
    scene.add_ray("Michelson's arms", "Across it", at("0", "0.5"), heading("90"),
                  colours("550e-9"))  # fmt: skip


# --- evidence -------------------------------------------------------------------------------


def _water_against_air(wavelength=589.3e-9):
    from simulation.datasets.optics import air, water

    w = Quantity(wavelength, METRE)
    return water("20")(w) / air("20")(w)


def _ptolemy_evidence(scene):
    n = _water_against_air()
    table = find("OPTICS")
    rows = []
    for angle in PTOLEMY_INCIDENCE:
        theta = decimal(angle, DIMENSIONLESS) * (functions.PI / 180.0)
        predicted = functions.degrees(fresnel.snell(1.0, n, theta))
        rows.append((f"Snell's law, water against air, at {angle} degrees", predicted,
                     table[f"Ptolemy's refraction into water at {angle} degrees"]))  # fmt: skip
    return rows


def _brewster_evidence(scene):
    n = _water_against_air()
    predicted = functions.degrees(fresnel.brewster_angle(1.0, n)) * 60.0
    return [("Brewster's law, tan(theta) = n, water against air (minutes of arc)", predicted,
             find("OPTICS")["Brewster's polarising angle, water"])]  # fmt: skip


def _rainbow_evidence(scene):
    from physics.electromagnetism.optics import deviation

    table = find("OPTICS")
    n = descartes_index()
    radius = functions.degrees(deviation.bow_radius(n, 1)) * 60.0
    second = functions.degrees(deviation.bow_radius(n, 2)) * 60.0
    return [
        ("the least deviation, Descartes's index 250/187 (minutes of arc)", radius,
         table["Descartes's greatest angle ONP, primary"]),
        ("the least deviation, two reflections, his index (minutes of arc)", second,
         table["Descartes's least angle SQR, secondary"]),
    ]  # fmt: skip


def _michelson_evidence(scene):
    arm = m("11")
    light = decimal("299792458", METRE / SECOND)
    wavelength = arm / decimal("2e7", DIMENSIONLESS)
    shift = interference.ether_fringe_shift(arm, light * decimal("1e-4", DIMENSIONLESS),
                                            wavelength, light)  # fmt: skip
    limit = find("RELATIVITY")["fringe shift on turning through a right angle"]
    return [("a still ether, the Earth at v/c = 1e-4 (fringes)", shift, limit)]


def _foucault_speed_evidence(scene):
    from simulation.mixins.optics import LIGHT_SPEED

    return [("light's speed in vacuum, the exact c that defines the metre",
             LIGHT_SPEED, find("LIGHT_SPEED")["Foucault's speed of light in vacuum, 1862"])]  # fmt: skip


# --- the presets ----------------------------------------------------------------------------


def _optics(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="systems", tier="11d",
                  evidence=evidence)  # fmt: skip


TIER11D_PRESETS = [
    _optics(
        "NEWTONS_PRISM",
        "Newton's prism",
        "Sunlight through a prism of N-BK7 with an apex of 64 degrees, Newton's, struck at the "
        "least deviation of yellow light: violet leaves turned 44.40 degrees and red 42.56, so "
        "white light spreads into a spectrum 1.83 degrees long. Each colour is turned by its "
        "own index, SCHOTT's Sellmeier formula.",
        newtons_prism,
        "Newton's prism",
    ),
    _optics(
        "RAINBOW_FROM_A_DROP",
        "The rainbow's 42 degrees",
        "Rays through a water drop, once reflected inside, leave bunched at their least "
        "deviation: the primary bow at 42.08 degrees from the point opposite the Sun for "
        "yellow light, red outside violet, and the secondary at 50.89 with its colours "
        "reversed. Descartes's own index, 250/187, gives his 41 degrees 30 minutes.",
        rainbow,
        "Raindrop",
        _rainbow_evidence,
    ),
    _optics(
        "COLOURLESS_RAINBOW",
        "A universe where light has no colours",
        "The same drop with every index held at its value for 589.3 nm: every wavelength is "
        "turned alike, the bow is a white ring at 42.08 degrees, and Newton's prism would "
        "show no spectrum.",
        colourless_rainbow,
        "Raindrop",
    ),
    _optics(
        "MIRAGE_ON_A_HOT_ROAD",
        "A road that looks wet",
        "Air over a road at 50 degrees C under air at 30: its index rises 1.64e-5 across the "
        "lowest 10 cm. Rays from an eye 1.5 m up that head down at less than 0.328 "
        "degrees turn back before they reach it: the sky is seen on the road from about "
        "260 m ahead.",
        mirage,
        "Hot road",
    ),
    _optics(
        "KEPLERS_TELESCOPE",
        "Kepler's telescope",
        "An objective of 0.5 m focal length and an eyepiece of 0.05 m set their focal lengths "
        "apart: parallel starlight at half a degree leaves at 4.94 to 4.97 degrees, turned "
        "over, magnified 9.9 times, near the ratio of the focal lengths, 9.82.",
        telescope,
        "Kepler's telescope",
    ),
    _optics(
        "COMPOUND_MICROSCOPE",
        "The compound microscope",
        "An objective of 10.7 mm focal length makes a real image, six times larger, of a "
        "specimen 12.5 mm before it; an eyepiece of 26 mm looks at that image. Rays from "
        "one point of the specimen leave the eyepiece within half a degree of parallel.",
        microscope,
        "Microscope",
    ),
    _optics(
        "OPTICAL_FIBRE",
        "Light trapped in a glass rod",
        "Rays enter a glass rod at 20 and 45 degrees. In air the glass's critical angle is "
        "41.26 degrees and both are trapped, reflected wholly from wall to wall; in water the "
        "critical angle is 61.53 degrees, and the 45 degree ray leaks out at its first wall.",
        fibre,
        "Fibre in air",
    ),
    _optics(
        "BREWSTERS_ANGLE",
        "Brewster's angle at water",
        "Light falls on water at 40, 53.12 and 70 degrees. At 53.12 degrees, tan(theta) = n, "
        "the reflected and refracted rays stand at right angles and p-light is not reflected "
        "at all. Brewster measured 52 degrees 45 minutes in 1815.",
        brewster,
        "Pool",
        _brewster_evidence,
    ),
    _optics(
        "PTOLEMY_AGAINST_SNELL",
        "Ptolemy's table of refraction",
        "Eight rays enter water at 10 to 80 degrees, beside Ptolemy's second-century table "
        "read to his translator's half degree. Snell's law agrees with his entries to 70 "
        "degrees and misses his 50 at 80 by 2.4 degrees: his table is a smooth rule, its "
        "second differences exactly half a degree.",
        ptolemy,
        "Ptolemy's basin",
        _ptolemy_evidence,
    ),
    _optics(
        "NEGATIVE_INDEX_UNIVERSE",
        "A universe of negative index",
        "Two slabs 2 m thick in vacuum, one of N-BK7 and one of index -1 (a flagged what-if). "
        "Rays from a point 1 m before each spread on through the glass; the what-if slab bends "
        "each back across the normal, to a focus at its middle and again 1 m beyond it.",
        negative_index,
        "A what-if glass, n = -1",
    ),
    _optics(
        "LIGHT_SLOWER_IN_WATER",
        "Foucault's water: light slower than in air",
        "Light crosses 3 m of water beside 3 m of air. Its front in water falls behind by "
        "(n_water - n_air) times 3 m over c, 3.33 ns: the wave theory's prediction, which "
        "Foucault confirmed in 1850. Newton's corpuscles needed light faster in water.",
        foucault,
        "Foucault's tube",
    ),
    _optics(
        "FOUCAULT_SPEED_OF_LIGHT_1862",
        "Foucault's turning mirror: the speed of light in space",
        "A pulse leaves a slit, crosses 20 m of air to a mirror and returns: 40 m in 133.5 ns. "
        "Foucault's turning mirror measured that time by the angle it turned meanwhile and "
        "gave the speed of light in space as 298 million m/s, 0.60 percent below the exact "
        "299 792 458 m/s, with corrections he bounded at 500 000 m/s.",
        foucault_line,
        "Foucault's line",
        _foucault_speed_evidence,
    ),
    _optics(
        "MICHELSON_ON_A_MOVING_EARTH",
        "Michelson's arms on a moving Earth",
        "Two arms of 11 m at right angles. A still ether blowing past at 1e-4 c would make "
        "light along one arm lag the other: turning them through a right angle should move "
        "the fringes 0.4 of a fringe. Michelson and Morley saw less than 0.02. The trigger "
        "to Tier 13b.",
        michelson,
        "Michelson's arms",
        _michelson_evidence,
    ),
]
