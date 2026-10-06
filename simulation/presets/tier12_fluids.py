"""Tier 12's presets of liquid and vapour: van der Waals fluids taken along isotherms and
round the critical point, and carbon dioxide set beside Andrews's and Span and Wagner's
measurements.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, SECOND, decimal
from engine.tier12_thermodynamics import van_der_waals as vdw
from engine.tier12_thermodynamics.units import AVOGADRO, BOLTZMANN
from simulation.datasets.carbon_dioxide import CARBON_DIOXIDE, MOLAR_MASS, ZERO_CELSIUS
from simulation.presets.preset import Preset

STEP = decimal("0.5", SECOND)
CO2_CRITICAL = (304.1282, 7.3773e6)  # Span and Wagner's T_c in K and P_c in Pa


def isotherm(scene):
    scene.set_step_size(STEP)
    scene.add_van_der_waals("At t = 0.9", 0.9, 4.0, [(100.0, 0.9, 0.5)])
    scene.stop_at_time(decimal("100", SECOND))


def carbon_dioxide(scene):
    scene.set_step_size(STEP)
    scene.add_van_der_waals("Carbon dioxide at 0 C", 273.15 / 304.1282, 4.0,
                            [(100.0, 273.15 / 304.1282, 0.5)], critical=CO2_CRITICAL)  # fmt: skip
    scene.stop_at_time(decimal("100", SECOND))


def continuity(scene):
    scene.set_step_size(STEP)
    scene.add_van_der_waals("Through boiling", 0.9, 3.0, [(60.0, 0.9, 0.55)])
    scene.add_van_der_waals("Round the critical point", 0.9, 3.0,
                            [(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])  # fmt: skip
    scene.stop_at_time(decimal("60", SECOND))


def critical_isotherm(scene):
    scene.set_step_size(STEP)
    scene.add_van_der_waals("At t_c", 1.0, 3.0, [(100.0, 1.0, 0.5)])
    scene.add_van_der_waals("Above, t = 1.2", 1.2, 3.0, [(100.0, 1.2, 0.5)])
    scene.stop_at_time(decimal("100", SECOND))


def _density_of(z_critical, temperature, pressure):
    """rho_c = P_c M / (Z_c R T_c): the critical density a theory's Z_c gives."""
    gas_constant = BOLTZMANN * AVOGADRO
    return pressure * MOLAR_MASS / (z_critical * gas_constant * temperature)


def _carbon_dioxide_evidence(scene):
    """Van der Waals's and Dieterici's critical densities from the measured T_c and P_c, and
    van der Waals's vapour pressures, beside Span and Wagner's."""
    temperature = CARBON_DIOXIDE["critical temperature"].range
    pressure = CARBON_DIOXIDE["critical pressure"].range
    density = CARBON_DIOXIDE["critical density"]
    dieterici = Quantity(2.0 / math.e**2, DIMENSIONLESS, radius=4.0e-16)
    rows = [
        ("van der Waals: Z_c = 3/8", _density_of(Quantity(0.375), temperature, pressure), density),
        ("Dieterici: Z_c = 2/e^2", _density_of(dieterici, temperature, pressure), density),
    ]
    for celsius in ("0", "10", "20"):
        t = (ZERO_CELSIUS.value + float(celsius)) / CO2_CRITICAL[0]
        reduced, _, _ = vdw.coexistence(t)
        predicted = Quantity(reduced * CO2_CRITICAL[1], pressure.dimension)
        rows.append((f"van der Waals at t = {t:.5f}", predicted,
                     CARBON_DIOXIDE[f"vapour pressure at {celsius} C"]))  # fmt: skip
    return rows


def _fluid(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="systems", tier=12,
                  evidence=evidence)  # fmt: skip


TIER12_FLUID_PRESETS = [
    _fluid(
        "VAN_DER_WAALS_ISOTHERM",
        "A gas condensed on an isotherm",
        "A van der Waals fluid at 0.9 of its critical temperature is compressed from 4 to 0.5 "
        "critical volumes. At 2.349 it begins to condense, its pressure held at Maxwell's "
        "0.647 while the liquid grows, and at 0.603 it is all liquid and stiff.",
        isotherm,
        "At t = 0.9",
    ),
    _fluid(
        "ANDREWS_CARBON_DIOXIDE",
        "Carbon dioxide and van der Waals's equation",
        "Carbon dioxide at 0 degrees Celsius, compressed: van der Waals's equation, fitted to "
        "its critical temperature and pressure, condenses it at 4.73 MPa against the measured "
        "3.49 MPa, and puts its critical density at 342 kg/m^3 against 467.6.",
        carbon_dioxide,
        "Carbon dioxide at 0 C",
        _carbon_dioxide_evidence,
    ),
    _fluid(
        "CONTINUITY_OF_STATES",
        "Andrews's continuity: gas to liquid without boiling",
        "Two fluids go from vapour at 0.9 T_c to liquid at 0.55 V_c. One is compressed and "
        "boils; the other is heated above the critical temperature, compressed and cooled, "
        "and becomes a liquid without ever being two phases.",
        continuity,
        "Round the critical point",
    ),
    _fluid(
        "CRITICAL_ISOTHERM",
        "The critical isotherm",
        "At the critical temperature the isotherm flattens to an inflection at V_c: there dp/dv "
        "= 0, and the fluid gives way to any push. Above it, at 1.2 T_c, the isotherm stays "
        "steep everywhere.",
        critical_isotherm,
        "At t_c",
    ),
]
