"""Generalized-coordinate, action, field, and equation systems mixin for Scene (Tier 10)."""

import logging

from mathematics.core.quantity import METRE, Quantity
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.geometry.vector import Vector
from physics.gravitation.units import PLANETS
from simulation.mechanics import lagrangian_systems as generalized

logger = logging.getLogger("simulation.scene")


class LagrangianMixin:
    """Lagrangian, action, field, and equation world methods of Scene (Tier 10)."""

    def add_lagrangian_system(self, name, kind, start, parameters=None):
        """A10.17: a system from the catalogue (physics.analytical.catalog.KINDS) named
        `name`, its `parameters` in place of the defaults, started at `start` = (q, q_dot),
        one quantity per coordinate each. Stepped on the scene's clock by its integrator."""
        self._norm_refuses("a system in generalized coordinates")  # A1.26
        parameters = dict(parameters or {})
        if self._universe.is_bent("A5.2"):  # A5.2: a catalogue's G M is a constant of ours
            raise ValueError(
                f"a catalogue system holds its G M fixed, and this universe bends A5.2: "
                f"{self._universe.rule('A5.2')}; unbend it first (A5.2)"
            )
        if kind in generalized.ON_TURNING_GROUND:
            turning = self.planet_turning
            if turning is None:  # A5.30: these systems stand on a turning planet's ground
                raise ValueError(
                    f"a {kind} stands on a turning planet: set_planet(planet, turning=True, "
                    "latitude=...) first (A5.30)"
                )
            gm, radius = PLANETS[self.planet]
            for key, value in (("spin", turning[0]), ("latitude", turning[1]), ("gm", gm),
                               ("radius", radius)):  # fmt: skip
                parameters.setdefault(key, value)  # A5.30: the scene's planet and its turning
        record = self._lagrangian.add(name, kind, parameters, *start, self._central_universe())
        logger.info("add_lagrangian_system: %s, %s, by %s", name, kind, record.method)
        return record

    def _central_universe(self):
        """A1.3, A5.3: the metric and the power of distance a central pull reads, as this
        scene's universe bends them."""
        return {"metric": self.rule("A1.3"), "exponent": float(self.rule("A5.3"))}

    def add_typed_system(self, name, coordinates, parameters, kinetic, potential, start):
        """A10.17, A10.1: a system typed as text. `coordinates`: (name, dimension) pairs;
        `parameters`: {name: quantity}; `kinetic`: T of the coordinates, their rates (name_dot),
        the parameters and t; `potential`: U of the coordinates, the parameters and t alone
        (A10.15). Read by a parser of arithmetic and sin, cos, sqrt, exp and log, with no eval."""
        record = self._lagrangian.add_typed(name, coordinates, parameters, kinetic, potential,
                                            *start)  # fmt: skip
        logger.info("add_typed_system: %s, by %s", name, record.method)
        return record

    def add_action_system(self, name, system):
        """A10.17, A10.1: a world written with the action's rows (simulation.solvers.action_world.ActionSystem), its
        Lagrangian built from its particles, constraints and terms, stepped on the scene's clock."""
        self._norm_refuses("a system in generalized coordinates")  # A1.26
        record = self._lagrangian.add_built(name, system)
        logger.info("add_action_system: %s, by %s", name, record.method)
        return record

    def add_field_system(self, name, system):
        """A10.32: a world of fields from its density, with its bodies (simulation.solvers.field_world.FieldWorld), stepped on
        the scene's clock with the scene's step (A10.35: the leapfrog's stability checked here)."""
        from simulation.solvers import field_world

        if name in self._field_worlds:
            raise ValueError(f"a world of fields named {name!r} is already in the scene")
        self._field_worlds[name] = field_world.attach(system, self._step_size.value)
        logger.info("add_field_system: %s, by %s", name, system.method)
        return system

    def field_worlds(self):
        return dict(self._field_worlds)

    def add_equation_system(self, name, system):
        """A10.41: a world of equations over variables (simulation.solvers.equation_world.EquationWorld), its rate equations
        in t stepped to the scene's time at each step; an equilibrium system is solved when it is built (A10.42)."""
        from simulation.solvers import equation_world

        if name in self._equation_worlds:
            raise ValueError(f"a world of equations named {name!r} is already in the scene")
        self._equation_worlds[name] = equation_world.attach(system, self._step_size.value)
        logger.info("add_equation_system: %s, independent variable %s", name, system.independent)
        return system

    def equation_worlds(self):
        return dict(self._equation_worlds)

    def set_system_start(self, name, q, q_dot):
        """A10.21: a new start for a system, typed or dragged; its twins move with it."""
        self._lagrangian.set_start(name, q, q_dot)

    def set_system_integrator(self, name, method, dt=None):
        """A10.7 to A10.9: "implicit-midpoint", "stormer-verlet" (a separable H alone), "rk4"
        or "forward-euler"; `dt`, the largest substep, the scene's step if None."""
        self._lagrangian.set_integrator(name, method, dt)

    def set_lagrangian_sign(self, name, sign):
        """A10.1: 1 for L = T - U; -1 for the what-if L = T + U, flagged in the laws."""
        self._lagrangian.set_sign(name, sign)

    def add_twin(self, name, of, coordinate, offset):
        """A10.20: a copy of the system `of`, started `offset` (a plain number in the
        coordinate's SI unit) away in `coordinate`; their separation is read every step."""
        return self._lagrangian.add_twin(name, of, coordinate, offset)

    def add_phase_cloud(self, name, of, spread_q, spread_p, count, coordinate=0):
        """A10.19: a loop of `count` states about the system `of`'s start, an ellipse of
        half-axes spread_q and spread_p in the plane of its coordinate `coordinate`."""
        return self._lagrangian.add_cloud(name, of, spread_q, spread_p, count, coordinate)

    def add_section(self, name, system, coordinate, value=0.0, upward=True, period=None):
        """A10.14: a Poincare section of `system`, the surface where its coordinate number
        `coordinate` equals `value` (a plain number in its SI unit), crossed upward (q_dot
        above zero) or downward. Each crossing from then on is a point (q, p) with its window.
        `period`: 2 pi for an angle that winds, cut then at every turn."""
        return self._lagrangian.add_section(name, system, coordinate, value, upward, period)

    def remove_lagrangian_system(self, name):
        self._lagrangian.remove(name)

    def lagrangian_systems(self):
        """The scene's systems in generalized coordinates, by name (A10.17)."""
        return dict(self._lagrangian.records)

    def lagrangian_component(self):
        """The scene's systems, twins and clouds, for the readings (simulation.mixins.systems)."""
        return self._lagrangian

