"""The Scene's statistical systems: lattices of spins, chains, rings, grids and grains that
run on the scene's clock beside its bodies.

Each system is a component the Scene holds by name. It keeps its own small steps, sweeps or
ticks, and is advanced to the scene's time at the end of every step (A12.66). A system is
reset with the scene, from its seed. Every random number it uses comes from its own
generator, seeded by a recorded seed (A12.67). A change of a setting starts a new stretch:
averages are taken from the change on, after the system's settling time (A12.68).

The calls a preset and the sandbox make are the Scene's methods below; the Scene inherits
them (simulation.scene.Scene).
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, require


class SystemsMixin:
    """The Scene's calls for its statistical systems."""

    def _system_table(self):
        if not hasattr(self, "_systems_held"):
            self._systems_held = {}
        return self._systems_held

    def systems(self):
        """Every statistical system of the scene, in the order added."""
        return list(self._system_table().values())

    def system(self, name):
        """The system of this name; KeyError if there is none."""
        try:
            return self._system_table()[name]
        except KeyError:
            raise KeyError(f"the scene holds no system named {name!r}") from None

    def add_system(self, system):
        """Hold a built system under its name, on the scene's clock from now (A12.66)."""
        self._norm_refuses(f"the system {system.name}")  # A1.26
        table = self._system_table()
        if system.name in table:  # A12.66: a name names one system
            raise ValueError(f"the scene already holds a system named {system.name!r}")
        system.begin(self.time)
        table[system.name] = system
        return system

    def remove_system(self, name):
        del self._system_table()[self.system(name).name]

    def _advance_systems(self):
        """A12.66: each system advanced to the scene's new time, after the bodies' step."""
        for system in self._system_table().values():
            system.advance_to(self.time)

    def _reset_systems(self):
        """A12.67: each system back to its start, from its seed."""
        for system in self._system_table().values():
            system.reset()

    def _checked_tick(self, tick, role):
        require(tick, SECOND, role)
        if tick.lower <= 0.0:  # A12.66
            raise ValueError(f"{role} must be a surely positive time, not {tick!r}")
        return tick
