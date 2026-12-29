"""The deflection of starlight grazing the Sun, as measured, for Tier 15c's preset SUN_BENDS_LIGHT.

Units: arcseconds, at an impact parameter of the Sun's radius. Conventions: docs/guides/data.md.

- Sobral and Príncipe (1919): Dyson, Eddington and Davidson, Phil. Trans. R. Soc. A 220, 291 (1920),
  DOI 10.1098/rsta.1920.0009, read on the printed page (a JSTOR scan, 2026-10-18): section 39, p. 331,
  Sobral's 4-inch lens 1.98 "with a probable error of about ± 0.12", Príncipe 1.61, "the probable error is
  about ± 0.30". Both are probable errors, converted to standard uncertainties by σ = PE/0.6745 (DATA.md).
- VLBI: γ = 0.99983 ± 0.00045, from Shapiro, Davis, Lebach and Gregory, Phys. Rev. Lett. 92, 121101 (2004),
  DOI 10.1103/PhysRevLett.92.121101, abstract read on the APS page on 2026-10-21: "we obtained
  γ=0.99983±0.00045 (estimated standard error)", so the ± is one standard uncertainty. The paper's text is
  behind a subscription and was not read. An earlier record credited this figure to Lambert and Le Poncin-
  Lafitte (A&A 499, 331, 2009), whose accepted text does not contain it; Lambert quotes Shapiro's value there
  as 0.99983 ± 0.00026 (statistical), a different σ that this record leaves aside. VLBI measures γ, dimensionless, so the row
  is γ itself and the run is set beside it through its own γ (docs/notes/tier_notes/tier15c.md); no radius enters
  the comparison.
"""

from mathematics.core.quantity import DIMENSIONLESS
from simulation.epistemic.data import Dataset, Source, measured

DYSON_1920 = Source(
    "F. W. Dyson, A. S. Eddington and C. Davidson, 'A determination of the deflection of light by the "
    "Sun's gravitational field', Phil. Trans. R. Soc. A 220, 291-333 (1920)",
    where="section 39, p. 331: the Sobral 4-inch plates, 1.98 with a probable error of about 0.12; Príncipe "
    "1.61, probable error about 0.30; the Sobral astrographic plates 0.93, given little weight",
    url="https://doi.org/10.1098/rsta.1920.0009",
)
SHAPIRO_2004 = Source(
    "S. S. Shapiro, J. L. Davis, D. E. Lebach and J. S. Gregory, 'Measurement of the solar gravitational "
    "deflection of radio waves using geodetic very-long-baseline interferometry data, 1979-1999', "
    "Phys. Rev. Lett. 92, 121101 (2004)",
    where="abstract: γ = 0.99983 ± 0.00045 (estimated standard error); the text is not read",
    url="https://doi.org/10.1103/PhysRevLett.92.121101",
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
        measured(VLBI_GAMMA, "0.99983", "0.00045", DIMENSIONLESS, SHAPIRO_2004,
                 note="Dimensionless: γ from VLBI delays, 1 in general relativity, 0 for Soldner (A0.40). "
                 "The abstract's 'estimated standard error' is taken as one standard uncertainty."),  # fmt: skip
    ],
    note="Dyson, Eddington and Davidson (1920) for 1919; Shapiro, Davis, Lebach and Gregory (2004) for VLBI.",
)
