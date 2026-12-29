"""Tier 14b.2's presets: the Lyman-alpha line and the H-alpha components against NIST, and the levels of the run for
every l below n, all calculators in which no body moves.

LYMAN_ALPHA_SCHRODINGER sets the Schrodinger line 121.56845 nm beside NIST's observed 121.56699 nm: 7.3 sigma without
the first omitted term, 0.8 sigma with it. HALPHA_ALLOWED_COMPONENTS sets the Schrodinger H-alpha line beside the
seven allowed components of NIST's table, each separately. HYDROGEN_LEVELS_BY_L shows the run's levels for l > 0 at
the Coulomb values (A14b.5). The explainers read their numbers from the evidence rows and the runs.
"""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.quantum.atom import radial_l, series
from simulation.epistemic.data import Measurement
from simulation.datasets.hydrogen_series import HALPHA_COMPONENTS, HYDROGEN_SERIES, LYMAN_ALPHA_OBS
from simulation.presets.preset import Preset

HYDROGEN_MASS_KG = 1.6735575e-27  # kg: a hydrogen atom at rest, its mass as a calculator's body (the proton's)
ONE_SECOND = decimal("1", SECOND)


def _calculator(name):
    """A plane, one second, and the hydrogen atom `name` at rest at the origin: nothing moves."""

    def build(scene):
        scene.set_axes(2)
        scene.set_step_size(ONE_SECOND)
        origin = Vector2(decimal("0", METRE), decimal("0", METRE))
        still = Vector2(decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND))
        scene.add_body(name, origin, still, mass=decimal(f"{HYDROGEN_MASS_KG:.10e}", KILOGRAM))
        scene.stop_at_time(ONE_SECOND)

    return build


def _metres(nm):
    return decimal(f"{nm * 1e-9:.12e}", METRE)


def lyman_evidence(scene):
    """The Schrodinger Lyman-alpha line beside NIST's observed line, bare and with the first omitted term (A14b.7).

    The model error is combined with the measured sigma in quadrature (JCGM 100:2008, 5.1.2): the wavelength's
    error of the first omitted term, the Dirac shift of the 1s - 2p centre, is 0.00184 nm."""
    measured_row = HYDROGEN_SERIES[LYMAN_ALPHA_OBS]
    lam_nm = series.schrodinger_wavelength_vacuum_nm(2, 1)
    bare = ("Schrodinger, reduced mass (no first omitted term)", _metres(lam_nm), measured_row)
    lam_m = lam_nm * 1e-9
    shift_m = lam_m * lam_m * series.centre_model_error_cm() * 100.0  # cm^-1 to m^-1, then to m (A14b.7)
    sigma = measured_row.sigma.value
    both = (sigma * sigma + shift_m * shift_m) ** 0.5
    logged = Measurement(
        LYMAN_ALPHA_OBS,
        measured_row.value,
        decimal(f"{both:.6e}", METRE),
        measured_row.source,
        f"{measured_row.note}; its sigma in quadrature with the first omitted term, {shift_m * 1e9:.5f} nm (A14b.7)",
    )
    dressed = ("Schrodinger plus first omitted term (Dirac alpha^2 shift, labelled estimate)", _metres(lam_nm), logged)
    return [bare, dressed]


# The levels of each allowed component of HALPHA_COMPONENTS: (n_upper, j_upper, n_lower, j_lower), from the ASD's
# rows (the upper level is the n = 3 term, the lower the n = 2 term), for the Dirac component positions (A14b.7).
HALPHA_LEVELS = {
    "H-alpha, 2p 2P1/2 - 3d 2D3/2, air, observed": (3, 1.5, 2, 0.5),
    "H-alpha, 2s 2S1/2 - 3p 2P3/2, air, observed": (3, 1.5, 2, 0.5),
    "H-alpha, 2p 2P1/2 - 3s 2S1/2, air, Ritz": (3, 0.5, 2, 0.5),
    "H-alpha, 2s 2S1/2 - 3p 2P1/2, air, observed": (3, 0.5, 2, 0.5),
    "H-alpha, 2p 2P3/2 - 3d 2D5/2, air, observed": (3, 2.5, 2, 1.5),
    "H-alpha, 2p 2P3/2 - 3d 2D3/2, air, Ritz": (3, 1.5, 2, 1.5),
    "H-alpha, 2p 2P3/2 - 3s 2S1/2, air, Ritz": (3, 0.5, 2, 1.5),
}


def halpha_evidence(scene):
    """The Schrodinger H-alpha line beside each allowed component of NIST's table, each on its own (A14b.6, A14b.7).

    The seven allowed components are the rows of HALPHA_COMPONENTS (four observed, three Ritz), without the M1 line, which the dipole
    rule forbids. The model error of each is the first omitted term: the difference between its Dirac position (the
    fine structure of its n = 3 and n = 2 levels) and the Schrodinger line, in air. It is combined with the component's
    NIST sigma in quadrature (JCGM 100:2008, 5.1.2). Each verdict is a separate comparison, statistical (A0.40)."""
    lam_nm = series.schrodinger_wavelength_air_nm(3, 2)
    rows = []
    for label, measurement in HALPHA_COMPONENTS.measurements.items():
        if "M1" in label:  # A14b.6: the forbidden line is not compared with the allowed prediction
            continue
        upper, j_upper, lower, j_lower = HALPHA_LEVELS[label]
        m_nm = series.dirac_component_model_error_nm(upper, j_upper, lower, j_lower)
        sigma = measurement.sigma.value
        both = (sigma * sigma + (m_nm * 1e-9) ** 2) ** 0.5
        logged = Measurement(
            label,
            measurement.value,
            decimal(f"{both:.6e}", METRE),
            measurement.source,
            f"{measurement.note}; sigma in quadrature with the first omitted term, {m_nm:.6f} nm (A14b.7)",
        )
        rows.append((f"Schrodinger H-alpha, air, first omitted term {m_nm:.4f} nm ({label})",
                     _metres(lam_nm), logged))
    return rows


TIER14B_SERIES_PRESETS = [
    Preset(
        "LYMAN_ALPHA_SCHRODINGER",
        "Lyman-alpha: the Schrodinger line against NIST, with and without its first omitted term",
        "The 1s - 2p line of hydrogen, 121.56845 nm in the Schrodinger atom with the reduced mass, against NIST's observed "
        "121.56699 nm. Without the first omitted term the separation is 7.3 sigma, a disagreement; with Dirac's alpha^2 "
        "shift of the centre carried as the model error, it is 0.8 sigma.",
        _calculator("H atom"),
        focus="H atom",
        view="plane",
        tier="14b",
        evidence=lyman_evidence,
    ),
    Preset(
        "HALPHA_ALLOWED_COMPONENTS",
        "H-alpha: the Schrodinger line against each allowed component",
        "The 3 - 2 line of hydrogen, 656.2883 nm in the Schrodinger atom (air), set beside each of the seven components "
        "that the dipole rule allows in NIST's table. Bare, each is 449 to 5 277 sigma away; with its first omitted "
        "term, the fine structure of its Dirac position, each agrees within 1.04 sigma.",
        _calculator("H atom"),
        focus="H atom",
        view="plane",
        tier="14b",
        evidence=halpha_evidence,
    ),
    Preset(
        "HYDROGEN_LEVELS_BY_L",
        "The run's levels for every l below n, at the Coulomb values",
        "The radial equation solved for l = 0 to 3 and n = 2 to 4: each level -1/(2 n^2) to the labelled error of the "
        "run, the degeneracy in l that the Schrodinger atom has.",
        _calculator("H atom"),
        focus="H atom",
        view="plane",
        tier="14b",
        evidence=None,
    ),
]


def levels_by_l():
    """The run's energies (hartree) and errors for n = 2..4 and every l below n, as (n, l, energy, error)."""
    out = []
    for n in (2, 3, 4):
        for l in range(n):
            level = radial_l.eigenvalue(n, l)
            out.append((n, l, level.value, level.estimate))
    return out
