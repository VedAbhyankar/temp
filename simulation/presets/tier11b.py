"""Tier 11b's presets: a magnet through a ring, Faraday's ring, a magnet falling down a copper
pipe, the eddy brake, the generator, the transformer, a circuit at resonance, and Lenz's law
reversed as an alternate universe.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from engine.tier11a_charge.units import ELEMENTARY_CHARGE, PROTON_MASS
from engine.tier11a_charge.units import (
    AMPERE_METRE_SQUARED,
    COULOMB,
    FARAD,
    HENRY,
    OHM,
    TESLA,
    VOLT,
)
from engine.tier11b_induction.induced_field import TESLA_PER_SECOND
from engine.tier11b_induction.ring import OHM_METRE
from simulation.datasets.induction import INDUCTION
from simulation.presets.preset import Preset


def magnet_into_a_ring(scene):
    scene.set_step_size(decimal("0.00002", SECOND))
    magnet = scene.add_object(
        "Magnet",
        decimal("0.2", METRE),
        decimal("-1", METRE_PER_SECOND),
        0.0 * METRE_PER_SECOND_SQUARED,
    )
    scene.add_ring("Ring", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE))
    scene.carry_magnet("Magnet", decimal("1", AMPERE_METRE_SQUARED), magnet.id)
    scene.stop_at_time(decimal("0.175", SECOND))


def lenz_reversed(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.00001", SECOND))
    zero = 0.0 * METRE
    magnet = scene.add_body(
        "Magnet",
        Vector3(zero, zero, decimal("0.1", METRE)),
        Vector3(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND, decimal("-1", METRE_PER_SECOND)),
        decimal("0.0075", KILOGRAM),
    )
    scene.add_ring(
        "Ring",
        Vector3(zero, zero, zero),
        decimal("0.05", METRE),
        decimal("0.001", METRE),
        axis=Vector3(zero, zero, decimal("1", METRE)),
    )
    moment = decimal("1", AMPERE_METRE_SQUARED)
    scene.carry_magnet("Magnet", Vector3(0.0 * moment, 0.0 * moment, moment), magnet.id)
    scene.bend("A11.21", -1)  # A0.43: Lenz's law reversed
    scene.stop_at_time(decimal("0.002", SECOND))


def faradays_ring(scene):
    scene.set_step_size(decimal("0.000002", SECOND))
    for name, at in (("Battery's coil", "0"), ("Galvanometer's coil", "0.05")):
        scene.add_ring(name, decimal(at, METRE), decimal("0.05", METRE), decimal("0.001", METRE))
    scene.drive_ring(
        "Battery's coil", decimal("0.001", VOLT), switched_off_at=decimal("0.002", SECOND)
    )
    scene.stop_at_time(decimal("0.004", SECOND))


def magnet_down_a_copper_pipe(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_planet("earth")
    magnet = scene.add_body(
        "Magnet",
        Vector2(0.0 * METRE, 0.0 * METRE),
        Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        decimal("0.006", KILOGRAM),
    )
    scene.carry_magnet("Magnet", decimal("0.832", AMPERE_METRE_SQUARED), magnet.id)
    scene.add_copper_tube(
        "Pipe",
        "Magnet",
        decimal("0.00785", METRE),
        decimal("0.00975", METRE),
        conductivity=1.0 / decimal("1.75e-8", OHM_METRE),
        axis=Vector2(0.0 * METRE, decimal("1", METRE)),
    )
    scene.stop_at_time(decimal("0.1", SECOND))


def bar_on_rails_brakes(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    bar = scene.add_body(
        "Bar",
        Vector2(0.0 * METRE, 0.0 * METRE),
        Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        decimal("0.1", KILOGRAM),
    )
    scene.add_bar_on_rails(
        "Rails", bar.id, decimal("0.2", METRE), decimal("0.5", TESLA), decimal("0.01", OHM)
    )
    scene.stop_at_time(decimal("0.5", SECOND))


def spinning_ring_generator(scene):
    scene.set_step_size(decimal("0.00002", SECOND))
    scene.add_ring("Ring", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE))
    # B A omega for 0.01 T through the ring's 7.85398e-3 m^2 at 50 turns a second
    scene.drive_ring_alternating(
        "Ring", decimal("0.0246740110", VOLT), decimal("314.159265358979", RADIAN_PER_SECOND)
    )
    scene.stop_at_time(decimal("0.04", SECOND))


def transformer(scene):
    scene.set_step_size(decimal("0.0000005", SECOND))
    scene.add_ring(
        "Primary", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE), turns=10
    )
    scene.add_ring(
        "Secondary",
        decimal("0.01", METRE),
        decimal("0.05", METRE),
        decimal("0.001", METRE),
        turns=100,
        load=decimal("100", OHM),
    )
    scene.drive_ring_alternating(
        "Primary", decimal("1", VOLT), decimal("100000", RADIAN_PER_SECOND)
    )
    scene.stop_at_time(decimal("0.002", SECOND))


def rlc_resonance(scene):
    scene.set_step_size(decimal("0.0000005", SECOND))
    scene.add_coil(
        "Circuit", decimal("0.001", HENRY), decimal("10", OHM), decimal("0.000001", FARAD)
    )
    scene.drive_ring_alternating(
        "Circuit", decimal("1", VOLT), decimal("31622.7766016838", RADIAN_PER_SECOND)
    )
    scene.stop_at_time(decimal("0.002", SECOND))


def lc_slosh(scene):
    scene.set_step_size(decimal("0.0000005", SECOND))
    # 1 uF charged to 1 V holds 1 uC
    scene.add_coil(
        "Circuit",
        decimal("0.001", HENRY),
        decimal("0", OHM),
        decimal("0.000001", FARAD),
        charge=decimal("0.000001", COULOMB),
    )
    scene.stop_at_time(decimal("0.0004", SECOND))


def betatron(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00000004", SECOND))
    centre = Vector2(0.0 * METRE, 0.0 * METRE)
    proton = scene.add_body(
        "Proton",
        Vector2(decimal("0.075", METRE), 0.0 * METRE),
        Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        PROTON_MASS,
    )
    scene.set_charge(proton.id, ELEMENTARY_CHARGE)
    # the guide field fills the orbit; the core's flux is the other half of the orbit's flux
    scene.ramp_solenoid(
        "Guide field", centre, decimal("0.2", METRE), decimal("100", TESLA_PER_SECOND)
    )
    # (0.075 m / 0.05 m)^2 x 100 T/s: the betatron condition
    scene.ramp_solenoid("Core", centre, decimal("0.05", METRE), decimal("225", TESLA_PER_SECOND))
    scene.stop_at_time(decimal("0.0002", SECOND))


def _pipe_evidence(scene):
    """The thin-wall and ring-stack predictions of the time of passage beside Levin's 22.9 s;
    the magnet's moment is chosen, so the verdict is undecided (A0.40)."""
    measured = INDUCTION["time of passage, one magnet"]
    length = INDUCTION["copper pipe, length"]
    system = scene.induction()
    carrier = system.magnets["Magnet"]["carrier"]
    weight = scene.weight(carrier).magnitude()  # the Earth's pull where the magnet is
    passage = length.value * system.tubes["Pipe"]["coefficient"] / weight
    return [("ring stack, resistive limit, moment chosen", passage, measured)]


TIER11B_PRESETS = [
    Preset(
        "MAGNET_INTO_A_RING",
        "A magnet carried into a copper ring",
        "A 1 A m^2 magnet at 1 m/s drives 15.6 mA round a 5 cm ring and is pushed back",
        magnet_into_a_ring,
        focus="Magnet",
        view="vertical",
        tier="11b",
    ),
    Preset(
        "LENZ_REVERSED",
        "Lenz's law reversed",
        "With Faraday's sign flipped a ring's current feeds itself and energy is made from "
        "nothing",
        lenz_reversed,
        focus="Magnet",
        view="solid",
        tier="11b",
    ),
    Preset(
        "FARADAYS_RING",
        "Faraday's ring, in air",
        "A battery's coil switched on and off; the galvanometer's coil pulses at make and at "
        "break, and is still between",
        faradays_ring,
        focus=None,
        view="systems",
        tier="11b",
    ),
    Preset(
        "MAGNET_DOWN_A_COPPER_PIPE",
        "A magnet falling down a copper pipe",
        "Levin, da Silveira and Rizzato's pipe: the eddy rings hold a 6 g magnet to a few "
        "centimetres a second",
        magnet_down_a_copper_pipe,
        focus="Magnet",
        view="plane",
        tier="11b",
        evidence=_pipe_evidence,
    ),
    Preset(
        "BAR_ON_RAILS_BRAKES",
        "The eddy brake: a bar on rails",
        "A 0.1 kg bar launched at 2 m/s through 0.5 T slows as e^(-t/0.1 s) and coasts 0.2 m",
        bar_on_rails_brakes,
        focus="Bar",
        view="plane",
        tier="11b",
    ),
    Preset(
        "SPINNING_RING_GENERATOR",
        "A ring spun in a field: the generator",
        "The ring turning 50 times a second in 0.01 T: 24.7 mV, a current lagging 2.78 degrees",
        spinning_ring_generator,
        focus=None,
        view="systems",
        tier="11b",
    ),
    Preset(
        "TRANSFORMER",
        "A transformer of two coils in air",
        "Ten turns driven at 100 000 rad/s, a hundred turns 1 cm away into 100 Ohm",
        transformer,
        focus=None,
        view="systems",
        tier="11b",
    ),
    Preset(
        "RLC_RESONANCE",
        "A circuit driven at its resonance",
        "1 mH, 10 Ohm and 1 uF driven by 1 V at 31 623 rad/s: the current builds to 0.1 A",
        rlc_resonance,
        focus=None,
        view="systems",
        tier="11b",
    ),
    Preset(
        "LC_SLOSH",
        "Energy sloshing between a coil and a capacitor",
        "1 mH and 1 uF charged to 1 V: the energy passes between the two fields at 5.03292 kHz",
        lc_slosh,
        focus=None,
        view="systems",
        tier="11b",
    ),
    Preset(
        "BETATRON",
        "The betatron: a proton pushed round by a field with no source",
        "A field rising at 100 T/s round a core rising at 225 T/s speeds a proton up on a circle "
        "of Kerst's 7.5 cm, its radius kept by the betatron condition",
        betatron,
        focus="Proton",
        view="plane",
        tier="11b",
    ),
]
