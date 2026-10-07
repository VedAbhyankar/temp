"""Tier 5's presets of Newton's predictions, made and tested: Halley's comet's return, Uranus's
wandering and Neptune found, Mercury's perihelion, and Cavendish weighing the Earth.

Each scene is a window a World steps in the sandbox, built from JPL's Horizons; the decades
behind each prediction are the long runs of simulation/predictions.py, precomputed with their
seeds (decision 6), and the preset's evidence sets them beside what the sky did.
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, Quantity, decimal
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import G
from simulation import predictions
from simulation.datasets import horizons
from simulation.datasets.predictions import MARCH_1759, PREDICTIONS
from simulation.presets.preset import Preset

DAY = decimal("86400", SECOND)


def mass_of(name):
    """A body's mass for the World, G M over G's middle: the product G M stays as measured,
    and G's range rides in the World's ranges (A5.26)."""
    return horizons.gm(name) / Quantity(G.value, G.dimension)


def halleys_comet_returns(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("21600", SECOND))  # a quarter of a day
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    epoch = predictions.HALLEY_EPOCH  # 1682 Aug 31.0 TDB
    for name in ("Sun", "Jupiter", "Saturn"):
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1682.txt", epoch)
        scene.add_body(name, x=x, v=v, mass=mass_of(name))
    x, v = horizons.state("halley_1682.txt", epoch)
    scene.add_body("Halley's comet", x=x, v=v, mass=decimal("1000", KILOGRAM))
    scene.stop_at_time(decimal("3456000", SECOND))  # 40 days


def halley_evidence(scene):
    """Each long run's perihelion of 1759 beside the observed one, as the time after 1759
    March 1.0 TDB; the range is the run's truncation, estimated (A5.29)."""
    observed = PREDICTIONS["Halley's comet's perihelion of 1759, after 1759 March 1.0 TDB"]
    runs = predictions.precomputed("halley")["runs"]
    rows = []
    for label, run in runs.items():
        after = (run["return_jd"] - float(MARCH_1759)) * horizons.DAY
        spread = run["truncation_days"] * horizons.DAY
        rows.append((f"Newton's law, {label}", Quantity(after, SECOND, radius=spread), observed))
    return rows


PREDICTION_PRESETS = [
    Preset(
        "HALLEYS_COMET_RETURNS",
        "Halley's comet returns",
        "The comet of 1682 run forward to 1759 from its fitted orbit: under the Sun alone it "
        "comes back in 1760 February; with Jupiter and Saturn, 1759 March 23.6; with every "
        "planet, March 10.4, beside the March 13.06 observed.",
        halleys_comet_returns,
        focus="Halley's comet",
        view="solid",
        strobe=None,
        tier=5,
        evidence=halley_evidence,
    ),
]
