"""A wave bench in the Scene: steady patterns of light that rays cannot make, each computed
from a closed form of Tier 11d's engine and drawn beside the ray model's answer.

A bench holds experiments by name: Newton's rings, two slits, a round disc, a narrow slit, two
glass blocks with a gap, a film or a coating, metal plates, and a charge faster than light in
its medium. Each is a monochromatic wave in a steady state (A11.82), checked at the call for
the regime its closed form holds in (A11.83). A film's half-wave flip can be switched off as a
what-if, flagged in every reading (A11.84). A probe reads a pattern at one place straight from
its formula (A11.85).

The calls a preset and the sandbox make are WaveBenchMixin's; the Scene inherits them.
Derivation: docs/notes/tier_notes/tier11d.md, "Where rays come from".
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal, require
from physics.electromagnetism.optics.guides import HERTZ
from simulation.mixins.optics import LIGHT_SPEED, medium

WHAT_IFS = ("no half-wave flip",)
FRAUNHOFER_PHASE = 0.1  # rad: the path error a two-slit pattern may carry at the slits' far edge
WAVES_ACROSS = 50.0  # k z, at least: Hankel's far form for a wave behind an opening (A11.70)


class Experiment:
    """One experiment on a bench: its kind, its parameters as given, the span of its screen
    along x (metres) and where its probe stands (None until placed)."""

    def __init__(self, name, kind, span, axis=METRE, **parameters):
        self.name, self.kind, self.span, self.axis = name, kind, span, axis
        self.parameters = parameters
        self.probe = None
        self.cache = {}


class WaveBench:
    """Experiments in steady monochromatic light (A11.82)."""

    kind = "wave bench"

    def __init__(self, name):
        self.name = name
        self.experiments = {}
        self.what_ifs = set()

    def begin(self, time):
        """The patterns hold no clock: nothing starts (A11.82)."""

    def reset(self):
        for experiment in self.experiments.values():
            experiment.probe = None

    def advance_to(self, time):  # A11.82: the patterns are steady; the clock changes nothing
        """The scene's clock is no input of a steady pattern."""

    def changed(self):
        for experiment in self.experiments.values():
            experiment.cache.clear()


def _metres(value, role):
    return require(value, METRE, role)


def _positive(value, role):
    require(value, METRE, role)
    if value.lower <= 0.0:  # A11.83: a length of the bench is surely positive
        raise ValueError(f"{role} must be a surely positive length, not {value!r} (A11.83)")
    return value


def _wavelengths(texts, role="a wavelength"):
    found = tuple(_positive(w, role) for w in texts)
    if not found:  # A11.83
        raise ValueError(f"{role}: give at least one (A11.83)")
    return found


def _speed(velocity):
    return velocity.magnitude()


class WaveBenchMixin:
    """The Scene's calls for wave benches."""

    def add_wave_bench(self, name):
        """A bench of steady wave patterns on the scene's clock (A11.82)."""
        if self.axes < 2 and not self._objects:  # decision A10.5: a scene of a bench alone takes its plane
            self.set_axes(2)
        return self.add_system(WaveBench(name))

    def wave_bench(self, name):
        bench = self.system(name)
        if bench.kind != WaveBench.kind:
            raise ValueError(f"{name!r} is a {bench.kind}; these calls take a wave bench")
        return bench

    def set_bench_what_if(self, bench, what, on=True):
        """Bend a law on this bench, flagged in its readings: "no half-wave flip" gives every
        film's two reflections the positive sign of their coefficients (A11.84)."""
        found = self.wave_bench(bench)
        if what not in WHAT_IFS:  # A11.84
            raise ValueError(f"a what-if is one of {WHAT_IFS}, not {what!r} (A11.84)")
        (found.what_ifs.add if on else found.what_ifs.discard)(what)
        found.changed()

    def probe_place(self, bench, experiment, text):
        """The place typed or dragged to, `text`, as a quantity on the experiment's screen:
        metres from its axis, hertz for the plates (A11.85)."""
        found = self.wave_bench(bench).experiments[experiment]
        return decimal(text, found.axis)

    def move_probe(self, bench, experiment, x):
        """Place an experiment's probe at `x` along its screen, in metres from the axis (in hertz
        for the plates' frequency); None takes it away. The probe reads the pattern's closed form at
        that place (A11.85)."""
        found = self.wave_bench(bench).experiments[experiment]
        if x is None:
            found.probe = None
            return
        x = require(x, found.axis, "a probe's place")
        low, high = found.span
        if not low <= x.value <= high:  # A11.85: the probe stands on the experiment's screen
            raise ValueError(
                f"{experiment}'s screen runs from {low:g} to {high:g} m; {x.value:g} m is "
                "off it (A11.85)"
            )
        found.probe = x.value

    def _add_experiment(self, bench, experiment):
        found = self.wave_bench(bench)
        if experiment.name in found.experiments:
            raise ValueError(f"the bench already holds an experiment named {experiment.name!r}")
        found.experiments[experiment.name] = experiment
        return experiment

    # --- the experiments ------------------------------------------------------------------

    def add_newtons_rings(self, bench, name, radius_of_curvature, wavelengths, glass="N-BK7",
                          count=6):  # fmt: skip
        """A convex surface of `radius_of_curvature` in `glass` on a flat of the same glass, an
        air film between, seen in reflected light: the reflectance of the film along a radius,
        for each vacuum wavelength, to the `count`-th dark ring."""
        radius = _positive(radius_of_curvature, "a lens's radius of curvature")
        if not 1 <= count <= 20:  # A11.83: the rings drawn are 1 to 20
            raise ValueError(f"rings drawn run from 1 to 20, not {count} (A11.83)")
        waves = _wavelengths(wavelengths)
        span = (0.0, math.sqrt(2.0 * radius.value * 0.5 * count * max(w.value for w in waves)))
        return self._add_experiment(bench, Experiment(
            name, "rings", span, radius=radius, wavelengths=waves, glass=medium(glass),
            count=count))  # fmt: skip

    def add_double_slit(self, bench, name, separation, width, wavelengths, distance,
                        half_screen):  # fmt: skip
        """Two slits `separation` apart, each `width` wide, lit by a plane wave, and a flat
        screen `distance` behind them: the intensity along the screen, in Fraunhofer's limit."""
        d, a = _positive(separation, "the slits' separation"), _positive(width, "a slit's width")
        waves = _wavelengths(wavelengths)
        z, half = _positive(distance, "the screen's distance"), _positive(half_screen, "the screen")
        for w in waves:  # A11.83: Fraunhofer's far field, its path error pi F at the far edge
            error = math.pi * (0.5 * (d.value + a.value)) ** 2 / (w.value * z.value)
            if error > FRAUNHOFER_PHASE:
                raise ValueError(
                    f"the screen is too near for Fraunhofer's pattern: the path error at the "
                    f"slits' far edge is {error:.3g} rad, over {FRAUNHOFER_PHASE} (A11.83)"
                )
        return self._add_experiment(bench, Experiment(
            name, "double slit", (-half.value, half.value), separation=d, width=a,
            wavelengths=waves, distance=z))  # fmt: skip

    def add_disc(self, bench, name, radius, wavelength, distance, half_screen):
        """A round opaque disc of `radius` lit by a plane wave, and the intensity across a
        screen `distance` behind it, by Fresnel's integral beside the ray model's shadow."""
        a, w = _positive(radius, "a disc's radius"), _wavelengths([wavelength])[0]
        z, half = _positive(distance, "the screen's distance"), _positive(half_screen, "the screen")
        k = 2.0 * math.pi / w.value
        if k * z.value < WAVES_ACROSS:  # A11.83: Fresnel's approximation needs wavelengths of room
            raise ValueError(f"the screen is {z.value / w.value:.3g} wavelengths away (A11.83)")
        if k * half.value * a.value / z.value > 25.0:  # A11.83: J0 is summed to 25
            raise ValueError("the screen reaches so far off the axis that J0's argument passes "
                             "25: the pattern is not summed (A11.83)")  # fmt: skip
        return self._add_experiment(bench, Experiment(
            name, "disc", (0.0, half.value), radius=a, wavelength=w, distance=z))  # fmt: skip

    def add_slit(self, bench, name, width, wavelength, distance, half_screen):
        """A slit `width` wide in a screen, lit by a plane wave, and the intensity across a
        screen `distance` behind it by the Rayleigh-Sommerfeld integral, beside the ray model's
        sharp shadow and its declared blur."""
        a, w = _positive(width, "a slit's width"), _wavelengths([wavelength])[0]
        z, half = _positive(distance, "the screen's distance"), _positive(half_screen, "the screen")
        if 2.0 * math.pi / w.value * z.value < WAVES_ACROSS:  # A11.83
            raise ValueError(f"the screen is {z.value / w.value:.3g} wavelengths away (A11.83)")
        if half.value < 0.5 * a.value:  # A11.83: the screen shows the whole geometric image
            raise ValueError("the screen must reach the geometric image's edge (A11.83)")
        return self._add_experiment(bench, Experiment(
            name, "slit", (-half.value, half.value), width=a, wavelength=w,
            distance=z))  # fmt: skip

    def add_gap(self, bench, name, block, gap, angle, wavelength, gaps, widest):
        """Two blocks of `block` with a gap of `gap` between, s-light at `angle` in the block:
        the share crossing against the gap's width, to `widest`. `gaps` are the widths read."""
        n1, n2, w = medium(block), medium(gap), _wavelengths([wavelength])[0]
        reach = _positive(widest, "the widest gap")
        require(angle, DIMENSIONLESS, "an angle")
        critical = math.asin(n2.at(w).value / n1.at(w).value) if (
            n2.at(w).value < n1.at(w).value) else math.pi / 2
        if angle.value <= critical:  # A11.83: tunnelling is light past the critical angle
            raise ValueError(
                f"light at {math.degrees(angle.value):.3f} degrees is short of the critical "
                f"angle {math.degrees(critical):.3f}: it crosses by rays (A11.83)"
            )
        read = tuple(_metres(g, "a gap") for g in gaps)
        return self._add_experiment(bench, Experiment(
            name, "gap", (0.0, reach.value), block=n1, gap=n2, angle=angle, wavelength=w,
            gaps=read))  # fmt: skip

    def add_film_wedge(self, bench, name, film, wavelengths, thickest, incident="air",
                       substrate="air"):  # fmt: skip
        """A film of `film` between `incident` and `substrate` media, seen in reflected light
        at normal incidence: its reflectance against its thickness, to `thickest`, for each
        vacuum wavelength. A soap film is a wedge, thinnest at its top."""
        reach = _positive(thickest, "the thickest film")
        return self._add_experiment(bench, Experiment(
            name, "film wedge", (0.0, reach.value), film=medium(film), incident=medium(incident),
            substrate=medium(substrate), wavelengths=_wavelengths(wavelengths)))  # fmt: skip

    def add_coating(self, bench, name, coating, glass, design_wavelength, shortest, longest,
                    incident="air"):  # fmt: skip
        """A quarter-wave layer of `coating` on `glass`, thick for `design_wavelength`: its
        reflectance against the vacuum wavelength from `shortest` to `longest`, beside the
        bare glass's."""
        low, high = _positive(shortest, "the shortest wavelength"), _positive(longest, "longest")
        if high.value <= low.value:  # A11.83
            raise ValueError("the wavelengths run from the shortest to a longer one (A11.83)")
        return self._add_experiment(bench, Experiment(
            name, "coating", (low.value, high.value), coating=medium(coating),
            glass=medium(glass), incident=medium(incident),
            design=_wavelengths([design_wavelength])[0]))  # fmt: skip

    def add_plates(self, bench, name, separation, frequencies, highest):
        """Two parallel perfect conductors `separation` apart and a wave between them, E along
        the plates: the speed it travels along them against its frequency to `highest`, and
        each of `frequencies` read, above the cutoff or below it."""
        a = _positive(separation, "the plates' separation")
        require(highest, HERTZ, "the highest frequency")
        read = tuple(require(f, HERTZ, "a frequency") for f in frequencies)
        if highest.lower <= 0.0 or any(f.lower <= 0.0 for f in read):  # A11.83
            raise ValueError("frequencies are surely positive (A11.83)")
        return self._add_experiment(bench, Experiment(
            name, "plates", (0.0, highest.value), HERTZ, separation=a,
            frequencies=read))  # fmt: skip

    def add_charge(self, bench, name, start, velocity, medium_="water"):
        """A charge from `start` moving at constant `velocity` (a vector, m/s) through a medium:
        the wavelets it leaves along its path and the cone they add on (A11.87). Slower than
        the light of the medium, no cone forms."""
        if start.axes != 2 or velocity.axes != 2:  # A11.87: the cone is drawn in a plane
            raise ValueError("a charge's path is drawn in a plane: two axes (A11.87)")
        require(velocity[0], METRE / SECOND, "a velocity")
        beta = _speed(velocity) / LIGHT_SPEED
        if beta.upper >= 1.0:  # A11.87: no charge reaches c in a vacuum
            raise ValueError(f"a charge at {beta.value:g} c passes light's speed in a vacuum "
                             "(A11.87)")  # fmt: skip
        return self._add_experiment(bench, Experiment(
            name, "charge", (0.0, 0.0), start=start, velocity=velocity,
            medium=medium(medium_)))  # fmt: skip
