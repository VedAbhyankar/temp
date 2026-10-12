"""The deflection of starlight grazing the Sun, as measured, for Tier 15c's preset SUN_BENDS_LIGHT.

Units: arcseconds, at an impact parameter of the Sun's radius. Conventions: docs/DATA.md.

- Sobral and Príncipe (1919): Dyson, Eddington and Davidson, Phil. Trans. R. Soc. A 220, 291 (1920),
  DOI 10.1098/rsta.1920.0009; the two figures as the brief gives them (1.98 ± 0.12, 1.61 ± 0.30).
  The DOI resolves and the volume and pages were checked; the figures were not read in the text.
- VLBI: γ = 0.99983 ± 0.00045, from Lambert and Le Poncin-Lafitte, A&A 499, 331 (2009), DOI
  10.1051/0004-6361/200911714 (the DOI resolves; the value was not read in the text). The deflection
  the VLBI measures is (1 + γ)/2 times the general-relativistic value, taken here as 1.7505 arcseconds
  as the brief gives it; the engine's value at the IAU radius is 1.75120 (docs/tier_notes/tier15c.md).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, measured

DYSON_1920 = Source(
    "F. W. Dyson, A. S. Eddington and C. Davidson, 'A determination of the deflection of light by the "
    "Sun's gravitational field', Phil. Trans. R. Soc. A 220, 291-333 (1920)",
    where="the Sobral and Príncipe plates of the 29 May 1919 eclipse, as the brief quotes them",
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
VLBI_DEFLECTION = "the solar deflection by VLBI, (1 + γ)/2 × 1.7505"

SUN_BENDS_LIGHT_DATA = Dataset(
    "SUN_BENDS_LIGHT",
    "The deflection of starlight at the Sun's limb, arcseconds",
    DYSON_1920,
    [
        measured(SOBRAL_1919, "1.98", "0.12", DIMENSIONLESS, DYSON_1920,
                 note="Arcseconds, at the Sun's limb; the eclipse of 29 May 1919 at Sobral."),  # fmt: skip
        measured(PRINCIPE_1919, "1.61", "0.30", DIMENSIONLESS, DYSON_1920,
                 note="Arcseconds; Príncipe's plates, the weaker of the two, with its larger error."),  # fmt: skip
        measured(VLBI_DEFLECTION, "1.75035", "0.00039", DIMENSIONLESS, LAMBERT_2009,
                 note="Arcseconds: (1 + 0.99983)/2 × 1.7505, with σ = 0.00045/2 × 1.7505 (A0.40)."),  # fmt: skip
    ],
    note="Dyson, Eddington and Davidson (1920) for 1919; Lambert and Le Poncin-Lafitte (2009) for VLBI.",
)
