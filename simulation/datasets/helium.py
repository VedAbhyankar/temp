"""Helium's first and second ionisation energies, as NIST's Atomic Spectra Database prints them (Tier 14b.4).

NIST's ionisation-energy page for helium (ie.pl, read 2026-10-20) prints two rows: He I, 24.587389011 eV with uncertainty
0.000000025 eV, reference L17714; and He II, 54.4177655282 eV with uncertainty 0.0000000010 eV, reference L19200. The
values are kept as printed, in eV, and converted to joules in code by the exact elementary charge. The uncertainties are
standard uncertainties as the database states them. NIST's levels page for He I names Kandula et al. (2010) as the source
of the ionisation limit (read 2026-10-20; that paper was not read). The CRC Handbook's values, 24.58738 eV and 54.41776 eV
(read 2026-10-20 on the Wikipedia data page, which cites the CRC), agree with NIST to the digits printed there.

The total binding energy of the two electrons is their sum, IE1 + IE2 = 79.005 eV, in the nucleus's frame with its
recoil included; the engine's infinite-mass model is compared with it in tests/test_tier14b_helium.py.
"""

from decimal import Decimal

from engine.tier0_kinematics_scalar.quantity import Dimension
from simulation.data import Dataset, Source, measured

ELEMENTARY_CHARGE = Decimal("1.602176634E-19")  # C, exact by the SI of 2019: the eV-to-joule factor
JOULE = Dimension(length=2, time=-2, mass=1)

IE1_EV = Decimal("24.587389011")  # eV, He I, as NIST prints it
IE1_SIGMA_EV = Decimal("0.000000025")  # eV, standard uncertainty as printed
IE2_EV = Decimal("54.4177655282")  # eV, He II, as NIST prints it
IE2_SIGMA_EV = Decimal("0.0000000010")  # eV, standard uncertainty as printed

NIST_ASD_HELIUM = Source(
    "NIST Atomic Spectra Database, ionisation energies of helium (ver. 5.12), A. Kramida, Yu. Ralchenko, J. Reader and "
    "the NIST ASD Team, NIST, Gaithersburg; the reference codes L17714 (He I) and L19200 (He II), whose full citations "
    "the page does not print (not read)",
    where="ie.pl for spectra=helium: the row He I, ionisation energy 24.587389011 eV, uncertainty 0.000000025 eV, "
    "reference L17714; the row He II, 54.4177655282 eV, uncertainty 0.0000000010 eV, reference L19200; read 2026-10-20",
    url="https://physics.nist.gov/cgi-bin/ASD/ie.pl?spectra=helium&units=1&e_out=0&unc_out=1&at_num_out=1&el_name_out=1"
    "&ion_charge_out=1&biblio=1",
)


def _joule(ev):
    """A printed value in eV as a decimal string in joules, by the exact elementary charge (the conversion is in code)."""
    return f"{ev * ELEMENTARY_CHARGE:.15e}"


HELIUM_IONISATION = Dataset(
    "HELIUM_IONISATION",
    "Helium's first and second ionisation energies, NIST ASD",
    NIST_ASD_HELIUM,
    [
        measured("HELIUM_IE1", _joule(IE1_EV), _joule(IE1_SIGMA_EV), JOULE, NIST_ASD_HELIUM,
                 note="He I, reference L17714; NIST prints 24.587389011 eV"),  # fmt: skip
        measured("HELIUM_IE2", _joule(IE2_EV), _joule(IE2_SIGMA_EV), JOULE, NIST_ASD_HELIUM,
                 note="He II, reference L19200; NIST prints 54.4177655282 eV"),  # fmt: skip
    ],
    note="The total binding energy is IE1 + IE2 (79.005 eV, with the recoil and the relativistic terms it contains); the "
    "engine's Tier 14b.4 estimate is the infinite-mass variational energy, and the gap is its model error.",
)
