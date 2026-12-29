"""Tier 14b's presets: the Balmer lines from the Schrodinger run, Balmer's formula of 1885, the levels of hydrogen in n, a
heavy atom's 1s electron where the Schrodinger binding breaks down, and muonic hydrogen.

All five are calculator presets, as Tier 14d's and 14a's are: the scene holds one body at rest, and the numbers are the
engine's, read from the radial run (radial.py), the Dirac levels of Tier 16b (dirac.py) and the records in simulation/datasets
(hydrogen_lines.py, balmer_1885.py, particles.py). The Schrodinger levels are the run's; their model error, the fine-structure
bound of A14b.3, is carried beside every Balmer line.
"""

import math

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, decimal
from physics.quantum.atom import balmer, radial
from physics.quantum.atom.constants import PROTON_ELECTRON_MASS_RATIO, RYDBERG_INFINITE
from physics.quantum.fine_structure.constants import ALPHA
from physics.quantum.fine_structure.dirac import electron_rest_cm, energy_above_rest
from simulation.epistemic.data import ModelError
from simulation.datasets import hydrogen_lines
from simulation.datasets.balmer_1885 import ANGSTROM_SCALE, BALMER_1885, BALMER_CONSTANT, BALMER_PRECISION
from simulation.datasets.particles import PARTICLES
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)  # a positive horizon for the lessons' previews; the numbers are the engine's
LINES = {"H-alpha": 3, "H-beta": 4, "H-gamma": 5}  # the upper level of each Balmer line (NIST's observed air lines)
CM_PER_M = 100.0
NM_PER_M = 1e9
RYDBERG_RECORD = RYDBERG_INFINITE  # m^-1, CODATA 2018 (constants.py)
MERCURY_Z = 80  # mercury, the heavy atom of the breakdown: a choice, with no measured figure read here


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))


def hydrogen_atom(scene):
    _at_rest(scene, "Hydrogen atom, at rest")


def balmer_1885(scene):
    _at_rest(scene, "Hydrogen, Balmer's constant")


def hydrogen_levels(scene):
    _at_rest(scene, "Hydrogen, n = 1 to 5")


def mercury_1s(scene):
    _at_rest(scene, "Mercury's 1s electron, Z = 80")


def muonic_hydrogen(scene):
    _at_rest(scene, "Muonic hydrogen")


# --- the Schrodinger run's lines against NIST's air wavelengths (A14b.1 to A14b.3) ------------------------------------------

def air_nm(label):
    """NIST's observed air wavelength of a line, nm, from the record (hydrogen_lines.py)."""
    return hydrogen_lines.BALMER_AIR[f"{label}, air, observed"].value.value * NM_PER_M


def lines():
    """The run's Balmer lines beside NIST: each row the engine's comparison, with the residual in cm^-1."""
    return balmer.comparisons({name: air_nm(name) for name in LINES})


def fine_structure_bound_nm(wavelength_nm):
    """The fine-structure bound of A14b.3 (0.5 cm^-1) as a wavelength near `wavelength_nm`, nm: d lambda = lambda^2 d nu."""
    lam = wavelength_nm * 1e-9
    return balmer.FINE_STRUCTURE_BOUND_CM * CM_PER_M * lam * lam * NM_PER_M  # 0.5 cm^-1 = 50 m^-1; d lambda = lambda^2 d nu


def balmer_evidence(scene):
    """Each run line beside NIST's observed air wavelength, with the fine-structure bound as the model error (A14b.3)."""
    rows = []
    for row in lines():
        name = row["name"]
        bound = fine_structure_bound_nm(row["air_nm"])
        model = ModelError(decimal(f"{bound * 1e-9:.6e}", METRE), "sourced estimate",
                           "the fine-structure bound of A14b.3: 0.5 cm^-1 on each line, from Dirac's levels (16b)")
        rows.append((f"Schrodinger's run, the reduced mass (A14b.2), {name} in air",
                     decimal(f"{row['air_nm'] * 1e-9:.12e}", METRE), hydrogen_lines.BALMER_AIR[f"{name}, air, observed"],
                     model))  # fmt: skip
    return rows


# --- Balmer's formula of 1885 ---------------------------------------------------------------------------------------------

def balmer_wavelength_nm(n, constant_nm):
    """Balmer's lambda = b n^2 / (n^2 - 4), nm, for the level n (n >= 3)."""
    return constant_nm * n * n / (n * n - 4.0)


def balmer_constant_nm():
    return BALMER_1885[BALMER_CONSTANT].value.value * NM_PER_M


def balmer_relative_uncertainty():
    """Balmer's prediction's relative standard uncertainty: the constant's own, Balmer's stated agreement and Angstrom's scale,
    in quadrature (A0.40)."""
    constant = BALMER_1885[BALMER_CONSTANT]
    precision = BALMER_1885[BALMER_PRECISION].sigma.value
    scale = BALMER_1885[ANGSTROM_SCALE].sigma.value
    return math.sqrt((constant.sigma.value / constant.value.value) ** 2 + precision ** 2 + scale ** 2)


def balmer_1885_evidence(scene):
    """Balmer's H-alpha with his constant and its systematics, beside NIST's air line; and the Rydberg constant in air, through
    Edlen's index, with the fine-structure bound as its model error (A14b.2, A14b.3). Both agree."""
    prediction = Quantity(balmer_wavelength_nm(3, balmer_constant_nm()) * 1e-9, METRE,
                          radius=balmer_wavelength_nm(3, balmer_constant_nm()) * 1e-9 * balmer_relative_uncertainty())
    rydberg_air = 1.0 / balmer.air_wavenumber(balmer.rydberg_reduced() * (1.0 / 4.0 - 1.0 / 9.0))  # m, Edlen (A14b.2)
    bound = fine_structure_bound_nm(rydberg_air * NM_PER_M) * 1e-9
    model = ModelError(decimal(f"{bound:.6e}", METRE), "sourced estimate",
                       "the fine-structure bound of A14b.3: 0.5 cm^-1 on the line, from Dirac's levels (16b)")
    measurement = hydrogen_lines.BALMER_AIR["H-alpha, air, observed"]
    return [("Balmer, 1885: b n^2 / (n^2 - 4), H-alpha, with his constant and the scale (UNVERIFIED scale sign)",
             prediction, measurement),
            ("Rydberg constant in air, Edlen's index (A14b.2), H-alpha", decimal(f"{rydberg_air:.12e}", METRE),
             measurement, model)]  # fmt: skip


# --- the levels in n (the run, A14b.1) --------------------------------------------------------------------------------------

def levels():
    """The run's eigenvalues for n = 1 to 5 in hartree, each with its declared error."""
    return {n: radial.eigenvalue(n) for n in range(1, 6)}


# --- a heavy atom's 1s electron (A16b.2): Dirac's binding against the Schrodinger binding -----------------------------------

def binding_cm(Z):
    """Dirac's and Schrodinger's binding energies of the 1s electron of atomic number Z, in cm^-1, with the infinite
    nucleus: Dirac's E - mc^2 by Tier 16b's energy_above_rest with alpha = Z alpha, Schrodinger's (Z alpha)^2 mc^2 / 2."""
    mc2 = electron_rest_cm(RYDBERG_RECORD)
    za = Z * ALPHA
    dirac = -energy_above_rest(1, 0.5, mc2, alpha=za)
    schrodinger = mc2 * za * za / 2.0
    return dirac, schrodinger


# --- the electron replaced by a muon (the reduced mass, A14b.2) -------------------------------------------------------------

def muon_to_electron_mass_ratio():
    return PARTICLES["muon mass"].value.value / PARTICLES["electron mass"].value.value


def reduced_mass_in_electron_masses(mass_ratio):
    """mu / m_e for a particle of mass mass_ratio m_e orbiting a proton of PROTON_ELECTRON_MASS_RATIO m_e."""
    proton = PROTON_ELECTRON_MASS_RATIO
    return mass_ratio * proton / (mass_ratio + proton)


def muonic_h_alpha_nm():
    """Muonic hydrogen's H-alpha in vacuum, nm: the electron's Rydberg scaled by mu_mu / mu_e."""
    scale = reduced_mass_in_electron_masses(muon_to_electron_mass_ratio())
    wavenumber = RYDBERG_RECORD * scale * (1.0 / 4.0 - 1.0 / 9.0)  # m^-1
    return NM_PER_M / wavenumber


def electron_h_alpha_vacuum_nm():
    return NM_PER_M / (RYDBERG_RECORD * balmer.reduced_mass_ratio() * (1.0 / 4.0 - 1.0 / 9.0))


def _preset(key, name, description, build, evidence=None):
    return Preset(key, name, description, build, focus=None, view="systems", tier="14b", evidence=evidence)


TIER14B_PRESETS = [
    _preset("BALMER_LINES", "The Balmer lines: the run's levels against NIST's air wavelengths",
            "H-alpha, H-beta and H-gamma from the Schrodinger run's levels with the reduced mass: each lies within "
            "0.25 cm^-1 of NIST's air line, inside the fine-structure bound the run leaves out.",
            hydrogen_atom, balmer_evidence),
    _preset("BALMER_1885", "Balmer's formula, 1885: one constant fits the lines to a tenth of a nanometre",
            "Balmer's lambda = b n^2 / (n^2 - 4) with his constant b = 364.56 nm predicts H-alpha at 656.21 nm, "
            "against NIST's 656.279 nm in air, the first law of the hydrogen lines.",
            balmer_1885, balmer_1885_evidence),
    _preset("HYDROGEN_LEVELS_IN_N", "The levels of hydrogen fall as 1 over n squared",
            "The radial run's levels for n = 1 to 5: each is the first level divided by n squared, to the run's "
            "declared error of about 10^-11 hartree.",
            hydrogen_levels),
    _preset("MERCURY_1S", "Mercury's 1s electron: the Schrodinger binding is 9 per cent too small",
            "At Z = 80 the 1s electron moves at 0.58 of the speed of light in the Bohr sense, and Dirac's binding is 10 "
            "per cent above the Schrodinger one: the non-relativistic levels fail where Z alpha is not small.",
            mercury_1s),
    _preset("MUONIC_HYDROGEN", "Muonic hydrogen: a muon for the electron shrinks the atom 186 times",
            "A muon of 207 electron masses in place of the electron: its reduced mass is 186 electron masses, so every "
            "line shrinks by that factor, and H-alpha falls to 3.53 nm, in the soft X-rays.",
            muonic_hydrogen),
]
