"""The deflection of starlight grazing the Sun, as measured, for Tier 15c's preset SUN_BENDS_LIGHT.

Units: arcseconds, at an impact parameter of the Sun's radius. Conventions: docs/DATA.md.

- Sobral and Príncipe (1919): Dyson, Eddington and Davidson, Phil. Trans. R. Soc. A 220, 291 (1920),
  DOI 10.1098/rsta.1920.0009, read on the printed page (a JSTOR scan, 2026-10-18): section 39, p. 331,
  Sobral's 4-inch lens 1.98 "with a probable error of about ± 0.12", Príncipe 1.61, "the probable error is
  about ± 0.30". Both are probable errors, converted to standard uncertainties by σ = PE/0.6745 (DATA.md).
- VLBI: γ = 0.99983 ± 0.00045, from Lambert and Le Poncin-Lafitte, A&A 499, 331 (2009), DOI
  10.1051/0004-6361/200911714 (Crossref gives the title, volume and pages 331-335; the value was not
  read in the text: unverified). VLBI measures γ, dimensionless, so the row is γ itself and the run is
  set beside it through its own γ (docs/tier_notes/tier15c.md); no radius enters the comparison.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, measured

DYSON_1920 = Source(
    "F. W. Dyson, A. S. Eddington and C. Davidson, 'A determination of the deflection of light by the "
    "Sun's gravitational field', Phil. Trans. R. Soc. A 220, 291-333 (1920)",
    where="section 39, p. 331: the Sobral 4-inch plates, 1.98 with a probable error of about 0.12; Príncipe "
    "1.61, probable error about 0.30; the Sobral astrographic plates 0.93, given little weight",
    url="https://doi.org/10.1098/rsta.1920.0009",
)
LAMBERT_2009 = Source(
    "A. Lambert and F. Le Poncin-Lafitte, 'Determining the relativistic parameter γ using very long "
    "baseline interferometry', A&A 499, 331-335 (2009)",
    where="γ = 0.99983 ± 0.00045, as the brief gives it; the number is not yet read in the paper's text",
    url="https://doi.org/10.1051/0004-6361/200911714",
)

SOBRAL_1919 = "Sobral's deflection, 1919 eclipse"
PRINCIPE_1919 = "Príncipe's deflection, 1919 eclipse"
VLBI_GAMMA = "the PPN parameter γ, by VLBI"

SUN_BENDS_LIGHT_DATA = Dataset(
    "SUN_BENDS_LIGHT",
    "The deflection of starlight at the Sun's limb, arcseconds, and γ by VLBI",
    DYSON_1920,
    [
        measured(SOBRAL_1919, "1.98", "0.12", DIMENSIONLESS, DYSON_1920, kind="probable",
                 note="Arcseconds, at the Sun's limb; the eclipse of 29 May 1919 at Sobral, the 4-inch "
                 "lens. The ± is a probable error (p. 331), so σ = 0.12/0.6745 = 0.178."),  # fmt: skip
        measured(PRINCIPE_1919, "1.61", "0.30", DIMENSIONLESS, DYSON_1920, kind="probable",
                 note="Arcseconds; Príncipe's plates, the weaker of the two. The ± is a probable error "
                 "(p. 331), so σ = 0.30/0.6745 = 0.445."),  # fmt: skip
        measured(VLBI_GAMMA, "0.99983", "0.00045", DIMENSIONLESS, LAMBERT_2009,
                 note="Dimensionless: γ from VLBI delays, 1 in general relativity, 0 for Soldner (A0.40)."),  # fmt: skip
    ],
    note="Dyson, Eddington and Davidson (1920) for 1919; Lambert and Le Poncin-Lafitte (2009) for VLBI.",
)
