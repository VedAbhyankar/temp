"""The assumptions of Tier 12's statistical mechanics beyond the gas of discs: proven
exponentials, the statistics of correlated runs, lattices of spins and their exact results,
and the models that follow. Each states where it is enforced and where it is checked, in
Tier 0's form. Their ids run from A12.61, leaving A12.1 to A12.60 to the gas's registry
(physics/assumptions/tier12.py)."""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.thermodynamics"
_EXP = f"{_PKG}.exponential"
_MC = f"{_PKG}.montecarlo"
_ISING = f"{_PKG}.ising"
_EXACT = f"{_PKG}.ising_exact"
_TESTS = "tests/test_tier12_ising.py::"
_CYCLES = f"{_PKG}.cycles"
_PISTON = f"{_PKG}.piston"
_CYCLE_TESTS = "tests/test_tier12_cycles.py::"
_COUNTING = f"{_PKG}.counting"
_COUNTING_TESTS = "tests/test_tier12_counting.py::"
_VDW = f"{_PKG}.van_der_waals"
_VAPOUR_TESTS = "tests/test_tier12_fluids.py::"
_P = "tests/test_tier12_piston_gas.py::test_"
_WALK = f"{_PKG}.brownian"
_WALK_TESTS = "tests/test_tier12_brownian.py::"
_EINSTEIN_TESTS = "tests/test_tier12_einstein.py::"

ASSUMPTIONS = (
    Assumption(
        "A12.61",
        "Exponentials and logarithms with proven ranges",
        "e^x is summed from its series after x is reduced to k ln 2 + t with |t| at most 0.35, "
        "and ln x from the series of 2 atanh((m - 1)/(m + 1)) after x is reduced to m 2^e with "
        "m within a factor sqrt 2 of 1; in each the terms left out sum to at most twice the "
        "first of them, which widens the range. Both rise with their argument, so the range of "
        "a range is the span of the two ends' ranges. The arithmetic-geometric mean lies "
        "between every step's pair.",
        [
            "mathematics.special.exponential.exp",
            "mathematics.special.exponential.log",
            "mathematics.special.exponential._exp_at",
            "mathematics.special.exponential._log_at",
            "mathematics.special.exponential.log_of_whole",
            "mathematics.special.exponential.mean_of_means",
        ],
        [
            f"{_TESTS}test_exponentials_and_logarithms_hold_the_exact_values",
            f"{_TESTS}test_the_elliptic_integral_and_the_mean_of_means_hold_the_exact_values",
        ],
    ),
    Assumption(
        "A12.62",
        "A Monte Carlo average is a statistic",
        "The samples of a Markov chain are correlated. A mean's standard error is "
        "sqrt(2 tau var / n), tau the integrated autocorrelation time summed to the first lag "
        "at least six times tau (Sokal's window); a function of several means, such as a "
        "susceptibility or Binder's cumulant, takes its error from the jackknife over blocks. "
        "Each is an estimate of a spread, and a verdict reads it in standard deviations "
        "(A0.40). Every sum is correctly rounded.",
        ["mathematics.spectral.montecarlo.integrated_time", "mathematics.spectral.montecarlo.estimate", "mathematics.spectral.montecarlo.jackknife"],
        [f"{_TESTS}test_a_correlated_series_gives_back_its_own_standard_error"],
    ),
    Assumption(
        "A12.63",
        "The Ising lattice",
        "Spins of +1 and -1 sit on a hypercubic lattice of 2 or more sites a side in 1 to 4 "
        "axes, closed on itself, each coupled to its 2d nearest neighbours: "
        "E = -J sum s_i s_j - mu B sum s_i. Temperature and field are reduced, t = kT/J above "
        "zero and h = mu B/J, so the lattice has no units of its own; its energy and "
        "magnetization are whole numbers changed exactly at each flip.",
        [
            f"{_ISING}.SpinLattice",
            f"{_ISING}.neighbour_table",
            f"{_ISING}.metropolis_sweep",
            f"{_ISING}.wolff_step",
            f"{_EXACT}._reduced",
        ],
        [
            f"{_TESTS}test_a_lattice_keeps_its_energy_and_magnetization_exact_through_every_flip",
            f"{_TESTS}test_a_lattice_refuses_a_temperature_at_or_below_zero",
        ],
    ),
    Assumption(
        "A12.64",
        "Sampling at a temperature",
        "A sweep offers as many flips as there are sites, each at a site drawn at random and "
        "accepted with probability min(1, e^(-dE/kT)) (Metropolis), which keeps detailed "
        "balance with Boltzmann's weights; or grows and turns Wolff's clusters, each aligned "
        "neighbour joining with probability 1 - e^(-2J/kT), in zero field alone; a sweep of "
        "clusters is a number fixed for the stretch from 50 trial clusters, so no sweep ends at "
        "a moment the state chooses. Every random number is read from a stream the "
        "caller gives. The acceptance is binary64's exponential, within a few parts in 10^16, "
        "so the chain samples a temperature within 1e-15 of its own share of t.",
        [
            f"{_ISING}.acceptance",
            f"{_ISING}.metropolis_sweep",
            f"{_ISING}.wolff_step",
            f"{_ISING}.wolff_sweep",
            f"{_ISING}.clusters_per_sweep",
            f"{_ISING}.sweep",
        ],
        [
            f"{_TESTS}test_metropolis_on_a_4x4_torus_agrees_with_every_state_counted",
            f"{_TESTS}test_wolff_and_metropolis_sample_the_same_lattice_alike",
        ],
    ),
    Assumption(
        "A12.65",
        "The exact results a run is set against",
        "A lattice of up to 24 spins has every state counted. Kaufman's partition function of "
        "the square torus, Onsager's critical temperature and energy, Yang's magnetization and "
        "the ring's transfer matrix are summed with proven ranges, their derivatives taken by "
        "dual numbers. Weiss's mean-field magnetization is bracketed between two points where "
        "m - tanh((2d m + h)/t) is proven of opposite signs, which holds a root by continuity.",
        [
            f"{_EXACT}.density_of_states",
            f"{_EXACT}.mean_field_magnetization",
        ],
        [
            f"{_TESTS}test_kaufmans_torus_equals_every_state_counted",
            f"{_TESTS}test_onsager_and_yang_hold_their_exact_values",
            f"{_TESTS}test_the_ring_and_the_mean_field_hold_their_exact_values",
        ],
    ),
    Assumption(
        "A12.71",
        "Quasi-static processes of an ideal gas",
        "A leg passes through equilibrium states of an ideal gas: P V = N k T and U = (f/2) N k T, "
        "f the quadratic terms of a molecule, 1 or more. Its work is the integral of P dV, its "
        "heat follows from the first law, dQ = dU + P dV, and its entropy change is the integral "
        "of dQ/T. Every temperature is absolute and lies above zero. Logarithms and powers carry "
        "proven ranges (A12.61).",
        [
            f"{_CYCLES}._checked",
            f"{_CYCLES}.isothermal",
            f"{_CYCLES}.adiabatic",
            f"{_CYCLES}.isochoric",
            f"{_CYCLES}.isobaric",
        ],
        [
            f"{_CYCLE_TESTS}test_every_cycle_closes_and_its_efficiency_equals_its_closed_form",
            f"{_CYCLE_TESTS}test_the_area_inside_each_cycle_is_its_net_work",
        ],
    ),
    Assumption(
        "A12.72",
        "A cycle and its efficiency",
        "A cycle's legs end where they began, within the ranges of its temperature and size. "
        "The heat taken in is the sum of the legs' positive heats; a leg whose heat may have "
        "either sign is refused. Heat lent to a regenerator and taken back within the turn is "
        "counted neither in nor out. The efficiency is the net work over the heat taken in. "
        "Otto's heating at the smallest volume must heat: a compression that alone passes T_3 "
        "is refused.",
        [f"{_CYCLES}.Cycle.__init__", f"{_CYCLES}.Cycle.heat_in", f"{_CYCLES}.Cycle.heat_out",
         f"{_CYCLES}.Cycle.efficiency", f"{_CYCLES}.otto", f"{_CYCLES}.stirling"],  # fmt: skip
        [
            f"{_CYCLE_TESTS}test_every_cycle_closes_and_its_efficiency_equals_its_closed_form",
            f"{_CYCLE_TESTS}test_a_cycle_that_does_not_close_or_a_heating_that_cools_is_refused",
        ],
    ),
    Assumption(
        "A12.73",
        "Molecules, a moving piston and a bath",
        "A molecule rebounds from the piston as from a mirror moving at the piston's steady "
        "speed, v' = 2u - v, and gives it the impulse m (v - v'). At the end wall it rebounds, "
        "or, if the wall is a bath, leaves with a velocity drawn at the bath's temperature "
        "(A12.17). Each rebound's change of kinetic energy is booked as work or heat, so "
        "dU = Q - W rebound by rebound; in binary64 the books balance within a stated bound of "
        "four units of rounding on each energy booked. The piston never reaches the end wall.",
        [f"{_PISTON}.PistonGas.advance", f"{_PISTON}.PistonGas._molecule",
         f"{_PISTON}.PistonGas.books"],  # fmt: skip
        [f"{_CYCLE_TESTS}test_the_piston_gas_keeps_the_first_law_rebound_by_rebound"],
    ),
    Assumption(
        "A12.74",
        "A gas of one axis is ideal; across it, molecules that never meet",
        "Along one axis two equal point molecules that meet exchange velocities, so the gas "
        "with collisions is the gas without, labels aside: the ideal gas with f = 1 and "
        "gamma = 3. In 2 or 3 axes the molecules carry motion across the axis that only the "
        "bath changes: a gas whose molecules never meet, a bent universe.",
        [f"{_PISTON}.PistonGas.__init__"],
        [
            f"{_CYCLE_TESTS}test_a_slow_stroke_keeps_t_l_squared_in_one_axis",
            f"{_CYCLE_TESTS}test_molecules_that_never_meet_are_heated_along_the_axis_alone",
        ],
    ),
    Assumption(
        "A12.77",
        "Counted systems visit every arrangement equally often",
        "Two Einstein solids hold whole quanta, Omega(N, q) = C(q + N - 1, q) ways each. A hop "
        "takes a quantum from an oscillator chosen at random to another chosen at random; a hop "
        "and its reverse are offered with the same chance, so in a long run every arrangement "
        "of the pair is visited equally often, and a macrostate as often as its share of the "
        "arrangements. Ehrenfest's urns are the same rule for balls: each tick one ball chosen "
        "at random changes urn. Every count is a whole number held exactly.",
        [f"{_COUNTING}.einstein_multiplicity", f"{_COUNTING}.pair_table",
         f"{_COUNTING}.EinsteinPair.__init__", f"{_COUNTING}.Urns.__init__"],  # fmt: skip
        [
            f"{_COUNTING_TESTS}test_the_counts_are_exact_and_the_pair_peaks_where_omega_does",
            f"{_COUNTING_TESTS}test_a_long_run_visits_each_macrostate_as_often_as_its_share",
        ],
    ),
    Assumption(
        "A12.78",
        "Kac's ring is deterministic and reversible",
        "Every ball moves one site a tick, and a ball that crosses a marked edge changes colour. "
        "Turned round, every ball retraces its ticks, each colour changing back at the same "
        "edges, so the ring returns to any earlier state exactly. With m marks every ball "
        "crosses each once in N ticks: the ring returns to its start after N ticks if m is "
        "even, 2N if odd.",
        [f"{_COUNTING}.KacRing.__init__", f"{_COUNTING}.KacRing.reverse"],
        [f"{_COUNTING_TESTS}test_kacs_ring_returns_after_its_period_and_retraces_when_reversed"],
    ),
    Assumption(
        "A12.80",
        "Van der Waals's fluid",
        "Molecules of a fixed volume b that attract one another weakly obey "
        "(P + a N^2/V^2)(V - N b) = N k T; in reduced units p = 8t/(3v - 1) - 3/v^2, the same "
        "for every substance, with v above 1/3, where the molecules fill the volume. The "
        "attraction is a mean field: each molecule feels the average of the others.",
        [f"{_VDW}.pressure"],
        [f"{_VAPOUR_TESTS}test_van_der_waals_holds_its_critical_point_and_corresponding_states"],
    ),
    Assumption(
        "A12.81",
        "Maxwell's equal areas, by bisection on proven brackets",
        "Below t = 1 the loop between the spinodal points, where dp/dv > 0, is unstable; the "
        "fluid there is liquid and vapour at the pressure that makes the areas above and below "
        "the level line equal, which gives the two phases the same free energy. Each root is "
        "found by bisection between two points where its function is shown of opposite signs, "
        "narrowed to a share 1e-13 of its value; a bracket with no change of sign is refused. "
        "Inside the region the shares follow the lever rule.",
        [f"{_VDW}._bisect", f"{_VDW}.spinodal", f"{_VDW}.coexistence"],
        [f"{_VAPOUR_TESTS}test_maxwells_line_has_equal_areas_and_the_tables_vapour_pressure"],
    ),
    Assumption(
        "A12.85",
        "Stokes's drag on a slow sphere",
        "A grain is a sphere of radius a moving slowly through a liquid of viscosity eta at "
        "rest, far from every wall: the liquid's mean pull is -zeta v with zeta = 6 pi eta a, "
        "valid while the grain's Reynolds number rho_f v a / eta stays below 0.01. For "
        "Perrin's grains at their thermal speed it is below 10^-5.",
        [f"{_WALK}.drag_coefficient"],
        [f"{_WALK_TESTS}test_einsteins_relation_counts_the_atoms_from_stokess_drag"],
    ),
    Assumption(
        "A12.86",
        "Einstein's relation: the kicks and the drag are one",
        "The grain's kicks and the liquid's drag come from the same molecules: in equilibrium "
        "the drift in a field balances the spreading, so D = k T / zeta. With Stokes's drag "
        "the mean square of a projection in a time t is 2 D t = k T t / (3 pi eta a), and "
        "Avogadro's number is R T t / (3 pi eta a <x^2>).",
        [f"{_WALK}.diffusion_constant", f"{_WALK}.avogadro"],
        [f"{_WALK_TESTS}test_einsteins_relation_counts_the_atoms_from_stokess_drag"],
    ),
    Assumption(
        "A12.87",
        "The walk is the law's limit",
        "Solved, Newton's law for a grain kicked and dragged gives <x^2> = 2 D [t - tau (1 - "
        "e^(-t/tau))], tau = m / zeta, which departs from 2 D t by at most tau / t; the "
        "liquid's own memory adds at most 2 sqrt(tau_f / (pi t)), tau_f = rho_f a^2 / eta. An "
        "interval whose departure exceeds the bound asked (10^-3 in the scene) is refused; "
        "above it each interval is one independent Gaussian step of spread sqrt(2 D t) an "
        "axis, drawn by Box and Muller's transformation from the seeded stream (A12.18).",
        [f"{_WALK}.check_walk", f"{_WALK}.velocity_memory"],
        [f"{_WALK_TESTS}test_an_interval_shorter_than_the_grains_memory_is_refused"],
    ),
    Assumption(
        "A12.88",
        "Perrin's atmosphere",
        "Grains heavier than the liquid they displace settle until the walk upward balances "
        "the fall: their number falls by e over the height k T / (m' g), m' the grain's mass "
        "less the liquid's, as a gas's does in a field (Boltzmann's factor).",
        [f"{_WALK}.scale_height"],
        [f"{_WALK_TESTS}test_perrins_atmosphere_has_boltzmanns_scale_height"],
    ),
    Assumption(
        "A12.91",
        "Transport in a dilute gas of hard bodies",
        "A gas of hard discs or spheres of diameter sigma carries momentum, energy and its "
        "own molecules by Chapman and Enskog's first approximation: eta, kappa and D as "
        "closed forms in d = 2 or 3 axes, eta and kappa free of the density, D in proportion "
        "to 1/n. Its model error is held at 3 percent for the first approximation plus 6 phi "
        "for Enskog's correction at packing phi, and a packing above 0.02 is refused.",
        [f"{_PKG}.transport._geometry", f"{_PKG}.transport._checked",
         f"{_PKG}.transport.self_diffusion", f"{_PKG}.transport.model_error"],  # fmt: skip
        [
            "tests/test_tier12_transport.py::test_the_coefficients_are_chapman_and_cowlings_"
            "in_space_and_gasss_in_a_plane",
            "tests/test_tier12_transport.py::test_the_free_path_cancels_the_density_in_the_"
            "viscosity",
        ],
    ),
    Assumption(
        "A12.92",
        "Fourier's law read between a hot wall and a cold one",
        "Two opposite walls of a gas are thermal at two temperatures, the others specular. "
        "Each wall's heat is booked hit by hit; the flux is the mean of the hot wall's heat "
        "given and the cold wall's taken, per second per unit of wall, between snapshots "
        "after the settling time. The temperature is read in ten slabs; only slabs two free "
        "paths or more from either wall, at least three, enter the gradient, which is fitted "
        "to Theta = 2/3 T^(3/2), linear across the gas for kappa = c sqrt T.",
        [f"{_PKG}.gas.HardDiscGas._at_plane", f"{_PKG}.transport.line_fit",
         "simulation.observables.transport_readings.conduction", "simulation.mixins.gases.SceneGas.build"],  # fmt: skip
        ["tests/test_tier12_transport.py::test_heat_crosses_a_gas_from_the_hot_wall_to_the_cold"],
    ),
    Assumption(
        "A12.93",
        "The count in part of a box wanders by the compressibility",
        "N molecules of a fluid in equilibrium put N p (1 - p) S(0) of variance on the count "
        "in a part of share p, S(0) = 1 / d(eta Z)/d eta from Henderson's discs or Carnahan "
        "and Starling's spheres; a part many molecules wide, the formula's model error held "
        "at 3 percent; a packing from 0 to 0.5, the bulk's anywhere between the whole "
        "box's and the box the centres reach, the prediction spanning both. The run's "
        "variance is read from snapshots after the settling time, 40 at least, its error by the jackknife over 20 blocks, in "
        "a gas with no hole and no wall set apart.",
        [f"{_PKG}.fluctuations.structure_factor", f"{_PKG}.fluctuations.part_variance",
         "simulation.observables.gas_readings.half_count"],  # fmt: skip
        ["tests/test_tier12_transport.py::test_the_count_in_half_a_box_wanders_by_the_"
         "compressibility"],  # fmt: skip
    ),
    Assumption(
        "A12.94",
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
         f"{_PKG}.moving_wall.MovingWall.books", f"{_PKG}.gas.HardDiscGas.add_moving_wall"],  # fmt: skip
        [
            f"{_P}the_work_a_moving_wall_does_is_the_gas_change_of_energy",
            f"{_P}a_wall_outside_the_box_behind_a_disc_or_past_the_fluid_is_refused",
        ],
    ),
    Assumption(
        "A12.95",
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
        "A12.96",
        "A front driven by a piston is steady, and crosses by Rankine and Hugoniot",
        "A piston moved at u into a gas at rest drives a steady front at a speed s fixed by the "
        "conservation of mass, momentum and energy across it with the equation of state, the "
        "energy all kinetic (A12.95); Newton's air keeps T fixed in place of the energy. The "
        "root in s is bracketed by [c, c + 4u], shown of opposite signs, and bisected. To first "
        "order in u, s = c + beta u / 2 with beta = 1 + (rho/c)(dc/drho) along the adiabat, "
        "(gamma + 1)/2 for points. The front's middle reaches a far wall at L / s; the walls' "
        "thinning of the middle (A12.35) enters the prediction's range.",
        [f"{_PKG}.equations_of_state.shock_speed", f"{_PKG}.equations_of_state.piston_front"],
        [f"{_P}a_front_driven_into_points_runs_at_c_plus_three_quarters_of_the_piston",
         f"{_P}the_rankine_hugoniot_front_meets_the_closed_forms_of_points"],  # fmt: skip
    ),
    Assumption(
        "A12.97",
        "A piston's readings: the books with the heat, the adiabat at rest, a front's arrival",
        "A gas with a piston keeps dU = W + Q, Q the heat its thermal walls gave, within the "
        "piston's bound and an estimate of 4 units of rounding on each joule of heat. The "
        "adiabat and the entropy produced are read only once the piston rests and only for a "
        "gas that takes no heat. A front's arrival at the far wall is read from the wall's "
        "pressure averaged over seeds: a step from p0 (the mean before a quarter of the run) to "
        "p2 (after four fifths) at t* gives the impulse balance t* = t_late - integral of "
        "(p - p0) dt over the window between, divided by (p2 - p0); for a front symmetric about "
        "its middle, t* is the middle's arrival. Its standard error is the jackknife's over the "
        "seeds, three at least. The step's shape is read as its share in eight equal stretches "
        "of the run, coarse enough to average the windows' noise. A prediction's range is a bound, and the verdict counts the "
        "sigmas beyond it.",
        ["simulation.observables.piston_readings.piston", "simulation.observables.piston_readings.sound",
         "simulation.observables.piston_readings._profile", "simulation.observables.piston_readings.report_lines"],  # fmt: skip
        [f"{_P}the_books_take_in_the_heat_and_the_adiabat_reads_a_gas_at_rest",
         f"{_P}a_step_arrives_by_the_impulse_balance_and_its_profile_reads_its_shape"],  # fmt: skip
    ),
    Assumption(
        "A12.98",
        "Newton's and Laplace's sound, run from the figures of their time and of ours",
        "Newton's sound is c = sqrt(P/rho) with P/rho = g H, H = h (Hg/water)/(air/water) the "
        "height of a uniform air, and g = pi^2 L / s^2 from his pendulum of two seconds a "
        "swing there and back, so c = pi sqrt(H L) per second; his figures are statements. "
        "Laplace's is sqrt(gamma P/rho), with each time's gamma, and P/rho of dry air at 0 C "
        "from the standard atmosphere, 101325 Pa exact, over the handbook's density; its "
        "range, three sigma of the density, half that share in c. Kinetic theory's gamma = 7/5 "
        "for a diatomic gas leaves out dry air's argon (0.93 percent by number, gamma up by "
        "0.0015), oxygen's vibration (gamma down by some 0.0006) and the gas's departure from "
        "ideal (of order 1e-3 in c squared): an estimate of 0.1 percent of c, added to the "
        "range.",
        ["simulation.presets.tier12_piston.newton_from_his_data",
         "simulation.presets.tier12_piston.air_evidence",
         "simulation.presets.tier12_piston.argon_evidence"],  # fmt: skip
        [f"{_P}newton_from_his_own_figures_finds_his_979_feet_and_laplace_corrects_it"],
    ),
    Assumption(
        "A12.101",
        "A steady force on one disc of the gas, as a train of impulses",
        "A force F on one disc is given as an impulse F dt at the middle of each step dt, its "
        "velocity changed by J / m at once and its place kept; between impulses it flies "
        "straight, so the gas stays event by event, and the work of each push is counted in the "
        "gas's books. For a free flight the train gives "
        "x = F t^2 / (2m) at every whole step exactly; among collisions the train and the "
        "steady force differ by the midpoint rule's error, of order (dt / tau)^2 / 24 of the "
        "drift, tau the disc's memory, and a step is a tenth of tau or less.",
        [f"{_PKG}.gas.HardDiscGas.push", "simulation.mixins.einstein.EinsteinSystem.run",
         "simulation.mixins.einstein.EinsteinMixin.add_einstein_pairs"],  # fmt: skip
        [f"{_EINSTEIN_TESTS}test_a_train_of_impulses_at_the_steps_middles_is_a_steady_force_"
         "at_every_step",
         f"{_EINSTEIN_TESTS}test_a_pushed_disc_chooses_its_next_meeting_again",
         f"{_EINSTEIN_TESTS}test_a_push_counts_its_work_so_the_gas_energy_books_close"],  # fmt: skip
    ),
    Assumption(
        "A12.102",
        "Einstein's relation read from the slopes of one window",
        "D is the slope of the mean squared displacement over a window, over 2d, from every "
        "axis of the free runs and the driven runs' axes across the force (which a small "
        "force changes at second order); the mobility the slope of the mean drift along the "
        "force over the same window, over F. In equilibrium and for a "
        "small force both are one integral of the velocity's correlation, so their ratio is "
        "k T at any window; the window is set past the disc's memory, from a third of the "
        "run's duration to its end. Errors by the jackknife over pairs of runs, three at "
        "least. A run whose heavy disc meets a wall while sampled is refused: D and the "
        "mobility are those of a disc in an open gas.",
        [f"{_PKG}.einstein.relation", f"{_PKG}.einstein.diffusion", f"{_PKG}.einstein.mobility",
         "simulation.mixins.einstein.EinsteinSystem.run", "simulation.observables.system_readings.einstein_relation"],
        [f"{_EINSTEIN_TESTS}test_the_relation_reads_d_and_mu_from_walks_made_to_obey_it",
         f"{_EINSTEIN_TESTS}test_einsteins_relation_holds_in_the_saved_pairs_of_runs"],  # fmt: skip
    ),
    Assumption(
        "A12.103",
        "A heavy disc among light ones, from a canonical start",
        "A plane holds one heavy disc, heavier and wider than the light, at its start, and 1 "
        "to 4000 light discs placed around it by random sequential addition; every velocity "
        "is a Gaussian draw at T, unscaled, so the runs together are the canonical ensemble "
        "at T. Each run settles before it is sampled; 3 to 400 pairs of runs, each run from "
        "its own seed.",
        ["simulation.mixins.einstein.EinsteinSystem.build", "simulation.mixins.einstein._placed",
         "simulation.mixins.einstein.EinsteinMixin.add_einstein_pairs"],  # fmt: skip
        [f"{_EINSTEIN_TESTS}test_a_pair_of_runs_repeats_from_its_seed_and_the_settings_are_"
         "checked"],  # fmt: skip
    ),
    Assumption(
        "A12.104",
        "Epstein's drag, an estimate",
        "A slow heavy disc of contact radius a = R + r in a dilute gas that bounces off it as "
        "off a mirror feels zeta = 2 sqrt(2 pi) n a sqrt(m k T) in a plane, (4 pi / 3) n m "
        "<v> a^2 in space (Epstein 1924). Each molecule meets the disc once, uncorrelated "
        "with the last: an estimate for a free path long beside a, a disc much heavier than "
        "a molecule and a thin gas, its model error read from the run. The drag rises by "
        "V^2 / (8 s^2) at a speed V, s^2 = k T / m.",
        [f"{_PKG}.kinetic.epstein_drag", f"{_PKG}.kinetic.drag_rise",
         "simulation.mixins.einstein.EinsteinSystem.kinetic"],  # fmt: skip
        [f"{_EINSTEIN_TESTS}test_epsteins_drag_in_a_plane_is_the_rims_integral_and_rises_as_"
         "v_squared_over_8"],  # fmt: skip
    ),
    Assumption(
        "A12.105",
        "A point blast: energy given at once to the discs nearest the centre, read in rings",
        "At a moment set before the run, the discs nearest the box's centre, a count set with "
        "it, are given between them a share of the gas's kinetic energy then, each the same "
        "energy along its own direction, by one push each (A12.101), so the work is booked. "
        "The gas lies in a plane. From then on, at a set spacing, it is read in rings about "
        "the centre out to the inscribed circle: discs per unit area over the box's mean and "
        "the mean kinetic energy over k; the shock's radius is the middle of the densest ring, "
        "smoothed over three, at least 1.2 times the mean, its least count a ring's width.",
        ["simulation.mixins.gases.GasesMixin.set_gas_blast", "simulation.mixins.gases.SceneGas._blast",
         "simulation.mixins.gases.SceneGas.rings", "simulation.observables.gas_readings.shock_radius",
         "simulation.observables.gas_readings.blast"],  # fmt: skip
        ["tests/test_tier13a_blast.py::test_a_blast_gives_the_named_share_of_the_energy_and_the_books_close",
         "tests/test_tier13a_blast.py::test_the_rings_hold_every_disc_inside_the_circle_and_the_shock_is_read"],  # fmt: skip
    ),
)

TIER = 12  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
