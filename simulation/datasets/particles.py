"""The particles Tier 13b's presets push near the speed of light: their masses and the
muon's mean life at rest, each with its source (docs/guides/data.md)."""

from mathematics.core.quantity import SECOND, Dimension
from simulation.epistemic.data import Dataset, Source, measured

KILOGRAM = Dimension(mass=1)
JOULE = Dimension(length=2, time=-2, mass=1)

CODATA_2018 = Source(
    "E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, 'CODATA recommended values of the "
    "fundamental physical constants: 2018', Reviews of Modern Physics 93, 025010 (2021)",
    where="the extensive listing of 2018 values, pages 2 (electron, muon) and 3 (proton)",
    url="https://physics.nist.gov/cuu/pdf/all_2018.pdf",
)
MULAN = Source(
    "V. Tishchenko, S. Battu, R. M. Carey et al. (the MuLan collaboration), 'Detailed report "
    "of the MuLan measurement of the positive muon lifetime and determination of the Fermi "
    "constant', Physical Review D 87, 052003 (2013)",
    where="the abstract: tau_mu(MuLan) = 2196980.3(2.2) ps (1.0 ppm)",
    url="https://arxiv.org/abs/1211.0960",
)

PARTICLES = Dataset(
    "PARTICLES",
    "The electron's, the muon's and the proton's masses, and the muon's mean life at rest",
    CODATA_2018,
    [
        measured("electron mass", "9.1093837015e-31", "0.0000000028e-31", KILOGRAM, CODATA_2018),
        measured(
            "electron rest energy", "8.1871057769e-14", "0.0000000025e-14", JOULE, CODATA_2018,
            note="0.510 998 950 00(15) MeV as CODATA prints it beside the joules",
        ),
        measured("muon mass", "1.883531627e-28", "0.000000042e-28", KILOGRAM, CODATA_2018),
        measured(
            "muon rest energy", "1.692833804e-11", "0.000000038e-11", JOULE, CODATA_2018,
            note="105.658 3755(23) MeV as CODATA prints it beside the joules",
        ),
        measured("proton mass", "1.67262192369e-27", "0.00000000051e-27", KILOGRAM, CODATA_2018),
        measured(
            "proton rest energy", "1.50327761598e-10", "0.00000000046e-10", JOULE, CODATA_2018,
            note="938.272 088 16(29) MeV as CODATA prints it beside the joules",
        ),
        measured(
            "positive muon's mean life at rest", "2196980.3e-12", "2.2e-12", SECOND, MULAN,
            note="Muons stopped in a target, their decay positrons counted: 1.6 x 10^12 of them.",
        ),
    ],  # fmt: skip
    note="Every uncertainty is a standard uncertainty, the (n) in the last digits as printed. "
    "One CODATA edition, 2018, throughout (docs/project/plans/decisions.md, decision 10).",
)
