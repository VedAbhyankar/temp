"""Tier 13a: linear and nonlinear acoustic wave laws, impedance, resonance, and Doppler shifts.

Provides first-principles continuum acoustic relations with outward-rounded `Quantity` support and
`enforce()` guards: Laplace adiabatic sound speed, acoustic impedance, reflection/transmission at
media interfaces, organ-pipe standing modes, Helmholtz cavity resonance, Doppler shift, Mach cone
angle, and local acoustic energy density.

Standard library, `mathematics/`, and `physics/` alone.
"""

import math

from mathematics.core.enforcement import PRECONDITION, decide, enforce
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
    sqrt,
)
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.special import trigonometric

TIER = (13, "a")

PASCAL = NEWTON / (METRE * METRE)
DENSITY = KILOGRAM / (METRE * METRE * METRE)
R_GAS = Quantity(8.314462618, NEWTON * METRE / DIMENSIONLESS, 0.0)  # J / (mol K), exact SI 2019


def _as_float(x) -> float:
    return float(x.value) if isinstance(x, Quantity) else float(x)


def _zero_like(q):
    return Quantity(0.0, q.dimension, 0.0)


def sound_speed_ideal_gas(gamma, pressure, density):
    """Laplace adiabatic sound speed c = sqrt(gamma * P / rho) (A13a.0.1)."""
    if isinstance(pressure, Quantity) or isinstance(density, Quantity):
        g = gamma if isinstance(gamma, Quantity) else Quantity(float(gamma), DIMENSIONLESS)
        p = pressure if isinstance(pressure, Quantity) else Quantity(float(pressure), PASCAL)
        rho = density if isinstance(density, Quantity) else Quantity(float(density), DENSITY)
        enforce("A13a.0.1", decide(g, ">", _zero_like(g)), "adiabatic index gamma must be positive", lift=PRECONDITION)
        enforce("A13a.0.1", decide(p, ">", _zero_like(p)), "ambient pressure must be positive", lift=PRECONDITION)
        enforce("A13a.0.1", decide(rho, ">", _zero_like(rho)), "medium density must be positive", lift=PRECONDITION)
        return sqrt(g * p / rho)
    enforce("A13a.0.1", float(gamma) > 0.0 and float(pressure) > 0.0 and float(density) > 0.0,
            "gamma, pressure, and density must be positive", lift=PRECONDITION)
    return math.sqrt(float(gamma) * float(pressure) / float(density))


def acoustic_impedance(density, sound_speed):
    """Characteristic specific acoustic impedance Z = rho * c (Pa s / m)."""
    if isinstance(density, Quantity) or isinstance(sound_speed, Quantity):
        rho = density if isinstance(density, Quantity) else Quantity(float(density), DENSITY)
        c = sound_speed if isinstance(sound_speed, Quantity) else Quantity(float(sound_speed), METRE_PER_SECOND)
        enforce("A13a.0.1", decide(rho, ">", _zero_like(rho)), "density must be positive", lift=PRECONDITION)
        enforce("A13a.0.1", decide(c, ">", _zero_like(c)), "sound speed must be positive", lift=PRECONDITION)
        return rho * c
    enforce("A13a.0.1", float(density) > 0.0 and float(sound_speed) > 0.0,
            "density and sound speed must be positive", lift=PRECONDITION)
    return float(density) * float(sound_speed)


def reflection_coefficient(z1, z2):
    """Normal-incidence pressure reflection amplitude R = (Z2 - Z1) / (Z2 + Z1)."""
    zsum = z1 + z2
    enforce("A13a.0.1", decide(zsum, ">", _zero_like(zsum)) if isinstance(zsum, Quantity) else zsum > 0.0,
            "sum of impedances must be positive", lift=PRECONDITION)
    return (z2 - z1) / zsum


def transmission_coefficient(z1, z2):
    """Normal-incidence pressure transmission amplitude T = 2 Z2 / (Z2 + Z1)."""
    zsum = z1 + z2
    enforce("A13a.0.1", decide(zsum, ">", _zero_like(zsum)) if isinstance(zsum, Quantity) else zsum > 0.0,
            "sum of impedances must be positive", lift=PRECONDITION)
    return (2.0 * z2) / zsum


def doppler_frequency(f0, sound_speed, v_source=0.0, v_observer=0.0):
    """Classical acoustic Doppler shift f = f0 * (c + v_obs) / (c - v_src).

    Positive v_observer moves toward the source; positive v_source moves toward the observer.
    Refuses supersonic source approach (v_source >= c) where a shock forms.
    """
    if isinstance(sound_speed, Quantity):
        c = sound_speed
        vs = v_source if isinstance(v_source, Quantity) else Quantity(float(v_source), METRE_PER_SECOND)
        vo = v_observer if isinstance(v_observer, Quantity) else Quantity(float(v_observer), METRE_PER_SECOND)
        enforce("A13a.0.1", decide(c, ">", vs), "source speed must stay below sound speed for linear Doppler", lift=PRECONDITION)
        return f0 * ((c + vo) / (c - vs))
    c_f, vs_f, vo_f = float(sound_speed), float(v_source), float(v_observer)
    enforce("A13a.0.1", c_f > 0.0 and vs_f < c_f,
            "source speed must stay below sound speed for linear Doppler", lift=PRECONDITION)
    return float(f0) * (c_f + vo_f) / (c_f - vs_f)


def mach_angle(sound_speed, v_source):
    """Half-angle mu = arcsin(c / v_source) of a supersonic Mach cone (radians)."""
    if isinstance(sound_speed, Quantity) or isinstance(v_source, Quantity):
        c = sound_speed if isinstance(sound_speed, Quantity) else Quantity(float(sound_speed), METRE_PER_SECOND)
        vs = v_source if isinstance(v_source, Quantity) else Quantity(float(v_source), METRE_PER_SECOND)
        enforce("A13a.0.1", decide(vs, ">", c), "Mach cone needs supersonic source speed v > c", lift=PRECONDITION)
        return trigonometric.asin(c / vs)
    c_f, vs_f = float(sound_speed), float(v_source)
    enforce("A13a.0.1", c_f > 0.0 and vs_f > c_f, "Mach cone needs supersonic source speed v > c", lift=PRECONDITION)
    return math.asin(c_f / vs_f)


def helmholtz_frequency(sound_speed, neck_area, cavity_volume, neck_length):
    """Helmholtz resonator fundamental frequency f = (c / 2 pi) * sqrt(A / (V * L_eff))."""
    if any(isinstance(x, Quantity) for x in (sound_speed, neck_area, cavity_volume, neck_length)):
        c = sound_speed if isinstance(sound_speed, Quantity) else Quantity(float(sound_speed), METRE_PER_SECOND)
        a = neck_area if isinstance(neck_area, Quantity) else Quantity(float(neck_area), METRE * METRE)
        v = cavity_volume if isinstance(cavity_volume, Quantity) else Quantity(float(cavity_volume), METRE * METRE * METRE)
        ell = neck_length if isinstance(neck_length, Quantity) else Quantity(float(neck_length), METRE)
        enforce("A13a.0.1", decide(v * ell, ">", _zero_like(v * ell)), "cavity volume and neck length must be positive", lift=PRECONDITION)
        return (c / (2.0 * math.pi)) * sqrt(a / (v * ell))
    c_f, a_f, v_f, l_f = float(sound_speed), float(neck_area), float(cavity_volume), float(neck_length)
    enforce("A13a.0.1", c_f > 0.0 and a_f > 0.0 and v_f > 0.0 and l_f > 0.0,
            "Helmholtz parameters must be positive", lift=PRECONDITION)
    return (c_f / (2.0 * math.pi)) * math.sqrt(a_f / (v_f * l_f))


def pipe_modes(sound_speed, length, *, boundary="open-open", count=5):
    """Standing-wave eigenfrequencies of an ideal acoustic pipe (`open-open`, `closed-closed`, or `open-closed`)."""
    enforce("A13a.0.1", boundary in ("open-open", "closed-closed", "open-closed"),
            f"unknown pipe boundary {boundary!r}", lift=PRECONDITION)
    if isinstance(length, Quantity):
        require(length, METRE, "pipe length")
        enforce("A13a.0.1", decide(length, ">", _zero_like(length)), "pipe length must be positive", lift=PRECONDITION)
    else:
        enforce("A13a.0.1", float(length) > 0.0, "pipe length must be positive", lift=PRECONDITION)
    modes = []
    for n in range(1, int(count) + 1):
        if boundary == "open-closed":
            modes.append(((2 * n - 1) * sound_speed) / (4.0 * length))
        else:
            modes.append((n * sound_speed) / (2.0 * length))
    return modes


def acoustic_energy_density(pressure, velocity, density, sound_speed):
    """Instantaneous acoustic energy density u = p^2 / (2 rho c^2) + 1/2 rho v^2."""
    return (pressure * pressure) / (2.0 * density * sound_speed * sound_speed) + 0.5 * density * (velocity * velocity)
