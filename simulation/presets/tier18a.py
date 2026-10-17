"""Tier 18a's calculator presets: the supernovae's Hubble diagram against three models, the age of the
universe for three sets of parameters, and the Hubble tension between two measured H0.

Each world is a Hubble flow: free galaxies on a line, each with the velocity H0 x of Hubble's law at t = 0,
under no force. With no force the flow is exact (the empty universe, Milne's), so the scene runs it step by
step and the calculator checks every step. The figures the explainers quote come from the calculator: the
distance moduli, the fit and the ages, from engine/tier18a_cosmology, and the measurements, from
simulation/datasets. Each build function calls the Scene's public methods and nothing else.
"""

from functools import lru_cache

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier18a_cosmology.fit import chi2_at
from engine.tier18a_cosmology.friedmann import age, distance_modulus
from engine.tier18a_cosmology.units import MEGAPARSEC_M
from simulation.data import Measurement
from simulation.datasets.cosmology import (
    GIGAYEAR,
    GLOBULAR_CLUSTER_AGE,
    KM_PER_S_PER_MPC,
    PLANCK_AGE,
    PLANCK_H0,
    PLANCK_OMEGA_M,
    SHOES_2022,
    SHOES_H0,
)
from simulation.datasets.pantheon_plus import PANTHEON_PLUS, table
from simulation.presets.preset import Preset

PLANCK_OMEGA_R = 9.1e-5  # photons and three massless neutrinos at h = 0.674 (docs/tier_notes/tier18a.md)
STEPS = 400  # the run is cut into 400 steps; the free flow is exact at any step size
GRID = tuple(round(0.05 * i, 2) for i in range(1, 21))  # the coarse scan of Ω_m: 0.05 to 1.00
FINE = 0.005  # the fine step about the coarse minimum, and the half-width of the parabola's three points
BINS = ((0.01, 0.1), (0.1, 0.2), (0.2, 0.4), (0.4, 0.8), (0.8, 1.5), (1.5, 2.3))  # redshift bins


def _km_per_s_per_mpc(record):
    """A Hubble constant record, held in 1/s, as the printed number in km/s/Mpc."""
    return record.value.value / KM_PER_S_PER_MPC.value


def _si(record):
    return record.value.value


# --- the supernova fit (A18.2: diagonal errors, the offset marginalised) ---------------------------------------


@lru_cache(maxsize=None)
def supernova_fit():
    """Flat ΛCDM's Ω_m from the Pantheon+SH0ES table: a coarse scan, a fine scan about its minimum, and a parabola
    through the fine minimum and its two neighbours. Returns the fitted Ω_m, its one-sigma half-width (Δχ² = 1),
    and the Δχ² of Einstein–de Sitter and of Milne's empty open universe, each against the fitted minimum."""
    zs, mus, sigmas = table()

    def chi(om):
        return chi2_at(zs, mus, sigmas, om, 1.0 - om)  # flat: Ω_Λ = 1 − Ω_m, radiation neglected

    coarse = {om: chi(om) for om in GRID}
    centre = min(coarse, key=coarse.get)
    fine = {round(centre + FINE * k, 4): chi(round(centre + FINE * k, 4)) for k in range(-4, 5)}
    best = min(fine, key=fine.get)
    f0, fp, fm = fine[best], fine[round(best + FINE, 4)], fine[round(best - FINE, 4)]
    curvature = (fp + fm - 2.0 * f0) / (2.0 * FINE * FINE)  # χ² ≈ A (Ω_m − x)² + B
    vertex = best - FINE * (fp - fm) / (2.0 * (fp - 2.0 * f0 + fm))
    sigma = (1.0 / curvature) ** 0.5  # Δχ² = 1 at vertex ± σ
    chi_min = chi2_at(zs, mus, sigmas, vertex, 1.0 - vertex)
    eds = chi2_at(zs, mus, sigmas, 1.0, 0.0)
    milne = chi2_at(zs, mus, sigmas, 0.0, 0.0)  # Ω_m = Ω_Λ = 0: Ω_k = 1, open
    return {
        "omega_m": vertex,
        "sigma": sigma,
        "low": vertex - sigma,
        "high": vertex + sigma,
        "chi2_min": chi_min,
        "eds": eds - chi_min,
        "milne": milne - chi_min,
        "count": len(zs),
    }


@lru_cache(maxsize=None)
def residual_bins():
    """Each redshift bin's weighted mean residual, after the common offset Δ̂ = Σ w r / Σ w is removed (the
    absolute magnitude and H0 in one), for the three models: Einstein–de Sitter, Milne and the fitted flat ΛCDM.
    Returns {model: [(low, high, count, mean, error), ...]}; the error is 1 / sqrt(Σ w) over the bin."""
    zs, mus, sigmas = table()
    fit_om = supernova_fit()["omega_m"]
    models = {
        "Einstein–de Sitter": lambda z: distance_modulus(z, H0=70.0, Om=1.0, OL=0.0),
        "Milne (empty, open)": lambda z: distance_modulus(z, H0=70.0, Om=0.0, OL=0.0),
        "flat ΛCDM, fitted Ω_m": lambda z: distance_modulus(z, H0=70.0, Om=fit_om, OL=1.0 - fit_om),
    }
    out = {}
    weights = [1.0 / (s * s) for s in sigmas]
    for name, model in models.items():
        r = [mu - model(z) for z, mu in zip(zs, mus)]
        offset = sum(w * x for w, x in zip(weights, r)) / sum(weights)  # Δ̂, the common offset
        rows = []
        for low, high in BINS:
            idx = [i for i, z in enumerate(zs) if low < z <= high]
            sw = sum(weights[i] for i in idx)
            mean = sum(weights[i] * (r[i] - offset) for i in idx) / sw
            rows.append((low, high, len(idx), mean, 1.0 / sw ** 0.5))
        out[name] = rows
    return out


# --- the ages (flat ΛCDM with Ω_r, or Einstein–de Sitter) --------------------------------------------------------


@lru_cache(maxsize=None)
def ages():
    """The ages in gigayears that each H0 implies, flat ΛCDM (with Planck's Ω_m and Ω_r) and Einstein–de Sitter."""
    planck_h0 = _km_per_s_per_mpc(PLANCK_H0)
    shoes_h0 = _km_per_s_per_mpc(SHOES_H0)
    om = PLANCK_OMEGA_M.value.value
    return {
        "planck": age(H0=planck_h0, Om=om, Or=PLANCK_OMEGA_R),
        "eds": age(H0=planck_h0, Om=1.0, OL=0.0),
        "eds_shoes": age(H0=shoes_h0, Om=1.0, OL=0.0),
        "shoes": age(H0=shoes_h0, Om=om, Or=PLANCK_OMEGA_R),
        "planck_h0": planck_h0,
        "shoes_h0": shoes_h0,
    }


def _planck_flow_si():
    return _si(PLANCK_H0)


# --- the worlds: Hubble flows --------------------------------------------------------------------------------


def _hubble_flow(scene, hosts, h0, stop):
    """Free galaxies on one line, each at x0 with the velocity h0 x0 (Hubble's law at t = 0) and no force, for
    `stop` seconds. Each host is (name, x0 in Mpc). The flow is the empty universe's, which the calculator
    integrates exactly at any step, since no force acts on a galaxy."""
    scene.set_axes(2)
    scene.set_step_size(Quantity(stop / STEPS, SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(False)
    _add_hosts(scene, hosts, h0)
    scene.stop_at_time(Quantity(stop, SECOND))


def _add_hosts(scene, hosts, h0):
    """Each host as a galaxy of one kilogram (no force acts on it: the mass only names the body)."""
    for name, x_mpc in hosts:
        x0 = x_mpc * MEGAPARSEC_M
        scene.add_body(
            name,
            x=Vector2(Quantity(x0, METRE), Quantity(0.0, METRE)),
            v=Vector2(Quantity(h0 * x0, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND)),
            mass=Quantity(1.0, KILOGRAM),
        )


def supernovae_accelerate(scene):
    """Three hosts of Planck's flow at 50, 500 and 2 000 Mpc, run for one Hubble time 1/H0."""
    h0 = _planck_flow_si()
    _hubble_flow(scene, (("Near host", 50.0), ("Middle host", 500.0), ("Far host", 2000.0)), h0, 1.0 / h0)


def age_of_the_universe(scene):
    """Two hosts of Planck's flow, at 50 and 2 000 Mpc, run for Planck's age, 13.797 Gyr."""
    h0 = _planck_flow_si()
    _hubble_flow(scene, (("Near host", 50.0), ("Far host", 2000.0)), h0, _si(PLANCK_AGE))


def hubble_tension(scene):
    """SH0ES's flow to the left (two hosts at 100 and 1 000 Mpc) and Planck's to the right, the same run: one
    Hubble time of Planck's H0, so the two flows' spreads differ by the ratio of their H0."""
    h0 = _planck_flow_si()
    shoes = _si(SHOES_H0)
    _hubble_flow(scene, (("SH0ES near", -100.0), ("SH0ES far", -1000.0)), shoes, 1.0 / h0)
    _add_hosts(scene, (("Planck near", 100.0), ("Planck far", 1000.0)), h0)


# --- the evidence rows: (theory, prediction, measurement), as the sandbox sets them beside each other ------------


def _omega_measurement():
    fit = supernova_fit()
    return Measurement(
        "Pantheon+SH0ES: flat ΛCDM's Ω_m, from Δχ² = 1",
        Quantity(fit["omega_m"], DIMENSIONLESS),
        Quantity(fit["sigma"], DIMENSIONLESS),
        PANTHEON_PLUS,
        note="A18.2: diagonal errors only; the release's covariance is not in the fit.",
    )


def supernova_evidence(scene):
    """Ω_m rows only for models inside the fitted family, flat ΛCDM: Milne's empty open universe (Ω_k = 1) is not
    a value of the flat family's Ω_m, so it is judged by its Δχ² in the explainer and has no row here. The row's
    σ is the parabola's Δχ² = 1 width; Einstein–de Sitter's 34 σ is that width extrapolated, where its Δχ² of
    652 gives √652 = 25.5 σ."""
    measurement = _omega_measurement()
    return [
        ("Tier 18a: Einstein–de Sitter, Ω_m = 1", Quantity(1.0, DIMENSIONLESS), measurement),
        ("Tier 18a: flat ΛCDM at Planck's Ω_m", PLANCK_OMEGA_M.value, measurement),
    ]


def age_evidence(scene):
    """Each H0's implied age, in two models, against the globular clusters' age of the universe, which needs no
    cosmological model (Valcin et al. 2020). Planck's age and the SH0ES-H0 age are both model outputs, so neither
    is a measurement for the other; their ratio is the ratio of the H0, which the HUBBLE_TENSION preset judges."""
    t = ages()

    def gyr(x):
        return Quantity(x * GIGAYEAR.value, SECOND)

    return [
        ("Tier 18a: Einstein–de Sitter at Planck's H0, 2/(3H0)", gyr(t["eds"]), GLOBULAR_CLUSTER_AGE),
        ("Tier 18a: Einstein–de Sitter at SH0ES's H0, 2/(3H0)", gyr(t["eds_shoes"]), GLOBULAR_CLUSTER_AGE),
        ("Tier 18a: flat ΛCDM with Planck's parameters", gyr(t["planck"]), GLOBULAR_CLUSTER_AGE),
        ("Tier 18a: flat ΛCDM at SH0ES's H0, with Planck's Ω_m", gyr(t["shoes"]), GLOBULAR_CLUSTER_AGE),
    ]


def tension_evidence(scene):
    """The difference of the two H0 against zero, with the two standard uncertainties added in quadrature (A0.40):
    the prediction is SH0ES's H0 less Planck's, the measurement zero with the combined σ."""
    difference = SHOES_H0.value - PLANCK_H0.value
    combined = Quantity(
        (SHOES_H0.sigma.value ** 2 + PLANCK_H0.sigma.value ** 2) ** 0.5, SHOES_H0.value.dimension
    )
    measurement = Measurement(
        "SH0ES's H0 less Planck 2018's H0, with 0 as the value they would share",
        Quantity(0.0, SHOES_H0.value.dimension),
        combined,
        SHOES_2022,
        note="The two standard uncertainties in quadrature; Planck 2018's is Table 2's 0.54 km/s/Mpc.",
    )
    return [("Tier 18a: the two H0 share one value, under flat ΛCDM for Planck", difference, measurement)]


def _preset(key, name, description, build, focus, evidence):
    return Preset(
        key, name, description, build, focus=focus, view="plane", tier="18a", evidence=evidence
    )


TIER18A_PRESETS = [
    _preset(
        "SUPERNOVAE_ACCELERATE",
        "The supernovae's Hubble diagram: flat ΛCDM fits, the empty and the matter-only universes do not",
        "1 590 Pantheon+SH0ES supernovae against three models: Einstein–de Sitter and Milne's empty universe "
        "lie far from the data, and flat ΛCDM with Ω_m = 0.349 fits.",
        supernovae_accelerate,
        focus="Far host",
        evidence=supernova_evidence,
    ),
    _preset(
        "AGE_OF_THE_UNIVERSE",
        "The age of the universe: Planck's 13.79 Gyr, and the matter-only universe's 9.7 Gyr",
        "Planck's parameters give 13.79 Gyr and SH0ES's H0 with Planck's Ω_m 12.7 Gyr, both within 1.5 σ of the "
        "globular clusters' 13.5 ± 0.52 Gyr; Einstein–de Sitter gives 9.68 Gyr at Planck's H0, 7.3 σ short.",
        age_of_the_universe,
        focus="Far host",
        evidence=age_evidence,
    ),
    _preset(
        "HUBBLE_TENSION",
        "The Hubble tension: Planck's H0 and SH0ES's H0 in σ",
        "Planck 2018 gives H0 = 67.36 ± 0.54 from the early universe under ΛCDM; SH0ES gives 73.04 ± 1.04 from "
        "Cepheids and supernovae nearby. They differ by 4.85 σ, in tension and short of five sigma.",
        hubble_tension,
        focus="Planck near",
        evidence=tension_evidence,
    ),
]
