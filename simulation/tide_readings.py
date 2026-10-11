"""What a scene's Earth reads of the tides now: each source's equilibrium range, and the two
sources' together, from the bodies' places (A5.41, A5.42).

The readings call engine.tier5_gravitation.tides and compute nothing of their own.
Derivation: docs/tier_notes/tier5.md, "The tides".
"""

from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_RADIUS

PLANET = "Earth"
SOURCES = ("Moon", "Sun")


def _found(scene, name):
    """(reading, G M) of the body `name` with a mass, or None: the G M it pulls by (A5.27)."""
    for obj in scene.objects():
        if obj.name == name and obj.mass is not None:
            return scene.reading(obj.id), scene.gm_of(obj.id)
    return None


def tides_now(scene):
    """{"sources": [(name, distance, range)], "combined": range or None, "cosine": cos psi}
    for a scene holding an Earth and a Moon, a Sun or both; None for any other scene."""
    found = _found(scene, PLANET)
    if found is None:
        return None
    earth, planet_gm = found  # A5.27: the measured G M where the body is given by it
    power = scene.rule("A5.3")  # A5.3: the tide of the universe the scene bends to
    rows, lines = [], []
    for name in SOURCES:
        pulling = _found(scene, name)
        if pulling is None:
            continue
        source, source_gm = pulling
        line = source.x - earth.x
        distance = line.magnitude()
        height = tides.equilibrium_range(source_gm, distance, planet_gm, EARTH_RADIUS, power)
        rows.append((name, distance, height))
        lines.append(line)
    if not rows:
        return None
    if len(rows) < 2:
        return {"sources": rows, "combined": None, "cosine": None}
    cosine = tides.cosine_between(*lines)
    combined = tides.combined_range(rows[0][2], rows[1][2], cosine)
    return {"sources": rows, "combined": combined, "cosine": cosine}


def report_lines(scene):
    """The tide readings as text lines for tools/run_preset.py; [] for a scene with no tide."""
    found = tides_now(scene)
    if found is None:
        return []
    out = [
        f"  tide from the {name}: distance {distance.value:.6g} m, equilibrium range "
        f"{height.value:.6g} ± {height.radius:.2g} m"
        for name, distance, height in found["sources"]
    ]
    if found["combined"] is not None:
        both = found["combined"]
        out.append(
            f"  tide from both: cos psi {found['cosine'].value:.4f}, equilibrium range "
            f"{both.value:.6g} ± {both.radius:.2g} m"
        )
    return out
