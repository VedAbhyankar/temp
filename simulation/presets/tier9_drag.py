"""Tier 9's air drag presets: Newton's drops from St Paul's (Principia II, Prop. 40,
Exp. 13 and 14) and a skydiver beside the same fall without drag (A9.27, A9.28).

Each build function calls the Scene's public methods and nothing else. The evidence sets
three theories beside each of Newton's times: Newton's own (C_d = 1/2, air 1/860 of rain
water, his 193 1/3 inches fallen in the first second), quadratic drag with a smooth sphere's
C_d from Morrison's correlation in London's air (the run's law), and no drag at all
(Galileo's). Their times come from the engine's closed form of the fall, the time to fall h
from rest, t = (v_t / a_0) arccosh(exp(a_0 h / v_t^2)) (air_drag.AirDrag.time_to_fall),
with every range its inputs carry.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    between,
    decimal,
    sqrt,
)
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier9_oscillation.air_drag import AirDrag
from engine.tier9_oscillation.units import DENSITY, VISCOSITY
from simulation.data import Measurement
from simulation.datasets import find
from simulation.datasets.sound import SOUND
from simulation.datasets.st_pauls import AIR_GLOBES, BLADDERS, MERCURY_GLOBES
from simulation.presets.bounce_drag import sphere_drag_coefficient
from simulation.presets.preset import Preset

M, MS = METRE, METRE_PER_SECOND
DATA = find("ST_PAULS").measurements
GRAIN = decimal("0.00006479891", KILOGRAM)  # exact since 1959 (the troy grain of 1710 kept)
INCH = decimal("0.0254", M)  # exact since 1959
FOOT = 12.0 * INCH
DOME = 220.0 * FOOT  # Exp. 13, "220 English feet"
LANTERN = 272.0 * FOOT  # Exp. 14
GROUND_PULL = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)  # the planet's pull at the ground

# The air of London in June 1710 and July 1719, unrecorded: dry air of 1.2929 kg/m^3 at 0 C
# and 760 mm of mercury (CRC, dataset SOUND) taken by the gas law to 15 to 25 C and 990 to
# 1030 hPa, rho = 1.2929 (p / 1013.25) (273.15 / T): a chosen span, held as a range.
DRY_AIR = SOUND["dry air at 0 C and 760 mm Hg, density"].value
LOW_AIR = (
    DRY_AIR
    * (decimal("990", DIMENSIONLESS) / decimal("1013.25", DIMENSIONLESS))
    * (decimal("273.15", DIMENSIONLESS) / decimal("298.15", DIMENSIONLESS))
)
HIGH_AIR = (
    DRY_AIR
    * (decimal("1030", DIMENSIONLESS) / decimal("1013.25", DIMENSIONLESS))
    * (decimal("273.15", DIMENSIONLESS) / decimal("288.15", DIMENSIONLESS))
)
LONDON_AIR = between(LOW_AIR, HIGH_AIR)
RUN_AIR = Quantity(LONDON_AIR.value, DENSITY)  # the run's air: the span's middle
AIR_VISCOSITY = decimal("0.0000182", VISCOSITY)  # air near 20 C; it sets Re alone
LOWEST_RE = 1.0e4  # the falls' Reynolds numbers lie above this once the drag matters

# Newton's constants: water 16600 grains in a globe of 5 inches (Exp. 13), air 1/860 of it,
# and 193 1/3 inches fallen in the first second in vacuo, g = 2 x 193 1/3 in/s^2.
NEWTON_WATER = 16600.0 * GRAIN / ((PI / 6.0) * (5.0 * INCH) ** 3)
NEWTON_AIR = NEWTON_WATER / 860.0
NEWTON_G = decimal("386.6666666666667", DIMENSIONLESS) * INCH / (SECOND * SECOND)
NEWTON_C_D = decimal("0.5", DIMENSIONLESS)  # Prop. 38: 8/3 of the diameter, C_d = 1/2
GALILEO = "no drag: the air's lift alone (Galileo's fall, the lift added)"
NEWTONS = "Newton's theory: C_d = 1/2, air 1/860 of water, his g"
QUADRATIC = "quadratic drag: Morrison's C_d, London's air 1.16 to 1.25 kg/m^3"


class Globe:
    """A sphere as Newton records it: its weight in grains (weighed in air), its diameter in
    inches; its volume, cross-section, and true mass in air of density rho (the weight read
    in air plus the air it displaces, as Newton's "weight in vacuo")."""

    def __init__(self, grains, inches):
        self.weighed = decimal(grains, DIMENSIONLESS) * GRAIN
        self.diameter = decimal(inches, DIMENSIONLESS) * INCH
        self.area = 0.25 * PI * self.diameter * self.diameter
        self.volume = (PI / 6.0) * self.diameter**3

    def mass(self, rho):
        return self.weighed + rho * self.volume

    def drag(self, c_d, rho):
        return AirDrag(c_d, self.area, self.diameter, rho, AIR_VISCOSITY)

    def morrison(self, rho, pull, height):
        """C_d from Morrison's correlation over the fall's Reynolds numbers, from LOWEST_RE up
        to the greatest the fall reaches, as a range; the nominal at that greatest (A9.27).
        The greatest speed lies below both the terminal speed and the free fall's
        sqrt(2 g h) at the ground; a heavy globe's lies far below its terminal speed."""
        c_d = Quantity(0.42, DIMENSIONLESS)
        for _ in range(4):  # the terminal speed and its C_d, to a fixed point
            terminal = self.drag(c_d, rho).terminal_speed(self.weighed * pull)
            fastest = min(terminal.value, math.sqrt(2.0 * pull.value * height.value))
            top = rho.value * fastest * self.diameter.value / AIR_VISCOSITY.value
            c_d = Quantity(sphere_drag_coefficient(top), DIMENSIONLESS)
        span = [sphere_drag_coefficient(LOWEST_RE * (top / LOWEST_RE) ** (k / 50.0))
                for k in range(51)] if top > LOWEST_RE else [c_d.value]  # fmt: skip
        return c_d, between(Quantity(min(span)), Quantity(max(span)))

    def time(self, theory, height):
        """The time to fall `height` from rest by one theory's closed form, with its ranges."""
        if theory == NEWTONS:
            drag = self.drag(NEWTON_C_D, NEWTON_AIR)
            mass = self.mass(NEWTON_AIR)
            return drag.time_to_fall(mass, self.weighed * NEWTON_G, height)
        pull = between(GROUND_PULL, EARTH_GM / ((EARTH_RADIUS + height) ** 2))
        if theory == GALILEO:
            return AirDrag(Quantity(0.0), self.area, self.diameter, LONDON_AIR,
                           AIR_VISCOSITY).time_to_fall(self.mass(LONDON_AIR),
                                                       self.weighed * pull, height)  # fmt: skip
        _, span = self.morrison(RUN_AIR, GROUND_PULL, height)
        mass = self.mass(LONDON_AIR)
        return self.drag(span, LONDON_AIR).time_to_fall(mass, self.weighed * pull, height)


def _drop(scene, name, globe, x, top):
    """A globe let go at rest `top` above the ground with its drag and the air's lift."""
    body = scene.add_body(name, Vector2(x, top), Vector2(0.0 * MS, 0.0 * MS),
                          globe.mass(RUN_AIR))  # fmt: skip
    c_d, _ = globe.morrison(RUN_AIR, GROUND_PULL, top)
    scene.set_air_drag(body.id, c_d, globe.area, globe.diameter, RUN_AIR, AIR_VISCOSITY)
    lift = RUN_AIR * globe.volume * GROUND_PULL  # Archimedes: the weight of the air displaced
    scene.set_force(body.id, "The air's lift", Vector2(Quantity(0.0, NEWTON), lift))
    scene.watch_arrival(body.id, -1.0 * top, axis=1)
    return body


def newtons_drops_from_st_pauls(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_planet("earth")
    for n, ((grains, inches, _, _), (m_grains, m_inches, _, _, _)) in enumerate(
        zip(AIR_GLOBES, MERCURY_GLOBES), 1
    ):
        x = decimal(str(n), M)
        _drop(scene, f"Air globe {n}, {grains} grains", Globe(grains, inches), x, DOME)
        _drop(scene, f"Mercury globe {n}, {m_grains} grains", Globe(m_grains, m_inches),
              x + decimal("0.3", M), DOME)  # fmt: skip
    scene.stop_at_time(decimal("9", SECOND))


def _lag(n):
    """The measured lag of air globe n behind its quicksilver partner, the two let go by one
    table, sigma the two readings' added in quadrature."""
    air = DATA[f"Exp. 13, air globe {n}, time of falling"]
    mercury = DATA[f"Exp. 13, mercury globe {n}, time of falling"]
    sigma = sqrt(air.sigma * air.sigma + mercury.sigma * mercury.sigma)
    return Measurement(f"Exp. 13, pair {n}: the air globe's lag behind the quicksilver",
                       air.value - mercury.value, sigma, air.source,
                       note="both let go by the hinged table, so its delay cancels as far as "
                       "it held both alike; Newton says the larger globes lay on it longer",
                       basis="maximum")  # fmt: skip


def st_pauls_evidence(scene):
    rows = []
    for n, ((grains, inches, _, _), (m_grains, m_inches, _, _, _)) in enumerate(
        zip(AIR_GLOBES, MERCURY_GLOBES), 1
    ):
        air, mercury = Globe(grains, inches), Globe(m_grains, m_inches)
        for theory in (NEWTONS, QUADRATIC, GALILEO):
            rows.append((theory, air.time(theory, DOME) - mercury.time(theory, DOME), _lag(n)))
    return rows


def newtons_bladders_from_the_lantern(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_planet("earth")
    for n, (grains, inches, _) in enumerate(BLADDERS, 1):
        _drop(scene, f"Bladder {n}, {grains} grains", Globe(grains, inches),
              decimal(str(n), M), LANTERN)  # fmt: skip
    _drop(scene, "Leaden globe, 2 lb troy", Globe("11520", LEAD_INCHES), decimal("0", M),
          LANTERN)  # fmt: skip
    scene.stop_at_time(decimal("24", SECOND))


# The leaden globe, "about 2 pounds troy" (11520 grains), its diameter not recorded: a solid
# lead sphere of 11340 kg/m^3 (CRC, near 20 C), d = (6 m / (pi rho))^(1/3), in inches.
LEAD_INCHES = f"{(6.0 * 11520 * 64.79891e-6 / (math.pi * 11340.0)) ** (1 / 3) / 0.0254:.3f}"


def bladder_evidence(scene):
    rows = []
    for n, (grains, inches, _) in enumerate(BLADDERS, 1):
        bladder = Globe(grains, inches)
        measured = DATA[f"Exp. 14, bladder {n}, mean time of falling"]
        for theory in (NEWTONS, QUADRATIC, GALILEO):
            rows.append((theory, bladder.time(theory, LANTERN), measured))
    return rows


# --- a skydiver, belly to earth, beside the same fall in a vacuum --------------------------

SKYDIVER_MASS = decimal("80", KILOGRAM)  # chosen: a jumper with kit
SKY_AIR = decimal("1.2", DENSITY)  # chosen: air near the ground at 15 to 20 C
SKY_TERMINAL = decimal("55", MS)  # the Physics Factbook's four sources, 53 to 56 m/s
# C_d A chosen to give 55 m/s in this air: C_d A = 2 m g / (rho v_t^2) = 0.43 m^2; a body
# with arms and legs spread shows about 0.7 m^2 to the flow, so C_d is about 0.6.
SKY_LENGTH = decimal("1.7", M)  # the body's length across the flow, for Re only
SKY_AREA = decimal("0.7", M * M)  # chosen: a spread body's cross-section


def skydiver_drag_coefficient():
    return 2.0 * SKYDIVER_MASS * GROUND_PULL / (SKY_AIR * SKY_TERMINAL * SKY_TERMINAL * SKY_AREA)


def skydiver_and_free_fall(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_planet("earth")
    top = decimal("4000", M)
    still = Vector2(0.0 * MS, 0.0 * MS)
    jumper = scene.add_body("Skydiver, belly to earth", Vector2(decimal("0", M), top), still,
                            SKYDIVER_MASS)  # fmt: skip
    scene.set_air_drag(jumper.id, skydiver_drag_coefficient(), SKY_AREA, SKY_LENGTH, SKY_AIR,
                       AIR_VISCOSITY)  # fmt: skip
    scene.add_body("The same jumper in a vacuum", Vector2(decimal("20", M), top), still,
                   SKYDIVER_MASS)  # fmt: skip
    scene.watch_velocity(jumper.id, decimal("-54.45", MS), axis=1)  # 99% of v_t, downward
    scene.stop_at_time(decimal("20", SECOND))


def _preset(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="plane", tier=9,
                  evidence=evidence, shows=("velocity", "forces"))  # fmt: skip


TIER9_DRAG_PRESETS = [
    _preset(
        "NEWTONS_DROPS_FROM_ST_PAULS",
        "Newton's globes from the dome of St Paul's, 1710",
        "Six glass globes of air, about 5 inches across, and six of quicksilver fall 220 ft "
        "together; the air globes lag by 3.6 to 4.5 s, as quadratic drag gives them, near "
        "terminal speeds of 9 to 10 m/s.",
        newtons_drops_from_st_pauls,
        "Air globe 5, 483 grains",
        evidence=st_pauls_evidence,
    ),
    _preset(
        "NEWTONS_BLADDERS_FROM_THE_LANTERN",
        "Desaguliers's bladders from the lantern, 1719",
        "Five dried hogs' bladders about 5 inches across fall 272 ft in 17 to 23 s beside a "
        "2 lb leaden globe that takes about 4.2 s.",
        newtons_bladders_from_the_lantern,
        "Bladder 1, 128 grains",
        evidence=bladder_evidence,
    ),
    _preset(
        "SKYDIVER_REACHES_TERMINAL_SPEED",
        "A skydiver reaches terminal speed",
        "An 80 kg jumper, belly to earth, nears 55 m/s within about 15 s, while the same "
        "jumper in a vacuum passes 190 m/s in 20 s.",
        skydiver_and_free_fall,
        "Skydiver, belly to earth",
    ),
]
