"""A van der Waals fluid in the Scene: a cylinder taken slowly along a path of reduced
temperatures and volumes, its pressure and its share of liquid read at each step.

The path is a list of legs, each a straight line in (t, v) over a stretch of time. Below the
critical temperature, inside the coexistence region, the fluid is liquid and vapour at
Maxwell's vapour pressure, in the shares the lever rule gives; elsewhere it is one phase at
van der Waals's pressure (A12.80 to A12.82). A fluid may be given its substance's critical
constants, so that its readings are in kelvin and pascal.
"""

import functools
import math

from engine.tier12_thermodynamics import van_der_waals as vdw


class FluidSystem:
    """A van der Waals fluid on a path of legs, with its record (A12.82)."""

    kind = "fluid"

    def __init__(self, name, start, legs, critical, tick_time):
        self.name, self.start, self.legs, self.critical = name, start, list(legs), critical
        self.tick_time = tick_time
        self.origin = 0.0
        self.reset()

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        self.record = {"time": [], "t": [], "v": [], "p": [], "liquid": []}
        self._note(0.0)

    def state_at(self, elapsed):
        """(t, v) after `elapsed` seconds along the path; the last leg's end after it."""
        t, v = self.start
        for duration, t_to, v_to in self.legs:
            if elapsed <= duration:
                share = elapsed / duration
                return t + share * (t_to - t), v + share * (v_to - v)
            elapsed -= duration
            t, v = t_to, v_to
        return t, v

    def advance_to(self, time):
        """One sample at the scene's new time (A12.66)."""
        self._note(time.value - self.origin)

    def _note(self, elapsed):
        t, v = self.state_at(elapsed)
        p, liquid = phase(t, v)
        for key, value in zip(self.record, (elapsed, t, v, p, liquid)):
            self.record[key].append(value)


@functools.lru_cache(maxsize=512)
def coexistence(t):
    """Maxwell's (p, v_l, v_g) at t, kept for the isotherms a run returns to."""
    return vdw.coexistence(t)


def phase(t, v):
    """(p, share of liquid) of the fluid at (t, v): Maxwell's level line and the lever rule
    inside the coexistence region below t = 1, one phase elsewhere (A12.81)."""
    if t < 1.0:
        p_level, liquid, vapour = coexistence(t)
        if liquid < v < vapour:
            return p_level, (vapour - v) / (vapour - liquid)
        return vdw.pressure(t, v), 1.0 if v <= liquid else 0.0
    return vdw.pressure(t, v), math.nan


class FluidsMixin:
    """The Scene's calls for van der Waals fluids."""

    def add_van_der_waals(self, name, temperature, volume, legs, critical=None, tick_time=None):
        """A fluid at reduced temperature and volume (T/T_c, V/V_c), taken along `legs`:
        (duration in s, temperature, volume) each, straight in (t, v). critical: (T_c in K,
        P_c in Pa) of its substance, or None (A12.80, A12.82)."""
        checked = []
        for duration, t, v in [(1.0, temperature, volume)] + list(legs):
            if not (t > 0.0 and v > 1.0 / 3.0 and duration > 0.0):  # A12.80
                raise ValueError(f"a leg has t above 0, v above 1/3 and a duration: {t}, {v}")
            checked.append((float(duration), float(t), float(v)))
        tick = self._checked_tick(self.step_size if tick_time is None else tick_time, "a tick")
        start = (checked[0][1], checked[0][2])
        system = FluidSystem(name, start, checked[1:], critical, tick)
        return self.add_system(system)
