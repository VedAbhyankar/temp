"""Tier 11c in a scene: fields that move. Yee grids stepped on the scene's clock, painted
disturbances, sources, probes, and charges whose fields come from their own past.

The scene's clock is the master: after each of its steps every grid takes as many of its
own steps as fit, each far shorter than the scene's, so that E and c B are read at the
scene's time to within one grid step (A11.49). A grid is rebuilt from the calls that made
it when the scene goes back to its start (A0.24). Every what if (light slowed, Faraday's
law or the displacement current switched off) is flagged in every reading (A11.51).
Derivation: docs/notes/tier_notes/tier11c.md, "The scene's fields".
"""

import functools
import logging
import math

from mathematics.core.quantity import METRE, METRE_PER_SECOND, Quantity, require
from mathematics.core.units_dynamics import KILOGRAM
from physics.electromagnetism.charge.units import AMPERE
from mathematics.core import numbers
from physics.electromagnetism.fields_that_move import dispersion, layer_reflection, retarded
from physics.electromagnetism.fields_that_move.field_momentum import (
    EnergyAccount,
    interaction_momentum_rate,
)
from physics.electromagnetism.fields_that_move.units import COULOMB, VOLT_PER_METRE
from physics.electromagnetism.fields_that_move.yee import LIGHT, YeeGrid
from simulation.epistemic import universe as universes

logger = logging.getLogger("simulation.scene")

FORMULATIONS = ("grid", "retarded", "instantaneous")
SOURCE_KINDS = ("oscillating", "pulse", "switched")
FIELDS = ("E", "B")


class Source:
    """A current on a grid: a sheet on a line, a line across a plane, an element in space.

    kind "oscillating": strength amplitude sin(omega t + phase); "pulse": amplitude
    e^(-((t - delay)/width)^2); "switched": amplitude from t = 0 on."""

    def __init__(self, name, grid, kind, at, component, amplitude, angular_frequency=0.0,
                 phase=0.0, width=0.0, delay=0.0):  # fmt: skip
        if kind not in SOURCE_KINDS:
            raise ValueError(f"a source is one of {SOURCE_KINDS}, not {kind!r}")
        self.name, self.grid, self.kind, self.at = name, grid, kind, tuple(at)
        self.component, self.amplitude = component, float(amplitude)
        self.omega, self.phase = float(angular_frequency), float(phase)
        self.width, self.delay = float(width), float(delay)

    def strength(self, t):
        """The current at time t (s), in A/m, A or A m by the grid's axes."""
        if self.kind == "oscillating":
            return self.amplitude * math.sin(self.omega * t + self.phase)
        if self.kind == "pulse":
            return self.amplitude * math.exp(-(((t - self.delay) / self.width) ** 2))
        return self.amplitude if t >= 0.0 else 0.0


class Probe:
    """A place on a grid whose E and c B are recorded after each grid step."""

    def __init__(self, name, grid, at):
        self.name, self.grid, self.at = name, grid, tuple(at)
        self.times, self.E, self.cB = [], [], []


class FieldSpace:
    """The scene's moving fields: its grids, sources, probes and driven charges."""

    def __init__(self):
        self.grids = {}  # name -> YeeGrid
        self.accounts = {}  # name -> EnergyAccount, Poynting's theorem kept since it began
        self.recipes = {}  # name -> (the grid's arguments, [paint calls]): rebuilt on reset
        self.sources = []
        self.probes = {}
        self.charges = {}  # name -> (charge in C, retarded.Path)
        self.wires = {}  # name -> charged_wire.Wire (A11.54)
        self.test_charges = {}  # name -> charged_wire.TestCharge (A13.31)
        self.formulation = "grid"
        self.speed = LIGHT
        self.faraday = True
        self.displacement = True

    def holds_nothing(self):
        """Whether the scene has no grid, source, probe or driven charge: a FieldSpace made only
        by a read of the scene's fields (moving_fields) holds nothing (A1.27's check)."""
        return not (self.grids or self.sources or self.probes or self.charges or self.wires or self.test_charges)

    # --- what ifs ------------------------------------------------------------------------

    def what_ifs(self):
        """Each law bent in this scene, in words; empty in our universe (A11.51)."""
        found = []
        if self.speed != LIGHT:
            found.append(f"light slowed to {self.speed:g} m/s (A11.51)")
        if not self.faraday:
            found.append("Faraday's law switched off (A11.51)")
        if not self.displacement:
            found.append("no displacement current: B fixed by the currents at once (A11.51)")
        return found

    def set_speed(self, speed):
        if not speed > 0.0:  # A11.51
            raise ValueError(f"light's speed must be positive, not {speed!r} (A11.51)")
        self.speed = float(speed)
        self.rebuild()

    def set_laws(self, rule):
        """Maxwell's equations as the scene's universe has them (A11.33, bent by A0.43): one of
        MAXWELL_RULES. Without Faraday's law E never makes B; without eps0 dE/dt, Ampere's law
        fixes B by the currents at each instant, nothing travels, and the fields are the
        instantaneous formulation's (A11.51)."""
        self.faraday = rule in ("maxwell", "no displacement current")  # A11.33, as bent
        self.displacement = rule in ("maxwell", "no faraday")  # A11.33, as bent
        for grid in self.grids.values():
            grid.faraday_on = self.faraday
        if not self.displacement:
            self.formulation = "instantaneous"

    def set_formulation(self, kind):
        if kind not in FORMULATIONS:
            raise ValueError(f"a formulation is one of {FORMULATIONS}, not {kind!r}")
        if kind != "instantaneous" and not self.displacement:  # A11.33 bent, A11.51
            raise ValueError(
                "without the displacement current nothing travels: only the instantaneous "
                "formulation holds (A11.33 bent, A11.51)"
            )
        self.formulation = kind  # A11.49

    # --- grids ---------------------------------------------------------------------------

    def add_grid(self, name, **arguments):
        if name in self.grids:
            raise ValueError(f"a grid named {name!r} exists already")
        self.recipes[name] = (dict(arguments), [])
        self.grids[name] = self._built(name)
        return self.grids[name]

    def _built(self, name):
        arguments, paints = self.recipes[name]
        grid = YeeGrid(speed=self.speed, **arguments)
        grid.faraday_on = self.faraday
        for paint in paints:
            _paint(grid, *paint)
        self.accounts[name] = EnergyAccount(grid)  # A11.44: counted from the painted field
        return grid

    def paint(self, name, field, component, centre, width, amplitude, swirl=False):
        """Paint a Gaussian bump of a component, or a swirl of E or c B round a bump of the
        potential along `component` (A11.50)."""
        if field not in FIELDS:
            raise ValueError(f"a field is one of {FIELDS}, not {field!r}")
        grid = self.grids[name]
        if field == "E" and not swirl and int(component) < grid.axes:  # A11.50
            raise ValueError(
                "a bump of E along an axis of the grid has a divergence, a charge nobody "
                "placed: paint E as a swirl, or across the grid (A11.50)"
            )
        call = (field, int(component), tuple(centre), float(width), float(amplitude), swirl)
        _paint(self.grids[name], *call)
        self.recipes[name][1].append(call)
        self.accounts[name] = EnergyAccount(grid)  # A11.44: the paint is the field's start

    def release(self, name):
        """Set c B half a step back so that the painted E starts from rest (A11.38)."""
        self.grids[name].start_at_rest()
        self.recipes[name][1].append(("rest",))
        self.accounts[name] = EnergyAccount(self.grids[name])  # A11.44

    def add_source(self, source):
        if source.grid not in self.grids:
            raise ValueError(f"no grid named {source.grid!r}")
        self.sources.append(source)

    def add_probe(self, probe):
        if probe.grid not in self.grids:
            raise ValueError(f"no grid named {probe.grid!r}")
        self.probes[probe.name] = probe

    def add_charge(self, name, charge, path):
        path.check(self.speed)  # A11.43
        self.charges[name] = (float(charge), path)

    def add_wire(self, wire):
        if not abs(wire.drift) < self.speed:  # A11.43: every charge slower than light
            raise ValueError(f"a wire's electrons at {wire.drift} m/s are not slower than light ({self.speed} m/s) "
                             "(A11.43)")
        self.wires[wire.name] = wire

    def add_test_charge(self, charge):
        self.test_charges[charge.name] = charge

    def push_field(self, x, t):
        """(E, B) at x and t in floats from the wires and the driven charges, the field the test charges move in:
        each wire's sum (A11.54) and each driven charge's Lienard-Wiechert field at its estimated retarded time
        (A11.43), an estimate in binary64 (A13.31)."""
        E, B = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
        for wire in self.wires.values():
            e, b = wire.field(x, t, self.speed)
            E = [a + d for a, d in zip(E, e)]
            B = [a + d for a, d in zip(B, b)]
        for charge, path in self.charges.values():
            tr = retarded.retarded_time_estimate(path, x, t, c=self.speed)
            near, far, n = retarded._terms(path.position(tr), path.velocity(tr), path.acceleration(tr), tuple(x),
                                           self.speed)  # fmt: skip
            e = [retarded.K_RANGE[0] * charge * (a + b) for a, b in zip(near, far)]
            b = [(n[1] * e[2] - n[2] * e[1]) / self.speed, (n[2] * e[0] - n[0] * e[2]) / self.speed,
                 (n[0] * e[1] - n[1] * e[0]) / self.speed]  # fmt: skip
            E = [a + d for a, d in zip(E, e)]
            B = [a + d for a, d in zip(B, b)]
        return E, B

    def rebuild(self):
        """Every grid made again from its calls, its probes cleared (A0.24)."""
        for charge in self.test_charges.values():  # A0.24: each test charge back at its start
            charge.reset(self.speed)
        for name in self.grids:
            self.grids[name] = self._built(name)
        for probe in self.probes.values():
            probe.times, probe.E, probe.cB = [], [], []

    # --- stepping ------------------------------------------------------------------------

    def _kicks(self, name, grid):
        kicks = {}
        t = grid.time + 0.5 * grid.dt  # the current at the half step between two E's
        for source in self.sources:
            if source.grid == name:
                grid.current_kicks(source.component, source.at, source.strength(t), kicks)
        return kicks

    def step_grid(self, name):
        grid = self.grids[name]
        if self.accounts.get(name) is None:  # A11.44: counted again after a lesson's half-step
            self.accounts[name] = EnergyAccount(grid)
        self.accounts[name].step(self._kicks(name, grid))
        for probe in self.probes.values():
            if probe.grid == name:
                probe.times.append(grid.time)
                probe.E.append(tuple(grid.at("E", a, probe.at) for a in range(3)))
                probe.cB.append(tuple(grid.at("B", a, probe.at) for a in range(3)))

    def half_step(self, name, law):
        """One half-step of one law, the lesson mode's button (A11.35)."""
        grid = self.grids[name]
        grid.half_step(law, self._kicks(name, grid) if law == "ampere" else None)
        self.accounts[name] = None  # A11.44: a lone half-step leaves W undefined; begun again

    def advance(self, time):
        """Step every grid while a whole step of it fits before the scene's `time` (s): the
        grid's field is read within one of its steps of the scene's clock (A11.49). Each test charge is stepped to
        `time` in one step of its own (A13.31)."""
        for charge in self.test_charges.values():
            charge.step_to(time, self.push_field, self.speed)
        if self.formulation != "grid" or not self.displacement:
            return
        for name, grid in self.grids.items():
            if grid.last == "faraday":  # a lesson-mode half-step: complete the step first
                grid.half_step("ampere", self._kicks(name, grid))
            if self.accounts.get(name) is None and grid.last != "faraday":
                self.accounts[name] = EnergyAccount(grid)  # A11.44
            while grid.time + grid.dt <= time * (1.0 + 1e-12):
                self.step_grid(name)

    # --- reading -------------------------------------------------------------------------

    def field_at(self, x, t):
        """(E, B) at x (m) and t (s) from the driven charges, by the formulation chosen:
        Lienard and Wiechert's field from each charge's past, or Coulomb's from its present
        place as if its news arrived at once (A11.48), by the scene's choice (A11.49). Each a
        3-tuple of quantities.

        Charges at one place superpose: away from it their field is the field of their sum.
        At a charge's own place the field is undefined, and the reading is refused with a
        SourcePlaceError naming the charge (A11.43)."""
        return self._field_from(x, t)

    def _field_from(self, x, t, skip=None):
        """(E, B) at x and t from every driven charge but `skip`, by the formulation (A11.49):
        the sum of each charge's field, refused where x may be a charge's place (A11.43)."""
        total_E, total_B = _zero3(), _zero3()
        for name, (charge, path) in self.charges.items():
            if name == skip:
                continue  # A11.46: a charge's own field does not act on it
            try:
                if self.formulation == "instantaneous":
                    E, B = retarded.coulomb_field(charge, path.position(t), x), _zero3()
                else:
                    E, B = retarded.lienard_wiechert(charge, path, x, t, c=self.speed)
            except retarded.SourcePlaceError as refused:  # A11.43: R = 0 at the charge's place
                raise retarded.SourcePlaceError(f"charge {name!r}: {refused}") from None
            total_E = tuple(a + b for a, b in zip(total_E, E))
            total_B = tuple(a + b for a, b in zip(total_B, B))
        return total_E, total_B

    def forces(self, t):
        """{name: the force on each driven charge from the others' fields at t, N}, a 3-tuple of
        quantities: q (E + v x B), the field retarded or instantaneous by the scene's choice.
        Its driver pushes back with the opposite force, booked as from outside (A11.53).

        Each charge's own field is left out (A11.46). Two charges at one place each sit where
        the other's field is undefined: the push between two point charges grows as 1 / R^2
        without bound, and at R = 0 it has no value. The force is refused, naming both
        charges (A11.43)."""
        found = {}
        for name, (charge, path) in self.charges.items():
            x, v = path.position(t), path.velocity(t)
            try:
                field = self._field_from(x, t, skip=name)
            except retarded.SourcePlaceError as refused:  # A11.43: two charges at one place
                raise retarded.SourcePlaceError(
                    f"the force on charge {name!r} at {t} s is undefined: it needs the field at "
                    f"its place, and {refused}"
                ) from None
            found[name] = retarded.force(charge, *field, v)  # A11.53
        return found

    def retarded_distances(self, t):
        """[(source, at, t_r, R)] for each ordered pair of driven charges in the retarded
        formulation, None in the instantaneous one: the time t_r (s) the news now reaching the
        charge `at` left `source`, and the distance R (m) from the source's place then, each a
        quantity with its proven range (A11.43). R = c (t - t_r) is the distance the far field
        falls with, as 1 / R."""
        if self.formulation != "retarded":
            return None
        rows = []
        for source, (_, path) in sorted(self.charges.items()):
            for at, (_, other) in sorted(self.charges.items()):
                if at == source:
                    continue  # A11.46: a charge's own field does not act on it
                x = other.position(t)
                tr = retarded.retarded_time(path, x, t, c=self.speed)
                d = tuple(Quantity(float(a)) - b for a, b in zip(x, path.position(tr)))
                rows.append((source, at, tr, numbers.sqrt(sum(p * p for p in d))))
        return rows

    def momentum_account(self, t):
        """The third law's failure and the field that pays for it, at t (A11.45).

        The forces' sum; the drivers' forces, its opposite (A11.53); and, in the retarded
        formulation with every charge in uniform motion, the rate at which the field's
        interaction momentum changes, pair by pair, with its quadrature's estimated error.
        Momentum is promised counting the field's: the charges' momentum stays fixed, so
        the field's must change at minus the forces' sum, and `holds` says whether it does
        within three times the estimate and the sum's range. None where the account cannot
        be kept: an instantaneous field holds no momentum and its forces pair exactly."""
        forces = self.forces(t)
        total = _zero3()
        for force in forces.values():
            total = tuple(a + b for a, b in zip(total, force))
        row = {"forces": forces, "sum": total, "drivers": tuple(-a for a in total)}
        uniform = all(isinstance(path, retarded.Uniform) for _, path in self.charges.values())
        if self.formulation != "retarded" or not uniform or len(self.charges) < 2:
            row.update(field_rate=None, estimate=None, holds=None)
            return row
        rate, estimate = [0.0, 0.0, 0.0], 0.0
        names = sorted(self.charges)
        for i, one in enumerate(names):
            for two in names[i + 1 :]:
                pair = []
                for name in (one, two):
                    charge, path = self.charges[name]
                    pair.append((charge, path.position(t), path.velocity(t)))
                found, error = interaction_momentum_rate(*pair, c=self.speed)
                rate = [a + b for a, b in zip(rate, found)]
                estimate += error
        gap = max(abs(r + f.value) for r, f in zip(rate, total))
        allowed = 3.0 * estimate + max(f.radius for f in total)
        row.update(field_rate=tuple(rate), estimate=estimate, holds=gap <= allowed)  # A11.45
        return row

    def grid_reading(self, name):
        """What the sandbox shows of a grid: its Courant number, cell, step, time, energy,
        rounding radius and the factor kappa an error may grow by (A11.39; None on a line at
        S = 1; 1.5e8 one float under 1/sqrt 2, where the radius grows wide), Gauss residual
        and, with an oscillating source, the cells a wavelength and the exact phase error of that wave along an axis (A11.38).
        """
        grid = self.grids[name]
        row = {
            "name": name,
            "axes": grid.axes,
            "cells": grid.cells,
            "cell_m": grid.cell,
            "courant": grid.courant,
            "dt_s": grid.dt,
            "time_s": grid.time,
            "steps": grid.steps,
            "speed_m_per_s": grid.speed,
            "energy_J": grid.energy(),
            "rounding_V_per_m": grid.rounding.radius(),
            "rounding_growth": grid.rounding.kappa,  # A11.39: kappa, wide near the limit
            "largest_V_per_m": grid.largest(),
            "gauss_residual_V_per_m": max(map(abs, grid.divergence())),
            "boundary": grid.boundary,
            "polarization": grid.polarization,
            "what_ifs": self.what_ifs(),
        }
        account = self.accounts.get(name)
        if account is not None:  # A11.44: Poynting's theorem, kept on the grid
            row["energy_account"] = account.reading()
        for source in self.sources:
            if source.grid == name and source.kind == "oscillating" and source.omega > 0.0:
                wavelength = 2.0 * math.pi * grid.speed / source.omega
                cells = wavelength / grid.cell
                row["cells_per_wavelength"] = cells
                if cells > 2.0:
                    error = dispersion.phase_error(
                        cells, grid.courant, (1.0,) + (0.0,) * (grid.axes - 1)
                    )
                    row["phase_error"] = (error.value, error.radius)
                break
        return row

    def layer_width(self, name):
        """The width, in cells, of the pulse the layer's reflection is measured with: the
        shortest of the grid's own (a painted bump's width; an oscillating source's
        wavelength over 2 pi, its wave a Gaussian's one standard deviation; a pulse source's
        c width / sqrt 2), at least 2 cells; 4 cells when the grid has none (A11.41)."""
        grid = self.grids[name]
        found = [call[3] / grid.cell for call in self.recipes[name][1] if call[0] != "rest"]
        for source in self.sources:
            if source.grid != name:
                continue
            if source.kind == "oscillating" and source.omega > 0.0:
                found.append(grid.speed / source.omega / grid.cell)
            elif source.kind == "pulse" and source.width > 0.0:
                found.append(grid.speed * source.width / math.sqrt(2.0) / grid.cell)
        return max(min(found, default=4.0), 2.0)

    def layer_reading(self, name):
        """The share of a pulse's energy the grid's absorbing layer returns, measured with
        the grid's own layer, Courant number and polarization and a pulse of its own width
        (A11.41); None without an absorbing edge. In space the layer is measured on a plane,
        in each polarization, the larger kept: a run in space costs thousands of times more. On
        a plane or in space the reading is an estimate (a face's net inflow is counted). Takes
        seconds to minutes the first time, then is kept."""
        grid = self.grids[name]
        if "absorbing" not in grid.boundary:
            return None
        axes = min(grid.axes, 2)
        width = round(self.layer_width(name), 3)
        polarizations = ("in plane", "across") if grid.axes == 3 else (grid.polarization,)
        found = max(
            (_measured(axes, grid.courant, grid.layer, grid.loss, width, polarization,
                       grid.grading, grid.matched) for polarization in polarizations),
            key=lambda one: one["returned"][1],
        )  # fmt: skip
        return dict(
            found,
            target=layer_reflection.TARGET,
            holds=layer_reflection.within_target(found),  # A11.41: the reflection as measured
            estimate=grid.axes >= 2,  # on a plane the method counts each face's net inflow
        )

    def layers(self, name, arrows=16):
        """What the sandbox draws of a grid of two axes: for E and for c B (both in V/m), the
        component across the plane as a map of values at their own nodes, and the components
        in the plane as arrows on a lattice of at most `arrows` places along an axis, read by
        the grid's own weights (A11.47). None for a grid of one or three axes."""
        grid = self.grids[name]
        if grid.axes != 2:
            return None
        held = grid.held()
        nx, ny = grid.counts[0], grid.counts[1]
        found = {}
        for field, axes in zip(("E", "B"), held):
            values = grid.E if field == "E" else grid.cB
            layer = {"map": None, "arrows": None, "largest_in_plane": 0.0}
            if 2 in axes:
                x0, y0 = grid.place(field, 2, (0, 0, 0))
                rows = [[values[2][grid.flat((i, j, 0))] for i in range(nx)] for j in range(ny)]
                layer["map"] = {
                    "component": "z", "values": rows, "origin": (x0, y0), "cell_m": grid.cell,
                    "largest": max((abs(v) for row in rows for v in row), default=0.0),
                }  # fmt: skip
            if 0 in axes or 1 in axes:
                every = max(1, math.ceil(max(grid.cells) / arrows))
                vectors = []
                for j in range(0, grid.cells[1], every):
                    for i in range(0, grid.cells[0], every):
                        at = (
                            grid.origin[0] + (i + 0.5) * grid.cell,
                            grid.origin[1] + (j + 0.5) * grid.cell,
                            0.0,
                        )
                        vx = grid.at(field, 0, at) if 0 in axes else 0.0
                        vy = grid.at(field, 1, at) if 1 in axes else 0.0
                        vectors.append((at[0], at[1], vx, vy))
                layer["arrows"] = vectors
                layer["largest_in_plane"] = max(
                    (math.hypot(v[2], v[3]) for v in vectors), default=0.0
                )
            found[field] = layer
        shares = [math.fsum(x * x for component in (grid.E if f == "E" else grid.cB) for x in component)
                  for f in ("E", "B")]  # fmt: skip
        total = shares[0] + shares[1]
        return {
            "name": name,
            "time_s": grid.time,
            "steps": grid.steps,
            "speed_m_per_s": grid.speed,
            "courant": grid.courant,
            "cell_m": grid.cell,
            "polarization": grid.polarization,
            "boundary": grid.boundary,
            "origin": grid.origin,
            "extent": tuple((o, o + n * grid.cell) for o, n in zip(grid.origin, grid.cells)),
            "largest_V_per_m": grid.largest(),
            "energy_shares": (shares[0] / total, shares[1] / total) if total > 0.0 else (0.0, 0.0),
            "what_ifs": self.what_ifs(),
            "E": found["E"],
            "B": found["B"],
        }


@functools.lru_cache(maxsize=None)
def _measured(axes, courant, layer, loss, width, polarization, grading, matched):
    return layer_reflection.measure_reflection(
        axes, courant, layer, loss, width, polarization, grading, matched
    )


def _zero3():
    return (Quantity(0.0),) * 3


def _paint(grid, *call):
    if call[0] == "rest":
        grid.start_at_rest()
        return
    field, component, centre, width, amplitude, swirl = call

    def bump(place):
        r2 = sum((p - c) ** 2 for p, c in zip(place, centre))
        return amplitude * math.exp(-r2 / (2.0 * width * width))

    if swirl:
        grid.paint_swirl(field, component, bump)  # A11.50: a swirl keeps Gauss's law
    else:
        grid.paint(field, component, bump)


def _metres(x):
    """A length as a float in metres: a quantity of length, or a float taken as metres."""
    return require(x, METRE, "a length").value if isinstance(x, Quantity) else float(x)


def _place3(place):
    """A place as three floats in metres: a Vector or a tuple of lengths, a flat one's z = 0."""
    parts = place.components if hasattr(place, "components") else tuple(place)
    found = tuple(_metres(x) for x in parts)
    return found + (0.0,) * (3 - len(found))


def _velocity3(velocity):
    """A velocity as three floats in m/s."""
    parts = velocity.components if hasattr(velocity, "components") else tuple(velocity)
    found = tuple(require(v, METRE_PER_SECOND, "a velocity").value if isinstance(v, Quantity) else float(v)
                  for v in parts)  # fmt: skip
    return found + (0.0,) * (3 - len(found))


class MovingFieldsMixin:
    """The Scene's calls for Tier 11c's fields: grids, paint, sources, probes, driven
    charges and the what ifs. The Scene keeps the FieldSpace in self._em."""

    @property
    def moving_fields(self):
        """The scene's grids, sources, probes and driven charges (Tier 11c), made on first use."""
        if self._em is None:
            self._em = FieldSpace()
        return self._em

    def add_field_grid(self, name, cells, cell, courant=0.5, boundary="periodic",
                       polarization="in plane", origin=None, layer=12, loss=0.5,
                       matched_layer=True):  # fmt: skip
        """A Yee grid named `name`: `cells` along each axis (one to three), each `cell` metres
        wide, at Courant number S (A11.35, A11.36), its edges periodic, conducting or
        absorbing (A11.41), holding one polarization on a line or a plane (A11.42). An
        absorbing edge is `layer` cells deep with damping up to `loss` a half-step, its
        magnetic loss matched to its electric one unless `matched_layer` is False, the
        unmatched layer that reflects (A11.41; readings.layer_reflection measures it)."""
        self._hand_refuses("a field grid, its curls")  # A1.27
        require(cell, METRE, "a grid's cell")
        if isinstance(origin, Quantity):  # a line's origin, one coordinate (decision A10.4)
            origin = (origin,)
        corner = None if origin is None else tuple(_metres(x) for x in origin)
        grid = self.moving_fields.add_grid(
            name, cells=tuple(cells), cell=cell.value, courant=courant, boundary=boundary,
            polarization=polarization, origin=corner, layer=layer, loss=loss,
            matched=matched_layer,
        )  # fmt: skip
        logger.info("add_field_grid: %s %s", name, grid.cells)
        return grid.cells

    def paint_field(self, name, field, component, centre, width, amplitude, swirl=False):
        """A Gaussian bump of one component on grid `name`, E in V/m or c B in V/m; E along
        the grid's own axes only as a swirl, so that Gauss's law holds (A11.50)."""
        self.moving_fields.paint(
            name, field, component, tuple(_metres(x) for x in centre), _metres(width),
            require(amplitude, VOLT_PER_METRE, "a field's size").value, swirl,
        )  # fmt: skip
        logger.info("paint_field: %s %s%s", name, field, component)

    def release_field(self, name):
        """Start grid `name`'s painted E from rest (A11.38)."""
        self.moving_fields.release(name)

    def add_field_source(self, name, grid, kind, at, component, amplitude,
                         angular_frequency=None, phase=0.0, width=None, delay=None):  # fmt: skip
        """A current on grid `grid`: kind "oscillating", "pulse" or "switched", along
        `component`, of `amplitude` (A/m on a line, A on a plane, A m in space)."""
        self._hand_refuses("a field source, its curls")  # A1.27
        source = Source(
            name, grid, kind, tuple(_metres(x) for x in at), component, amplitude.value,
            angular_frequency=0.0 if angular_frequency is None else angular_frequency.value,
            phase=phase, width=0.0 if width is None else width.value,
            delay=0.0 if delay is None else delay.value,
        )  # fmt: skip
        self.moving_fields.add_source(source)
        logger.info("add_field_source: %s on %s", name, grid)

    def add_probe(self, name, grid, at):
        """A probe on grid `grid` at `at`, recording E and c B after each grid step."""
        self._hand_refuses("a probe, its c B")  # A1.27
        self.moving_fields.add_probe(Probe(name, grid, tuple(_metres(x) for x in at)))

    def step_half(self, grid, law):
        """One half-step of Faraday's law or of Ampere-Maxwell's on grid `grid` (A11.35)."""
        self.moving_fields.half_step(grid, law)

    def add_driven_charge(self, name, charge, path):
        """A point charge (C) whose motion is given by `path` (A11.53): its driver supplies
        whatever its field's push would change."""
        self._hand_refuses("a driven charge, its field")  # A1.27
        self.moving_fields.add_charge(name, require(charge, COULOMB, "a charge").value, path)

    def add_charged_wire(self, name, charge, spacing, rings, drift, around=1, radius=None, centre=None,
                         current=None):  # fmt: skip
        """A wire along x (A11.54): `rings` rings of `around` ions of `charge` (C) each, one ring every `spacing` (m) at
        `radius` (m) from the axis, and as many electrons per metre on the axis drifting at `drift` (m/s); centred on
        `centre`. Given `current` (A), the lattice stands for a wire of charge I / V per metre in each species."""
        from simulation.mechanics.charged_wire import Wire

        self._hand_refuses("a wire, its field")  # A1.27
        wire = Wire(name, require(charge, COULOMB, "an ion's charge").value, _metres(spacing), int(rings), int(around),
                    0.0 if radius is None else _metres(radius), require(drift, METRE_PER_SECOND, "a drift").value,
                    (0.0, 0.0, 0.0) if centre is None else _place3(centre),
                    None if current is None else require(current, AMPERE, "a current").value)  # fmt: skip
        self.moving_fields.add_wire(wire)
        logger.info("add_charged_wire: %s, %d charges", name, 2 * len(wire.ions))
        return name

    def add_test_charge(self, name, charge, mass, place, velocity):
        """A test charge (C) of `mass` (kg) at `place` moving at `velocity`, pushed by the driven charges' and the
        wires' fields by dp/dt = q (E + v x B), p = gamma m v, and pushing nothing back (A13.31)."""
        from simulation.mechanics.charged_wire import TestCharge

        self._hand_refuses("a test charge, its push")  # A1.27
        made = TestCharge(name, require(charge, COULOMB, "a charge").value, require(mass, KILOGRAM, "a mass").value,
                          _place3(place), _velocity3(velocity), self.moving_fields.speed)  # fmt: skip
        self.moving_fields.add_test_charge(made)
        return name

    def set_field_formulation(self, kind):
        """The electromagnetic field as "grid", "retarded" or "instantaneous" (A11.49)."""
        self.moving_fields.set_formulation(kind)

    def set_faraday(self, on):
        """A what if: Faraday's law switched off, or back on; the bend of A11.33 (A0.43)."""
        displacement = self.moving_fields.displacement
        self.bend("A11.33", _maxwell_rule(bool(on), displacement))

    def set_displacement_current(self, on):
        """A what if: Ampere's law without eps0 dE/dt, so nothing travels; the bend of A11.33
        (A0.43)."""
        self.bend("A11.33", _maxwell_rule(self.moving_fields.faraday, bool(on)))


# --- the bend of A11.33: Maxwell's equations, each of the two laws that make a wave kept or not

MAXWELL_RULES = ("maxwell", "no displacement current", "no faraday", "neither")


def _maxwell_rule(faraday, displacement):
    """The rule with Faraday's law and the displacement current each kept or not."""
    return {
        (True, True): "maxwell",
        (True, False): "no displacement current",
        (False, True): "no faraday",
        (False, False): "neither",
    }[(faraday, displacement)]


def _maxwell_checked(rule):
    if rule not in MAXWELL_RULES:  # A0.43: only these four universes are offered
        raise ValueError(f"Maxwell's equations are one of {MAXWELL_RULES}, not {rule!r}")
    return rule


def _maxwell_words(rule):
    return {
        "maxwell": "Faraday's law and Ampere-Maxwell's, the displacement current kept: a "
        "change of the field travels at c",
        "no displacement current": "Ampere's law without eps0 dE/dt: B is fixed by the currents "
        "at each instant, nothing travels, and every field acts at once",
        "no faraday": "Faraday's law switched off: the curl of E no longer moves B, so B keeps "
        "what it held and no wave forms",
        "neither": "neither law that makes a wave: the fields are the charges' and currents' "
        "at each instant",
    }[rule]


def _maxwell_withholds(scene, rule):
    """Energy, where a grid or a driven charge holds a field: Poynting's theorem needs both
    laws (A11.44), and without the displacement current charge itself need not be conserved."""
    if rule == "maxwell" or (not scene.moving_fields.grids and not scene.moving_fields.charges):
        return {}
    return {"energy": f"the field's energy is not kept: {_maxwell_words(rule)}"}


def _maxwell_changed(scene):
    scene.moving_fields.set_laws(scene.rule("A11.33"))  # A11.33, as the universe has it


universes.register_bend(
    "A11.33",
    "Maxwell's equations",
    tier="11c",
    ours=_maxwell_words("maxwell"),
    parameter="the laws that make a wave",
    kind="choice",
    choices=MAXWELL_RULES,
    ours_value="maxwell",
    allowed="maxwell, no displacement current, no faraday or neither",
    meaning="Without the displacement current Ampere's law fixes B by the currents at each "
    "instant, as before Maxwell, and nothing travels: the far charge feels a switch at once. "
    "Without Faraday's law the curl of E no longer moves B, and the two curls no longer pass a change "
    "back and forth, so no wave forms.",
    checked=_maxwell_checked,
    rule=_maxwell_words,
    when=universes.AT_ANY_MOMENT,
    withholds=_maxwell_withholds,
    changed=_maxwell_changed,
)
