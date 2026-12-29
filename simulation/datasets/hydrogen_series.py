"""Hydrogen's Lyman-alpha line and the components of H-alpha, from NIST's Atomic Spectra Database (Tier 14b.2).

Lyman-alpha is the 1s-2p doublet; its vacuum wavelengths are the ASD's, retrieved 2026-10-19 and saved beside this
module as files/nist_asd_h_lyman_2026-10-19.tsv. The 1s-2s magnetic-dipole line of the same table is the forbidden
companion: the dipole rule of Tier 14b.2 refuses it, and its printed Aki is 2.5e-6 per second.

The H-alpha components are the rows of the ASD's H I lines query, air wavelengths, 655 to 658 nm, retrieved
2026-10-12 and saved as files/nist_asd_h_lines_2026-10-12.tsv (the table that HYDROGEN_LEVELS and BALMER_AIR read). The
eight classified rows are held here with their printed uncertainties. Four have an observed wavelength (rows 27, 30,
34 and 37); the other four (rows 31, 32, 40 and 41) print only the ASD's Ritz wavelength, computed from its fitted
level values, and are held as Ritz values, labelled so. The one with type M1 is the 2s-3s magnetic-dipole line,
forbidden by the dipole rule, and the other seven are the allowed components with Delta l = +-1 (A14b.6).

The uncertainties are the ASD's printed standard uncertainties, held as printed (A0.40). Each figure is a measurement
with its source and least count. A Ritz value is a computed position from the ASD's levels, which rest on measured
lines; it is no direct observation of the line, and each one held here carries "Ritz" in its label and note.
"""

from simulation.datasets.hydrogen_lines import WAVELENGTH
from simulation.epistemic.data import Dataset, Source, measured

LYMAN_ASD = Source(
    "A. Kramida, Yu. Ralchenko, J. Reader and NIST ASD Team, 'NIST Atomic Spectra Database', version 5.12, "
    "National Institute of Standards and Technology, Gaithersburg, MD (2024)",
    where="lines query, H I, vacuum wavelengths, 120 to 124 nm; the first four rows: the 1s 2S1/2 - 2p 2P3/2 and "
    "2P1/2 lines, the 2 line, and the 1s - 2s M1; retrieved 2026-10-19, saved as "
    "files/nist_asd_h_lyman_2026-10-19.tsv",
    url="https://physics.nist.gov/cgi-bin/ASD/lines1.pl?spectra=H&low_w=120&upp_w=124&unit=1&format=3",
)

HALPHA_ASD = Source(
    "A. Kramida, Yu. Ralchenko, J. Reader and NIST ASD Team, 'NIST Atomic Spectra Database', version 5.12, "
    "National Institute of Standards and Technology, Gaithersburg, MD (2024)",
    where="lines query, H I, air wavelengths, 430 to 660 nm, observed wavelength columns, rows 27 to 41 of "
    "files/nist_asd_h_lines_2026-10-12.tsv (the same retrieval as BALMER_AIR)",
    url="https://physics.nist.gov/PhysRefData/ASD/lines_form.html",
)

LYMAN_ALPHA_2P32 = "Lyman-alpha, 1s 2S1/2 - 2p 2P3/2, vacuum, Ritz"
LYMAN_ALPHA_2P12 = "Lyman-alpha, 1s 2S1/2 - 2p 2P1/2, vacuum, Ritz"
LYMAN_ALPHA_OBS = "Lyman-alpha, vacuum, observed (both components)"
LYMAN_1S2S_M1 = "1s 2S1/2 - 2s 2S1/2, vacuum, M1 (forbidden)"

HALPHA_2P12_3D32 = "H-alpha, 2p 2P1/2 - 3d 2D3/2, air, observed"
HALPHA_2S12_3P32 = "H-alpha, 2s 2S1/2 - 3p 2P3/2, air, observed"
HALPHA_2P12_3S12 = "H-alpha, 2p 2P1/2 - 3s 2S1/2, air, Ritz"
HALPHA_2S12_3P12 = "H-alpha, 2s 2S1/2 - 3p 2P1/2, air, observed"
HALPHA_2P32_3D52 = "H-alpha, 2p 2P3/2 - 3d 2D5/2, air, observed"
HALPHA_2P32_3D32 = "H-alpha, 2p 2P3/2 - 3d 2D3/2, air, Ritz"
HALPHA_2P32_3S12 = "H-alpha, 2p 2P3/2 - 3s 2S1/2, air, Ritz"
HALPHA_2S12_3S12 = "H-alpha, 2s 2S1/2 - 3s 2S1/2, air, Ritz, M1 (forbidden)"

HYDROGEN_SERIES = Dataset(
    "HYDROGEN_SERIES",
    "Lyman-alpha (vacuum) and the components of H-alpha (air), NIST ASD, as printed",
    LYMAN_ASD,
    [
        measured(LYMAN_ALPHA_OBS, "121.56699e-9", "0.00020e-9", WAVELENGTH, LYMAN_ASD,
                 note="the ASD's observed wavelength, least count 1e-5 nm, printed uncertainty 2e-4 nm."),  # fmt: skip
        measured(LYMAN_ALPHA_2P32, "121.5668237310e-9", "0.0000000006e-9", WAVELENGTH, LYMAN_ASD,
                 note="the ASD's Ritz wavelength from its levels (not an observation); printed uncertainty 6e-10 nm."),  # fmt: skip
        measured(LYMAN_ALPHA_2P12, "121.5673644608e-9", "0.0000000004e-9", WAVELENGTH, LYMAN_ASD,
                 note="the ASD's Ritz wavelength from its levels; printed uncertainty 4e-10 nm."),  # fmt: skip
        measured(LYMAN_1S2S_M1, "121.5673123130200e-9", "0.0000000000015e-9", WAVELENGTH, LYMAN_ASD,
                 note="the ASD's wavelength of the M1 line; forbidden by the dipole rule (A14b.6); Aki 2.495e-6 per s."),  # fmt: skip
    ],
    note="The ASD prints every wavelength to the digits of its uncertainty; the uncertainties are standard. The "
    "Lyman-alpha observed value and the Ritz values are one line, the doublet's components measured together.",
)

HALPHA_COMPONENTS = Dataset(
    "HALPHA_COMPONENTS",
    "The eight classified components of H-alpha (air), NIST ASD, four observed and four Ritz, with the M1 line among them",
    HALPHA_ASD,
    [
        measured(HALPHA_2P12_3D32, "656.270970e-9", "0.000004e-9", WAVELENGTH, HALPHA_ASD,
                 note="row 27 of the file; allowed (Delta l = -1)."),  # fmt: skip
        measured(HALPHA_2S12_3P32, "656.272483e-9", "0.000003e-9", WAVELENGTH, HALPHA_ASD,
                 note="row 30; allowed (Delta l = -1, 3p to 2s)."),  # fmt: skip
        measured(HALPHA_2P12_3S12, "656.275181e-9", "0.000003e-9", WAVELENGTH, HALPHA_ASD,
                 note="row 31; allowed (Delta l = +1, 3s to 2p); no observed wavelength printed: the ASD's Ritz value."),  # fmt: skip
        measured(HALPHA_2S12_3S12, "656.276701e-9", "0.000003e-9", WAVELENGTH, HALPHA_ASD,
                 note="row 32; M1, forbidden by Delta l = 0 (A14b.6); no observed wavelength printed: the ASD's Ritz value."),  # fmt: skip
        measured(HALPHA_2S12_3P12, "656.277153e-9", "0.000003e-9", WAVELENGTH, HALPHA_ASD,
                 note="row 34; allowed (3p 1/2 to 2s)."),  # fmt: skip
        measured(HALPHA_2P32_3D52, "656.285175e-9", "0.000007e-9", WAVELENGTH, HALPHA_ASD,
                 note="row 37; allowed (3d 5/2 to 2p 3/2)."),  # fmt: skip
        measured(HALPHA_2P32_3D32, "656.286734e-9", "0.000003e-9", WAVELENGTH, HALPHA_ASD,
                 note="row 40; allowed (3d 3/2 to 2p 3/2); no observed wavelength printed: the ASD's Ritz value."),  # fmt: skip
        measured(HALPHA_2P32_3S12, "656.290944e-9", "0.000003e-9", WAVELENGTH, HALPHA_ASD,
                 note="row 41; allowed (3s to 2p 3/2); no observed wavelength printed: the ASD's Ritz value."),  # fmt: skip
    ],
    note="Rows 28, 29, 33, 35, 36, 38 and 39 of the file are blends or unclassified; they are not used. The eight "
    "held here span 656.2710 to 656.2909 nm, 0.02 nm, the fine structure of the n = 2 and n = 3 levels (Tier 16).",
)
