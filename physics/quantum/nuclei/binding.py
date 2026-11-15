"""The binding energy of a nucleus from the mass excesses of its atoms (A14e.1).

A mass excess is an atom's mass less its mass number, in keV (AME 2020's convention). For a
nucleus of Z protons and N neutrons, its binding energy is the mass its parts weigh less than
it does:

    B = Z·Δ(H) + N·Δ(n) − Δ(atom)

where Δ(H) is the hydrogen atom's mass excess and Δ(n) the neutron's. The hydrogen atom holds
one electron, so the Z electrons are counted on both sides and cancel. Their binding does not: B is the
binding from atomic masses (the AME convention, the one the formula is fitted to), and the bare
nucleus's is lower by B_e(Z) − 13.6 eV·Z, about 0.76 MeV for uranium, a model error not carried in the
returned σ (audit D2); the σ is the AME's alone. Each argument is a
pair (value in keV, standard uncertainty in keV). The uncertainties are combined in
quadrature, which neglects the correlations between the AME's values.
"""

TIER = (14, "e")  # the tier that introduced this module

from math import sqrt

# A14e.1: the electrons are counted, and their binding is not subtracted. The atomic masses
# hold the electrons' binding energy, which the nucleus's own binding does not. The
# Thomas–Fermi estimate of a neutral atom's total electron binding is 0.7687 Z^(7/3) hartree
# (Lieb, Reviews of Modern Physics 53, 603 (1981)), an estimate, no bound; the neglect is allowed while that estimate
# stays under 0.01 MeV per nucleon, and binding_energy_mev refuses a nucleus where it does not.
HARTREE_EV = 27.211386245988  # CODATA 2018, E_h in eV
THOMAS_FERMI_COEFFICIENT = 0.7687  # hartree, Lieb 1981
ELECTRON_BOUND_LIMIT_MEV = 0.01  # per nucleon, A14e.1


def electron_binding_mev(Z):
    """The Thomas–Fermi estimate of a neutral atom's total electron binding, in MeV (A14e.1)."""
    return THOMAS_FERMI_COEFFICIENT * Z ** (7.0 / 3.0) * HARTREE_EV * 1e-6


def binding_energy_mev(Z, N, atom, hydrogen, neutron):
    """The binding energy B, in MeV, and its standard uncertainty, in MeV.

    atom, hydrogen, neutron: (mass excess keV, its standard uncertainty keV). Raises ValueError
    when the neglected electron binding, A14e.1, is not small per nucleon.
    """
    A = Z + N
    if electron_binding_mev(Z) / A >= ELECTRON_BOUND_LIMIT_MEV:  # A14e.1: electrons counted
        raise ValueError(f"A14e.1: the electrons' binding is not negligible for Z={Z}, A={A}")
    value_kev = Z * hydrogen[0] + N * neutron[0] - atom[0]
    sigma_kev = sqrt((Z * hydrogen[1]) ** 2 + (N * neutron[1]) ** 2 + atom[1] ** 2)
    return value_kev / 1000.0, sigma_kev / 1000.0
