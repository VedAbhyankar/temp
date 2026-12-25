"""The principles report of the late tiers' calculator worlds, Tiers 16a to 19 (milestone A13, decisions A12.4 on).

A calculator world holds one marker body at rest, or free hosts. Its figures are the engine's closed forms and runs
(physics/quantum, physics/fields, physics/cosmology, physics/stars). Two sections come from here:

- "The world's own theory": the tier's action, a Lagrangian density for a field theory, Wilson's action on a lattice,
  the minisuperspace action of the Friedmann equations, the variational principle of a star; or the reason for no
  action.
- "The tree's edges, read from the run": for each marker body, the parameter that places the world on the tree of
  theories, computed by the engine's functions that make the preset's figures, and the side of the edge it is on.

Every figure is a binary64 estimate from the engine's functions, labelled as one; the evidence carries the ranges.
"""

from __future__ import annotations

from simulation.language import table

ACTIONS = {  # decisions A12.4 on: the action of each tier, or the reason for none
    "16a": [("Dirac", "L = psi-bar (i hbar c gamma^mu d_mu - m c^2) psi, a Lagrangian density first order in t; its "
                      "Euler-Lagrange equation is Dirac's, and the phase symmetry keeps the charge integral psi+ psi dx"),
            ("Klein-Gordon", "L = 1/2 [(d_t phi)^2 / c^2 - (d_x phi)^2 - (m c / hbar)^2 phi^2], a scalar field; the "
                             "lattice steps its discrete action by the leapfrog, the variational step (A16a.1)"),
            ("evidence", "the trembling, the Klein step and the lattice's group velocity are closed forms and runs "
                         "of these densities; the body at rest marks the particle")],
    "16c": [("spin-orbit", "the Pauli limit of Dirac's density (Tier 16a) to order (v/c)^2: H = (1/2) (g - 1) "
                           "(Z alpha hbar c / (m^2 c^2 r^3)) L . S; the (g - 1) holds the Thomas half"),
            ("Wigner rotation", "none: two boosts compose to a boost and a rotation, a fact of the Lorentz group, "
                                "kinematics with no action"),
            ("evidence", "the doublet and the rotation are closed forms; the body at rest marks the atom or the "
                         "boosts")],
    "17a": [("field", "L = integral 1/2 [(d_t phi)^2 / c^2 - |grad phi|^2] dx, a free massless scalar between two "
                      "plates (Dirichlet ends)"),
            ("lattice", "the sites a apart: L = sum 1/2 [phi_dot_i^2 / c^2 - (phi_(i+1) - phi_i)^2 / a^2] a, a chain "
                        "of masses and springs (Tier 9), whose normal modes are the field's"),
            ("vacuum", "each mode keeps its ground energy hbar omega / 2; the Casimir energy is their sum less the "
                       "bulk and surface terms (A17a.1)")],
    "17b": [("QED", "L = psi-bar (i hbar c gamma^mu D_mu - m c^2) psi - F_mu_nu F^mu_nu / (4 mu0), with "
                    "D_mu = d_mu + i e A_mu / hbar: Dirac's density (Tier 16a) coupled to Maxwell's"),
            ("calculators", "the series in alpha / pi of its Feynman diagrams: a_e to order 3 (A17b.1) and the "
                            "tree-level Compton cross-section of Klein and Nishina; no run in t"),
            ("model error", "the first omitted term of the series, |A_(n+1)| (alpha / pi)^(n+1) (item 72)")],
    "17c": [("gauge and Higgs", "Wilson's action on the lattice, S = beta sum_P (1 - cos theta_P) - kappa sum_(x,mu) "
                                "Re(phi_x* U_(x,mu) phi_(x+mu)): the plaquette's angle theta_P is the lattice's F, "
                                "and the hop is the covariant derivative"),
            ("phi^4", "S = sum_x [-2 kappa sum_mu phi_x phi_(x+mu) + phi_x^2 + lambda (phi_x^2 - 1)^2], the Euclidean "
                      "action of the scalar on the lattice"),
            ("Ising", "the weight exp(-H / kT), H = -J sum s_i s_j: the Euclidean action of the spins"),
            ("no L in t", "each run is a Markov chain that samples exp(-S) (Metropolis, Wolff), with no motion in t; "
                          "the Scene's clock counts the sweeps")],
    "17d": [("Standard Model", "L = -1/4 sum F^a_mu_nu F^a mu_nu + sum psi-bar i gamma^mu D_mu psi + |D_mu Phi|^2 - "
                               "V(Phi) + Yukawa terms, the gauge group SU(3) x SU(2) x U(1)"),
            ("calculators", "tree-level relations of this density (m_W from m_Z and the mixing angle, the Z's widths, "
                            "the CKM row, the octet's mass relation) and the running of alpha_s by the "
                            "renormalization group, a flow in the scale with no action in t"),
            ("model error", "the first omitted order: the loop corrections, of order alpha / pi or alpha_s / pi "
                            "(item 72)")],
    "18a": [("Einstein-Hilbert", "S = c^4 / (16 pi G) integral R sqrt(-g) d^4x + S_matter, in the flat "
                                 "Robertson-Walker metric ds^2 = -N^2 c^2 dt^2 + a(t)^2 dx^2"),
            ("minisuperspace", "per unit comoving volume, S = (3 c^2 / 8 pi G) integral (-a a_dot^2 / N - N a^3 "
                               "rho(a) 8 pi G / (3 c^2)) dt, with rho = rho_m a^-3 + rho_r a^-4 + rho_Lambda; a is "
                               "the coordinate and N the multiplier"),
            ("equations", "d/dN = 0 gives Friedmann's first equation H^2 = H0^2 E(a)^2, a constraint like E = 0; the "
                          "Euler-Lagrange equation in a gives a_ddot / a = -H0^2 / 2 (Omega_m a^-3 + 2 Omega_r a^-4 "
                          "- 2 Omega_Lambda)"),
            ("hosts", "a free host has L = 1/2 m |v|^2: the empty universe's flow, in which a = 1 + H0 t")],
    "18c": [("Saha", "none in t: ionization at equilibrium is the least free energy F = E - T S of electrons, protons "
                     "and atoms, chemical potentials balanced (Saha 1920); the background is Tier 18a's a(t)"),
            ("breakdown", "recombination falls out of equilibrium as the rate drops below H; a rate law (Peebles), "
                          "a Markov process with no L"),
            ("hosts", "a free host has L = 1/2 m |v|^2, the marker of the flow")],
    "18d": [("growth", "a pressureless fluid in the expanding background: L = a^3 [1/2 rho a^2 |x_dot|^2 - rho Phi] "
                       "per comoving volume, with Poisson's equation for Phi; its linear equation is "
                       "delta_ddot + 2 H delta_dot = 4 pi G rho delta"),
            ("Jeans", "with pressure, the term -c_s^2 k^2 delta / a^2 enters: scales below the Jeans length oscillate"),
            ("hosts", "a free host has L = 1/2 m |v|^2, the marker of the flow")],
    "19": [("hydrostatic", "a variational principle: the energy E = Omega + U of the gas ball is stationary under the "
                           "variations that keep each shell's mass (Chandrasekhar 1939); its Euler equation is "
                           "dP/dr = -G m rho / r^2"),
           ("polytrope", "P = K rho^(1 + 1/n): Lane-Emden's equation is the Euler-Lagrange equation of "
                         "L = xi^2 [1/2 theta'^2 - theta^(n+1) / (n + 1)]"),
           ("Eddington", "none: a balance of the radiation force on the electrons against gravity"),
           ("atmosphere", "none in t: Saha's and Boltzmann's equilibrium, the least free energy")],
}


def _series_rows(alpha, label):
    from simulation.presets import tier17b
    rows = []
    for order in tier17b.ORDERS:
        rows.append((f"a_e to order {order}, {label}", f"{tier17b.series(alpha, order):.12e}",
                     f"first omitted term {tier17b.omitted_term(alpha, order):.2e}"))
    rows.append((f"alpha / pi, {label}", f"{alpha / 3.141592653589793:.4e}", "the series' small parameter: "
                 "each order falls by it"))
    return rows


def _anomaly():
    from simulation.presets import tier17b
    return _series_rows(tier17b.ALPHA, "our alpha")


def _ten_alpha():
    from simulation.presets import tier17b
    return _series_rows(tier17b.ten_alpha(), "ten times alpha")


def _kusch_foley():
    from simulation.presets import tier17b
    return [("Schwinger's alpha / 2 pi", f"{tier17b.schwinger_first_term():.6e}",
             f"first omitted term {tier17b.omitted_term(tier17b.ALPHA, 1):.2e}, below Kusch and Foley's sigma")]


def _compton_sweep():
    from simulation.presets import tier17b
    return [(f"sigma_KN / sigma_T at {energy:g} MeV", f"{ratio:.4f}", f"E / (m c^2) = {energy / 0.51099895:.3g}: "
             + ("Thomson within 1e-2" if abs(ratio - 1.0) < 1e-2 else "past Thomson's limit: the photon's "
                "momentum is not small")) for energy, ratio in tier17b.sweep_table()]


def _compton_breakdown():
    from simulation.presets import tier17b
    ratio = tier17b.ratio_to_thomson(tier17b.BREAKDOWN_MEV)
    return [("sigma_KN / sigma_T at 0.5 MeV", f"{ratio:.4f}", "E / (m c^2) = 0.978: past Thomson's limit, "
             "the classical scattering breaks")]


def _casimir():
    from simulation import casimir_readings as casimir
    rows = []
    for row in casimir.lattice_rows():
        rows.append((f"E / E_continuum - 1 at N = {row['N']}", f"{row['deviation']:.3e}",
                     f"pi^2 / (240 M^2) = {row['predicted']:.3e}: the lattice's term in (a / L)^2"))
    plates = casimir.plate_figures()
    rows.append(("plates' pressure at 1 micrometre, Pa", f"{plates['pressure']:.4e}",
                 "-pi^2 hbar c / (240 d^4), the continuum's figure"))
    return rows


def _doublet():
    from physics.quantum.thomas import spin_orbit as so
    from simulation.presets import tier16b_fine_structure as tier16b
    from simulation.presets import tier16c_thomas as thomas
    record = tier16b.nist_splitting(2)
    measured, sigma = record.value, record.sigma.value
    rows = []
    for label, found in (("no Thomas half", so.doublet(thomas=False)), ("Thomas half", so.doublet(thomas=True)),
                         ("Thomas half + a_e", so.doublet_with_anomaly(thomas=True))):
        hz = thomas._theory_hertz(found).value
        rows.append((f"2P doublet, {label}, Hz", f"{hz:.6e}", f"{(hz - measured.value) / sigma:+.1f} sigma from "
                     f"NIST's {measured.value:.6e} +- {sigma:.2g}, before the model error"))
    alpha = 7.2973525693e-3  # CODATA 2018, the leading-order speed share of the 2P electron, Z alpha / n
    rows.append(("(v / c)^2 = (alpha / 2)^2", f"{(alpha / 2.0) ** 2:.2e}", "the order of the first omitted term: "
                 "the Pauli limit holds"))
    return rows


def _wigner():
    from simulation.presets import tier16c_thomas as thomas
    rows = []
    for beta, angle, _cosine in thomas.sweep_rows():
        small = beta * beta / 2.0
        rows.append((f"angle at beta = {beta:g}, rad", f"{angle.value:.5f}",
                     f"beta^2 / 2 = {small:.5f}; " + ("the Thomas limit within 1e-2" if abs(angle.value / small - 1.0)
                                                    < 1e-2 else "past the small-beta limit")))
    return rows


def _zitterbewegung():
    from simulation.presets import tier16a
    found = tier16a.zitterbewegung_run()
    width = tier16a.ZB_WIDTH
    return [("omega / (m c^2 / hbar)", f"{found['frequency']:.4f}", "2, Dirac's 2 m c^2 / hbar"),
            ("amplitude / (hbar / m c)", f"{found['amplitude']:.4f}", f"against the width {width:g}: "
             f"{found['amplitude'] / width:.3f}; the trembling mixes the energies' two signs"),
            ("positive-energy amplitude", f"{found['positive_amplitude']:.2e}", "the packet of one sign does not "
             "tremble: Schrodinger's side of the edge")]


def _muon():
    from simulation.presets import tier16a
    omega, amplitude = tier16a.muonic_zitterbewegung()
    omega_e, amplitude_e = tier16a.zitterbewegung_frequency(), tier16a.zitterbewegung_amplitude()
    return [("omega, rad/s", f"{omega:.4e}", f"{omega / omega_e:.1f} times the electron's"),
            ("amplitude hbar / (2 m c), m", f"{amplitude:.4e}", f"1/{amplitude_e / amplitude:.1f} of the electron's")]


def _klein_step():
    from simulation.presets import tier16a
    height, energy = tier16a.KLEIN_HEIGHT, tier16a.KLEIN_ENERGY
    return [("V0 / (m c^2)", f"{height:g}", f"past E + m c^2 = {energy + 1.0:g}: the Klein zone; the step makes pairs, "
             "the one-particle theory breaks (QED, Tier 17b)"),
            ("R", f"{tier16a.klein_reflection(height):.4f}", f"below 1; the limit at V0 -> inf is "
             f"{tier16a.klein_limit():.4f}")]


def _klein_sweep():
    from simulation.presets import tier16a
    rows = []
    for height in tier16a.KLEIN_HEIGHTS:
        side = "Klein zone" if height > tier16a.KLEIN_ENERGY + 1.0 else "below the zone"
        rows.append((f"R at V0 = {height:g} m c^2", f"{tier16a.klein_reflection(height):.4f}", side))
    return rows


def _lattice():
    from simulation.presets import tier16a
    return [(f"v_g lattice / continuum at k dx = {kdx:g}", f"{tier16a.lattice_ratio(kdx):.4f}",
             "the continuum within 1e-2" if abs(tier16a.lattice_ratio(kdx) - 1.0) < 1e-2 else
             "past the lattice's edge: k dx not small") for kdx in tier16a.KG_RATIOS]


EDGES = {  # the marker body's name -> the rows (parameter, value, the side of the edge)
    "Dirac packet, mixed spinor": _zitterbewegung,
    "Dirac particle of the muon's mass": _muon,
    "Dirac packet on a step, V0 = 6 mc^2": _klein_step,
    "Dirac packet, step height swept": _klein_sweep,
    "Klein-Gordon field on a grid": _lattice,
    "Hydrogen, the 2P doublet with the Thomas half": _doublet,
    "Two boosts, the Wigner rotation swept in beta": _wigner,
    "Lattice field 1": _casimir,  # the chain's first site marks the lattice field (Tier 17a)
    "Electron, g - 2 from the series": _anomaly,
    "Electron beam, Kusch and Foley": _kusch_foley,
    "Photon on a free electron, energy swept": _compton_sweep,
    "Photon of 0.5 MeV on an electron": _compton_breakdown,
    "Electron in a universe with ten times alpha": _ten_alpha,
}


def _cosmos(scene):
    """Tiers 18a, 18c and 18d (decision A12.10): the universe's state at the stop, the Euler-Lagrange equation of the
    minisuperspace action in a checked by differences of a(t), and each galaxy or host's recession speed over c."""
    from physics.cosmology.expansion import expansion
    from physics.cosmology.expansion.units import MEGAPARSEC_M
    rows, light = [], 299792458.0
    universe = getattr(scene, "_expanding", None)
    if universe is not None:
        reading = scene.universe_reading()
        args, t = universe["args"], reading["time"]
        h0 = args[0] * 1000.0 / MEGAPARSEC_M  # 1/s
        om, ol, orad = args[1], args[2], args[3]
        a = reading["a"]
        dt = 1e-3 * t  # Gyr
        seconds = dt * 1e9 * 365.25 * 86400.0
        a_minus, a_plus = expansion.scale_factor(t - dt, *args), expansion.scale_factor(t + dt, *args)
        found = (a_plus - 2.0 * a + a_minus) / (seconds * seconds) / a
        el = -0.5 * h0 * h0 * (om / a ** 3 + 2.0 * orad / a ** 4 - 2.0 * ol)
        rows += [("a, z at the stop", f"{a:.6f}, {reading['z']:.4f}", f"t = {t:.4f} Gyr; q = {reading['q']:.4f}, "
                  + ("accelerating" if reading["accelerating"] else "decelerating")),
                 ("a_ddot / a by differences, 1/s^2", f"{found:.6e}", f"the Euler-Lagrange equation in a gives "
                  f"{el:.6e}: share {abs(found / el - 1.0):.1e}, the differences' own error (h^2)"),
                 ("Omega_Lambda / (Omega_m a^-3) now", f"{ol * a ** 3 / om:.4f}" if om else "inf",
                  "above 1/2: Lambda drives the acceleration" if om and ol * a ** 3 / om > 0.5 else
                  "below 1/2: matter decelerates")]
    for obj in scene.objects():
        speed = sum(c.value ** 2 for c in scene.reading(obj.id).v.components) ** 0.5
        if speed > 0.0:
            share = speed / light
            rows.append((f"{obj.name}: v / c at the stop", f"{share:.4f}", "Newton's flow within 1e-2" if share < 1e-2
                         else "the Hubble flow is no Newtonian motion here: v / c is not small, and the evidence "
                              "uses Friedmann's a(t)"))
    return rows


def _recombination():
    from simulation.datasets.cosmology import PLANCK_Z_STAR
    from simulation.presets import tier18c
    z_half, z_tau = tier18c.saha_half()[0], tier18c.saha_tau_one()[0]
    z_star = PLANCK_Z_STAR.value.value
    return [("Saha's z of x_e = 1/2", f"{z_half:.2f}", f"Planck's z_* = {z_star:.2f}: Saha is {z_half - z_star:.0f} "
             "above; equilibrium fails as the rate falls below H, the edge to a rate law"),
            ("Saha's z of tau = 1", f"{z_tau:.2f}", f"{z_tau - z_star:+.0f} from z_*")]


def _growth():
    from physics.cosmology.growth import growth
    from physics.cosmology.recombination.optical_depth import OMEGA_M, OMEGA_R
    from simulation.presets import tier18d
    a = tier18d.A_BASE
    d = growth.growth_factor(a, OMEGA_M, Or=OMEGA_R)
    f, _ = growth.growth_rate_with_error(a, OMEGA_M, Or=OMEGA_R)
    linder = growth.linder_rate(a, OMEGA_M, Or=OMEGA_R)
    return [("D(a) at a = 0.5, D(1) = 1", f"{d:.6f}", f"Einstein-de Sitter's a = {a:g}: Lambda slows the growth"),
            ("f = d ln D / d ln a at a = 0.5", f"{f:.5f}", f"Linder's Omega_m(a)^0.55 = {linder:.5f}, a fit of "
             f"share {abs(linder / f - 1.0):.1e}")]


def _jeans():
    from physics.cosmology.growth import jeans
    scales = jeans.decoupling_scales()
    mpc = 3.0856775814913673e22
    return [("Jeans length before z_*, Mpc", f"{scales['lambda_before'] / mpc:.3f}", "the photon-baryon fluid, "
             f"c_s / c = {scales['c_s_before'] / 299792458.0:.3f}: pressure holds the baryons"),
            ("Jeans length after z_*, pc", f"{scales['lambda_after'] / mpc * 1e6:.1f}", "the adiabatic gas: scales "
             "above it grow")]


def _polytrope():
    from simulation.presets import tier19_stars as stars
    rows = []
    for n in (1.5, 3):
        ball = stars.sun_structure(n)
        rows.append((f"n = {n:g}: rho_c / rho_mean, T_c", f"{ball.density_ratio.value:.2f}, "
                     f"{ball.central_temperature.value:.4e} K", f"E = -3 G M^2 / ((5 - n) R): bound for n < 5"))
    return rows


def _eddington():
    from simulation.presets import tier19_stars as stars
    sun = stars.sun_eddington_luminosity().value
    massive = stars.massive_eddington_luminosity().value
    return [("L_sun / L_Edd", f"{3.828e26 / sun:.2e}", "far below 1: gravity holds the gas (IAU nominal L_sun)"),
            ("L / L_Edd at 100 solar masses", f"{stars.ILLUSTRATIVE_MASSIVE_LUMINOSITY * 3.828e26 / massive:.2f}",
             "the radiation force as a share of gravity; at 1 the balance ends (an illustrative L)")]


def _balmer():
    from simulation.presets import tier19_stars as stars
    temperature, share = stars.balmer_peak_result()
    return [("T of the n = 2 share's peak", f"{temperature:g} K", f"share {share:.3e}; below A19.3's limit near "
             "11 200 K, where Saha's and Boltzmann's equilibrium holds")]


KEY_EDGES = {"SUN_AS_A_POLYTROPE": _polytrope, "EDDINGTON_LIMIT": _eddington, "BALMER_PEAK": _balmer,
             "RECOMBINATION_SAHA": _recombination, "RECOMBINATION_BREAKDOWN": _recombination,
             "GROWTH_BASE": _growth, "JEANS_DECOUPLING": _jeans}  # decision A12.11: edges by the preset's key
TIER_EDGES = {"18a": _cosmos, "18c": _cosmos, "18d": _cosmos}


def _preset_of(world):
    """The preset of a late tier whose name is the program's title, or None (decision A12.8)."""
    form = getattr(world, "form", None)
    title = getattr((form.header if form is not None else {}).get("title"), "text", None)
    if title is None and form is not None:
        title = form.header.get("title")
    if not isinstance(title, str):
        return None
    from simulation.presets import ALL
    from simulation.presets.evidence_kept import LATE_TIERS
    return next((p for p in ALL if p.name == title and str(p.tier) in LATE_TIERS), None)


def _plain(x):
    """(value, standard uncertainty) of a figure: a Measurement's sigma, a quantity's radius, or a float."""
    sigma = getattr(x, "sigma", None)
    value = getattr(x, "value", x)
    if sigma is not None:
        return float(getattr(value, "value", value)), float(getattr(sigma, "value", sigma))
    if hasattr(value, "value"):
        return float(value.value), float(getattr(value, "radius", 0.0))
    return float(value), float(getattr(x, "radius", 0.0) or 0.0)


def evidence_edges(world, scene):
    """Decision A12.8: each row of the preset's evidence, read at the run, as an edge of the tree: the theory beside the
    measurement in standard uncertainties, its model error combined (A0.40: 3 sigma agree, 5 sigma disagree)."""
    preset = _preset_of(world)
    if preset is None or preset.evidence is None or scene is None:
        return None
    rows = []
    for row in preset.evidence(scene):
        if len(row) < 3:
            continue
        label, theory, measured = row[0], row[1], row[2]
        model = row[3] if len(row) > 3 and row[3] is not None else None
        try:
            t, t_sigma = _plain(theory)
            m, m_sigma = _plain(measured)
            model_sigma = float(model.size.value) if model is not None else 0.0
        except (TypeError, ValueError, AttributeError):
            continue
        combined = (t_sigma ** 2 + m_sigma ** 2 + model_sigma ** 2) ** 0.5
        z = (t - m) / combined if combined > 0.0 else float("inf") if t != m else 0.0
        verdict = "agree" if abs(z) <= 3.0 else "disagree" if abs(z) >= 5.0 else "between 3 and 5 sigma"
        rows.append((str(label)[:110], f"{t:.6g}", f"{m:.6g} +- {m_sigma:.2g}", f"{z:+.1f}", verdict))
    if not rows:
        return None
    return table.columns(("evidence row", "theory", "measured", "z", "the theory's side"), rows)


def edges(world, scene=None):
    """The rows of each marker body of the world that EDGES knows, then the preset's evidence read at the run; None
    where neither gives a row."""
    names = [obj.name for obj in scene.objects()] if scene is not None else [
        str(getattr(p, "name", "")) for p in getattr(world, "particles", ())]
    rows = []
    for name in names:
        made = EDGES.get(name)
        if made is not None:
            rows += [(name, *row) for row in made()]
    form = getattr(world, "form", None)
    stated = str(getattr(getattr(form, "tier", None), "stated", "") or "")
    if stated in TIER_EDGES and scene is not None:
        rows += [("the world", *row) for row in TIER_EDGES[stated](scene)]
    preset = _preset_of(world)
    if preset is not None and preset.key in KEY_EDGES:
        rows += [("the world", *row) for row in KEY_EDGES[preset.key]()]
    lines = table.columns(("body", "parameter", "value", "the tree's edge"), rows) if rows else []
    found = evidence_edges(world, scene)
    if found:
        lines += ([""] if lines else []) + found
    return lines or None
