"""Unified world state, composable term adapters, and operator-splitting runner.

This module implements Stage 1 of `docs/project/plans/general_solver_rework.md`: one `WorldState`
carrying mechanical coordinates, fields on grids, scalar ODE/DAE variables, and reservoir accounts
on one shared clock; a uniform `Term` protocol wrapping the general solvers (`ActionSystem`,
`FieldWorld`, `FieldEquations`, `EquationWorld`) alongside bidirectional `CouplingTerm`
interactions; and `WorldRunner` supporting Lie-Trotter (order 1) and symmetric Strang (order 2)
operator splitting.

Standard library, mathematics/, physics/ and simulation/.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import math
import struct
from typing import Callable, Protocol, Sequence, runtime_checkable

from physics.analytical import integrators
from physics.analytical.coordinates import State
from physics.theories import grid as theory_grid, tree as theory_tree

SPLITTINGS = ("lie_trotter", "strang")


def _as_float(value) -> float:
    """Convert a Quantity, Dual, or plain number to a Python float."""
    while not isinstance(value, (float, int)):
        value = value.value
    return float(value)


def _grid_summary(grid) -> dict | None:
    """Extract UI-agnostic metadata from a grid object."""
    if grid is None:
        return None
    summary = {}
    for attr in ("axes", "lo", "hi", "cells", "shape", "h", "boundary", "count", "weight"):
        if hasattr(grid, attr):
            val = getattr(grid, attr)
            summary[attr] = list(val) if isinstance(val, (list, tuple)) else val
    return summary or {"repr": repr(grid)}


@dataclass
class FieldSlot:
    """One field stored inside `WorldState`: grid metadata, component arrays, and optional rates."""

    grid: object
    components: dict[str, list[float]] = field(default_factory=dict)
    rates: dict[str, list[float]] = field(default_factory=dict)

    def copy(self) -> FieldSlot:
        return FieldSlot(
            grid=self.grid,
            components={k: list(v) for k, v in self.components.items()},
            rates={k: list(v) for k, v in self.rates.items()},
        )

    def to_snapshot(self) -> dict:
        return {
            "grid": _grid_summary(self.grid),
            "components": {k: list(v) for k, v in self.components.items()},
            "rates": {k: list(v) for k, v in self.rates.items()},
        }


@dataclass
class WorldState:
    """Shared dynamical state of a composite world on one clock.

    coords: generalized coordinate vectors keyed by subsystem or body name.
    velocities: time derivatives corresponding to `coords`.
    masses: optional scalar masses keyed by subsystem or body name.
    dimensions: optional SI unit labels keyed by coordinate or scalar name.
    fields: grid fields keyed by field name.
    scalars: differential and algebraic ODE/DAE variables.
    reservoirs: dissipated energy, work, or entropy accounts.
    """

    t: float = 0.0
    coords: dict[str, list[float]] = field(default_factory=dict)
    velocities: dict[str, list[float]] = field(default_factory=dict)
    masses: dict[str, float] = field(default_factory=dict)
    dimensions: dict[str, str] = field(default_factory=dict)
    fields: dict[str, FieldSlot] = field(default_factory=dict)
    scalars: dict[str, float] = field(default_factory=dict)
    reservoirs: dict[str, float] = field(default_factory=dict)

    def copy(self) -> WorldState:
        return WorldState(
            t=float(self.t),
            coords={k: list(v) for k, v in self.coords.items()},
            velocities={k: list(v) for k, v in self.velocities.items()},
            masses=dict(self.masses),
            dimensions=dict(self.dimensions),
            fields={k: slot.copy() for k, slot in self.fields.items()},
            scalars=dict(self.scalars),
            reservoirs=dict(self.reservoirs),
        )

    def snapshot(self, energies: dict[str, float] | None = None) -> dict:
        """Return a UI-agnostic plain-data payload describing the full world state."""
        payload = {
            "t": float(self.t),
            "coords": {k: list(v) for k, v in self.coords.items()},
            "velocities": {k: list(v) for k, v in self.velocities.items()},
            "masses": dict(self.masses),
            "dimensions": dict(self.dimensions),
            "fields": {k: slot.to_snapshot() for k, slot in self.fields.items()},
            "scalars": dict(self.scalars),
            "reservoirs": dict(self.reservoirs),
            "energies": dict(energies) if energies is not None else {},
        }
        return payload

    def to_binary(self) -> bytes:
        """Encode state into a compact little-endian `PES1` binary frame for WASM/WebGPU streaming.

        Layout: 4-byte magic `b'PES1'`, uint32 JSON manifest length, UTF-8 manifest naming array
        keys and shapes, followed by tightly packed little-endian IEEE 754 float64 values.
        """
        floats: list[float] = [float(self.t)]
        manifest: dict = {
            "coords": {},
            "velocities": {},
            "masses": sorted(self.masses),
            "dimensions": dict(self.dimensions),
            "fields": {},
            "scalars": sorted(self.scalars),
            "reservoirs": sorted(self.reservoirs),
        }
        for k in sorted(self.coords):
            vals = self.coords[k]
            manifest["coords"][k] = len(vals)
            floats.extend(float(x) for x in vals)
        for k in sorted(self.velocities):
            vals = self.velocities[k]
            manifest["velocities"][k] = len(vals)
            floats.extend(float(x) for x in vals)
        for k in manifest["masses"]:
            floats.append(float(self.masses[k]))
        for fname in sorted(self.fields):
            slot = self.fields[fname]
            fmeta = {"grid": _grid_summary(slot.grid), "components": {}, "rates": {}}
            for cname in sorted(slot.components):
                vals = slot.components[cname]
                fmeta["components"][cname] = len(vals)
                floats.extend(float(x) for x in vals)
            for rname in sorted(slot.rates):
                vals = slot.rates[rname]
                fmeta["rates"][rname] = len(vals)
                floats.extend(float(x) for x in vals)
            manifest["fields"][fname] = fmeta
        for k in manifest["scalars"]:
            floats.append(float(self.scalars[k]))
        for k in manifest["reservoirs"]:
            floats.append(float(self.reservoirs[k]))

        header_bytes = json.dumps(manifest, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        return b"PES1" + struct.pack("<I", len(header_bytes)) + header_bytes + struct.pack(f"<{len(floats)}d", *floats)

    @classmethod
    def from_binary(cls, data: bytes) -> WorldState:
        """Decode a `PES1` binary frame written by `to_binary()` back into a `WorldState`."""
        if len(data) < 8 or data[:4] != b"PES1":
            raise ValueError("invalid PES1 binary frame header")
        header_len = struct.unpack("<I", data[4:8])[0]
        manifest = json.loads(data[8 : 8 + header_len].decode("utf-8"))
        payload = data[8 + header_len :]
        if len(payload) % 8 != 0:
            raise ValueError("corrupted float64 payload length in PES1 frame")
        floats = struct.unpack(f"<{len(payload) // 8}d", payload)
        pos = 0
        t = floats[pos]
        pos += 1
        coords = {}
        for k, n in manifest["coords"].items():
            coords[k] = list(floats[pos : pos + n])
            pos += n
        velocities = {}
        for k, n in manifest["velocities"].items():
            velocities[k] = list(floats[pos : pos + n])
            pos += n
        masses = {}
        for k in manifest["masses"]:
            masses[k] = floats[pos]
            pos += 1
        fields = {}
        for fname, fmeta in manifest["fields"].items():
            comps = {}
            for cname, n in fmeta["components"].items():
                comps[cname] = list(floats[pos : pos + n])
                pos += n
            rates = {}
            for rname, n in fmeta["rates"].items():
                rates[rname] = list(floats[pos : pos + n])
                pos += n
            fields[fname] = FieldSlot(grid=fmeta["grid"], components=comps, rates=rates)
        scalars = {}
        for k in manifest["scalars"]:
            scalars[k] = floats[pos]
            pos += 1
        reservoirs = {}
        for k in manifest["reservoirs"]:
            reservoirs[k] = floats[pos]
            pos += 1
        return cls(
            t=t,
            coords=coords,
            velocities=velocities,
            masses=masses,
            dimensions=dict(manifest.get("dimensions", {})),
            fields=fields,
            scalars=scalars,
            reservoirs=reservoirs,
        )


@runtime_checkable
class Term(Protocol):
    """Uniform dynamical term stepped on a shared `WorldState`."""

    name: str
    kind: str

    def step(self, state: WorldState, dt: float) -> None: ...

    def energy(self, state: WorldState) -> float | None: ...


def _default_action_method(system) -> str:
    """Choose Stormer-Verlet when H is separable with constant M, else implicit midpoint (A10.9)."""
    explicit = getattr(system, "method", None)
    if explicit:
        return explicit
    try:
        probe = [0.3 - 0.9 * k for k in range(len(system.coordinates))]
        integrators.separable_mass(system, probe, 0.3)
        return "stormer-verlet"
    except (integrators.NotSeparableError, ValueError):
        return "implicit-midpoint"


class ActionTerm:
    """Adapter wrapping an `ActionSystem`, `LagrangianSystem`, or custom `(q, q_dot)` stepper."""

    def __init__(
        self,
        name: str,
        system=None,
        *,
        coord_key: str | None = None,
        method: str | None = None,
        stepper: Callable[[list[float], list[float], float, float], tuple[list[float], list[float]]]
        | None = None,
        energy_fn: Callable[[list[float], list[float], float], float | None] | None = None,
        initial_q: Sequence[float] | None = None,
        initial_v: Sequence[float] | None = None,
        mass: float | None = None,
        kind: str = "action",
    ):
        if system is None and stepper is None:
            raise ValueError("ActionTerm needs a system or a stepper callable")
        self.name = name
        self.kind = kind
        self.system = system
        self.coord_key = coord_key or name
        self._stepper = stepper
        self._energy_fn = energy_fn
        self._mass_matrix = None
        self._mass_value = float(mass) if mass is not None else None
        self._dimension_label: str | None = None

        if system is not None:
            self.method = method or _default_action_method(system)
            if self.method not in integrators.STEPS:
                raise ValueError(f"unknown mechanical integrator {self.method!r}")
            start = getattr(system, "start", None)
            if initial_q is None and start is not None:
                initial_q = [_as_float(x) for x in start[0]]
            if initial_v is None and start is not None:
                initial_v = [_as_float(x) for x in start[1]]
            if self._mass_value is None and len(getattr(system, "masses", ())) == 1:
                self._mass_value = _as_float(getattr(system.p(False), system.masses[0]))
            dims = getattr(getattr(system, "coordinates", None), "dimensions", ())
            if dims:
                self._dimension_label = ", ".join(str(d) for d in dims)
            if self.method == "stormer-verlet":
                probe = list(initial_q) if initial_q is not None else [0.0] * len(system.coordinates)
                self._mass_matrix = integrators.separable_mass(system, probe, 0.0)
        else:
            self.method = method or "custom"

        self._initial_q = [float(x) for x in initial_q] if initial_q is not None else None
        self._initial_v = [float(x) for x in initial_v] if initial_v is not None else None

    def initialize(self, state: WorldState) -> None:
        """Populate `state` with starting coordinates and velocities where absent."""
        if self.coord_key not in state.coords and self._initial_q is not None:
            state.coords[self.coord_key] = list(self._initial_q)
        if self.coord_key not in state.velocities and self._initial_v is not None:
            state.velocities[self.coord_key] = list(self._initial_v)
        if self._mass_value is not None and self.coord_key not in state.masses:
            state.masses[self.coord_key] = self._mass_value
        if self._dimension_label is not None and self.coord_key not in state.dimensions:
            state.dimensions[self.coord_key] = self._dimension_label

    def step(self, state: WorldState, dt: float) -> None:
        if dt == 0.0:
            return
        self.initialize(state)
        q = [float(x) for x in state.coords[self.coord_key]]
        v = [float(x) for x in state.velocities[self.coord_key]]
        t = float(state.t)

        if self._stepper is not None:
            q_next, v_next = self._stepper(q, v, t, dt)
            state.coords[self.coord_key] = [float(x) for x in q_next]
            state.velocities[self.coord_key] = [float(x) for x in v_next]
            return

        system = self.system
        if getattr(system, "unilateral", False):
            phase = system.to_phase(State(q, v, t))
            end_phase = system.unilateral_substep(integrators.STEPS[self.method], phase, dt)[-1]
            next_state = system.to_state(end_phase)
        elif getattr(system, "coulomb", False):
            phase = system.to_phase(State(q, v, t))
            end_phase = system.coulomb_substep(integrators.STEPS[self.method], phase, dt)[-1]
            next_state = system.to_state(end_phase)
        elif self.method == "stormer-verlet":
            phase = system.to_phase(State(q, v, t))
            end_phase = integrators.stormer_verlet(system, phase, dt, mass=self._mass_matrix)
            next_state = system.to_state(end_phase)
        elif self.method == "implicit-midpoint":
            phase = system.to_phase(State(q, v, t))
            end_phase = integrators.implicit_midpoint(system, phase, dt)
            next_state = system.to_state(end_phase)
        else:
            next_state = integrators.STEPS[self.method](system, State(q, v, t), dt)

        state.coords[self.coord_key] = [_as_float(x) for x in next_state.q]
        state.velocities[self.coord_key] = [_as_float(x) for x in next_state.q_dot]

    def energy(self, state: WorldState) -> float | None:
        self.initialize(state)
        if self.coord_key not in state.coords or self.coord_key not in state.velocities:
            return None
        q = [float(x) for x in state.coords[self.coord_key]]
        v = [float(x) for x in state.velocities[self.coord_key]]
        t = float(state.t)
        if self._energy_fn is not None:
            val = self._energy_fn(q, v, t)
            return None if val is None else float(val)
        if self.system is None:
            return None
        if getattr(self.system, "rows_hamiltonian", None) is not None:
            phase = self.system.to_phase(State(q, v, t))
            return _as_float(self.system.hamiltonian(phase.q, phase.p, t))
        return _as_float(self.system.energy_function(q, v, t))


class FieldTerm:
    """Adapter wrapping a `FieldWorld` (Lagrangian field density and optional coupled bodies)."""

    def __init__(
        self,
        name: str,
        world,
        *,
        field_key: str | None = None,
        body_keys: dict[str, str] | None = None,
        kind: str = "field",
    ):
        self.name = name
        self.kind = kind
        self.world = world
        self.field_key = field_key or name
        self.body_keys = dict(body_keys or {})

    def _body_key(self, body_name: str) -> str:
        return self.body_keys.get(body_name, body_name)

    def initialize(self, state: WorldState) -> None:
        """Populate `state.fields` and body slots from the wrapped `FieldWorld` where absent."""
        w = self.world
        n = w.N
        if self.field_key not in state.fields:
            comps = {c: list(w.f[a * n : (a + 1) * n]) for a, c in enumerate(w.components)}
            rates = (
                {c: list(w.v[a * n : (a + 1) * n]) for a, c in enumerate(w.components)}
                if w.theory.order == "second"
                else {}
            )
            state.fields[self.field_key] = FieldSlot(grid=w.grid, components=comps, rates=rates)
        for bi, body in enumerate(w.bodies):
            bkey = self._body_key(body.name)
            lo, hi = bi * w.axes, (bi + 1) * w.axes
            if bkey not in state.coords:
                state.coords[bkey] = list(w.X[lo:hi])
            if bkey not in state.velocities:
                state.velocities[bkey] = list(w.V[lo:hi])
            if bkey not in state.masses:
                state.masses[bkey] = float(body.mass)

    def _sync_in(self, state: WorldState) -> None:
        w = self.world
        n = w.N
        slot = state.fields[self.field_key]
        for a, comp in enumerate(w.components):
            vals = slot.components[comp]
            for i in range(n):
                w.f[a * n + i] = float(vals[i])
            if comp in slot.rates:
                rvals = slot.rates[comp]
                for i in range(n):
                    w.v[a * n + i] = float(rvals[i])
        for bi, body in enumerate(w.bodies):
            bkey = self._body_key(body.name)
            q = state.coords[bkey]
            v = state.velocities[bkey]
            for k in range(w.axes):
                w.X[bi * w.axes + k] = float(q[k])
                w.V[bi * w.axes + k] = float(v[k])
        w.t = float(state.t)
        if hasattr(w, "_acc"):
            delattr(w, "_acc")

    def _sync_out(self, state: WorldState) -> None:
        w = self.world
        n = w.N
        slot = state.fields[self.field_key]
        for a, comp in enumerate(w.components):
            slot.components[comp] = list(w.f[a * n : (a + 1) * n])
            if w.theory.order == "second":
                slot.rates[comp] = list(w.v[a * n : (a + 1) * n])
        for bi, body in enumerate(w.bodies):
            bkey = self._body_key(body.name)
            lo, hi = bi * w.axes, (bi + 1) * w.axes
            state.coords[bkey] = list(w.X[lo:hi])
            state.velocities[bkey] = list(w.V[lo:hi])

    def step(self, state: WorldState, dt: float) -> None:
        if dt == 0.0:
            return
        self.initialize(state)
        self._sync_in(state)
        self.world.step(dt)
        self._sync_out(state)

    def energy(self, state: WorldState) -> float | None:
        self.initialize(state)
        self._sync_in(state)
        return float(self.world.energy())


class FieldEquationTerm:
    """Adapter wrapping `FieldEquations` (method-of-lines PDEs on a grid)."""

    def __init__(
        self,
        name: str,
        world,
        *,
        field_key: str | None = None,
        energy_fn: Callable[[WorldState], float | None] | None = None,
        kind: str = "field_equation",
    ):
        self.name = name
        self.kind = kind
        self.world = world
        self.field_key = field_key or name
        self._energy_fn = energy_fn

    def initialize(self, state: WorldState) -> None:
        """Populate `state.fields[field_key]` from `FieldEquations` where absent."""
        if self.field_key in state.fields:
            return
        w = self.world
        n = w.N
        comps, rates = {}, {}
        for block_idx, (bkind, comp) in enumerate(w.blocks):
            vals = list(w.y[block_idx * n : (block_idx + 1) * n])
            if bkind == "value":
                comps[comp] = vals
            else:
                rates[comp] = vals
        state.fields[self.field_key] = FieldSlot(grid=w.grid, components=comps, rates=rates)

    def _sync_in(self, state: WorldState) -> None:
        w = self.world
        n = w.N
        slot = state.fields[self.field_key]
        for block_idx, (bkind, comp) in enumerate(w.blocks):
            src = slot.components[comp] if bkind == "value" else slot.rates[comp]
            base = block_idx * n
            for i in range(n):
                w.y[base + i] = float(src[i])
        w.t = float(state.t)

    def _sync_out(self, state: WorldState) -> None:
        w = self.world
        n = w.N
        slot = state.fields[self.field_key]
        for block_idx, (bkind, comp) in enumerate(w.blocks):
            vals = list(w.y[block_idx * n : (block_idx + 1) * n])
            if bkind == "value":
                slot.components[comp] = vals
            else:
                slot.rates[comp] = vals

    def step(self, state: WorldState, dt: float) -> None:
        if dt == 0.0:
            return
        self.initialize(state)
        self._sync_in(state)
        self.world.step(dt)
        self._sync_out(state)

    def energy(self, state: WorldState) -> float | None:
        if self._energy_fn is None:
            return None
        self.initialize(state)
        val = self._energy_fn(state)
        return None if val is None else float(val)


class EquationTerm:
    """Adapter wrapping `EquationWorld` (differential and algebraic scalar ODE/DAE systems)."""

    def __init__(
        self,
        name: str,
        world,
        *,
        scalar_map: dict[str, str] | None = None,
        energy_fn: Callable[[WorldState], float | None] | None = None,
        kind: str = "equation",
    ):
        self.name = name
        self.kind = kind
        self.world = world
        self.scalar_map = dict(scalar_map or {})
        self._energy_fn = energy_fn

    def _key(self, var_name: str) -> str:
        return self.scalar_map.get(var_name, var_name)

    def initialize(self, state: WorldState) -> None:
        """Populate `state.scalars` from `EquationWorld` differential and algebraic variables."""
        w = self.world
        for var_name, val in zip(w.diff, w.y):
            key = self._key(var_name)
            if key not in state.scalars:
                state.scalars[key] = float(val)
            if key not in state.dimensions and var_name in w.vars:
                state.dimensions[key] = str(w.vars[var_name].dimension)
        for var_name, val in zip(w.alg, w.z):
            key = self._key(var_name)
            if key not in state.scalars:
                state.scalars[key] = float(val)
            if key not in state.dimensions and var_name in w.vars:
                state.dimensions[key] = str(w.vars[var_name].dimension)

    def _sync_in(self, state: WorldState) -> None:
        w = self.world
        w.y = [float(state.scalars[self._key(var_name)]) for var_name in w.diff]
        w.z = [float(state.scalars[self._key(var_name)]) for var_name in w.alg]
        w.s = float(state.t)
        w._shadow = list(w.y)
        w._zcache = list(w.z)

    def _sync_out(self, state: WorldState) -> None:
        w = self.world
        for var_name, val in zip(w.diff, w.y):
            state.scalars[self._key(var_name)] = float(val)
        for var_name, val in zip(w.alg, w.z):
            state.scalars[self._key(var_name)] = float(val)

    def step(self, state: WorldState, dt: float) -> None:
        if dt == 0.0:
            return
        self.initialize(state)
        self._sync_in(state)
        if self.world.independent == "time":
            self.world.advance_to(state.t + dt)
        else:
            self.world.solve_algebraic()
        self._sync_out(state)

    def energy(self, state: WorldState) -> float | None:
        if self._energy_fn is None:
            return None
        self.initialize(state)
        val = self._energy_fn(state)
        return None if val is None else float(val)


class EnsembleTerm:
    """Adapter wrapping a Euclidean path-integral or lattice-gauge sampler (`FieldEnsemble`, `GaugeEnsemble`).

    Ensembles sample equilibrium configurations weighted by exp(-S_E) once on the first non-zero
    step, exporting expectation values and Sokal autocorrelation standard errors to `state.scalars`.
    """

    def __init__(self, name: str, world, *, scalar_prefix: str | None = None, kind: str = "ensemble"):
        self.name = name
        self.kind = kind
        self.world = world
        self.prefix = scalar_prefix or name

    def _export(self, state: WorldState) -> None:
        w = self.world
        if not getattr(w, "done", False):
            return
        if hasattr(w, "plaquettes"):
            plaq = w.estimate(w.plaquettes)
            act = w.estimate(w.actions)
            state.scalars[f"{self.prefix}.plaquette"] = float(plaq.mean)
            state.scalars[f"{self.prefix}.plaquette_err"] = float(plaq.error)
            state.scalars[f"{self.prefix}.plaquette_tau_int"] = float(plaq.time)
            state.scalars[f"{self.prefix}.action"] = float(act.mean)
            state.scalars[f"{self.prefix}.action_err"] = float(act.error)
            state.scalars[f"{self.prefix}.acceptance"] = float(getattr(w, "acceptance", 0.0))
        else:
            for comp in getattr(w, "components", ()):
                mean_q = w.reading(comp, "mean")
                sq_q = w.reading(comp, "square")
                if mean_q is not None:
                    state.scalars[f"{self.prefix}.{comp}.mean"] = _as_float(mean_q)
                    state.scalars[f"{self.prefix}.{comp}.mean_err"] = float(mean_q.radius)
                if sq_q is not None:
                    state.scalars[f"{self.prefix}.{comp}.square"] = _as_float(sq_q)
                    state.scalars[f"{self.prefix}.{comp}.square_err"] = float(sq_q.radius)
            act_q = w.reading(getattr(w, "components", ("",))[0], "action") if getattr(w, "components", ()) else None
            if act_q is not None:
                state.scalars[f"{self.prefix}.action"] = _as_float(act_q)
                state.scalars[f"{self.prefix}.action_err"] = float(act_q.radius)

    def initialize(self, state: WorldState) -> None:
        if getattr(self.world, "done", False):
            self._export(state)

    def step(self, state: WorldState, dt: float) -> None:
        if dt == 0.0:
            return
        if not getattr(self.world, "done", False):
            self.world.run()
        self._export(state)

    def energy(self, state: WorldState) -> float | None:
        return None


class FluidProjectionTerm:
    """Adapter wrapping a 2D incompressible Navier-Stokes `FluidProjection2D` solver on `WorldState`."""

    def __init__(self, name: str, fluid, *, field_key: str | None = None, kind: str = "fluid"):
        self.name = name
        self.kind = kind
        self.fluid = fluid
        self.field_key = field_key or name

    def _sync_out(self, state: WorldState) -> None:
        fl = self.fluid
        meta = {
            "axes": 2,
            "lo": [0.0, 0.0],
            "hi": [float(fl.Lx), float(fl.Ly)],
            "cells": [int(fl.nx), int(fl.ny)],
            "h": [float(fl.dx), float(fl.dy)],
            "boundary": str(fl.boundary),
        }
        state.fields[self.field_key] = FieldSlot(
            grid=meta,
            components={"u": list(fl.u), "v": list(fl.v), "p": list(fl.p)},
        )
        state.scalars[f"{self.name}.kinetic_energy"] = float(fl.kinetic_energy())
        state.scalars[f"{self.name}.enstrophy"] = float(fl.enstrophy())
        state.scalars[f"{self.name}.max_divergence"] = float(fl.max_divergence())

    def initialize(self, state: WorldState) -> None:
        self._sync_out(state)

    def step(self, state: WorldState, dt: float) -> None:
        if dt == 0.0:
            return
        self.fluid.step(float(dt))
        self._sync_out(state)

    def energy(self, state: WorldState) -> float | None:
        return float(self.fluid.kinetic_energy())


class SpacetimeTerm:
    """Adapter wrapping a 3+1 BSSN `Spacetime` (`simulation/numrel/spacetime.py`) on `WorldState`."""

    def __init__(self, name: str, spacetime, *, puncture_prefix: str = "puncture", kind: str = "spacetime"):
        self.name = name
        self.kind = kind
        self.spacetime = spacetime
        self.puncture_prefix = puncture_prefix

    def _sync_out(self, state: WorldState) -> None:
        st = self.spacetime
        for i, hole in enumerate(getattr(st, "holes", ())):
            pos = hole.track[-1][1] if hole.track else hole.position
            key = f"{self.puncture_prefix}_{i}"
            state.coords[key] = [float(c) for c in pos]
            state.masses[key] = float(hole.mass)
        for i, _body in enumerate(getattr(st, "bodies", ())):
            pos, mom = st.body_state(i)
            key = f"{self.name}.body_{i}"
            state.coords[key] = [float(c) for c in pos]
            state.velocities[key] = [float(c) for c in mom]
        state.scalars[f"{self.name}.t_geom"] = float(st.t)
        if hasattr(st, "constraint_norm"):
            try:
                state.scalars[f"{self.name}.hamiltonian_l2"] = float(st.constraint_norm())
            except Exception:  # noqa: BLE001
                pass

    def initialize(self, state: WorldState) -> None:
        if not getattr(self.spacetime, "built", False):
            self.spacetime.build()
        self._sync_out(state)

    def step(self, state: WorldState, dt: float) -> None:
        if dt == 0.0:
            return
        if not getattr(self.spacetime, "built", False):
            self.spacetime.build()
        st = self.spacetime
        target = st.t + float(dt)
        while st.t < target - 1e-12:
            st.step(1)
        self._sync_out(state)

    def energy(self, state: WorldState) -> float | None:
        return None


class CouplingTerm:
    """General bidirectional interaction acting across arbitrary `WorldState` slots."""

    def __init__(
        self,
        name: str,
        step_fn: Callable[[WorldState, float], None],
        *,
        energy_fn: Callable[[WorldState], float | None] | None = None,
        kind: str = "coupling",
    ):
        self.name = name
        self.kind = kind
        self._step_fn = step_fn
        self._energy_fn = energy_fn

    def step(self, state: WorldState, dt: float) -> None:
        if dt == 0.0:
            return
        self._step_fn(state, dt)

    def energy(self, state: WorldState) -> float | None:
        if self._energy_fn is None:
            return None
        val = self._energy_fn(state)
        return None if val is None else float(val)


class WorldRunner:
    """Step a `WorldState` forward across multiple `Term` objects via operator splitting.

    splitting:
    - "lie_trotter": first-order composition `T_1(dt) ... T_k(dt)`.
    - "strang": second-order symmetric composition
      `T_1(dt/2) ... T_{k-1}(dt/2) T_k(dt) T_{k-1}(dt/2) ... T_1(dt/2)`.
    """

    def __init__(self, state: WorldState, terms: Sequence[Term], *, splitting: str = "strang"):
        if splitting not in SPLITTINGS:
            raise ValueError(f"splitting must be one of {SPLITTINGS}, got {splitting!r}")
        self.state = state
        self.terms = list(terms)
        self.splitting = splitting
        self.steps = 0
        self.trace: list[dict] = []
        for term in self.terms:
            init = getattr(term, "initialize", None)
            if callable(init):
                init(self.state)

    def energies(self) -> dict[str, float]:
        """Return per-term energy readings (J) for every term that defines an energy."""
        found: dict[str, float] = {}
        for term in self.terms:
            val = term.energy(self.state)
            if val is not None:
                found[term.name] = float(val)
        return found

    def total_energy(self, *, reservoir_keys: Sequence[str] = ()) -> float:
        """Sum all term energies plus any named energy reservoirs in `state.reservoirs`."""
        total = sum(self.energies().values())
        for key in reservoir_keys:
            total += float(self.state.reservoirs.get(key, 0.0))
        return total

    def snapshot(self) -> dict:
        """Return a UI-agnostic snapshot of the current state with per-term energies."""
        per_term = self.energies()
        if per_term:
            per_term["total"] = sum(per_term.values())
        return self.state.snapshot(energies=per_term)

    def step(self, dt: float) -> WorldState:
        """Advance `self.state` by one step `dt` using the configured splitting scheme."""
        t0 = float(self.state.t)
        terms = self.terms
        if not terms:
            self.state.t = t0 + dt
        elif self.splitting == "lie_trotter" or len(terms) == 1:
            for term in terms:
                self.state.t = t0
                term.step(self.state, dt)
            self.state.t = t0 + dt
        else:
            half = 0.5 * dt
            for term in terms[:-1]:
                self.state.t = t0
                term.step(self.state, half)
            self.state.t = t0
            terms[-1].step(self.state, dt)
            for term in reversed(terms[:-1]):
                self.state.t = t0 + half
                term.step(self.state, half)
            self.state.t = t0 + dt
        self.steps += 1
        return self.state

    def run(self, steps: int, dt: float, *, record_every: int = 1) -> list[dict]:
        """Advance `steps` steps of size `dt` and capture snapshots into `self.trace`."""
        if not self.trace and record_every:
            self.trace.append(self.snapshot())
        for k in range(1, steps + 1):
            self.step(dt)
            if record_every and (k % record_every == 0 or k == steps):
                self.trace.append(self.snapshot())
        return self.trace

    def regime_readings(self, *, extra: dict | None = None) -> list[dict]:
        """Extract theory-tree dimensionless-parameter readings from `self.trace` (or current state)."""
        samples = self.trace if self.trace else [self.snapshot()]
        start_coords = samples[0]["coords"]
        rows = []
        for snap in samples:
            speeds = [
                math.sqrt(sum(c * c for c in vec))
                for vec in snap["velocities"].values()
                if vec
            ]
            extents = []
            for name, pos in snap["coords"].items():
                origin = start_coords.get(name)
                if origin and len(origin) == len(pos):
                    extents.append(math.sqrt(sum((a - b) ** 2 for a, b in zip(pos, origin))))
            masses = [abs(m) for m in snap["masses"].values() if m]
            reading = {
                "time": float(snap["t"]),
                "speed": max(speeds, default=0.0),
                "mass": min(masses) if masses else None,
                "extent": max(extents) if extents and max(extents) > 0.0 else None,
            }
            if extra:
                reading.update(extra)
            rows.append(reading)
        return rows

    def regime_check(
        self,
        theory: str = theory_tree.NEWTONIAN,
        *,
        precision: float | None = None,
        enforce_radius: bool = False,
        extra: dict | None = None,
    ) -> dict:
        """Evaluate `physics.theories.tree` limits from `theory` up to the Core Theory over the run."""
        readings = self.regime_readings(extra=extra)
        steps = theory_tree.walk(theory, readings) if enforce_radius else theory_tree.judge(theory, readings)
        margin = None
        binding = None
        if precision is not None and theory != theory_tree.THERMODYNAMICS:
            place = theory_grid.Place(theory)
            dom = theory_grid.domain(place)
            worst_margin = math.inf
            worst_bound = None
            for r in readings:
                m, b = dom.margin(r, precision)
                if m < worst_margin:
                    worst_margin, worst_bound = m, b
            margin = None if math.isinf(worst_margin) else float(worst_margin)
            binding = None if worst_bound is None else worst_bound.term.parameter.symbol
        return {
            "theory": theory,
            "path_to_core": theory_tree.path(theory),
            "precision": precision,
            "margin": margin,
            "binding_parameter": binding,
            "holds": all(not s.breaks for s in steps) and (margin is None or margin > 1.0),
            "edges": [
                {
                    "child": s.child,
                    "parent": s.parent,
                    "parameter": s.term.parameter.symbol,
                    "largest": s.largest,
                    "radius": s.term.parameter.radius,
                    "correction": s.correction,
                    "exact_coefficient": s.term.exact,
                    "breaks": s.breaks,
                    "assumption": s.term.assumption,
                    "source": s.term.source,
                    "summary": s.line(),
                }
                for s in steps
            ],
        }
