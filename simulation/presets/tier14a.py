"""Tier 14a's presets: a free electron packet spreading, Davisson and Germer's beams on nickel (1927), an electron in boxes
of three widths, the de Broglie wavelength of a baseball, and an electron with the proton's mass.

All five are calculator presets, as Tier 14d's are: the packet's spreading and the boxes' levels are the runs of
simulation/mechanics/wave_runs.py (the engine's grid, Crank-Nicolson, with Richardson's declared error), the beams and the
wavelengths are the closed forms of physics/quantum/waves, and the Davisson record is read from
simulation/datasets/electron_waves.py. The Scene holds one body at rest, whose motion plays no part in the numbers. No
wave is drawn: the wave view waits on slice 14a.3 of docs/project/plans/archive/phase_a_rest.md.
"""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_energy import JOULE
from physics.electromagnetism.charge.units import PROTON_MASS
from mathematics.special.trigonometric import degrees as angle_degrees
from physics.quantum.waves.constants import ELECTRON_MASS
from physics.quantum.waves.diffraction import ELECTRON_VOLT, beam_orders, wavelength
from simulation.mechanics import wave_runs
from simulation.datasets import electron_waves
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)  # a positive horizon for the lessons' previews; the numbers are the runs'
BALL_MASS = decimal("0.145", KILOGRAM)  # a baseball, chosen: the rules' 5 to 5 1/4 oz is 141.7 to 148.8 g (a model value)
BALL_SPEED = 40.0  # m/s, chosen: a fast pitch, about 90 mph
BALL_KINETIC = decimal(f"{0.5 * 0.145 * BALL_SPEED ** 2:.6g}", JOULE)  # 116 J, the non-relativistic energy of the ball
ELECTRON_ENERGY = electron_waves.DAVISSON_GERMER_1927[electron_waves.VOLTAGE_54].value.value * ELECTRON_VOLT  # 54 V, J


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes: the sandbox has something
    to show, and the numbers are the runs' and the closed forms', whose motion plays no part in them."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))


def free_packet(scene):
    _at_rest(scene, "Electron packet, sigma 1 nm")


def davisson_germer(scene):
    _at_rest(scene, "Nickel crystal, 54 V beam")


def boxes(scene):
    _at_rest(scene, "Electron in a 1 nm box")


def baseball(scene):
    _at_rest(scene, "Baseball at 40 m/s")


def proton_mass_electron(scene):
    _at_rest(scene, "Electron of the proton's mass")


def davisson_evidence(scene):
    """Each comparison of the run beside its measurement: the 54 V and 65 V first orders as angles, and d sin(theta) as
    a wavelength (A0.40; the record's sigmas are its own, electron_waves.py)."""
    return [(c.theory, c.prediction, c.measurement) for c in wave_runs.davisson_germer_1927().values()]


def first_order_degrees(mass=ELECTRON_MASS):
    """The first order of the record's grating at the 54 V beam, in degrees, for a particle of the given mass."""
    spacing = electron_waves.DAVISSON_GERMER_1927[electron_waves.GRATING].value
    first = [theta for m, theta in beam_orders(spacing, ELECTRON_ENERGY, mass=mass) if m == 1][0]
    return angle_degrees(first)


def ball_wavelength():
    return wavelength(BALL_KINETIC, mass=BALL_MASS)


def proton_wavelength():
    return wavelength(ELECTRON_ENERGY, mass=PROTON_MASS)


def _preset(key, name, description, build, evidence=None):
    return Preset(key, name, description, build, focus=None, view="systems", tier="14a", evidence=evidence)


TIER14A_PRESETS = [
    _preset("FREE_PACKET_SPREADS", "A free electron packet spreads as the square root of 1 + (t/t_s)^2",
            "A Gaussian electron packet of 1 nm width, at rest, spreads by a factor of the square root of 2 at one "
            "spreading time t_s = 17.3 fs: the run at two grid spacings agrees with the closed form to its declared error.",
            free_packet),
    _preset("DAVISSON_GERMER_1927", "Davisson and Germer's beams: electrons diffract from a nickel crystal",
            "Electron beams of 54 V and 65 V diffracted by a nickel crystal in 1927: the first orders at 50.9 and "
            "45.0 degrees, beside the measured 50 and 44 degrees, and d sin(theta) beside the de Broglie wavelength.",
            davisson_germer, davisson_evidence),
    _preset("ELECTRON_IN_A_BOX", "An electron in a box: the levels scale as 1 over the box's width squared",
            "An electron in boxes of 0.5, 1 and 2 nm: the run's levels at three quantum numbers, E_n = n^2 pi^2 hbar^2 "
            "/ 2 m L^2: each time the box doubles, every level falls by a factor of four.",
            boxes),
    _preset("BASEBALL_WAVELENGTH", "A baseball's de Broglie wavelength is far below anything a ball can show",
            "A 145 g baseball at 40 m/s has a de Broglie wavelength of 1.1 x 10^-34 m: the wave picture is "
            "too small to test, so the ball is a particle at every scale the sandbox can draw.",
            baseball),
    _preset("PROTON_MASS_ELECTRON", "An electron of the proton's mass: its beam diffracts at 1 degree",
            "The same 54 V beam on the same nickel crystal, with the electron's mass replaced by the proton's: the "
            "first order drops from 50.9 to 1.04 degrees, and 55 orders lie on each side of the beam, against one for the electron.",
            proton_mass_electron),
]
