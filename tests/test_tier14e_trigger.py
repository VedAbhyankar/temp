"""Tier 14e's trigger: a nucleus weighs less than its protons and neutrons.

In Tier 2's words and Tier 13b's (E = mc^2): the mass of a nucleus is less than the sum of the
masses of its protons and neutrons, and the missing mass is the binding energy. Test: for 2H,
4He, 12C, 56Fe, 62Ni, 208Pb, 235U and 238U, the mass defect from the AME 2020 atomic masses
(Wang et al., Chinese Physics C 45, 030003 (2021)) is positive, and B/A peaks at A = 56 to 62.
"""

from physics.quantum.nuclei.binding import binding_energy_mev
from simulation.datasets.nuclei import C12_EXCESS, NUCLEI

# (Z, A, the name the dataset gives it): the eight nuclei of the trigger.
TRIGGER = (
    (1, 2, "H-2"),
    (2, 4, "He-4"),
    (6, 12, "C-12"),
    (26, 56, "Fe-56"),
    (28, 62, "Ni-62"),
    (82, 208, "Pb-208"),
    (92, 235, "U-235"),
    (92, 238, "U-238"),
)


def _excess(name):
    """A mass excess in keV and its standard uncertainty in keV, from the AME 2020 table."""
    if name == "C-12":  # a definition, exactly zero (simulation/datasets/nuclei.py)
        return C12_EXCESS.value, 0.0
    measurement = NUCLEI[f"{name} mass excess, keV"]
    return measurement.value.value, measurement.sigma.value


def _binding(Z, A, name):
    """The binding energy in MeV, and its standard uncertainty, from the atomic masses."""
    return binding_energy_mev(Z, A - Z, _excess(name), _excess("H-1"), _excess("neutron"))


def test_every_trigger_nucleus_weighs_less_than_its_protons_and_neutrons():
    for Z, A, name in TRIGGER:
        binding, sigma = _binding(Z, A, name)
        assert binding > 0.0, f"{name}: mass defect {binding} MeV is not positive"
        assert sigma < 0.01, f"{name}: binding energy uncertainty {sigma} MeV is too large"


def test_binding_per_nucleon_peaks_at_iron_and_nickel():
    per_nucleon = {
        A: _binding(Z, A, name)[0] / A for Z, A, name in TRIGGER
    }
    peak = max(per_nucleon, key=per_nucleon.get)
    assert 56 <= peak <= 62, f"B/A peaks at A = {peak}, outside 56 to 62: {per_nucleon}"
