"""The free electrons of a metal: how many a cubic metre of copper holds, as the standard table prints it.

The figure is Ashcroft and Mermin's, worked from copper's density and atomic weight with one conduction electron per
atom (the free-electron count of Drude's model); its least count is its last printed place. It sets the drift speed
of the electrons in a copper wire, V = I / (n e A), which the film "Magnetism is relativity" reads beside its run.
Conventions: docs/guides/data.md.
"""

from mathematics.core.quantity import Dimension
from simulation.epistemic.data import Dataset, Source, measured

PER_CUBIC_METRE = Dimension(length=-3)

ASHCROFT_MERMIN = Source(
    "N. W. Ashcroft and N. D. Mermin, 'Solid State Physics' (Holt, Rinehart and Winston, New York, 1976)",
    where="chapter 1, Table 1.1, 'Free electron densities and r_s/a_0 of selected metallic elements', at room "
    "temperature: Cu, Z = 1, n = 8.47 x 10^22 per cm^3, r_s = 1.41 Angstrom, r_s/a_0 = 2.67 (to read again)",
)

CONDUCTION = Dataset(
    "CONDUCTION",
    "The conduction electrons per cubic metre of copper",
    ASHCROFT_MERMIN,
    [
        measured("copper, conduction electrons per cubic metre", "8.47e28", "0.01e28", PER_CUBIC_METRE,
                 ASHCROFT_MERMIN, kind="least count",
                 note="Printed 8.47 x 10^22 per cm^3, one free electron per atom; least count 0.01 x 10^22."),
    ],  # fmt: skip
    note="A derived figure, density over atomic mass, with one carrier per atom; the Hall coefficient of copper "
    "agrees with it to some per cent.",
)
