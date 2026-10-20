"""The model error of a uniform field near a planet's surface (A0.14, A0.15; item 72).

A fall near the ground at a constant acceleration is the leading term of the planet's pull,
g(r) = g_R (R / r)^2 with g_R = G M / R^2. Over a height span Δh above the surface the
expansion in h / R gives g(R + h) = g_R (1 - 2 h / R + ...), so the first omitted term is
2 g_R Δh / R: the uniform field's model error, of the same sign at every height of the span.
"""

from engine.tier5_gravitation.units import PLANETS


def surface_pull(planet):
    """g_R = G M / R^2, the planet's pull at its surface, from the planet record (A5.27)."""
    if planet not in PLANETS:
        raise ValueError(f"no planet {planet!r} in the record; one of {sorted(PLANETS)}")
    gm, radius = PLANETS[planet]
    return gm / (radius * radius)


def uniform_field_model_error(span, planet):
    """2 g_R Δh / R, the first omitted term of the uniform field over a height span Δh (m)
    above the surface of `planet`, a Quantity in m/s^2 with its range from the planet's G M
    and radius (A0.14, A0.15)."""
    if span.lower < 0.0 or span.upper < 0.0:
        raise ValueError(f"a height span is not negative: {span} (A0.14)")
    radius = PLANETS[planet][1] if planet in PLANETS else None
    if radius is None:
        raise ValueError(f"no planet {planet!r} in the record (A0.14)")
    if span.upper >= radius.lower:
        raise ValueError(f"a span {span} reaches the planet's radius {radius}: refused (A0.14)")
    return 2.0 * surface_pull(planet) * span / radius


def turning_model_error(distance, planet):
    """g_R d / R, the first omitted term of the pull's turning over a horizontal distance d (m)
    along the surface of `planet`: across the path the true pull turns by d / R from the
    uniform field's constant direction, so the field misses it by g_R sin(d / R), first order
    g_R d / R, a Quantity in m/s^2 with its range from the planet's G M and radius (A0.14, A0.15)."""
    if distance.lower < 0.0 or distance.upper < 0.0:
        raise ValueError(f"a horizontal distance is not negative: {distance} (A0.14)")
    radius = PLANETS[planet][1] if planet in PLANETS else None
    if radius is None:
        raise ValueError(f"no planet {planet!r} in the record (A0.14)")
    if distance.upper >= radius.lower:
        raise ValueError(f"a distance {distance} reaches the planet's radius {radius}: refused (A0.14)")
    return surface_pull(planet) * distance / radius
