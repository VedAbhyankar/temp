"""Tier 11b's presets: a magnet through a ring, Faraday's ring of 1831, the copper pipe brake of Levin and colleagues
(2006) with one, two and three magnets, a bar on rails, and a world where Lenz's law is reversed.

Each is a world of the Scene's induction system (simulation/induction.py): rings and pipes with their resistances,
magnets carried by bodies, and the push each induced current gives back. The readings are the rings' currents, EMFs,
fluxes and fields' energies, the ledger of heat against work, and the quasi-static ratio (tools/run_preset.py). Every
historical figure is read from the record INDUCTION (simulation/datasets/induction.py). Build calls only the Scene's
public methods, the calls the sandbox's controls make.
"""

import math

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
    sqrt,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.electromagnetism.charge.units import AMPERE_METRE_SQUARED, MU0, OHM, TESLA, VOLT
from simulation.datasets.induction import INDUCTION
from simulation.presets.evidence import named
from simulation.presets.preset import Preset

STILL = 0.0 * METRE_PER_SECOND_SQUARED
WIRE = decimal("0.001", METRE)  # the copper wire's radius, 1 mm: a ring of thick wire (chosen)


def _figure(label):
    return INDUCTION[label].value


# --- a magnet through a ring -------------------------------------------------------------------------------------

THROUGH_STEP = decimal("0.00002", SECOND)  # 20 us: the ring's time constant L/R is 0.155 ms (A11.28)
THROUGH_MOMENT = decimal("1", AMPERE_METRE_SQUARED)  # a strong small magnet, chosen
THROUGH_RING = decimal("0.05", METRE)  # a 5 cm ring


def _through(scene, speed="-1", start="0.15"):
    scene.set_step_size(THROUGH_STEP)
    magnet = scene.add_object("Magnet", decimal(start, METRE), decimal(speed, METRE_PER_SECOND), STILL)
    scene.add_ring("Ring", decimal("0", METRE), THROUGH_RING, WIRE)
    scene.carry_magnet("Magnet's moment", THROUGH_MOMENT, magnet.id)


def magnet_through_a_ring(scene):
    """A magnet of 1 A m^2 carried at 1 m/s along the axis of a copper ring 5 cm across, from 15 cm away to 15 cm
    beyond: the ring's EMF is -dPhi/dt, its current follows EMF/R a time constant behind, and the current pushes back."""
    _through(scene)
    scene.stop_at_time(decimal("0.3", SECOND))


def lenz_reversed(scene):
    """The same magnet and ring with Lenz's law reversed (A11.21): the induced current aids the change that drives it,
    so it feeds itself and runs away; the ledger shows heat and field energy paid for by nothing."""
    _through(scene)
    scene.set_lenz_sign(-1)
    scene.stop_at_time(decimal("0.003", SECOND))


# --- Faraday's ring, 29 August 1831 ----------------------------------------------------------------------------

FARADAY_STEP = decimal("0.000002", SECOND)  # 2 us: each coil's L/R is 0.155 ms
FARADAY_RADIUS = _figure("Faraday's ring, external diameter") * decimal("0.5", DIMENSIONLESS)  # 6 in across
FARADAY_GAP = decimal("0.05", METRE)  # the two coils 5 cm apart on one axis: no iron (A11.30), chosen
FARADAY_BATTERY = decimal("0.001", VOLT)  # the battery's EMF across the first coil, chosen: Faraday prints none


def faradays_ring(scene):
    """Faraday's ring as two coaxial copper coils of the ring's radius, one on a battery switched on at 0 and off at
    2 ms, the other closed on itself as the galvanometer's circuit: a pulse one way at make, the other way at break,
    and nothing while the battery's current is steady."""
    scene.set_step_size(FARADAY_STEP)
    scene.add_ring("Battery's coil", decimal("0", METRE), FARADAY_RADIUS, WIRE)
    scene.add_ring("Galvanometer's coil", FARADAY_GAP, FARADAY_RADIUS, WIRE)
    scene.drive_ring("Battery's coil", FARADAY_BATTERY, switched_off_at=decimal("0.002", SECOND))
    scene.stop_at_time(decimal("0.004", SECOND))


# --- the copper pipe brake (Levin, da Silveira and Rizzato 2006) ------------------------------------------------

PIPE_STEP = decimal("0.002", SECOND)  # 2 ms: the brake's time m/k is 6.6 ms for one magnet (A11.29)
PIPE_LENGTH = _figure("copper pipe, length")
PIPE_INNER = _figure("copper pipe, inner radius")
PIPE_OUTER = PIPE_INNER + _figure("copper pipe, wall thickness")
PIPE_CONDUCTIVITY = 1.0 / _figure("copper pipe, resistivity")
MAGNET_MASS = _figure("neodymium magnet, mass of one")
MAGNET_RADIUS = _figure("neodymium magnet, radius")
MAGNET_HEIGHT = _figure("neodymium magnet, height of one")
FACE_FIELD = {1: _figure("field at the centre of a flat face, one magnet"),
              2: _figure("field at the centre of a flat face, two magnets stuck together"),
              3: _figure("field at the centre of a flat face, three magnets stuck together")}  # fmt: skip


def stack_moment(stack):
    """The moment of a stack of `stack` magnets, A m^2, from the field Levin measured at the centre of its flat face,
    by his eqs. (11) and (12): a uniformly magnetized cylinder of radius r and height h = n d has the pole strength
    q_m = 2 pi B r^2 sqrt(h^2 + r^2)/(mu0 h), and the moment q_m h = 2 pi B r^2 sqrt(h^2 + r^2)/mu0. The uniform
    magnetization is the paper's approximation; its own test is that q_m comes out nearly the same for n = 1, 2, 3."""
    height = MAGNET_HEIGHT * decimal(str(stack), DIMENSIONLESS)
    return (2.0 * math.pi * FACE_FIELD[stack] * MAGNET_RADIUS ** 2
            * sqrt(height ** 2 + MAGNET_RADIUS ** 2) / MU0)  # fmt: skip


ONE_MOMENT = stack_moment(1)  # A m^2, from the measured 393 mT; mu0 CODATA 2022's (Tier 11a)


def _pipe(scene, label, stack, x):
    """A stack of `stack` magnets falling from rest at the top of its own pipe, at x across the plane."""
    body = scene.add_body(label, Vector2(decimal(x, METRE), PIPE_LENGTH),
                          Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                          MAGNET_MASS * decimal(str(stack), DIMENSIONLESS))  # fmt: skip
    scene.carry_magnet(f"{label}'s moment", stack_moment(stack), body.id)
    scene.add_copper_tube(f"{label}'s pipe", f"{label}'s moment", PIPE_INNER, PIPE_OUTER,
                          conductivity=PIPE_CONDUCTIVITY, axis=Vector2(0.0 * DIMENSIONLESS, 1.0 * DIMENSIONLESS),
                          extent=(0.0 * METRE, PIPE_LENGTH))  # fmt: skip
    return body


def _falling(scene):
    scene.set_axes(2)
    scene.set_step_size(PIPE_STEP)
    scene.set_planet("earth")  # the Earth's pull on the magnets, from the scene's surface (no uniform g)


def copper_pipe_brake(scene):
    """One of Levin's magnets dropped from rest into the top of his 1.7 m copper pipe, braked by the eddy currents its
    fall drives in the pipe's wall: it reaches its terminal speed in a few hundredths of a second and falls the rest of
    the way at it. The run stops when the magnet leaves the bottom."""
    _falling(scene)
    magnet = _pipe(scene, "Magnet", 1, "0")
    scene.stop_when(scene.watch_position(magnet.id, 0.0 * METRE, axis=1))


def copper_pipe_stacks(scene):
    """One, two and three of Levin's magnets stuck together, each stack in its own pipe, side by side, each a point
    dipole of the moment its own measured face field gives (nearly n times one magnet's) and n times the mass: the
    point dipole falls about n times slower, and Levin's three times of passage say otherwise.
    The run stops at 3 s, long after each stack has reached its terminal speed."""
    _falling(scene)
    for stack, x in ((1, "-0.05"), (2, "0"), (3, "0.05")):
        _pipe(scene, f"{stack} magnet" + ("s" if stack > 1 else ""), stack, x)
    scene.stop_at_time(decimal("3", SECOND))


def _passage_time(scene, label):
    """The time of passage through the whole pipe at the stack's terminal speed, read from the run: the length over
    the speed at the end of the run (the speed reached in a few brake times, a negligible share of the passage)."""
    speed = abs(named(scene, label).particle.v[1])
    return PIPE_LENGTH / speed


def _ran(scene):
    """The scene run to its stop, if it has not been: the evidence reads the run's own figures."""
    if scene.time.value == 0.0:
        scene.run()


def _pipe_evidence(scene):
    """The run's time of passage, the moment the magnet leaves the bottom, beside Levin's measured 22.9 s, a
    statement with no sigma: undecided (A0.40)."""
    _ran(scene)
    return [("Tier 11b: the pipe's eddy brake, a point dipole of the moment from the measured 393 mT", scene.time,
             INDUCTION["time of passage, one magnet"])]  # fmt: skip


def _stacks_evidence(scene):
    """Each stack's time of passage beside Levin's, statements with no sigma: undecided, and the trend is the point."""
    _ran(scene)
    labels = (("1 magnet", "time of passage, one magnet"), ("2 magnets", "time of passage, two magnets stuck together"),
              ("3 magnets", "time of passage, three magnets stuck together"))  # fmt: skip
    return [(f"Tier 11b: {label}, a point dipole of the moment from its measured face field", _passage_time(scene, label),
             INDUCTION[record]) for label, record in labels]  # fmt: skip


# --- a bar on rails ---------------------------------------------------------------------------------------------

def bar_on_rails(scene):
    """A 0.1 kg bar sliding at 2 m/s along rails 20 cm apart through a field of 0.5 T, the circuit of 0.01 ohm: the
    motional EMF B l v drives a current whose push slows the bar exponentially, its kinetic energy turned to heat."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    bar = scene.add_body("Bar", Vector2(0.0 * METRE, 0.0 * METRE),
                         Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                         decimal("0.1", KILOGRAM))  # fmt: skip
    scene.add_bar_on_rails("Rails", bar.id, decimal("0.2", METRE), decimal("0.5", TESLA), decimal("0.01", OHM))
    scene.stop_at_time(decimal("0.2", SECOND))


def _preset(key, name, description, build, focus, view, evidence=None):
    return Preset(key, name, description, build, focus=focus, view=view, tier="11b", evidence=evidence)


TIER11B_PRESETS = [
    _preset("MAGNET_THROUGH_A_RING", "A magnet through a ring: the EMF is -dΦ/dt",
            "A 1 A m² magnet carried at 1 m/s through a 5 cm copper ring: the current swings one way as the magnet "
            "comes, the other as it goes, and pushes back on it.",
            magnet_through_a_ring, "Magnet", "horizontal"),
    _preset("FARADAYS_RING_1831", "Faraday's ring, 1831: a pulse at make and at break",
            "Two coils of Faraday's six-inch ring, one on a battery made and broken: the other's current pulses one "
            "way at make, the other way at break, and is still while the battery's current is steady.",
            faradays_ring, None, "horizontal"),
    _preset("COPPER_PIPE_BRAKE", "A magnet in a copper pipe falls slowly",
            "One of Levin's neodymium magnets, its moment from his measured 393 mT, dropped into his 1.7 m copper "
            "pipe: it reaches a terminal speed of a few centimetres a second, and its time of passage is set "
            "beside his 22.9 s.",
            copper_pipe_brake, "Magnet", "plane", _pipe_evidence),
    _preset("COPPER_PIPE_STACKS", "One, two and three magnets in the pipe: where the point dipole fails",
            "Stacks of one, two and three magnets, each in its own pipe, each moment from Levin's measured face "
            "field: a point dipole predicts times nearly in the ratio 1 : 2 : 3, and Levin measured 22.9, 26.7 "
            "and 23.7 s.",
            copper_pipe_stacks, "2 magnets", "plane", _stacks_evidence),
    _preset("BAR_ON_RAILS", "A bar on rails slows as its current heats the circuit",
            "A bar at 2 m/s on rails through 0.5 T: the motional EMF B l v drives a current whose push decays the "
            "speed as e^(-t/τ), and the heat equals the kinetic energy lost.",
            bar_on_rails, "Bar", "plane"),
    _preset("LENZ_REVERSED", "A world with Lenz's law reversed: the current runs away",
            "The magnet and ring with the sign of Faraday's law reversed: the induced current aids its own cause, "
            "grows as e^(t/τ), and the ledger of heat against work breaks.",
            lenz_reversed, "Magnet", "horizontal"),
]
