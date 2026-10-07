"""Tier 10's presets: systems in generalized coordinates, each built from one function, L.

The spec's scenarios first: twin double pendulums that part (chaos), and one pendulum
stepped by three integrators, of which the symplectic one keeps H in a band. Then the
inventive ones: the race down a cycloid and a straight wire, a bead that climbs a
spinning hoop, a cloud of states that keeps its area, and orbits under laws of other
universes, r^-2.1 and r^-3 beside Newton's r^-2. Then the double pendulum's chaos
measured on Poincare's sections, Noether's laws with a symmetry broken by a bent metric,
Kepler's problem in Hamilton's form for the Earth's orbit, the Lagrange points of the Sun
and Jupiter beside the Trojan asteroids, and Foucault's pendulum on a turning Earth. Each
build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier10_analytical.catalog import JUPITER_DISTANCE, JUPITER_GM, SUN_GM
from simulation import readings
from simulation.datasets import find
from simulation.presets.preset import Preset

RATE = DIMENSIONLESS / SECOND
AU = decimal("149597870700", METRE)  # the astronomical unit, exact by definition (IAU 2012 B2)
DAY = decimal("86400", SECOND)
# The Earth's orbit, J2000 mean elements: a = 1.00000261 au, e = 0.01671123 (E. M. Standish,
# "Keplerian elements for approximate positions of the major planets", JPL (2006), Table 1).
EARTH_A, EARTH_E = 1.00000261, 0.01671123


def _at_rest(*degrees):
    """A start at these angles, each at rest: (q, q_dot)."""
    return [Quantity(math.radians(d)) for d in degrees], [0.0 * RATE for _ in degrees]


def double_pendulum_twins(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_lagrangian_system("Pendulum", "double pendulum", _at_rest(120.0, 120.0))
    scene.set_system_integrator("Pendulum", "rk4")
    scene.add_twin("Twin", "Pendulum", "theta_1", 1e-9)
    scene.stop_at_time(decimal("18", SECOND))


def hamiltonian_kept(scene):
    scene.set_step_size(decimal("0.05", SECOND))
    for name, method in (("Euler", "forward-euler"), ("RK4", "rk4"), ("Verlet", "stormer-verlet")):
        scene.add_lagrangian_system(name, "pendulum", _at_rest(60.0))
        scene.set_system_integrator(name, method)
    scene.stop_at_time(decimal("100", SECOND))


def brachistochrone_race(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    scene.add_lagrangian_system("Cycloid", "bead on a cycloid", _at_rest(-179.0))
    scene.set_system_integrator("Cycloid", "rk4")
    scene.add_lagrangian_system("Wire", "bead on a line", ([0.0 * METRE], [0.0 * METRE_PER_SECOND]))
    scene.add_lagrangian_system("Low on the cycloid", "bead on a cycloid", _at_rest(-60.0))
    scene.set_system_integrator("Low on the cycloid", "rk4")
    scene.stop_at_time(decimal("0.85", SECOND))


def bead_on_a_spinning_hoop(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    for name, spin in (("Slow hoop", "4"), ("Fast hoop", "6")):
        scene.add_lagrangian_system(
            name, "bead on a hoop", _at_rest(10.0), {"spin": decimal(spin, RATE)}
        )
        scene.set_system_integrator(name, "implicit-midpoint", decimal("0.0025", SECOND))
    scene.stop_at_time(decimal("5", SECOND))


def liouville_blob(scene):
    scene.set_step_size(decimal("0.0319", SECOND))
    for name, method in (("Verlet", "stormer-verlet"), ("Euler", "forward-euler")):
        scene.add_lagrangian_system(name, "pendulum", _at_rest(60.0))
        scene.set_system_integrator(name, method)
        scene.add_phase_cloud(f"{name}'s cloud", name, 0.2, 0.6, 64)
    scene.stop_at_time(decimal("3.19", SECOND))


def inverse_cube_universe(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    start = (
        [decimal("1", METRE), 0.0 * DIMENSIONLESS],
        [0.0 * METRE_PER_SECOND, decimal("1.02", RATE)],
    )
    for name, exponent in (("Newton's law, n = 2", 2.0), ("n = 2.1", 2.1)):
        scene.add_lagrangian_system(name, "central power", start, {"exponent": exponent})
        scene.set_system_integrator(name, "rk4")
    nudged = (
        [decimal("1", METRE), 0.0 * DIMENSIONLESS],
        [0.0 * METRE_PER_SECOND, decimal("1.01", RATE)],
    )
    scene.add_lagrangian_system("n = 3, nudged 1% fast", "central power", nudged, {"exponent": 3.0})
    scene.set_system_integrator("n = 3, nudged 1% fast", "rk4")
    scene.stop_at_time(decimal("15", SECOND))


def double_pendulum_sections(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    for name, degrees in (("Regular, from 10 degrees", 10.0), ("Chaotic, from 120 degrees", 120.0)):
        scene.add_lagrangian_system(name, "double pendulum", _at_rest(degrees, degrees))
        scene.set_system_integrator(name, "rk4", decimal("0.005", SECOND))
        scene.add_twin(f"Twin of the {name.split(',')[0].lower()}", name, "theta_1", 1e-9)
        cut = f"Section, {name.split(',')[0].lower()}"
        scene.add_section(cut, name, 0, 0.0, upward=True, period=2.0 * math.pi)
    scene.stop_at_time(decimal("40", SECOND))


def noether_with_a_bent_law(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    scene.bend("A5.3", 3)
    start = ([decimal("1", METRE), decimal("0", DIMENSIONLESS)],
             [0.0 * METRE_PER_SECOND, decimal("1.01", RATE)])  # fmt: skip
    scene.add_lagrangian_system("Orbit", "central power", start)
    scene.set_system_integrator("Orbit", "rk4")
    scene.stop_at_time(decimal("15", SECOND))


def _earth_start():
    """The Earth at perihelion, r = a (1 - e), at the vis-viva speed sqrt(G M (1 + e) / r)."""
    gm, au = SUN_GM.value, AU.value
    r = EARTH_A * (1.0 - EARTH_E) * au
    speed = math.sqrt(gm * (1.0 + EARTH_E) / r)
    return (
        [decimal(f"{r:.12g}", METRE), 0.0 * DIMENSIONLESS],
        [0.0 * METRE_PER_SECOND, decimal(f"{speed / r:.12g}", RATE)],
    )


def kepler_in_hamiltons_form(scene):
    scene.set_step_size(4 * DAY)
    pull = SUN_GM * decimal("1", KILOGRAM) / (AU * AU)  # G M m / a^2 at a = 1 au, in newtons
    parameters = {"pull": pull, "scale": AU, "mass": decimal("1", KILOGRAM)}
    for name, method in (("Earth, implicit midpoint", "implicit-midpoint"), ("Earth, RK4", "rk4")):
        scene.add_lagrangian_system(name, "central power", _earth_start(), parameters)
        scene.set_system_integrator(name, method)
    scene.stop_at_time(50 * 365 * DAY)


def _corner(lead_degrees, nudge=0.0):
    """A start at rest in the turning axes, on Jupiter's circle about the Sun, `lead_degrees`
    ahead of Jupiter, its distance from the Sun times (1 + nudge)."""
    a = JUPITER_DISTANCE.value
    mu = JUPITER_GM.value / (SUN_GM.value + JUPITER_GM.value)
    angle = math.radians(lead_degrees)
    r = a * (1.0 + nudge)
    x, y = r * math.cos(angle) - mu * a, r * math.sin(angle)
    return ([decimal(f"{x:.15g}", METRE), decimal(f"{y:.15g}", METRE)],
            [0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND])  # fmt: skip


def lagrange_points(scene):
    orbit = (
        2.0 * math.pi * math.sqrt(JUPITER_DISTANCE.value**3 / (SUN_GM.value + JUPITER_GM.value))
    )  # Jupiter's year in seconds, about 11.86 years
    scene.set_step_size(decimal(f"{orbit / 200:.6g}", SECOND))
    for name, start in (("At L4", _corner(60.0)), ("Tadpole, from 80 degrees", _corner(80.0)),
                        ("Near L4, 2% farther out", _corner(60.0, 0.02))):  # fmt: skip
        scene.add_lagrangian_system(name, "sun and jupiter", start)
        scene.set_system_integrator(name, "rk4")
    scene.stop_at_time(decimal(f"{40 * orbit:.6g}", SECOND))


def _lead(trajectory):
    """The lead over Jupiter, in degrees, at each logged step: the angle at the Sun from
    Jupiter to the body, the Sun at (-mu a, 0) in the turning axes."""
    a, mu = trajectory["parameters"]["distance"], trajectory["parameters"]["share"]
    return [math.degrees(math.atan2(q[1], q[0] + mu * a)) for q in trajectory["q"]]


def lagrange_evidence(scene):
    """The L4 point and the run's tadpole beside the Trojans' L4 cloud; the restricted
    problem's even split beside the clouds' counts."""
    trojans = find("TROJANS")
    point = _lead(readings.trajectory(scene, "At L4"))[-1]
    tadpole = _lead(readings.trajectory(scene, "Tadpole, from 80 degrees"))
    mean = compensated_sum(tadpole) / len(tadpole)
    cloud = trojans["The L4 cloud's mean lead over Jupiter, degrees"]
    counts = trojans["Numbered Trojans in the L4 cloud, over those in the L5 cloud"]
    return [
        ("The point L4 of the restricted problem", Quantity(point), cloud),
        ("The run's tadpole from 80 degrees, its mean lead", Quantity(mean), cloud),
        ("The restricted problem's mirror: as many at L5 as at L4", Quantity(1.0), counts),
    ]


def foucault_pantheon(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.02", SECOND))
    scene.set_planet("earth", turning=True, latitude=decimal("0.8525270170876542", DIMENSIONLESS))
    start = ([decimal("3", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 2)
    scene.add_lagrangian_system("Pantheon pendulum", "foucault pendulum", start)
    scene.set_system_integrator("Pantheon pendulum", "rk4")
    scene.stop_at_time(decimal("70", SECOND))


TIER10_PRESETS = [
    Preset(
        "DOUBLE_PENDULUM_TWINS",
        "Twin double pendulums part",
        "Two double pendulums let go at 120 degrees, one a billionth of a radian further: "
        "they move as one for seconds, then part completely.",
        double_pendulum_twins,
        focus="Pendulum",
        view="plane",
        tier=10,
    ),
    Preset(
        "HAMILTONIAN_KEPT",
        "Three integrators, one pendulum",
        "A 1 m pendulum at 60 degrees stepped every 0.05 s by forward Euler, RK4 and "
        "Stormer-Verlet: only the symplectic step keeps H in a band that does not grow.",
        hamiltonian_kept,
        focus="Verlet",
        view="plane",
        tier=10,
    ),
    Preset(
        "BRACHISTOCHRONE_RACE",
        "The quickest way down",
        "Beads race 1 m down and pi/2 m along, on a cycloid and on a straight wire: the "
        "longer cycloid wins, and a bead let go lower on it arrives at the same moment.",
        brachistochrone_race,
        focus="Cycloid",
        view="plane",
        tier=10,
    ),
    Preset(
        "BEAD_ON_A_SPINNING_HOOP",
        "A bead climbs a spinning hoop",
        "A bead on a 0.5 m hoop turned at 4 rad/s swings about the bottom; turned at "
        "6 rad/s, past 4.43175 rad/s, it climbs to swing about 56.937 degrees.",
        bead_on_a_spinning_hoop,
        focus="Fast hoop",
        view="solid",
        tier=10,
    ),
    Preset(
        "LIOUVILLE_BLOB",
        "A cloud of states keeps its area",
        "A loop of pendulum states about a release at 60 degrees, stepped at omega h = 0.1: "
        "under Stormer-Verlet it shears and keeps its area; under forward Euler it grows.",
        liouville_blob,
        focus="Verlet",
        view="plane",
        tier=10,
    ),
    Preset(
        "INVERSE_CUBE_UNIVERSE",
        "Orbits in other universes",
        "A body about a centre pulling as r^-2, r^-2.1 and r^-3: Newton's ellipse closes, "
        "the r^-2.1 orbit's axis turns 19.473 degrees a turn, and the r^-3 orbit spirals out.",
        inverse_cube_universe,
        focus="n = 2.1",
        view="plane",
        tier=10,
    ),
    Preset(
        "DOUBLE_PENDULUM_SECTIONS",
        "Chaos measured on Poincare's sections",
        "Two double pendulums, from 10 and from 120 degrees, each with a twin a billionth of a "
        "radian away and a section where the upper rod passes straight down: one traces closed "
        "curves and keeps its twin, the other scatters and loses it.",
        double_pendulum_sections,
        focus="Chaotic, from 120 degrees",
        view="systems",
        tier=10,
    ),
    Preset(
        "NOETHER_WITH_A_BENT_LAW",
        "A broken symmetry loses its law",
        "A body about a centre in a universe whose gravitation falls as r^-3: the shift in time "
        "and the turn are still symmetries, so energy and angular momentum stay, while the "
        "inverse square's hidden symmetry is gone and the eccentricity vector wanders.",
        noether_with_a_bent_law,
        focus="Orbit",
        view="systems",
        tier=10,
    ),
    Preset(
        "KEPLER_IN_HAMILTONS_FORM",
        "The Earth's orbit in Hamilton's form",
        "The Earth about the Sun as H(r, phi, p_r, p_phi), stepped every 4 days for 50 years "
        "by the implicit midpoint rule and by RK4: the symplectic step keeps H and the "
        "perihelion's direction, RK4 lets H drift.",
        kepler_in_hamiltons_form,
        focus="Earth, implicit midpoint",
        view="systems",
        tier=10,
    ),
    Preset(
        "LAGRANGE_POINTS",
        "The Sun, Jupiter and the Trojans",
        "Small bodies in the plane of the Sun and Jupiter, seen in axes turning with them: one "
        "at L4 stays, one 20 degrees ahead swings on a tadpole, set beside 10633 Trojan "
        "asteroids from JPL's catalogue.",
        lagrange_points,
        focus="Tadpole, from 80 degrees",
        view="systems",
        tier=10,
        evidence=lagrange_evidence,
    ),
    Preset(
        "FOUCAULT_PANTHEON",
        "Foucault's pendulum in the Pantheon",
        "A 28 kg bob on 67 m at 48.8462 degrees N on the turning Earth: its plane turns "
        "clockwise at the sine law, from L alone, with no Coriolis force typed.",
        foucault_pantheon,
        focus="Pantheon pendulum",
        view="systems",
        tier=10,
    ),
]
