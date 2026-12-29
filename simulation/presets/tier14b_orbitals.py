"""Tier 14b.5's presets: the orbital clouds as readings (1s, 2p_z, 2p_x, 2p_y, 3d_z2) and the hydrogen molecular ion H2+ by a
linear combination of two 1s orbitals.

All six are calculator presets, as the other tier 14b families are: the scene holds one body at rest, and the numbers are
the engine's. The clouds are readings of simulation/observables/orbital_readings.py, which the sandbox draws on a plane through the
nucleus; the H2+ curve is physics/quantum/atom/h2plus.py, its reference values the record of simulation/datasets/h2plus.py.
"""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from simulation.presets.preset import Preset


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes. The scene has two axes, as
    the plane the cloud is drawn on (decision A11.23: a plane view shows a scene of two axes, S34)."""
    zero = decimal("0", METRE)
    still = decimal("0", METRE_PER_SECOND)
    scene.set_axes(2)
    scene.set_step_size(decimal("1", SECOND))
    scene.add_object(name, Vector2(zero, zero), Vector2(still, still),
                     Vector2(still / SECOND, still / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))


def orbital_1s(scene):
    _at_rest(scene, "Hydrogen, 1s cloud")


def orbital_2pz(scene):
    _at_rest(scene, "Hydrogen, 2p_z cloud")


def orbital_2px(scene):
    _at_rest(scene, "Hydrogen, 2p_x cloud")


def orbital_2py(scene):
    _at_rest(scene, "Hydrogen, 2p_y cloud")


def orbital_3dz2(scene):
    _at_rest(scene, "Hydrogen, 3d_z2 cloud")


def h2plus(scene):
    _at_rest(scene, "H2+, two protons, one electron")


def _preset(key, name, description, build):
    return Preset(key, name, description, build, focus=None, view="plane", tier="14b", evidence=None)


TIER14B_ORBITAL_PRESETS = [
    _preset("ORBITAL_1S", "The 1s cloud: a sphere, with no node, its density the same in every direction",
            "|psi|^2 of the 1s state on a plane through the nucleus: a disc that falls as e^(-2r), its mean radius 3/2 a0.",
            orbital_1s),
    _preset("ORBITAL_2PZ", "The 2p_z cloud: two lobes along the z axis, a node on the plane z = 0",
            "The real 2p_z state on the xz-plane: two equal lobes, one above and one below the nucleus, and no density on "
            "the plane z = 0; its mean radius 5 a0.",
            orbital_2pz),
    _preset("ORBITAL_2PX", "The 2p_x cloud: the same two lobes, turned onto the x axis",
            "The real 2p_x state on the xz-plane: its node is the plane x = 0, which the plane cuts along the z axis.",
            orbital_2px),
    _preset("ORBITAL_2PY", "The 2p_y cloud: the lobes lie along y, so the xz-plane shows nothing",
            "The real 2p_y state is zero on the xz-plane, so the picture is drawn on the yz-plane instead.",
            orbital_2py),
    _preset("ORBITAL_3DZ2", "The 3d_z2 cloud: two lobes along z and a ring about the middle, its nodes two cones, and no radial node",
            "The real 3d_z2 state: its radial function has no node (n - l - 1 = 0) and its angular part has two cones, "
            "cut by the circle of the picture at four points; its mean radius 10.5 a0.",
            orbital_3dz2),
    _preset("H2PLUS_LCAO", "H2+: two protons share one electron, and the two 1s orbitals bind it",
            "The LCAO energy of H2+ against the separation: its minimum at 2.4928 a0 and 1.764 eV, beside Wind's calculated "
            "1.9975 a0 and 0.1021 hartree, with the difference as the model error.",
            h2plus),
]
