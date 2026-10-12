"""The Sun, for Tier 19's stars: the IAU 2015 nominal constants and the standard solar model's centre.

The nominal values are conversion constants, exact by definition (Prsa et al. 2016, IAU 2015 Resolution B3):
GM_sun in m^3 s^-2, R_sun in m, L_sun in W. They carry no uncertainty, so each is a statement (stated), and
no verdict is given against them. The standard model's central values are model outputs, so each is also a
statement: Bahcall, Pinsonneault and Basu (2001), Table 5, row "Standard". The table's caption prints T_c in 10^7 K
and rho_c in 10^2 g cm^-3; read so, 15.696 and 152.7 would be 1.6e8 K and 1.5e4 g cm^-3. The ideal gas at the
table's centre composition (mu_c = 0.855) and P_c = 2.342e17 erg cm^-3 settles the units: 15.696 x 10^6 K and
152.7 g cm^-3 give 2.331e16 Pa, 0.5 per cent from the printed P_c, so the caption's powers of ten are misprints
and the values are read as 10^6 K and g cm^-3.
Bahcall and Serenelli (2005, astro-ph/0412440) print Y_c and Z_c, not T_c or rho_c, so they are not a source here.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND
from engine.tier3_energy.units import JOULE
from engine.tier5_gravitation.units import GM
from engine.tier12_thermodynamics.units import KELVIN, KILOGRAM_PER_CUBIC_METRE, PASCAL
from simulation.data import Dataset, Source, stated

PRSA = Source(
    "A. Prsa, P. Harmanec, G. Torres, E. Mamajek, M. Asplund, N. Capitaine, J. Christensen-Dalsgaard, E. Depagne, "
    "M. Haberreiter, S. Hekker, J. Hilton, G. Kopp, V. Kostov, D. W. Kurtz, J. Laskar, B. D. Mason, E. F. Milone, "
    "M. Montgomery, M. Richards, W. Schmutz, J. Schou, S. G. Stewart, 'Nominal Values for Selected Solar and "
    "Planetary Quantities: IAU 2015 Resolution B3', The Astronomical Journal 152, 41 (2016)",
    where="Table 1 and the nominal values of its section 2: (GM)_sun^N = 1.3271244e20 m^3 s^-2; "
    "R_sun^N = 6.957e8 m; L_sun^N = 3.828e26 W",
    url="https://arxiv.org/abs/1605.09788",
)

BAHCALL = Source(
    "J. N. Bahcall, M. H. Pinsonneault, S. Basu, 'Solar Models: Current Epoch and Time Dependences, Neutrinos, "
    "and Helioseismological Properties', The Astrophysical Journal 555, 990 (2001), arXiv:astro-ph/0010346",
    where="Table 5, row 'Standard': Tc = 15.696, rho_c = 152.7, Pc = 2.342 (10^17 erg cm^-3), Y_init = 0.2735, "
    "Z_init = 0.0188, Y_c = 0.6405, Z_c = 0.0198 (caption units 10^7 K and 10^2 g cm^-3, misprints for 10^6 K and "
    "g cm^-3: see the module); "
    "the arXiv v2 text was read on 2026-10-12, the journal reference is not in that text (unverified)",
    url="https://arxiv.org/abs/astro-ph/0010346",
)

SUN = Dataset(
    "SUN",
    "The Sun: the IAU 2015 nominal constants, and the standard solar model's centre",
    PRSA,
    [
        stated(
            "GM nominal",
            "1.3271244e20",
            GM,
            PRSA,
            note="(GM)_sun^N, exact by definition; the mass is GM / G (SI, Tier 19's units)",
        ),
        stated(
            "radius nominal",
            "6.957e8",
            METRE,
            PRSA,
            note="R_sun^N, exact by definition",
        ),
        stated(
            "luminosity nominal",
            "3.828e26",
            JOULE / SECOND,
            PRSA,
            note="L_sun^N, exact by definition",
        ),
        stated(
            "central temperature",
            "1.5696e7",
            KELVIN,
            BAHCALL,
            note="the standard model's centre, Table 5: 15.696, read as 10^6 K (the caption's 10^7 K is a misprint); "
            "a model value, no uncertainty printed",
        ),
        stated(
            "central density",
            "1.527e5",
            KILOGRAM_PER_CUBIC_METRE,
            BAHCALL,
            note="Table 5: 152.7, read as g cm^-3 (the caption's 10^2 g cm^-3 is a misprint; 1 g cm^-3 = 1000 kg m^-3); "
            "no uncertainty printed",
        ),
        stated(
            "central pressure",
            "2.342e16",
            PASCAL,
            BAHCALL,
            note="Table 5: 2.342 in units of 10^17 erg cm^-3 (1 erg cm^-3 = 0.1 Pa); no uncertainty printed",
        ),
        stated("initial helium fraction", "0.2735", DIMENSIONLESS, BAHCALL, note="Table 5, Y_init (zero-age model)"),
        stated("initial metal fraction", "0.0188", DIMENSIONLESS, BAHCALL, note="Table 5, Z_init (zero-age model)"),
        stated("central helium fraction", "0.6405", DIMENSIONLESS, BAHCALL, note="Table 5, Y_c (present centre)"),
        stated("central metal fraction", "0.0198", DIMENSIONLESS, BAHCALL, note="Table 5, Z_c (present centre)"),
    ],
    note="The nominal constants and the standard model's centre, each figure with its own source. Read on "
    "2026-10-12 from arXiv:1605.09788v1 and arXiv:astro-ph/0010346v2.",
)
