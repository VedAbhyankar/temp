"""Tier 13b's presets: bodies near the speed of light, their clocks, and the measurements.

Bertozzi's electrons, the spec's electron through a megavolt and Newton's beside it, muons
kept at γ = 29.33 and muons falling from Mount Washington, two balls that stick and weigh
more, a year at one g, a GPS clock's speed, and Mr Tompkins's town with light at 10 m/s.
Each build function calls the Scene's public methods and nothing else.
"""

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    between,
    decimal,
    sqrt,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation.units import EARTH_GM
from physics.electromagnetism.charge.units import (
    ELECTRON_MASS,
    ELEMENTARY_CHARGE,
    VOLT,
    VOLT_PER_METRE,
)
from physics.relativity.special import dynamics, lorentz
from mathematics.special import hyperbolic as functions
from mathematics.geometry.spacetime import C
from simulation.spacetime import relativity as relativistic
from simulation.datasets.particles import PARTICLES
from simulation.datasets.relativity import (
    BERTOZZI_CALORIMETER_RUNS_MEV,
    BERTOZZI_ENERGIES_MEV,
    BERTOZZI_FLIGHT_PATH,
    RELATIVITY,
)
from simulation.presets.preset import Preset

ZERO = 0.0 * METRE
STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
NO_ACCELERATION = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)
EAST = Vector2(decimal("1", DIMENSIONLESS), decimal("0", DIMENSIONLESS))
MEV = decimal("1e6", VOLT) * ELEMENTARY_CHARGE  # a megaelectronvolt, in joules
MUON_MASS = decimal("1.883531627e-28", KILOGRAM)  # CODATA 2018
MUON_LIFE = decimal("2.1969803e-6", SECOND)  # MuLan 2013, at rest
YEAR = decimal("31557600", SECOND)  # a Julian year, 365.25 days
DAY = decimal("86400", SECOND)


def speed(fraction):
    """A velocity along x, a fraction of the speed of light."""
    return Vector2(decimal(fraction, DIMENSIONLESS) * C, 0.0 * METRE_PER_SECOND)


def velocity_of_kinetic_energy(energy, mass):
    """The velocity along x of a body of this rest mass and kinetic energy."""
    return lorentz.velocity(dynamics.proper_velocity_of_kinetic_energy(energy, mass, EAST))


def velocity_of_gamma(gamma):
    """The velocity along x with Lorentz factor γ: |u| = c √((γ - 1)(γ + 1))."""
    u = C * sqrt((gamma - 1.0) * (gamma + 1.0))
    return lorentz.velocity(Vector2(u, 0.0 * METRE_PER_SECOND))


# --- Bertozzi's electrons -------------------------------------------------------------------


def electrons_at_the_ultimate_speed(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-10", SECOND))
    scene.set_relativity(True)
    for lane, energy in enumerate(BERTOZZI_ENERGIES_MEV):
        electron = scene.add_body(
            f"{energy} MeV",
            Vector2(ZERO, decimal(str(lane), METRE) * 0.1),
            velocity_of_kinetic_energy(decimal(energy, DIMENSIONLESS) * MEV, ELECTRON_MASS),
            ELECTRON_MASS,
        )
        scene.watch_position(electron.id, decimal("8.4", METRE), axis=0)
    scene.stop_at_time(decimal("33e-9", SECOND))


PATH = decimal(BERTOZZI_FLIGHT_PATH, METRE)
LINAC_FIRST_SECTION = decimal("1", METRE)  # p. 554: "the first section of the Linac (about 1 m)"


def newton_speed(energy):
    """Newton's speed for kinetic energy K: v = √(2K/m)."""
    return sqrt(2.0 * energy / ELECTRON_MASS)


def flight_time_windows(speeds):
    """The flight time over 8.4 m each run allows, given the speed at each run's energy.

    Runs a to c coast at the energy the Van de Graaff gave (the Linac off, p. 553-554): 8.4/v.
    Run d left the Van de Graaff at 1.5 MeV and gained 3 MeV in the Linac's first metre, so
    the electron moved at least at v(1.5) there and at v(4.5) after: the time lies between
    8.4/v(4.5) and 1/v(1.5) + 7.4/v(4.5). Run e gained energy over most of the path, from
    1.5 to 15 MeV, so its speed lay between v(1.5) and v(15): between 8.4/v(15) and 8.4/v(1.5).
    Speed grows with energy under both theories, so each window holds the run's time."""
    coasting = [PATH / v for v in speeds[:3]]
    rest_of_path = PATH - LINAC_FIRST_SECTION
    run_d = between(PATH / speeds[3], LINAC_FIRST_SECTION / speeds[2] + rest_of_path / speeds[3])
    run_e = between(PATH / speeds[4], PATH / speeds[2])
    return coasting + [run_d, run_e]


def bertozzi_evidence(scene):
    """Each run's flight time, Einstein's from the scene's electrons and Newton's from
    v = √(2K/m), beside Table I; then the calorimeter's energy per electron beside e V, the
    work of the field whatever the speed, and beside Newton's ½ m v² at the timed speed."""
    einstein = flight_time_windows([obj.particle.v.magnitude() for obj in scene.objects()])
    newton = flight_time_windows(
        [newton_speed(decimal(energy, DIMENSIONLESS) * MEV) for energy in BERTOZZI_ENERGIES_MEV]
    )
    rows = []
    for energy, mine, his in zip(BERTOZZI_ENERGIES_MEV, einstein, newton):
        measured = RELATIVITY[f"Bertozzi flight time at {energy} MeV"]
        rows.append(("Einstein: 8.4 m / v, γ = 1 + K/(m c^2)", mine, measured))
        rows.append(("Newton: 8.4 m / v, v = √(2K/m)", his, measured))
    for run in BERTOZZI_CALORIMETER_RUNS_MEV:
        heat = RELATIVITY[f"Bertozzi calorimetric energy per electron in MeV, {run} MeV setting"]
        work = decimal(run, DIMENSIONLESS)  # e V in MeV, the setting's
        rows.append(("e V: the field's work, whatever the speed", work, heat))
        timed = RELATIVITY[f"Bertozzi flight time at {run} MeV"].range  # A0.40: 3σ either side
        v = PATH / timed
        rows.append(("Newton: ½ m v^2 at the timed speed", 0.5 * ELECTRON_MASS * v * v / MEV, heat))
    return rows


# --- the spec's electron, under Einstein and under Galileo ------------------------------------

FIELD = decimal("1e6", VOLT_PER_METRE)  # 1 MV/m between the plates


def electron_through_a_megavolt(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-11", SECOND))
    scene.set_relativity(True)
    electron = scene.add_body("Electron", Vector2(ZERO, ZERO), STILL, ELECTRON_MASS)
    scene.set_force(
        electron.id, "e E", Vector2(ELEMENTARY_CHARGE * FIELD, 0.0 * (ELEMENTARY_CHARGE * FIELD))
    )
    out = scene.watch_position(electron.id, decimal("1", METRE), axis=0)
    scene.stop_when(out)


def galileos_universe(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-11", SECOND))
    electron = scene.add_body("Electron", Vector2(ZERO, ZERO), STILL, ELECTRON_MASS)
    scene.set_force(
        electron.id, "e E", Vector2(ELEMENTARY_CHARGE * FIELD, 0.0 * (ELEMENTARY_CHARGE * FIELD))
    )
    scene.watch_velocity(electron.id, C, axis=0)
    out = scene.watch_position(electron.id, decimal("1", METRE), axis=0)
    scene.stop_when(out)


def michelson_morley_evidence(scene):
    """Galileo's ether makes the arms' round trips differ by 2 L (γ^2 - γ); turning through a
    right angle reverses the difference, and the fringes move 4 D (γ^2 - γ) ≈ 2 D β^2. Lorentz's
    transformation moves them by none (D = 2 × 10^7 wavelengths, β = 10^-4)."""
    bound = RELATIVITY["fringe shift on turning through a right angle"]
    wavelengths = decimal("2e7", DIMENSIONLESS)
    g = lorentz.gamma_of_speed(decimal("1e-4", DIMENSIONLESS) * C)
    galileo = 4.0 * wavelengths * g * (g - 1.0)
    return [
        ("Galileo's ether: 4 D (γ^2 - γ)", galileo, bound),
        ("Lorentz's transformation: no shift", 0.0 * galileo, bound),
    ]


# --- Michelson and Morley's interferometer ----------------------------------------------------

ARM = RELATIVITY["light path in each arm"].value  # D, "about eleven meters"
WAVELENGTHS = decimal("2e7", DIMENSIONLESS)  # "or 2 x 10^7 wave-lengths of yellow light"
ETHER_WIND = decimal("1e-4", DIMENSIONLESS)  # their v/V, the Earth's orbital speed over light's


def michelson_and_morley(scene):
    """The interferometer in the frame where light runs at c both ways, the ether's frame of
    1887: the apparatus moves through it at 10^-4 c. Each arm is a light clock (A13.28). The
    arm across is 11 m; one arm along is 11 m/γ in this frame, its rest length 11 m (Lorentz
    and FitzGerald's contraction, Einstein's transformation); the other along is 11 m in this
    frame, the rigid arm the ether theory of 1887 assumed."""
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-9", SECOND))
    scene.set_relativity(True)
    wind = Vector2(ETHER_WIND * C, 0.0 * METRE_PER_SECOND)
    gamma = lorentz.gamma_of_speed(ETHER_WIND * C)
    scene.add_light_clock("Arm across", Vector2(ZERO, ZERO), Vector2(ZERO, ARM), wind)
    scene.add_light_clock("Arm along, contracted", Vector2(ZERO, decimal("15", METRE)),
                          Vector2(ARM / gamma, ZERO), wind)  # fmt: skip
    scene.add_light_clock("Arm along, rigid", Vector2(ZERO, decimal("20", METRE)),
                          Vector2(ARM, ZERO), wind)  # fmt: skip
    scene.stop_at_time(decimal("250e-9", SECOND))


def fringe_shift(scene, along):
    """Turning the interferometer through a right angle swaps the arms, so the fringes move by
    twice the path difference between them, in wavelengths: 2 c (T_along - T_across)/λ with
    λ = D/(2 x 10^7)."""
    across = scene.light_clock("Arm across").tick
    return 2.0 * C * (scene.light_clock(along).tick - across) * WAVELENGTHS / ARM


def interferometer_evidence(scene):
    rows = []
    for label in ("fringe shift on turning through a right angle",
                  "fringe shift on turning through a right angle, probably"):  # fmt: skip
        bound = RELATIVITY[label]
        rigid = fringe_shift(scene, "Arm along, rigid")
        rows.append(("The ether of 1887, rigid arms: 2 c ΔT/λ", rigid, bound))
        rows.append(("Lorentz and Einstein, the arm contracted: 2 c ΔT/λ",
                     fringe_shift(scene, "Arm along, contracted"), bound))  # fmt: skip
    return rows


# --- muons ------------------------------------------------------------------------------------


def muons_at_gamma_29(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.5e-6", SECOND))
    scene.set_relativity(True)
    gamma = RELATIVITY["Lorentz factor of the stored muons"].value
    muon = scene.add_body("Muon", Vector2(ZERO, ZERO), velocity_of_gamma(gamma), MUON_MASS)
    scene.set_lifetime(muon.id, MUON_LIFE)
    one_life = scene.watch_proper_time(muon.id, MUON_LIFE)
    scene.stop_when(one_life)


def storage_ring_evidence(scene):
    (watch,) = scene.watches()
    moment = scene.calculator_moments(watch)[0][0] if scene.calculator_moments(watch) else None
    if moment is None:
        gamma = RELATIVITY["Lorentz factor of the stored muons"].value
        moment = gamma * MUON_LIFE
    return [
        ("Einstein: γ τ0", moment, RELATIVITY["positive muon's mean life in the ring"]),
        ("Einstein: γ τ0", moment, RELATIVITY["negative muon's mean life in the ring"]),
        ("Newton: one clock, τ0", MUON_LIFE, RELATIVITY["positive muon's mean life in the ring"]),
    ]


def mount_washington_muons(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-8", SECOND))
    scene.set_relativity(True)
    height = RELATIVITY["height of the summit station above the sea-level one"].value
    down = Vector2(0.0 * METRE_PER_SECOND, decimal("-0.9952", DIMENSIONLESS) * C)
    muon = scene.add_body("Muon", Vector2(ZERO, height), down, MUON_MASS)
    scene.set_lifetime(muon.id, MUON_LIFE)
    sea = scene.watch_position(muon.id, 0.0 * METRE, axis=1)
    scene.stop_when(sea)


def mount_washington_evidence(scene):
    """The share of the summit's muons that reach the sea, and the dilation factor, beside
    Frisch and Smith's. Einstein's share is the scene's muon's survival, e^(-τ/τ0) with τ its
    own clock at the sea; Newton's is e^(-t/τ0) with t the ground's time; Frisch and Smith's
    own prediction of 1963 is exp(-1907 m/(γ c τ)), their p. 355, at their effective γ = 8.4 ± 2
    (a spread they call 'essentially only guessed at', taken as a range) and τ = 2.211 μs."""
    share = RELATIVITY["share of the summit's muons reaching sea level"]
    muon = scene.objects()[0]
    height = RELATIVITY["height of the summit station above the sea-level one"].value
    fall = height / (decimal("0.9952", DIMENSIONLESS) * C)  # the ground's time for the fall
    their_tau = RELATIVITY["muon mean life at rest used by Frisch and Smith"].value
    effective = between(decimal("6.4", DIMENSIONLESS), decimal("10.4", DIMENSIONLESS))
    theirs = functions.exp(-height / (effective * C * their_tau))
    factor = RELATIVITY["time dilation factor of muons from Mount Washington"]
    gamma = lorentz.gamma_of_speed(decimal("0.9952", DIMENSIONLESS) * C)
    return [
        ("Einstein: e^(-τ/τ0), the muon's own clock", scene.survival(muon.id), share),
        ("Frisch and Smith, 1963: exp(-h/(γ c τ)), γ = 8.4 ± 2", theirs, share),
        ("Newton: e^(-t/τ0), one clock", functions.exp(-fall / MUON_LIFE), share),
        ("Einstein: γ at 0.9952 c", gamma, factor),
        ("Newton: one clock, a factor of 1", decimal("1", DIMENSIONLESS), factor),
    ]


# --- collisions -------------------------------------------------------------------------------


def heavier_when_stuck(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-10", SECOND))
    scene.set_relativity(True)
    scene.set_collisions("stick")
    one, radius = decimal("1", KILOGRAM), decimal("0.1", METRE)
    scene.add_body("Left", Vector2(decimal("-1", METRE), ZERO), speed("0.6"), one, radius=radius)
    scene.add_body("Right", Vector2(decimal("1", METRE), ZERO), speed("-0.6"), one, radius=radius)
    scene.stop_at_time(decimal("10e-9", SECOND))


def fast_ball_sticks_to_one_at_rest(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-10", SECOND))
    scene.set_relativity(True)
    scene.set_collisions("stick")
    one, radius = decimal("1", KILOGRAM), decimal("0.1", METRE)
    scene.add_body("Moving", Vector2(decimal("-1", METRE), ZERO), speed("0.6"), one, radius=radius)
    scene.add_body("Resting", Vector2(ZERO, ZERO), STILL, one, radius=radius)
    scene.stop_at_time(decimal("10e-9", SECOND))


# --- clocks -----------------------------------------------------------------------------------


def light_clock(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-10", SECOND))
    scene.set_relativity(True)
    across = Vector2(ZERO, decimal("1", METRE))
    scene.add_light_clock("At rest", Vector2(ZERO, ZERO), across, STILL)
    scene.add_light_clock("At 0.6 c", Vector2(ZERO, decimal("2", METRE)), across, speed("0.6"))
    moving_mirror = scene.objects()[2]
    six_ticks_at_rest = decimal("12", METRE) / C  # six round trips of 2 m at c
    scene.watch_proper_time(moving_mirror.id, six_ticks_at_rest)
    scene.stop_at_time(decimal("55e-9", SECOND))


def barn_and_pole(scene):
    """A pole 20 m long at rest, moving at γ = 2, and a barn 10 m long: its two ends are two
    bodies, a rigid pole being refused (A13.14). The doors shut at the moment the barn's frame
    has the pole inside, two named events, read in the pole's frame by the slider."""
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-9", SECOND))
    scene.set_relativity(True)
    gamma, barn = decimal("2", DIMENSIONLESS), decimal("10", METRE)
    v = velocity_of_gamma(gamma)
    scene.add_object("Near door", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
    scene.add_object("Far door", Vector2(barn, ZERO), STILL, NO_ACCELERATION)
    contracted = decimal("20", METRE) / gamma  # A13.4: the pole's length in the barn's frame
    rear = scene.add_object("Pole's rear", Vector2(-contracted, ZERO), v, NO_ACCELERATION)
    front = scene.add_object("Pole's front", Vector2(ZERO, ZERO), v, NO_ACCELERATION)
    inside = barn / v[0]  # the front reaches the far door as the rear reaches the near one
    scene.add_event("Near door shuts", inside, Vector2(ZERO, ZERO))
    scene.add_event("Far door shuts", inside, Vector2(barn, ZERO))
    # A13.14: had the far door stayed shut, the front stops there; the earliest the rear can
    # hear of it is by light run back along the pole, meeting the rear after barn/(c + v).
    heard = barn / (C + v[0])
    scene.add_event("Rear first hears", inside + heard, Vector2(heard * v[0], ZERO))
    scene.watch_position(rear.id, ZERO, axis=0)
    scene.watch_position(front.id, barn, axis=0)
    scene.stop_at_time(decimal("60e-9", SECOND))


TURN = decimal("0.1", DIMENSIONLESS) * YEAR  # the turnaround's length in the home frame


def twin_paradox(scene):
    """Out at 0.8 c, a turnaround of 0.1 year at a steady proper acceleration that carries the
    proper velocity from +4c/3 to -4c/3 (du/dt = α, so α = (8/3) c/T), and home at 0.8 c."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", DIMENSIONLESS) * YEAR)
    scene.set_relativity(True)
    home = scene.add_object("Home twin", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
    traveller = scene.add_object("Travelling twin", Vector2(ZERO, ZERO), speed("0.8"),
                                 NO_ACCELERATION)  # fmt: skip
    brake = Vector2(decimal("-8", DIMENSIONLESS) * C / (3.0 * TURN), 0.0 * METRE_PER_SECOND_SQUARED)
    start_turn = decimal("5", DIMENSIONLESS) * YEAR - 0.5 * TURN
    scene.schedule_acceleration(traveller.id, start_turn, brake, until=start_turn + TURN)
    scene.watch_proper_time(traveller.id, decimal("3", DIMENSIONLESS) * YEAR)
    scene.stop_at_time(decimal("10", DIMENSIONLESS) * YEAR)


def one_g_for_a_year(scene):
    scene.set_axes(2)
    scene.set_step_size(0.25 * DAY)
    scene.set_relativity(True)
    g = Vector2(decimal("9.82022", METRE_PER_SECOND_SQUARED), 0.0 * METRE_PER_SECOND_SQUARED)
    ship = scene.add_object("Ship", Vector2(ZERO, ZERO), STILL, g)
    scene.add_object("Earth", Vector2(ZERO, decimal("1e14", METRE)), STILL, NO_ACCELERATION)
    scene.watch_proper_time(ship.id, 0.5 * YEAR)
    scene.stop_at_time(YEAR)


EARTH_RADIUS = RELATIVITY["Earth's equatorial radius in WGS-84"].value  # a1
NTS2_RADII = decimal("4.2", DIMENSIONLESS)  # Ashby: NTS-2's clock "at 4.2 earth radii"


def gps_clock(scene):
    """A GPS satellite's clock and NTS-2's, each at its circular orbit's speed √(G M/a), and a
    clock at rest; the clocks run at the rate their speed sets (A13.29)."""
    scene.set_axes(2)
    scene.set_step_size(decimal("60", SECOND))
    scene.set_relativity(True)
    orbit = RELATIVITY["GPS orbit's semi-major axis"].value
    v = Vector2(sqrt(EARTH_GM / orbit), 0.0 * METRE_PER_SECOND)
    scene.add_object("Satellite clock", Vector2(ZERO, orbit), v, NO_ACCELERATION)
    scene.add_object("Ground clock", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
    nts2 = NTS2_RADII * EARTH_RADIUS
    w = Vector2(sqrt(EARTH_GM / nts2), 0.0 * METRE_PER_SECOND)
    scene.add_object("NTS-2 clock", Vector2(ZERO, -nts2), w, NO_ACCELERATION)
    scene.stop_at_time(DAY)


def gps_evidence(scene):
    """NTS-2's clock rate over the ground's, 1977, beside three predictions: the speed's part
    alone, -G M/(2 a c^2), Tier 13b's; that part with the height's part the scene leaves out
    (A13.29), G M (1/a1 - 1/a)/c^2; and general relativity's, as Ashby quotes it. "4.2 earth
    radii" is read as 4.15 to 4.25, the range its last digit allows."""
    measured = RELATIVITY["NTS-2 clock's rate over clocks on the ground"]
    radius = between(decimal("4.15", DIMENSIONLESS), decimal("4.25", DIMENSIONLESS)) * EARTH_RADIUS
    speed = -EARTH_GM / (2.0 * radius * C * C)
    height = relativistic.gravity_left_out(EARTH_GM, radius, EARTH_RADIUS)
    einstein = RELATIVITY["general relativity's predicted rate for NTS-2"].value
    return [
        ("Tier 13b, the speed alone: -G M/(2 a c^2)", speed, measured),
        ("The speed and the height left out (A13.29)", speed + height, measured),
        ("General relativity, as Ashby quotes it", einstein, measured),
    ]


def mr_tompkins_town(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_relativity(True)
    scene.set_speed_of_light(decimal("10", METRE_PER_SECOND))
    cruise = Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
    scene.add_object("Cyclist", Vector2(ZERO, decimal("2", METRE)), cruise, NO_ACCELERATION)
    scene.add_object("Walker", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
    push = Vector2(decimal("1", METRE_PER_SECOND_SQUARED), 0.0 * METRE_PER_SECOND_SQUARED)
    scene.add_object("Rider", Vector2(ZERO, decimal("4", METRE)), STILL, push)
    scene.stop_at_time(decimal("10", SECOND))


def _preset(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="plane", tier="13b",
                  evidence=evidence)  # fmt: skip


TIER13B_PRESETS = [
    _preset(
        "ELECTRONS_AT_THE_ULTIMATE_SPEED",
        "Bertozzi's electrons never pass c",
        "Electrons of 0.5 to 15 MeV cross 8.4 m in 32.5 to 28.0 ns: thirty times the energy "
        "buys a speed 16% higher, levelling at c, as Bertozzi timed them in 1964.",
        electrons_at_the_ultimate_speed,
        "15 MeV",
        bertozzi_evidence,
    ),
    _preset(
        "ELECTRON_THROUGH_A_MEGAVOLT",
        "An electron through a megavolt stays below c",
        "The spec's trigger in Einstein's mechanics: 1 MV/m pushes an electron 1 m and it "
        "leaves at 0.941 c with 1 MeV, its momentum grown by e E t.",
        electron_through_a_megavolt,
        "Electron",
    ),
    _preset(
        "GALILEOS_UNIVERSE",
        "Galileo's universe: an electron passes c",
        "A what if: Newton's mechanics kept at every speed. The same electron reaches c after "
        "1.70 ns and leaves the field at 1.98 c; Michelson and Morley's fringes would have moved.",
        galileos_universe,
        "Electron",
        michelson_morley_evidence,
    ),
    _preset(
        "MICHELSON_AND_MORLEY",
        "Michelson and Morley's interferometer",
        "Two arms of 11 m moving at 10⁻⁴ c through the frame where light runs at c both ways: "
        "rigid, the arms differ by 0.4 fringe on turning; contracted, by none. Michelson and "
        "Morley saw under 0.02 in 1887.",
        michelson_and_morley,
        "Arm along, contracted: first mirror",
        interferometer_evidence,
    ),
    _preset(
        "MUONS_AT_GAMMA_29",
        "Muons at γ = 29.33 live 29 times longer",
        "A muon's clock reaches its mean life of 2.197 μs when the lab's reads 64.44 μs, as "
        "the CERN storage ring measured in 1977.",
        muons_at_gamma_29,
        "Muon",
        storage_ring_evidence,
    ),
    _preset(
        "MOUNT_WASHINGTON_MUONS",
        "Muons from Mount Washington reach the sea",
        "Muons at 0.9952 c fall 1907 m in 6.39 μs of the ground's time and 0.626 μs of their "
        "own: three quarters survive, where one clock would leave one in eighteen.",
        mount_washington_muons,
        "Muon",
        mount_washington_evidence,
    ),
    _preset(
        "HEAVIER_WHEN_STUCK",
        "Two balls that stick weigh 2.5 kg",
        "Two 1 kg balls meet head-on at 0.6 c and stick: the 4-momentum kept, the pair is at "
        "rest with a rest mass of 2.5 kg, the kinetic energy become rest energy.",
        heavier_when_stuck,
        "Left",
    ),
    _preset(
        "FAST_BALL_STICKS_TO_ONE_AT_REST",
        "A fast ball sticks to one at rest",
        "1 kg at 0.6 c sticks to 1 kg at rest: 2.12 kg moving at c/3, the momentum γ m v of "
        "0.75 kg c kept, where Newton's m v would read 0.6 before and 0.67 after.",
        fast_ball_sticks_to_one_at_rest,
        "Moving",
    ),
    _preset(
        "LIGHT_CLOCK",
        "Two light clocks, one moving",
        "A flash between mirrors 1 m apart ticks every 6.67 ns at rest; at 0.6 c its path is "
        "the diagonal, 1.25 m each way, and the clock ticks every 8.34 ns.",
        light_clock,
        "At 0.6 c: first mirror",
    ),
    _preset(
        "TWIN_PARADOX",
        "The twins: 10 years at home, 6 on board",
        "A twin flies 4 light-years out at 0.8 c and back. Home ages 10 years and the traveller "
        "6.02, the turnaround's 0.1 year included; each twin's account of the other agrees.",
        twin_paradox,
        "Travelling twin",
    ),
    _preset(
        "BARN_AND_POLE",
        "A 20 m pole inside a 10 m barn",
        "At γ = 2 the pole is 10 m long in the barn's frame, and both doors shut on it at "
        "once; in the pole's frame the barn is 5 m long and the far door shuts 57.8 ns first.",
        barn_and_pole,
        "Pole's front",
    ),
    _preset(
        "ONE_G_FOR_A_YEAR",
        "A year at one g",
        "A ship whose accelerometer reads 9.82 m/s² for a year of the Earth's reaches 0.719 c "
        "and 0.424 light-years; its crew ages 0.875 years. Newton would give 1.03 c.",
        one_g_for_a_year,
        "Ship",
    ),
    _preset(
        "GPS_CLOCK",
        "A GPS clock loses 7.2 μs a day to its speed",
        "A clock at a GPS satellite's 3874 m/s falls 7.21 μs a day behind one at rest; the "
        "satellites' clocks gain 38 μs a day, the rest from gravity, Tier 15's.",
        gps_clock,
        "Satellite clock",
        gps_evidence,
    ),
    _preset(
        "MR_TOMPKINS_TOWN",
        "Mr Tompkins's town: light at 10 m/s",
        "A what if (Gamow, 1940): c = 10 m/s. A cyclist at 5 m/s is 13.4% shorter and her "
        "watch loses 1.34 s in 10; a rider pushing at 1 m/s² never reaches 10 m/s.",
        mr_tompkins_town,
        "Cyclist",
    ),
]

from simulation.presets.tier13b_propagation import PROPAGATION_PRESETS  # noqa: E402

TIER13B_PRESETS += PROPAGATION_PRESETS  # A13.14 to A13.16, A13.30: no force at once
