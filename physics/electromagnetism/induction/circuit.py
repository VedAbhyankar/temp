"""Circuits of lumped elements in closed form: RC, RL, LC and RLC, each the calculator the
simulation of coupled circuits is checked against.

A series loop of L, R and C under an EMF obeys L q'' + R q' + q/C = EMF: Tier 9's damped
oscillator with L for the mass, R for the damping and 1/C for the stiffness (A11.28), so
omega_0 = 1/sqrt(L C) and gamma = R/(2 L), and Tier 9's closed forms give its charge and
current in every regime.

Derivation: docs/notes/tier_notes/tier11b.md, "The circuit is Tier 9's oscillator".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import require, sqrt
from physics.oscillation import closed_form
from mathematics.special.elementary import atan, exp
from physics.electromagnetism.charge.units import FARAD, HENRY, OHM, VOLT


def series_rlc(inductance, resistance, capacitance):
    """(omega_0, gamma) = (1/sqrt(L C), R/(2 L)): a series loop as Tier 9's oscillator (A11.28)."""
    require(inductance, HENRY, "an inductance")
    require(resistance, OHM, "a resistance")
    require(capacitance, FARAD, "a capacitance")
    return 1.0 / sqrt(inductance * capacitance), resistance / (2.0 * inductance)


def rlc(charge, current, inductance, resistance, capacitance, t, emf=None):
    """(q, I) of a series RLC loop t after (q0, I0), under a steady EMF or none (A11.28).

    The steady EMF moves the rest point to q = C EMF; about it the loop is Tier 9's damped
    oscillator, in whichever regime its gamma and omega_0 put it."""
    omega0, gamma = series_rlc(inductance, resistance, capacitance)
    rest = capacitance * emf if emf is not None else 0.0 * charge
    q, i = closed_form.damped(charge - rest, current, omega0, gamma, t)
    return q + rest, i


def rc_charge(charge, resistance, capacitance, t, emf=None):
    """A capacitor's charge through a resistor: q = C EMF + (q0 - C EMF) e^(-t/(R C))."""
    rest = capacitance * emf if emf is not None else 0.0 * charge
    return rest + (charge - rest) * exp(-(t / (resistance * capacitance)))


def rl_current(current, resistance, inductance, t, emf=None):
    """A coil's current through a resistor: I = EMF/R + (I0 - EMF/R) e^(-t R/L)."""
    settled = emf / resistance if emf is not None else 0.0 * current
    return settled + (current - settled) * exp(-(t * resistance / inductance))


def quality_factor(inductance, resistance, capacitance):
    """Q = omega_0 L / R = (1/R) sqrt(L/C): the stored energy over the energy lost per radian."""
    return sqrt(inductance / capacitance) / resistance


def driven_current(amplitude, drive, inductance, resistance, capacitance):
    """(I_0, phi): the steady current I_0 cos(Omega t - phi) under EMF_0 cos(Omega t).

    I_0 = EMF_0 / sqrt(R^2 + X^2),  X = Omega L - 1/(Omega C),  tan phi = X / R"""
    require(amplitude, VOLT, "an EMF's amplitude")
    reactance = drive * inductance - 1.0 / (drive * capacitance)
    size = sqrt(resistance * resistance + reactance * reactance)
    return amplitude / size, atan(reactance / resistance)
