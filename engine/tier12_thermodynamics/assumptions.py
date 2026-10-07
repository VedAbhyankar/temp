"""The assumptions of Tier 12's gas: hard discs and spheres stepped from event to event, read
as a temperature, a pressure and a distribution of speeds. Each states where it is enforced
and where it is checked, in Tier 0's form. Ids A12.1 to A12.60 belong to the gas; the
statistical models beyond it run from A12.61."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier12_thermodynamics"
_GAS = f"{_PKG}.gas.HardDiscGas"
_DIAG = f"{_PKG}.diagnostics"
_STATS = f"{_PKG}.statistics"
_DIST = f"{_PKG}.distributions"
_WALLS = f"{_PKG}.walls"
_T = "tests/test_tier12_gas.py::test_"
_P = "tests/test_tier12_piston_gas.py::test_"
_THERMAL = f"{_T}a_gas_between_thermal_walls_at_300_k_started_at_200_k_warms_to_300_k"
_PRESSURE = f"{_T}the_walls_pressure_gives_hendersons_z_and_the_virial_agrees"
_SHELL = f"{_T}one_speed_becomes_the_shell_of_fixed_energy_by_the_chi_squared_test"
_STATISTICS = f"{_T}the_statistics_read_a_correlated_series_and_a_chi_squared_tail"
_BENT = f"{_T}a_speed_keeping_wall_keeps_every_speed_and_restitution_above_one_heats_the_gas"

ASSUMPTIONS = (
    Assumption(
        "A12.1",
        "Temperature is the mean kinetic energy per axis",
        "Each axis of each body holds half of k T on average, so T = sum m v.v / (N d k) at an "
        "instant; for a gas whose energy is all kinetic and kept, T = 2E / (d N k) from the "
        "conserved energy, a proven range.",
        [f"{_DIAG}.temperature", f"{_DIAG}.temperature_of_energy", f"{_DIAG}.mean_temperature"],
        [_THERMAL],
    ),
    Assumption(
        "A12.2",
        "Pressure is momentum delivered to a wall",
        "A wall's pressure is the impulse it receives per unit time per unit of its size (a "
        "length in a plane, an area in space), over a stated window, a mean with a standard "
        "error; the virial theorem gives the same pressure from the meetings, "
        "P V = N k T + sum(sigma |J|) / (d tau).",
        [f"{_DIAG}.pressure", f"{_DIAG}.virial_pressure", f"{_GAS}._at_plane", f"{_GAS}._meet"],
        [_PRESSURE],
    ),
    Assumption(
        "A12.3",
        "Smooth hard discs and spheres",
        "Discs (spheres in space) take room, each apart from every other; two meet when their centres are "
        "the sum of their radii apart and leave by Tier 4's elastic collision along the line of "
        "centres; a specular wall reverses the velocity's part along its normal, exactly.",
        [
            f"{_PKG}.gas.Disc.__init__",
            f"{_GAS}._check_apart",
            f"{_GAS}._proven_meeting",
            f"{_PKG}.meeting.discs_meet",
            f"{_PKG}.meeting.plane_time",
        ],
        [
            f"{_T}two_discs_head_on_meet_at_the_calculators_moment_within_the_proven_range",
            f"{_T}every_meeting_is_tier_4s_elastic_collision_keeping_momentum_and_energy",
            f"{_T}two_spheres_in_space_meet_obliquely_at_the_calculators_moment",
        ],
    ),
    Assumption(
        "A12.4",
        "Events in time order, each decided on its ranges",
        "Events are taken in time order. A meeting the ranges leave undecided, or two events of "
        "one disc whose moments the ranges cannot order, is flagged, and the disc's proof ends "
        "there; entries at one moment come out in the order pushed, so a run repeats bit for "
        "bit.",
        [f"{_GAS}._order_undecided", f"{_GAS}._meet", f"{_PKG}.meeting.discs_meet"],
        [
            f"{_T}a_moment_two_discs_meet_is_found_without_cancelling_digits",
            f"{_T}the_cells_change_no_event_bit_for_bit",
        ],
    ),
    Assumption(
        "A12.5",
        "A place is proven until its first undecided event",
        "A disc carries Tier 0's ranges until its first undecided event, its range outgrowing "
        "the cells' margin, or a meeting with a lost disc; from there its place is nominal, it "
        "runs on in binary64, and it is counted as lost with its reason.",
        [f"{_GAS}._lose", f"{_GAS}.proven_fraction"],
        [f"{_T}the_proof_of_every_place_ends_within_ten_collisions_per_disc"],
    ),
    Assumption(
        "A12.6",
        "An average over a run is a statistic",
        "A reading averaged over a run is a mean with a standard error from block averages, "
        "the blocks doubled until the estimate stops growing (Flyvbjerg and Petersen), so that "
        "a block outlasts the correlation time.",
        [f"{_STATS}.block_average", f"{_DIAG}.pressure", f"{_DIAG}.mean_temperature"],
        [_STATISTICS],
    ),
    Assumption(
        "A12.7",
        "A statistical verdict at 3 and 5 sigma",
        "A comparison agrees when its tail probability is at least 2.70e-3, disagrees below "
        "5.73e-7 and is in tension between: A0.40's 3 and 5 standard deviations.",
        [f"{_STATS}.verdict", f"{_STATS}.verdict_of_separation"],
        [_STATISTICS],
    ),
    Assumption(
        "A12.8",
        "The chi-squared test",
        "The speeds of snapshots spaced past the correlation time are counted as independent; "
        "each bin expects at least five; the degrees of freedom are the bins less one, an even "
        "number, and the tail is its closed form.",
        [f"{_STATS}.chi_squared", f"{_STATS}.chi_squared_tail", f"{_DIST}.speed_test"],
        [_SHELL],
    ),
    Assumption(
        "A12.9",
        "Equal a-priori probability and molecular chaos",
        "Every state of a given energy is equally likely, and colliding discs are uncorrelated "
        "before they meet: the premises of the shell's marginal and of Maxwell and Boltzmann's "
        "distribution.",
        [f"{_DIST}.maxwell_boltzmann", f"{_DIST}.shell_marginal"],
        [_SHELL],
    ),
    Assumption(
        "A12.11",
        "The kelvin and an exact Boltzmann constant",
        "Temperature is a base dimension, in kelvins (A0.42); the SI of 2019 fixes "
        "k = 1.380649e-23 J/K and N_A = 6.02214076e23 exactly.",
        [f"{_PKG}.units"],
        [_THERMAL],
    ),
    Assumption(
        "A12.14",
        "Neighbours by a grid of cells",
        "Neighbours are sought in a grid of cells at least as wide as the widest pair's sum of "
        "radii; a disc's crossing of a cell's edge is an event of its own, and the cells change "
        "no event.",
        [f"{_PKG}.cells.CellGrid.__init__", f"{_GAS}._cross", f"{_GAS}._outgrows"],
        [f"{_T}the_cells_change_no_event_bit_for_bit"],
    ),
    Assumption(
        "A12.17",
        "A thermal wall re-emits at its temperature",
        "A thermal wall sends each disc back with a velocity drawn at its temperature: the "
        "normal part from the flux-weighted distribution, each other part from a Gaussian. The "
        "energy exchanged is heat, booked, and the gas is open.",
        [f"{_WALLS}.Plane.__init__", f"{_WALLS}.thermal_velocity", f"{_GAS}._turned"],
        [_THERMAL],
    ),
    Assumption(
        "A12.18",
        "The engine draws nothing at random",
        "Every uniform number a wall uses comes from the simulation's seeded stream, handed to "
        "the gas; the engine imports no random module.",
        [f"{_WALLS}.thermal_velocity", f"{_GAS}._turned"],
        [_THERMAL],
    ),
    Assumption(
        "A12.19",
        "Equations of state and kinetic formulas are estimates",
        "Henderson's Z for hard discs and Carnahan and Starling's for hard spheres, past the "
        "second virial term, and kinetic theory's free path and rates are closed forms with "
        "their own model error, set beside a run as estimates.",
        [f"{_PKG}.equations_of_state.hard_disc_z", f"{_PKG}.equations_of_state.hard_sphere_z"],
        [_PRESSURE],
    ),
    Assumption(
        "A12.27",
        "Binary64 past the horizon of proof",
        "A gas may run in binary64, from the start or from any moment: each decision taken on "
        "nominal numbers, its energy's drift measured against the proven start, nothing of a "
        "disc's place proven.",
        [f"{_GAS}.__init__", f"{_GAS}.set_arithmetic"],
        [f"{_T}a_gas_in_binary64_keeps_its_energy_to_its_rounding_over_ten_thousand_events"],
    ),
    Assumption(
        "A12.31",
        "A wall that keeps the speed (a universe bent)",
        "A speed-keeping wall sends a disc back at its own speed in a direction drawn uniformly "
        "over those leaving the wall: energy is kept, and the wall has no temperature of its "
        "own.",
        [f"{_WALLS}.speed_kept_velocity"],
        [_BENT],
    ),
    Assumption(
        "A12.32",
        "Restitution in a gas (a universe bent)",
        "Two discs may part with restitution e along their line of centres; e = 1 is Tier 4's "
        "elastic collision, and e above 1 gives the gas energy at every meeting.",
        [f"{_PKG}.gas._bent_outcome"],
        [_BENT],
    ),
    Assumption(
        "A12.33",
        "The box the centres reach",
        "A disc's centre stays a radius from every wall, so a gas of one radius holds its "
        "centres in a box of sides L - 2r: its volume, and the size of each wall a pressure "
        "is read over. With these an ideal gas of discs of any radius has P V = N k T exactly.",
        [f"{_GAS}.reach", f"{_GAS}.volume", f"{_GAS}.wall_size", f"{_GAS}.pressure"],
        [f"{_T}a_gas_reaches_its_box_less_one_radius_on_every_side", _PRESSURE],
    ),
    Assumption(
        "A12.34",
        "A hole in the box lets a disc out",
        "A disc whose centre reaches a box wall where it is open passes out of the gas: its "
        "moment and speed are counted, it takes no further part, and the readings of the gas "
        "read the discs still inside.",
        [f"{_GAS}._escape", f"{_GAS}._predict", f"{_GAS}.inside"],
        [f"{_T}a_disc_through_a_hole_in_the_box_leaves_the_gas_counted_with_its_speed"],
    ),
    Assumption(
        "A12.35",
        "Discs crowd the walls of a dense gas",
        "A hard wall holds a surface excess of discs, so the middle of a box is thinner than "
        "N / V on the box the centres reach: by a share s = c_d ρ σ^(d+1) Σ 2/L' to first order "
        "(c_2 = 2/3, c_3 = π/4), an estimate: 5.4 % at η 0.430 with 400 discs, where a run "
        "counts 4.2 ± 0.3 %. Z on the reach is "
        "set beside (1 - s) Z(η (1 - s)), the shift's whole size joined to its range; the "
        "equation of state is tested at the density counted in the box's middle, four "
        "diameters in from each wall.",
        [f"{_PKG}.equations_of_state.wall_excess_share", f"{_DIAG}.middle_density"],
        [
            f"{_T}a_crowded_box_thins_its_middle_and_the_middle_reads_hendersons_z",
            f"{_T}the_walls_excess_is_the_first_moment_of_a_half_disc_or_half_ball",
        ],
    ),
    Assumption(
        "A12.36",
        "A piston: a wall that moves along its normal on a path known in advance",
        "The wall's face moves through stretches of steady speed and then rests; it stays inside "
        "the box, every disc starts on the gas's side, and it never packs the gas past the "
        "fluid's end (0.69 for discs, 0.49 for spheres). A disc rebounds from it as from a "
        "mirror moving at its speed u, v' = v + 2 (u - v.n) n, and the change of kinetic energy "
        "is booked as the wall's work, so dU = W within the rebounds' rounding, proven, and the "
        "meetings' rounding, an estimate of 16 units on each meeting's energy. The meeting "
        "times are taken in binary64, so only a gas run in binary64 takes a moving wall.",
        [f"{_PKG}.moving_wall.MovingWall.__init__", f"{_PKG}.moving_wall.MovingWall.check_in",
         f"{_PKG}.moving_wall.MovingWall.time", f"{_PKG}.moving_wall.MovingWall.hit",
         f"{_PKG}.moving_wall.MovingWall.books", f"{_GAS}.add_moving_wall"],  # fmt: skip
        [
            f"{_P}the_work_a_moving_wall_does_is_the_gas_change_of_energy",
            f"{_P}a_wall_outside_the_box_behind_a_disc_or_past_the_fluid_is_refused",
        ],
    ),
    Assumption(
        "A12.37",
        "The adiabat of hard bodies",
        "Hard bodies hold no potential energy, so S = (d/2) N k ln T + k ln Q(V) and a "
        "compression with no heat keeps (d/2) d ln T = -Z d ln V: T V^(2/d) constant for points "
        "(gamma = (d + 2)/d), and with Henderson's or Carnahan and Starling's Z, "
        "ln(T1/T0) = (2/d)[ln(eta1/eta0) + F(eta1) - F(eta0)], F the integral of (Z - 1)/eta in "
        "closed form. In a box the walls' excess (A12.35) enters through (1 - s) Z(eta (1 - s)), "
        "integrated by Simpson's rule; the adiabat with and without it bound the estimate. A "
        "compression that ends at T where the adiabat ends at T_ad has produced the entropy "
        "(d/2) N k ln(T/T_ad).",
        [f"{_PKG}.equations_of_state.excess_integral",
         f"{_PKG}.equations_of_state.adiabat_temperature",
         f"{_PKG}.equations_of_state.adiabat_in_box",
         f"{_PKG}.equations_of_state.hard_body_entropy_change"],  # fmt: skip
        [
            f"{_P}the_adiabat_of_hard_bodies_and_its_closed_forms",
            f"{_P}a_slow_compression_of_a_dilute_gas_follows_the_adiabat",
        ],
    ),
    Assumption(
        "A12.38",
        "A front driven by a piston, to first order in its speed",
        "A piston moved at u into a gas at rest drives a front at s = c + beta u / 2, the mean of "
        "the characteristic speeds ahead and behind, with beta = 1 + (rho/c)(dc/drho) along the "
        "adiabat: (gamma + 1)/2 for points. The terms of order u^2 are left out, an estimate of "
        "size (u/c)^2 c.",
        [f"{_PKG}.equations_of_state.shock_speed"],
        [f"{_P}a_front_driven_into_points_runs_at_c_plus_three_quarters_of_the_piston"],
    ),
)
