"""The physics of each wave-bench experiment, as sheets: the curves a screen would show, the
marks on them and the figures read from them, each figure a Quantity from Tier 11d's engine
with its range.

A curve is sampled in floats from a closed form, to be drawn; a figure quoted from it comes
from the engine with its range (A11.85). A fringe or a ring is found by golden-section search
on the curve to a stated tolerance, and the search's width is added to the figure's range.

Derivation: docs/notes/tier_notes/tier11d.md, "Where rays come from".
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, sqrt
from mathematics.geometry.vector import Vector2
from physics.electromagnetism.optics import diffraction, fresnel, guides, interference, layers, rays
from mathematics.special import trigonometric as functions
from mathematics.geometry.complex_numbers import Complex
from simulation.datasets.optics import INCH, NEWTON_RING_UNIT_INCH
from simulation.mixins.optics import LIGHT_SPEED, medium

SAMPLES = 201
SEARCH = 1e-6  # a found place is the middle of a bracket this share of its starting width
ZERO = Quantity(0.0)
NEWTON_UNIT = INCH / float(NEWTON_RING_UNIT_INCH)  # 1/178000 inch, in metres
FLIP = "no half-wave flip"


class Curve:
    """A line on a screen: its label, the wavelength it is for, its points, and the function
    of x that made them (None for a drawn shape). `step` marks a ray model's sharp edges."""

    def __init__(self, label, xs, ys, f=None, wavelength=None, step=False):
        self.label, self.xs, self.ys, self.f = label, xs, ys, f
        self.wavelength, self.step = wavelength, step

    @classmethod
    def sampled(cls, label, f, low, high, wavelength=None, step=False, samples=SAMPLES):
        xs = [low + (high - low) * k / (samples - 1) for k in range(samples)]
        return cls(label, xs, [f(x) for x in xs], f, wavelength, step)


class Sheet:
    """What one experiment shows: axes, curves, marks (label, x), figures (facts)."""

    def __init__(self, x_label, x_unit, x_scale, y_label, curves, marks=(), facts=(),
                 equal=False):  # fmt: skip
        self.x_label, self.x_unit, self.x_scale, self.y_label = x_label, x_unit, x_scale, y_label
        self.curves, self.marks, self.facts, self.equal = curves, list(marks), list(facts), equal


def fact(label, q, unit="", scale=1.0):
    """Build a plain-data reading dictionary from a `Quantity` scaled by `scale` into `unit`."""
    return {"label": label, "value": q.value * scale, "radius": q.radius * abs(scale),
            "unit": unit}  # fmt: skip


def nm(w):
    """Format a wavelength `Quantity` `w` (in metres) as a nanometre string."""
    return f"{w.value * 1e9:.1f} nm"


def _golden(f, low, high):
    """The place of the greatest f on [low, high], f rising then falling there, by
    golden-section search to SEARCH of the bracket (A11.85). Returns (place, radius)."""
    g = (math.sqrt(5.0) - 1.0) / 2.0
    width = high - low
    a, b = low, high
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = f(c), f(d)
    while b - a > SEARCH * width:
        if fc > fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = f(d)
    return 0.5 * (a + b), 0.5 * (b - a)


def maxima(f, low, high, step):
    """Every maximum of f on [low, high], each as (place, radius) (A11.85): the samples a
    `step` apart find the bracket, the golden-section search the place. A maximum at `low`
    itself has radius 0."""
    xs = [low + k * step for k in range(int(math.floor((high - low) / step)) + 1)]
    ys = [f(x) for x in xs]
    found = []
    for k, x in enumerate(xs):
        left = ys[k - 1] if k > 0 else -math.inf
        right = ys[k + 1] if k + 1 < len(xs) else -math.inf
        if k == 0 and ys[0] > right:
            found.append((x, 0.0))
        elif 0 < k < len(xs) - 1 and ys[k] > left and ys[k] >= right:
            found.append(_golden(f, xs[k - 1], xs[k + 1]))
    return found


def _r(n1, n2):
    """Fresnel's normal-incidence coefficient (n1 - n2)/(n1 + n2), in floats (A11.57)."""
    return (n1 - n2) / (n1 + n2)


def film_function(n_in, n_film, n_sub, wavelength, flip):
    """The reflectance of a film of thickness t as a function of t, in floats, by Airy's sum
    (A11.68). With the half-wave flip switched off, each face's coefficient takes its positive
    sign (A11.84)."""
    r12, r23 = _r(n_in.value, n_film.value), _r(n_film.value, n_sub.value)
    if not flip:  # A11.84: the what-if "no half-wave flip"
        r12, r23 = abs(r12), abs(r23)
    k = 2.0 * math.pi * n_film.value / wavelength.value
    return lambda t: layers.airy_intensity(r12, r23, k * t)


def film_reflectance(n_in, n_film, n_sub, thickness, wavelength, flip):
    """One film's reflectance as a Quantity: the layer matrix with the flip, Airy's sum with
    its positive coefficients without (A11.84)."""
    if flip:
        return layers.stack(n_in, [layers.Layer(n_film, thickness)], n_sub, ZERO,
                            wavelength, "s").reflectance  # fmt: skip
    r12 = fresnel.coefficients(n_in, n_film, ZERO).r_s.magnitude()
    r23 = fresnel.coefficients(n_film, n_sub, ZERO).r_s.magnitude()
    phase = functions.TWO_PI / wavelength * n_film * thickness
    return layers.airy_sum(Complex(r12), Complex(r23), phase).norm()


# --- Newton's rings ---------------------------------------------------------------------------


def rings(bench, experiment):
    """Build the wave-bench `Sheet` for Newton's rings air-gap reflectance vs radial distance (A11.82, A11.84)."""
    p, flip = experiment.parameters, FLIP not in bench.what_ifs
    radius, count, air = p["radius"], p["count"], medium("air")
    curves, marks, facts = [], [], []
    for w in p["wavelengths"]:
        n_g, n_a = p["glass"].at(w), air.at(w)
        f_t = film_function(n_g, n_a, n_g, w, flip)
        reach = count * w.value / (2.0 * n_a.value)  # the last dark ring's gap

        def air_gap(r):
            return r * r / (radius.value + math.sqrt(radius.value**2 - r * r))

        def on_radius(r, f_t=f_t, air_gap=air_gap):
            return f_t(air_gap(r))

        high = math.sqrt(reach * (2.0 * radius.value - reach))
        curves.append(Curve.sampled(f"{nm(w)}", on_radius, 0.0, high, w))
        centre = film_reflectance(n_g, n_a, n_g, Quantity(0.0, METRE), w, flip)
        facts.append(fact(f"reflectance at the contact, {nm(w)}", centre))
        step = w.value / (40.0 * n_a.value)
        ring = 0
        for t, spread in maxima(f_t, 0.0, reach + 2.0 * step, step):
            r = math.sqrt(t * (2.0 * radius.value - t))
            slope = (radius.value - t) / r if r > 0.0 else 0.0
            if t == 0.0:
                facts.append(fact(f"bright centre, {nm(w)}", Quantity(0.0, METRE), "mm", 1e3))
                marks.append((f"centre {nm(w)}", 0.0))
                continue
            ring += 1
            marks.append((f"bright {ring}, {nm(w)}", r))
            gap_q = Quantity(t, METRE, spread)
            facts.append(fact(f"bright ring {ring} radius, {nm(w)}",
                              Quantity(r, METRE, slope * spread), "mm", 1e3))  # fmt: skip
            facts.append(fact(f"bright ring {ring} gap, {nm(w)}", gap_q / NEWTON_UNIT,
                              "/178000 in"))  # fmt: skip
        if flip:
            first = interference.newtons_ring(1, radius, w / n_a, True)
            facts.append(fact(f"ring 1 by the closed form sqrt(lambda R / 2), {nm(w)}", first,
                              "mm", 1e3))  # fmt: skip
    return Sheet("distance from the contact", "mm", 1e3, "reflectance", curves, marks, facts)


# --- two slits ---------------------------------------------------------------------------------


def double_slit(bench, experiment):
    """Build the wave-bench `Sheet` for Young's double-slit intensity pattern and geometric ray comparison (A11.82)."""
    p = experiment.parameters
    d, a, z = p["separation"], p["width"], p["distance"]
    low, high = experiment.span
    curves, marks, facts = [], [], []
    for w in p["wavelengths"]:

        def on_screen(y, w=w):
            theta = functions.atan(Quantity(y / z.value))
            return interference.double_slit(d, a, w, theta).value

        curves.append(Curve.sampled(nm(w), on_screen, low, high, w))
        spacing = w * z / d
        facts.append(fact(f"fringe spacing lambda L / d, {nm(w)}", spacing, "mm", 1e3))
        found = []
        quarter = spacing.value / 4.0
        for m, theta in interference.orders(d, w):
            y = z.value * math.tan(theta.value)
            if m == 0:
                found.append((0, 0.0, 0.0))  # by symmetry, on the axis
            elif m > 0 and y + quarter <= high:
                found.append((m, *_golden(on_screen, y - quarter, y + quarter)))
        for m, y, spread in found:
            marks.append((f"bright {m}, {nm(w)}", y))
        if len(found) > 1:
            m, y, spread = found[-1]
            seen = Quantity(y, METRE, spread)
            facts.append(fact(f"bright fringe {found[1][0]} at, {nm(w)}",
                              Quantity(found[1][1], METRE, found[1][2]), "mm", 1e3))  # fmt: skip
            facts.append(fact(f"bright fringe {m} at, {nm(w)}", seen, "mm", 1e3))
            read = d * functions.sin(functions.atan(seen / z)) / float(m)
            facts.append(fact(f"wavelength read from fringe {m}, d sin(theta) / m, {nm(w)}",
                              read, "nm", 1e9))  # fmt: skip
    ray = []
    for centre in (-0.5 * d.value, 0.5 * d.value):
        ray += [(centre - 0.5 * a.value, 0.0), (centre - 0.5 * a.value, 1.0),
                (centre + 0.5 * a.value, 1.0), (centre + 0.5 * a.value, 0.0)]  # fmt: skip
    curves.append(Curve("ray model: two bright bands", [x for x, _ in ray], [y for _, y in ray],
                        None, None, True))  # fmt: skip
    return Sheet("place on the screen", "mm", 1e3, "intensity over the peak", curves, marks, facts)


# --- a round disc, a narrow slit ----------------------------------------------------------------


def disc(bench, experiment):
    """Build the wave-bench `Sheet` for Fresnel diffraction behind a circular disc showing the Arago spot (A11.82)."""
    p = experiment.parameters
    a, w, z = p["radius"], p["wavelength"], p["distance"]

    def behind(rho):
        return diffraction.round_obstacle(a, Quantity(rho, METRE), z, w).value

    low, high = experiment.span
    shadow = Curve("ray model: a sharp shadow", [low, a.value, a.value, high], [0.0, 0.0, 1.0, 1.0],
                   None, None, True)  # fmt: skip
    on_axis = diffraction.round_obstacle(a, Quantity(0.0, METRE), z, w)
    edge = diffraction.round_obstacle(a, a, z, w)
    facts = [
        fact("on the axis behind the disc, Fresnel's integral", on_axis),
        fact("on the axis, closed form z^2 / (z^2 + a^2)", diffraction.disc_on_axis(a, z)),
        fact("on the axis, the ray model", Quantity(0.0)),
        fact("at the shadow's edge, Fresnel's integral", edge),
        fact("Fresnel number a^2 / (lambda z)", diffraction.fresnel_number(a, w, z)),
    ]
    wave = Curve.sampled("wave: Fresnel's integral", behind, low, high, w)
    return Sheet("distance from the axis", "mm", 1e3, "intensity over the open wave's",
                 [wave, shadow], [], facts)  # fmt: skip


def slit(bench, experiment):
    """Build the wave-bench `Sheet` for Rayleigh-Sommerfeld single-slit diffraction and geometric blur (A11.82)."""
    p = experiment.parameters
    a, w, z = p["width"], p["wavelength"], p["distance"]
    low, high = experiment.span
    opening = [(-0.5 * a, 0.5 * a)]

    def behind(y):
        return diffraction.line_aperture(opening, Quantity(y, METRE), z, w).norm().value

    wave = Curve.sampled("wave: Rayleigh-Sommerfeld", behind, low, high, w, samples=161)
    half = 0.5 * a.value
    blur = rays.blur(w, z, a)
    sharp = Curve("ray model: a sharp shadow", [low, -half, -half, half, half, high],
                  [0.0, 0.0, 1.0, 1.0, 0.0, 0.0], None, None, True)  # fmt: skip

    def share(limit):
        """The share of the slit's power inside |y| < limit, the trapezoid rule on the curve's
        samples, its error estimated from every second sample (A11.85)."""
        if abs(wave.xs[0]) < limit or abs(wave.xs[-1]) < limit:  # the screen must hold it
            return None
        inner = [(x, y) for x, y in zip(wave.xs, wave.ys) if abs(x) < limit]
        points = [(-limit, behind(-limit))] + inner + [(limit, behind(limit))]

        def trapezoid(pts):
            return sum(0.5 * (y0 + y1) * (x1 - x0) for (x0, y0), (x1, y1) in zip(pts, pts[1:]))

        halved = points[::2] + ([points[-1]] if len(points) % 2 == 0 else [])
        fine, coarse = trapezoid(points), trapezoid(halved)
        return Quantity(fine / (a.value), DIMENSIONLESS, abs(fine - coarse) / a.value)

    facts = [
        fact("Fresnel number (a/2)^2 / (lambda z)", diffraction.fresnel_number(0.5 * a, w, z)),
        fact("the ray model's blur, lambda z / a", blur, "um", 1e6),
        fact("slit's width over the wavelength", a / w),
    ]
    inside = share(half)
    if inside is not None:
        facts.append(fact("share of the slit's power inside the geometric image, error "
                          "estimated", inside))  # fmt: skip
    widened = share(half + blur.value)
    if widened is not None:
        facts.append(fact("share inside the image widened by the blur, error estimated",
                          widened))  # fmt: skip
    return Sheet("place on the screen", "um", 1e6, "intensity over the open wave's",
                 [wave, sharp], [], facts)  # fmt: skip


# --- light that tunnels, films, coatings ---------------------------------------------------------


def gap(bench, experiment):
    """Build the wave-bench `Sheet` for frustrated total internal reflection across an evanescent gap (A11.82)."""
    p = experiment.parameters
    w, theta = p["wavelength"], p["angle"]
    n1, n2 = p["block"].at(w), p["gap"].at(w)

    def across(d):
        return fresnel.frustrated_transmission(n1, n2, theta, Quantity(d, METRE), w).value

    low, high = experiment.span
    facts = [
        fact(f"critical angle, {nm(w)}", fresnel.critical_angle(n1, n2) * (180.0 / math.pi), "°"),
        fact("the field falls e-fold in", fresnel.evanescent_depth(n1, n2, theta, w), "nm", 1e9),
    ]
    for g in p["gaps"]:
        closed = fresnel.frustrated_transmission(n1, n2, theta, g, w)
        matrix = layers.stack(n1, [layers.Layer(n2, g)], n1, theta, w, "s").transmittance
        label = f"{g.value * 1e9:.0f} nm"
        facts.append(fact(f"s-light across a gap of {label}, closed form", closed))
        facts.append(fact(f"s-light across a gap of {label}, layer matrix", matrix))
        facts.append(fact(f"the ray model across a gap of {label}", Quantity(0.0)))
    curve = Curve.sampled("s-light, closed form", across, low, high, w)
    return Sheet("width of the gap", "nm", 1e9, "share crossing", [curve], [], facts)


def film_wedge(bench, experiment):
    """Build the wave-bench `Sheet` for thin-film reflectance versus film thickness across wavelengths (A11.82, A11.84)."""
    p, flip = experiment.parameters, FLIP not in bench.what_ifs
    low, high = experiment.span
    curves, facts = [], []
    for w in p["wavelengths"]:
        n_in, n_f, n_s = (p[k].at(w) for k in ("incident", "film", "substrate"))
        curves.append(Curve.sampled(nm(w), film_function(n_in, n_f, n_s, w, flip), low, high, w))
        quarter = layers.quarter_wave(n_f, w)
        facts.append(fact(f"quarter-wave thickness lambda / 4n, {nm(w)}", quarter, "nm", 1e9))
        for share, text in ((1.0, "at a quarter wave"), (0.1, "at a tenth of it"),
                            (0.0, "at zero thickness")):  # fmt: skip
            facts.append(fact(f"reflectance {text}, {nm(w)}",
                              film_reflectance(n_in, n_f, n_s, quarter * share, w,
                                               flip)))  # fmt: skip
    return Sheet("thickness of the film", "nm", 1e9, "reflectance", curves, [], facts)


def coating(bench, experiment):
    """Build the wave-bench `Sheet` comparing quarter-wave antireflection-coated and bare glass reflectance (A11.82, A11.84)."""
    p, flip = experiment.parameters, FLIP not in bench.what_ifs
    low, high = experiment.span
    design = p["design"]
    n_in, n_c, n_g = (p[k].at(design) for k in ("incident", "coating", "glass"))
    thickness = layers.quarter_wave(n_c, design)

    def coated(wavelength):
        w = Quantity(wavelength, METRE)
        a, b, c = (p[k].at(w).value for k in ("incident", "coating", "glass"))
        r12, r23 = _r(a, b), _r(b, c)
        if not flip:  # A11.84
            r12, r23 = abs(r12), abs(r23)
        return layers.airy_intensity(r12, r23, 2.0 * math.pi * b * thickness.value / wavelength)

    def bare(wavelength):
        w = Quantity(wavelength, METRE)
        return _r(p["incident"].at(w).value, p["glass"].at(w).value) ** 2

    ideal = sqrt(n_in * n_g)
    ends = (Quantity(low, METRE), Quantity(high, METRE))
    facts = [
        fact(f"coating's thickness lambda / 4n at {nm(design)}", thickness, "nm", 1e9),
        fact(f"coating's index at {nm(design)}", n_c),
        fact(f"ideal index sqrt(n_air n_glass) at {nm(design)}", ideal),
        fact(f"coated glass reflects at {nm(design)}",
             film_reflectance(n_in, n_c, n_g, thickness, design, flip)),  # fmt: skip
        fact(f"bare glass reflects at {nm(design)}", fresnel.reflectance(n_in, n_g, ZERO)),
    ]
    for w in ends:
        a, b, c = (p[k].at(w) for k in ("incident", "coating", "glass"))
        facts.append(fact(f"coated glass reflects at {nm(w)}",
                          film_reflectance(a, b, c, thickness, w, flip)))  # fmt: skip
    curves = [Curve.sampled("coated", coated, low, high), Curve.sampled("bare glass", bare,
                                                                          low, high)]  # fmt: skip
    return Sheet("vacuum wavelength", "nm", 1e9, "reflectance", curves, [], facts)


# --- plates, a charge ---------------------------------------------------------------------------


def plates(bench, experiment):
    """Build the wave-bench `Sheet` for parallel-plate waveguide group speed and evanescent cutoff frequencies (A11.82)."""
    p = experiment.parameters
    a = p["separation"]
    cutoff = guides.plate_cutoff(a, 1, LIGHT_SPEED)
    low, high = experiment.span

    def speed(f):
        return math.sqrt(1.0 - (cutoff.value / f) ** 2) if f > cutoff.value else 0.0

    facts = [fact("lowest cutoff, c / 2a", cutoff, "GHz", 1e-9),
             fact("second cutoff, 2 c / 2a", guides.plate_cutoff(a, 2, LIGHT_SPEED), "GHz", 1e-9)]
    for f in p["frequencies"]:
        text = f"{f.value * 1e-9:.4g} GHz"
        if f.lower > cutoff.upper:
            v = guides.guided_speed(f, cutoff, LIGHT_SPEED)
            facts.append(fact(f"at {text} the wave travels along the plates at", v / LIGHT_SPEED,
                              "c"))  # fmt: skip
        else:
            facts.append(fact(f"at {text} the wave dies along the plates, e-fold in",
                              guides.decay_length(f, cutoff, LIGHT_SPEED), "m"))  # fmt: skip
    curve = Curve.sampled("speed along the plates", speed, low, high)
    return Sheet("frequency", "GHz", 1e-9, "speed over c", [curve], [], facts)


MOMENT = Quantity(1e-9, SECOND)  # the moment the picture shows, after the first wavelet


def charge(bench, experiment):
    """Wavelets left along a charge's path and the cone they add on (A11.87)."""
    p = experiment.parameters
    start, velocity, n = p["start"], p["velocity"], p["medium"].at(Quantity(589.3e-9, METRE))
    speed = velocity.magnitude()
    along = (1.0 / speed) * velocity  # a unit vector: scalar times vector
    across = Vector2(-along[1], along[0])
    beta = speed / LIGHT_SPEED
    slow = LIGHT_SPEED / n  # the light's speed in the medium
    steps = 5
    places = [start + ((k / steps) * speed * MOMENT) * along for k in range(steps + 1)]
    reaches = [slow * MOMENT * (1.0 - k / steps) for k in range(steps)]
    curves = [Curve("path", [places[0][0].value, places[-1][0].value],
                    [places[0][1].value, places[-1][1].value])]  # fmt: skip
    for k, (centre, reach) in enumerate(zip(places, reaches)):
        turn = [2.0 * math.pi * j / 48 for j in range(49)]
        curves.append(Curve(f"wavelet from point {k}",
                            [centre[0].value + reach.value * math.cos(t) for t in turn],
                            [centre[1].value + reach.value * math.sin(t)
                             for t in turn]))  # fmt: skip
    facts = [fact("speed over c", beta), fact("n times speed over c", n * beta),
             fact("light's speed in the medium over c", slow / LIGHT_SPEED)]  # fmt: skip
    try:
        theta = interference.cherenkov_angle(n, beta)
    except ValueError:  # A11.87: below the medium's light speed no cone forms
        facts.append(fact("no cone: the charge is slower than light in the medium",
                          Quantity(0.0)))  # fmt: skip
        return Sheet("x", "m", 1.0, "y", curves, [], facts, equal=True)
    touch = places[0] + (reaches[0] * functions.cos(theta)) * along
    one = touch + (reaches[0] * functions.sin(theta)) * across
    other = touch - (reaches[0] * functions.sin(theta)) * across
    for name, point in (("cone, one side", one), ("cone, other side", other)):
        curves.append(Curve(name, [places[-1][0].value, point[0].value],
                            [places[-1][1].value, point[1].value]))  # fmt: skip
    line = one - places[-1]
    normal = Vector2(-line[1] / line.magnitude(), line[0] / line.magnitude())
    gaps = [abs(abs((centre - places[-1]).dot(normal)) - reach)
            for centre, reach in zip(places, reaches)]  # fmt: skip
    facts += [fact("light's angle to the path, acos(1 / n beta)", theta * (180.0 / math.pi), "°"),
              fact("cone's half angle at the charge, 90° less the light's angle",
                   (0.5 * math.pi - theta) * (180.0 / math.pi), "°"),
              fact("largest gap between a wavelet's radius and its distance to the cone",
                   max(gaps, key=lambda q: q.upper), "m")]  # fmt: skip
    return Sheet("x", "m", 1.0, "y", curves, [], facts, equal=True)


SHEETS = {"rings": rings, "double slit": double_slit, "disc": disc, "slit": slit, "gap": gap,
          "film wedge": film_wedge, "coating": coating, "plates": plates,
          "charge": charge}  # fmt: skip
