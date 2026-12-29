"""Tier 16c's presets: THOMAS_DOUBLET, the 2P doublet with and without the Thomas half beside NIST's and Dirac's, and
WIGNER_SWEEP, the Wigner rotation of two perpendicular boosts swept in beta.

Two calculator presets, as Tier 16b's are: each scene holds one body at rest and stops after one second. The doublet and
the rotation are closed forms (physics/quantum/thomas), so the motion plays no part in them. The explainers' numbers are
the engine's, written by the generator from these same functions and checked by tests/test_tier16c_presets.py.

Each evidence row is a theory's doublet beside NIST's measured figure, in hertz. The theory's range is its proven
rounding; its model error, the first omitted term (A16c.3: the anomaly's part for the doublets without it, Dirac's
next order for the doublet with it), is the entry's ModelError, combined with NIST's sigma; the verdict is statistical
(A0.40).
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from physics.quantum.thomas import spin_orbit as so
from physics.quantum.thomas.thomas import C_SI
from physics.quantum.thomas.wigner import wigner_angle_perpendicular, wigner_cosine
from simulation.presets import tier16b_fine_structure as tier16b
from simulation.epistemic.data import ModelError
from simulation.presets.preset import Preset

FREQUENCY = Dimension(time=-1)  # hertz
TICK = decimal("1", SECOND)
SWEEP_BETAS = (0.1, 0.3, 0.5, 0.6, 0.8, 0.9, 0.99)  # the speeds of the sweep, as shares of c


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes: the sandbox has something to
    show, and the values are closed forms, whose motion does not change them."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))  # a positive horizon, for the lessons' previews


def dimensionless(x):
    """A dimensionless quantity with radius 0: the number given exactly as binary64."""
    return Quantity(float(x), DIMENSIONLESS)


def _theory_hertz(si):
    """A doublet from the engine (m^-1, a quantity) as hertz: times c (m/s, exact), its range the proven rounding.
    m^-1 times m/s is 1/s, checked by the quantity's dimension."""
    hz = si * C_SI
    return Quantity(hz.value, FREQUENCY, radius=hz.radius)


def _model_error_hertz(anomaly):
    """The truncation's own error in hertz, the first omitted term (A16c.3, docs/guides/data.md): the anomaly's part for the
    doublets without it, Dirac's next order for the doublet with it. The comparison combines it with NIST's sigma."""
    size = so.model_error(anomaly=anomaly) * C_SI
    source = ("Dirac's exact 2P3/2 - 2P1/2 less the leading term (physics/quantum/thomas/spin_orbit.py, next_order_si)"
              if anomaly else "the anomaly's part of the doublet (Tier 16b, anomaly_splitting_cm)")
    return ModelError(Quantity(size.value, FREQUENCY), "first omitted term", source)


def thomas_evidence(scene):
    """The doublet without the Thomas half, with it, and with it plus the anomaly, beside NIST's measured splitting, each
    with its model error, so each verdict is on the combined sigma (A16c.3, A0.40)."""
    measurement = tier16b.nist_splitting(2)
    return [
        ("Plain sum, no Thomas half (f = 1, A16c.2)", _theory_hertz(so.doublet(thomas=False)), measurement,
         _model_error_hertz(False)),
        ("Thomas half, leading order (f = 1/2, A16c.2)", _theory_hertz(so.doublet(thomas=True)), measurement,
         _model_error_hertz(False)),
        ("Thomas half plus a_e (A16c.2, A16b.3)", _theory_hertz(so.doublet_with_anomaly(thomas=True)), measurement,
         _model_error_hertz(True)),
    ]


def sweep_rows():
    """The sweep: for each beta, the Wigner angle of perpendicular boosts beta along x then beta along y (its range),
    and the cosine from the matrix product, whose range must contain the closed form's cosine."""
    rows = []
    for beta in SWEEP_BETAS:
        b1 = (dimensionless(beta), dimensionless(0), dimensionless(0))
        b2 = (dimensionless(0), dimensionless(beta), dimensionless(0))
        rows.append((beta, wigner_angle_perpendicular(b1, b2), wigner_cosine(b1, b2)))
    return rows


def thomas_doublet(scene):
    _at_rest(scene, "Hydrogen, the 2P doublet with the Thomas half")


def wigner_sweep(scene):
    _at_rest(scene, "Two boosts, the Wigner rotation swept in beta")


THOMAS_DOUBLET = Preset(
    "THOMAS_DOUBLET",
    "The 2P doublet with and without the Thomas half",
    "The spin-orbit term of hydrogen's 2P doublet is alpha^4 mu c^2/32 with the Thomas half and alpha^4 mu c^2/16 without: "
    "0.365030 cm^-1 against 0.730060 cm^-1, beside NIST's 0.3658881 cm^-1.",
    thomas_doublet,
    focus=None,
    view="systems",
    tier="16c",
    evidence=thomas_evidence,
)

WIGNER_SWEEP = Preset(
    "WIGNER_SWEEP",
    "The Wigner rotation of two boosts, swept in beta",
    "Two perpendicular boosts compose to a boost times a rotation: at beta = 0.6 the rotation is 0.221314 rad, and it grows "
    "to pi/2 as beta approaches 1.",
    wigner_sweep,
    focus=None,
    view="systems",
    tier="16c",
)

TIER16C_PRESETS = [THOMAS_DOUBLET, WIGNER_SWEEP]
