"""The assumptions of Tier 19's stars. Their ids run from A19.1. Each states where it is enforced and where it is
checked, in Tier 0's form."""

from physics.assumptions.tier0 import Assumption, NoBend

_PKG = "physics.stars"
_T = "tests/test_tier19_assumptions.py::test_"
_E = "tests/test_tier19_eddington.py::test_"

ASSUMPTIONS = (
    Assumption(
        "A19.1",
        "A self-gravitating ideal gas in hydrostatic equilibrium, polytropic, radiation pressure bounded at the centre",
        "A star is a ball of ideal gas, P = rho k T / (mu m_u), in hydrostatic equilibrium, dP/dr = -rho G M(r)/r^2, "
        "with the polytropic pressure P = K rho^(1 + 1/n) for an index n in [0, 3] (the uniform ball at 0, Eddington's "
        "standard model at 3). Radiation pressure is left out of the structure: the check bounds it at the centre, "
        "where a T^4 / 3 must be below 1e-2 of the gas pressure. The check refuses an index outside [0, 3] and a "
        "radiation share above the bound, on its line.",
        [f"{_PKG}.structure.ball", f"{_PKG}.structure.uniform_ball"],
        [
            f"{_T}an_index_above_3_is_refused_by_a19_1",
            f"{_T}a_radiation_share_above_the_bound_is_refused_by_a19_1",
            f"{_T}a19_1_admits_the_standard_model_and_the_polytropes",
        ],
    ),
    Assumption(
        "A19.2",
        "Electron scattering is the only opacity: kappa = 0.2 (1 + X) cm^2/g, fully ionised",
        "The gas is fully ionised, so its opacity is taken as Thomson scattering by free electrons alone, "
        "kappa = 0.02 (1 + X) m^2/kg (0.2 (1 + X) cm^2/g), with X the hydrogen mass fraction. This is the smallest "
        "opacity a fully ionised gas has: free-free and bound-free absorption (which exceed it in the Sun's core) add "
        "to kappa and lower the limit, so L_Edd with electron scattering alone is an upper bound on a stellar "
        "luminosity. The check refuses a hydrogen fraction outside [0, 1], on its line.",
        [f"{_PKG}.eddington.electron_scattering_opacity", f"{_PKG}.eddington.eddington_luminosity"],
        [
            f"{_E}the_opacity_of_pure_helium_is_0_2_cm2_per_g_or_0_02_m2_per_kg",
            f"{_E}a19_2_refuses_a_hydrogen_fraction_outside_zero_one",
        ],
    ),
    Assumption(
        "A19.4",
        "A solar-type star burns hydrogen amounting to a tenth of its mass on the main sequence, within [0.07, 0.12]",
        "The main-sequence lifetime t = f eps M c^2 / L takes the burnt fraction f, the burnt hydrogen's share of the star's mass, from the labelled "
        "range [0.07, 0.12], centred at 0.10 (a labelled estimate: the Sun burns hydrogen amounting to about a tenth of its mass on the main "
        "sequence; Kippenhahn, Weigert and Weiss 2012, chapter on the main sequence, to read). The energy per unit rest "
        "energy, eps = NET_MEV / (4 m_p c^2) = 0.0071224, is the pp chain's net energy from the atomic masses (A14e.7). "
        "The lifetime's range from f is 7.4 to 12.6 Gyr at the solar luminosity; the Sun's luminosity was lower when young "
        "(to read), which the present-luminosity lifetime does not include. The check refuses a burnt fraction outside "
        "the range, on its line.",
        [f"{_PKG}.main_sequence.main_sequence_lifetime_s", f"{_PKG}.main_sequence.main_sequence_energy_j"],
        [
            "tests/test_tier19_main_sequence.py::test_the_suns_hydrogen_lasts_about_ten_billion_years_from_the_pp_chain",
            "tests/test_tier19_main_sequence.py::test_a_burnt_fraction_outside_its_range_is_refused",
        ],
    ),
    Assumption(
        "A19.5",
        "Eddington's standard model: L = (1 - beta) L_Edd, with beta the gas share, and L in (0, L_Edd]",
        "The luminosity of a star in Eddington's standard model is L = (1 - beta) L_Edd, where L_Edd = 4 pi G M c / kappa "
        "is proportional to M and beta is the gas pressure's share at every radius (Eddington 1926). Eddington's quartic, "
        "(1 - beta)/beta^4 = C mu^4 M^2, gives the exponent a(beta) = (4 - beta)/(4 - 3 beta) of L in M, derived in the "
        "module's docstring: 1 at beta = 0 and 3 at beta = 1; the constant C does not enter it. For the Sun 1 - beta is "
        "2.6e-5 and a = 2.9998. The check refuses a luminosity outside (0, L_Edd] and a gas share outside [0, 1], on their "
        "lines. The model error is the standard model's departure from the observed exponent (Torres, Andersen and Gimenez "
        "2010, to read); the exponent leaves it out.",
        [f"{_PKG}.main_sequence.beta_from_luminosity", f"{_PKG}.main_sequence.homology_exponent"],
        [
            "tests/test_tier19_main_sequence.py::test_the_solar_eddington_fraction_gives_a_mass_luminosity_exponent_of_three",
            "tests/test_tier19_main_sequence.py::test_the_exponent_runs_from_one_in_the_radiation_limit_to_three_in_the_gas_limit",
            "tests/test_tier19_main_sequence.py::test_a_luminosity_above_the_eddington_limit_is_refused",
            "tests/test_tier19_main_sequence.py::test_a_star_of_twice_the_mass_lives_a_quarter_as_long_when_it_is_eight_times_as_bright",
        ],
    ),
    Assumption(
        "A19.6",
        "Kramers's opacity holds through the radiative zone, and the mass-radius law is R ~ M^nu with nu in [0, 1]",
        "The free-free opacity kappa = kappa_0 rho T^-3.5 (Kramers's law, to read) is taken through the whole radiative "
        "zone, the gas pressure dominates, and the star is homologous: L = T^7.5 R / (kappa_0 rho^2) gives L ~ M^5.5 R^-0.5 "
        "at a fixed composition (derived in the module). The mass-radius law R ~ M^nu is an assumption: nu = 0.8 is a "
        "labelled estimate of the main sequence's law (to read), so the Kramers exponent 5.5 - nu/2 is 5.1 at that value. "
        "The check refuses a mass-radius exponent outside [0, 1], on its line. The model error is the departure of the real "
        "solar opacity from Kramers's law (not read), which the exponent does not carry.",
        [f"{_PKG}.main_sequence.kramers_mass_exponent", f"{_PKG}.main_sequence.kramers_luminosity_scaling",
         f"{_PKG}.main_sequence.solar_mass_exponent_bracket"],
        [
            "tests/test_tier19_main_sequence.py::test_kramers_luminosity_at_a_fixed_radius_goes_as_the_mass_to_the_five_and_a_half",
            "tests/test_tier19_main_sequence.py::test_the_kramers_homology_power_law_gives_m_to_the_five_and_a_half_and_r_to_the_minus_a_half",
            "tests/test_tier19_main_sequence.py::test_a_mass_radius_exponent_outside_its_range_is_refused",
            "tests/test_tier19_main_sequence.py::test_the_solar_mass_exponent_is_a_labelled_estimate_between_the_two_opacities",
        ],
    ),
    Assumption(
        "A19.7",
        "A limit of the tree of theories holds below the radius of its expansion",
        "Each edge of the tree of theories (physics/theories/tree.py) is a truncated theory: its small parameters (v/c, "
        "|U|/(m c^2), hbar t/(m L^2), m/M, h/R, v/c_s, 1/sqrt(N), Kn) are read from a run's states as labelled "
        "estimates, and the leading correction is reported beside each. The walk from a node to the root refuses, on "
        "its line, a parameter whose largest value reaches the radius of its expansion, where the successive terms stop "
        "decreasing (docs/guides/data.md, item 72): 1 for v/c, 1/2 for |U|/(m c^2) (A15a.1), 1 for the rest.",
        ["physics.theories.tree.walk"],
        [
            "tests/test_theory_tree.py::test_a_newtonian_particle_past_the_speed_of_light_is_refused_by_a19_7",
            "tests/test_theory_tree.py::test_the_ball_drop_walks_to_the_root_with_every_correction_small",
        ],
        kind="idealisation",
        limit="Margin: the parameter over its radius. Past it the first omitted term is as large as the term it corrects "
        "(Blanchet 2014, Living Rev. Relativity 17, 2, section 1.2).",
        bend=NoBend("the radius is where the expansion stops converging, a fact of the series and not a value to set"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A19.8",
        "Dissipation passes energy into a subsystem and produces entropy",
        "A Rayleigh function R takes the power P = q_dot . dR/dq_dot from the motion (Lagrange-d'Alembert, dE/dt = -P) "
        "and puts it into the internal energy U of the subsystem its row names, a lumped body of constant heat capacity "
        "C whose temperature is T0 + U/C; P >= 0 is checked at every substep, so the entropy produced, dU/T, is never "
        "negative; the balance E0 - E - sum U = 0 is checked by Richardson's rule over runs at h, h/2 and h/4.",
        ["simulation.mechanics.subsystems.Ledger.add", "simulation.mechanics.subsystems.report"],
        ["tests/test_language_action.py::test_friction_heats_the_sheet_and_the_balance_closes"],
        kind="idealisation",
        limit="Margin: the sheet's internal relaxation time over the run's (lumped capacitance; Incropera and DeWitt "
        "2002, section 5.1), and 1/sqrt(N) of its atoms.",
        bend=NoBend("the second law is not a parameter of the engine"),
        lift="held",
        shown_by=("worlds/action/FRICTION_HEATS_FLOOR.scene",),
        book="none yet",
    ),    Assumption(
        "A19.9",
        "A world is stepped in the cheapest theory whose domain holds its state",
        "An adaptive world starts in the cheapest theory of axis one whose domain of validity holds its start (every "
        "leading correction above it below the program's precision share) and is handed up the binding edge where its "
        "margin falls to 1, down where the theory below holds again with its correction falling; the phase-space point "
        "(q, p) carries over and the new theory derives the velocities (physics/theories/grid.py STATE_MAPS).",
        ["simulation.solvers.handover.check", "simulation.solvers.handover.start_theory"],
        ["tests/test_language_action.py::test_the_probe_hands_over_from_newtonian_to_special_relativistic"],
        kind="idealisation",
        limit="Margin: the precision share over the largest leading correction, (v/c)^2/4 for Newtonian -> special.",
        bend=NoBend("the handover follows the precision the program states"),
        lift="held",
        shown_by=("worlds/action/PROBE_PAST_POINT_THREE_C.scene",),
        book="none yet",
    ),
    Assumption(
        "A19.10",
        "Coulomb's friction is set-valued at rest and isotropic",
        "A Rayleigh function positively homogeneous of degree one in q_dot (mu N |v|) has at rest the set of forces "
        "dR(0), every g with g . w <= R(w). The world steps event-driven: a slip is smooth; a stop is found by "
        "root-finding on the step's length and q_dot set to zero there; it sticks where the other forces f satisfy "
        "f . w <= R(w), w the would-be motion, and slips along w otherwise. The test reads dR(0) along one direction, "
        "so R must be isotropic (c |v| in Cartesian coordinates); an anisotropic R of degree one is refused at build.",
        ["simulation.solvers.action_world._coulomb", "simulation.solvers.action_world.ActionSystem.coulomb_substep",
         "simulation.solvers.action_world.ActionSystem.unstick"],
        ["tests/test_language_action.py::test_friction_heats_the_sheet_and_the_balance_closes"],
        kind="idealisation",
        limit="One coefficient for static and kinetic friction, and no creep or stick-slip memory (Popov, Contact "
        "Mechanics and Friction, 2nd ed., 2017, chapter 10). More than 15 stops in one substep is refused (chatter).",
        bend=NoBend("Coulomb's law is a fitted law; another law is another Rayleigh row"),
        lift="held",
        shown_by=("worlds/action/FRICTION_HEATS_FLOOR.scene",),
        book="none yet",
    ),
)

TIER = 19  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
