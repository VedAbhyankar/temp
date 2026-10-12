"""Tier 18a's expanding universe in the Scene: one flat universe's scale factor a(t), and comoving galaxies.

add_universe takes the universe's H0 (km/s/Mpc) and densities (A18.1: flat, enforced by the engine). The Scene's clock
is cosmic time counted from the scene's start, which is the universe's time at start_redshift. add_comoving_galaxy
takes a galaxy's comoving position (a Vector of lengths, in metres, converted by the exact megaparsec). Galaxies
feel no force: the universe moves them, so a galaxy's proper position is a(t) times its comoving position at every
reading. The readings are computed by the engine's functions (engine/tier18a_cosmology/expansion.py) at the scene's time.
"""

import math

from engine.tier18a_cosmology import expansion
from engine.tier18a_cosmology.friedmann import age
from engine.tier18a_cosmology.units import JULIAN_YEAR_S, MEGAPARSEC_M

SECONDS_PER_GYR = JULIAN_YEAR_S * 1.0e9


class ExpansionMixin:
    """The scene's one universe and its galaxies (A18.1)."""

    def add_universe(self, name, H0, Omega_m, Omega_Lambda, Omega_r=0.0, start_redshift=0.0):
        if getattr(self, "_expanding", None) is not None:
            raise ValueError("a scene holds one universe; a second one is a logged re-opening of Tier 18a")
        if start_redshift < 0.0:
            raise ValueError("the scene starts at a redshift not below zero")
        expansion.flat(Omega_m, Omega_Lambda, Omega_r)  # A18.1: flat, the densities summing to one
        args = (H0, Omega_m, Omega_Lambda, Omega_r)
        self._expanding = {
            "name": name, "H0": H0, "args": args, "z_start": start_redshift, "galaxies": {},
            "t_start": expansion.cosmic_time(1.0 / (1.0 + start_redshift), *args),
        }  # fmt: skip

    def add_comoving_galaxy(self, name, position):
        universe = self._the_universe()
        if name in universe["galaxies"]:
            raise ValueError(f"a galaxy named {name!r} is already in the scene")
        comoving = tuple(part.value / MEGAPARSEC_M for part in position.components)  # Mpc
        chi = math.sqrt(sum(part * part for part in comoving))
        universe["galaxies"][name] = {"comoving": comoving, "chi": chi}

    def _the_universe(self):
        universe = getattr(self, "_expanding", None)
        if universe is None:
            raise ValueError("add_universe comes before a galaxy: the scene has no universe yet")
        return universe

    def _cosmic_time(self, universe):
        """The universe's cosmic time now, in Gyr: its time at the start plus the scene's clock."""
        return universe["t_start"] + self._time.value / SECONDS_PER_GYR

    def universe_reading(self):
        """The scale factor a, the redshift, H in km/s/Mpc, the deceleration q and the cosmic time, all now."""
        universe = self._the_universe()
        args = universe["args"]
        t = self._cosmic_time(universe)
        a = expansion.scale_factor(t, *args)
        q = expansion.deceleration(a, *args)
        return {
            "time": t, "a": a, "z": 1.0 / a - 1.0, "H": expansion.hubble_at(a, *args),
            "q": q, "accelerating": q < 0.0, "age": age(*args),
        }  # fmt: skip

    def galaxy_readings(self):
        """Each galaxy's proper distance d = a chi (Mpc), its recession speed H d (km/s), the redshift of the light
        it emits now and that light's travel time (Gyr), with the arrival's cosmic time."""
        universe = self._the_universe()
        reading = self.universe_reading()
        a, H, t = reading["a"], reading["H"], reading["time"]
        out = {}
        for name, galaxy in universe["galaxies"].items():
            d = a * galaxy["chi"]
            light, z_arrival = expansion.light_travel_time(galaxy["chi"], 1.0 / a - 1.0, *universe["args"])
            out[name] = {
                "proper": d, "speed": H * d, "redshift": 1.0 / a - 1.0,
                "light_time": light, "arrival_time": t + light, "arrival_z": z_arrival,
            }  # fmt: skip
        return out
