"""The hydrogen molecular ion H2+: the exact Born-Oppenheimer values the LCAO of Tier 14b.5 is compared with, and the
measured dissociation energy, each with its source and least count (docs/guides/data.md).

A secondary source: no figure here was read in Wind's or Johnson's paper. Every figure here was read from the page cited, on 2026-10-20, at the page of Alicante's course notes on molecular
physics (node 11 of temas-7-9, Spanish course "Quimica cuantica", web.ua.es), which quotes H. Wind, J. Chem. Phys. 42, 2371
(1965), and V. A. Johnson, Phys. Rev. 60, 373 (1941). The page gives no standard uncertainty for the calculated values;
the least count held is the last printed digit, the honest bound the source allows, and it is recorded as such.

The source's own numbers differ: its calculated D_e is 0.1021 hartree and its experimental-derived D_e is 0.10262 hartree,
a gap of 4.2e-4 hartree, four times the calculated value's printed digit. Both are held; the comparison in the tests uses
the calculated one, the Born-Oppenheimer value of the same calculation as the bond length, and reports the other beside it.
"""

from simulation.epistemic.data import Source

WIND_1965 = Source(
    "H. Wind, 'Electronic energy levels of H2+', J. Chem. Phys. 42, 2371 (1965), secondary: as quoted in the course notes of "
    "web.ua.es (Quimica cuantica, temas 7-9, node 11), read 2026-10-20",
    where="the table of the calculated R_e and D_e of H2+, 7 decimal places of R_e as printed",
    url="https://web.ua.es/en/cuantica/docencia/qce/temas-7-9/node11.htm",
)

JOHNSON_1941 = Source(
    "V. A. Johnson, Phys. Rev. 60, 373 (1941), secondary: as quoted in the same page, read 2026-10-20",
    where="the electronic energy at equilibrium, -132132 +- 10 cm^-1",
    url="https://web.ua.es/en/cuantica/docencia/qce/temas-7-9/node11.htm",
)

# Bohr radii and hartree, the units of the engine. The least count is the last printed digit of the source.
R_E_CALCULATED = (1.9975, 1e-4, WIND_1965)  # a0: the calculated equilibrium separation, 1.057 angstrom in the source
D_E_CALCULATED = (0.1021, 1e-4, WIND_1965)  # hartree: the calculated dissociation energy, 2.778 eV in the source
D_E_EXPERIMENTAL = (0.10262, 1e-5, JOHNSON_1941)  # hartree: the experimental-derived value, 2.7924 eV in the source
U_E_EXPERIMENTAL = (-0.6021, 1e-4, JOHNSON_1941)  # hartree: the electronic energy at equilibrium, -16.382 eV in the source

RECORDS = {
    "R_e, calculated (Wind 1965)": R_E_CALCULATED,
    "D_e, calculated (Wind 1965)": D_E_CALCULATED,
    "D_e, experimental-derived": D_E_EXPERIMENTAL,
    "U(R_e), electronic, at equilibrium": U_E_EXPERIMENTAL,
}
