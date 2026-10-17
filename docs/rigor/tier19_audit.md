# Tier 19's stars: the polytrope, the Eddington limit, and the Balmer peak: the audit's starting list for the gate

Written 2026-10-17 for the gate (`docs/plans/rigor_sweep.md`, section 7, the row for the tier; item 110, point 3). It
lists the rigour tool's rows for the code of 19, and what the gate reviewer asks about and the tool does not check.
It is a starting list: no verdict is given here, and nothing in it is fixed.

The code audited is the tier's files at the head of its prep branch: the engine package, the tier's presets, the tests
`tests/test_tier19_*.py`, and the lesson `docs/tier_notes/tier19.md`. A search of `simulation/` and `viz/` for the tier's
names finds what the gate reads in them.

## 1. The method

The tool was run at the head of the prep branch:

    python tools/rigor_audit.py scan --ref HEAD --out <path>

It reads `engine/` and `simulation/` at that ref and writes every finding; the rows below are the findings whose file
belongs to this tier. The rules are those of `tools/rigor_audit.py`: R1 a bare float or `complex` where a named type is
required, R2 a tolerance with no derivation on its line, R4 an assumption id with no enforcing citation, R5 an operation
defined in more than one module, R6 a float where a dimensioned quantity is required. The rows are copied as the tool
wrote them.

## 2. The findings

### The tool's findings

42 rows for the tier's files: 12 R1, 3 R2, 20 R3, 7 R4.

| Rule | File | Line | Code | Reason |
|---|---|---:|---|---|
| R1 | `engine/tier19_stars/eddington.py` | 34 | `return ELECTRON_SCATTERING_PER_UNIT_X * (1.0 + hydrogen_fraction)` | returns arithmetic on a bare float |
| R3 | `engine/tier19_stars/eddington.py` | 40 | `luminosity = 4.0 * 3.141592653589793 * G.value * mass * SPEED_OF_LIGHT.value / kappa` | 3.141592653589793 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/saha.py` | 30 | `ELECTRON_VOLT = 1.602176634e-19  # J, exact (SI 2019)` | 1.602176634e-19 has 10 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/saha.py` | 31 | `RYDBERG_ENERGY_EV = 13.605693122994  # eV: R_inf h c, CODATA 2018` | 13.605693122994 has 14 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/saha.py` | 32 | `PROTON_MASS = 1.67262192369e-27  # kg, CODATA 2018` | 1.67262192369e-27 has 12 significant digits: a figure, to be a dataset record with its source |
| R4 | `engine/tier19_stars/saha.py` | 37 | `HYDROGEN_LEVEL_CUT = 10  # A19.3: the levels n <= 10 enter U_0` | cites A19.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R3 | `engine/tier19_stars/saha.py` | 38 | `LEVEL_CUT_BOUND = 2e-3  # A19.3: the largest relative change of U_0 that a doubling of the cut may make` | 2e-3 has 1 significant digits: a figure, to be a dataset record with its source |
| R4 | `engine/tier19_stars/saha.py` | 38 | `LEVEL_CUT_BOUND = 2e-3  # A19.3: the largest relative change of U_0 that a doubling of the cut may make` | cites A19.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R3 | `engine/tier19_stars/saha.py` | 41 | `PAYNE_1925_LOG_A_R = {"H": 11.0, "He": 8.3, "Si": 4.8}` | 11.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/saha.py` | 41 | `PAYNE_1925_LOG_A_R = {"H": 11.0, "He": 8.3, "Si": 4.8}` | 4.8 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/saha.py` | 41 | `PAYNE_1925_LOG_A_R = {"H": 11.0, "He": 8.3, "Si": 4.8}` | 8.3 has 2 significant digits: a figure, to be a dataset record with its source |
| R1 | `engine/tier19_stars/saha.py` | 54 | `2.0 * n * n * math.exp(-HYDROGEN_IONISATION_ENERGY * (1.0 - 1.0 / (n * n)) / kt) for n in range(1, cut + 1)` | math.exp returns a bare float |
| R1 | `engine/tier19_stars/saha.py` | 83 | `return (2.0 / hydrogen_partition_function(temperature)) * THERMAL_WAVELENGTH_FACTOR * temperature**1.5 * math.exp(` | math.exp returns a bare float |
| R1 | `engine/tier19_stars/saha.py` | 83 | `return (2.0 / hydrogen_partition_function(temperature)) * THERMAL_WAVELENGTH_FACTOR * temperature**1.5 * math.exp(` | returns arithmetic on a bare float |
| R1 | `engine/tier19_stars/saha.py` | 92 | `return electron_pressure / (BOLTZMANN.value * temperature)` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `engine/tier19_stars/saha.py` | 97 | `return 1.0 / (1.0 + saha_factor(temperature) / electron_density(temperature, electron_pressure))` | returns arithmetic on a bare float |
| R1 | `engine/tier19_stars/saha.py` | 103 | `return SECOND_LEVEL_WEIGHT * math.exp(-SECOND_LEVEL_ENERGY / (BOLTZMANN.value * temperature)) / (` | math.exp returns a bare float |
| R1 | `engine/tier19_stars/saha.py` | 103 | `return SECOND_LEVEL_WEIGHT * math.exp(-SECOND_LEVEL_ENERGY / (BOLTZMANN.value * temperature)) / (` | returns arithmetic on .value, a float with no enclosure of its own |
| R2 | `engine/tier19_stars/saha.py` | 118 | `while t <= high + 1e-9:` | the tolerance 1e-9 names no derivation on its line |
| R2 | `engine/tier19_stars/saha.py` | 123 | `if best_t <= low or best_t + step > high + 1e-9:` | the tolerance 1e-9 names no derivation on its line |
| R4 | `engine/tier19_stars/structure.py` | 40 | `POLYTROPE_LIMIT = 3.0  # A19.1: the indices this tier builds, from the uniform ball (n = 0) to Eddington's (n = 3)` | cites A19.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier19_stars/structure.py` | 41 | `RADIATION_LIMIT = 1e-2  # A19.1: the radiation pressure at the centre, as a share of the gas pressure there` | cites A19.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `engine/tier19_stars/structure.py` | 43 | `UNIFORM_XI_1 = math.sqrt(6.0)  # n = 0: theta = 1 - xi^2 / 6 vanishes at sqrt 6` | math.sqrt returns a bare float |
| R1 | `engine/tier19_stars/structure.py` | 44 | `UNIFORM_OMEGA = 2.0 * math.sqrt(6.0)  # n = 0: -xi_1^2 theta'(xi_1) = 6 sqrt(6) / 3` | math.sqrt returns a bare float |
| R2 | `engine/tier19_stars/structure.py` | 49 | `if min(hydrogen, helium, metals) < 0.0 or abs(hydrogen + helium + metals - 1.0) > 1e-9:` | the tolerance 1e-9 names no derivation on its line |
| R1 | `engine/tier19_stars/structure.py` | 51 | `return 1.0 / (2.0 * hydrogen + 0.75 * helium + 0.5 * metals)` | returns arithmetic on a bare float |
| R1 | `engine/tier19_stars/structure.py` | 77 | `return UNIFORM_XI_1, UNIFORM_OMEGA, 0.0` | returns a float literal, a number with no enclosure |
| R4 | `engine/tier19_stars/structure.py` | 94 | `# A19.1: the radiation pressure a T^4 / 3 at the centre, as a share of the gas pressure there, is below the limit.` | cites A19.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R3 | `engine/tier19_stars/units.py` | 13 | `SOLAR_GM = 1.3271244e20  # m^3 s^-2: (GM)_sun^N, IAU 2015, exact by definition` | 1.3271244e20 has 8 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/units.py` | 15 | `SOLAR_RADIUS = 6.957e8  # m: R_sun^N, IAU 2015, exact by definition` | 6.957e8 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/units.py` | 16 | `SOLAR_LUMINOSITY = 3.828e26  # W: L_sun^N, IAU 2015, exact by definition` | 3.828e26 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/units.py` | 17 | `SOLAR_INITIAL_HELIUM = 0.2735  # Y_init, the zero-age model's helium mass fraction (BP2001, Table 5)` | 0.2735 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/units.py` | 18 | `SOLAR_INITIAL_METALS = 0.0188  # Z_init, the zero-age model's heavy-element mass fraction (BP2001, Table 5)` | 0.0188 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/units.py` | 20 | `SOLAR_CENTRAL_HELIUM = 0.6405  # Y_c, the present centre's helium mass fraction (BP2001, Table 5)` | 0.6405 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier19_stars/units.py` | 21 | `SOLAR_CENTRAL_METALS = 0.0198  # Z_c, the present centre's heavy-element mass fraction (BP2001, Table 5)` | 0.0198 has 3 significant digits: a figure, to be a dataset record with its source |
| R4 | `simulation/presets/tier19_stars.py` | 33 | `SUN_HYDROGEN_FRACTION = SOLAR_INITIAL_HYDROGEN  # X_init = 0.7077 (A19.2)` | cites A19.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R3 | `simulation/presets/tier19_stars.py` | 41 | `MASSIVE_STAR = 100.0  # solar masses` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier19_stars.py` | 96 | `BALMER_TRIGGER_PRESSURE = 20.0  # N/m²: the electron pressure of the calculator, illustrative (labelled in the explai...` | 20.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier19_stars.py` | 97 | `BALMER_SCAN = (4000.0, 11000.0, 10.0)  # K: from the cool atmosphere to A19.3's limit near 11 200 K, in steps of 10 K` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier19_stars.py` | 97 | `BALMER_SCAN = (4000.0, 11000.0, 10.0)  # K: from the cool atmosphere to A19.3's limit near 11 200 K, in steps of 10 K` | 11000.0 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier19_stars.py` | 97 | `BALMER_SCAN = (4000.0, 11000.0, 10.0)  # K: from the cool atmosphere to A19.3's limit near 11 200 K, in steps of 10 K` | 4000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R4 | `simulation/presets/tier19_stars.py` | 97 | `BALMER_SCAN = (4000.0, 11000.0, 10.0)  # K: from the cool atmosphere to A19.3's limit near 11 200 K, in steps of 10 K` | cites A19.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

## For the gate

Point 3 of item 110 asks three things of a tier whose code the gate reads. Each is answered by a location, with no fix.

### (a) Figures computed in floats and not labelled an estimate

Presets and explainers: `simulation/presets/tier19_stars.py` (or the file holding `SUN_AS_A_POLYTROPE`, `EDDINGTON_LIMIT`
and `BALMER_PEAK`) with explainers of the same names. Their figures are floats of the engine's closed forms; the notes
state the Balmer peak and the Eddington limit with their rounding, and the polytrope's figures with the Richardson error
where one is stated:

- `docs/tier_notes/tier19.md:12`: the central temperature 1.203 × 10⁷ K, "23 per cent below" the standard model's
  1.5696 × 10⁷ K: a float ratio.
- `docs/tier_notes/tier19.md:40`: the solar pressure 1.34 × 10¹⁴ Pa, from M = 1.988 × 10³⁰ kg and R = 6.957 × 10⁸ m, floats.
- `docs/tier_notes/tier19.md:69`: ξ₁ = 6.896849, ω₃ = 2.018236, ρ_c/ρ̄ = 54.18, floats; `:70`: ρ_c = 7.64 × 10⁴ kg/m³ and
  P_c = 1.24 × 10¹⁶ Pa.
- `docs/tier_notes/tier19.md:104` and `:106`: T_c = 7.04 × 10⁶ K and 1.203 × 10⁷ K "with the range from G of ±811 K": a
  labelled range; the Richardson error on the density ratio is named at `:106`.
- `docs/tier_notes/tier19.md:109` to `:112`: the standard model's centre (printed to five, four and four digits), "with no
  uncertainty: model values", stated as such.
- `docs/tier_notes/tier19.md:114` and `:115`: the ratios 0.766, 0.50, 0.53 and 1.068: floats.
- `docs/tier_notes/tier19.md:131`: "92.6/54.18 = 1.71 times hotter": a float ratio.
- `docs/tier_notes/tier19.md:153`: κ = 0.020031 (1 + X) m²/kg from σ_T = 6.6525 × 10⁻²⁹ m² (floats); `:155` and `:156`: the
  standard rounding 0.02 m²/kg and "0.16 per cent", a stated rounding.
- `docs/tier_notes/tier19.md:167`: L_Edd = 1.464 × 10³¹ W = 3.82 × 10⁴ L_sun "to 1 per cent": the bound stated.
- `docs/tier_notes/tier19.md:170`: "0.26 of the limit", for the 100 solar-mass star: the figure labelled "illustrative and
  not a source-checked one" on the line.
- `docs/tier_notes/tier19.md:227`: the Balmer maximum at 9870 K with N₂/N_total = 8.74 × 10⁻⁶ at P_e = 20 N/m²: the line
  says the 20 N/m² "is illustrative"; the 9870 K is a float of the closed form.
- `docs/tier_notes/tier19.md:248`: the Inglis–Teller estimate with 23.26 and 7.5, floats in the fit's form.
- Engine: `engine/tier19_stars/structure.py`, `eddington.py`, `saha.py` compute these as floats; the tool's rows name them.

### (b) Historical figures not in a dataset record

Historical and measured figures. `simulation/datasets/sun.py` holds the Sun's record (checked: one dataset file for the
stars); the rest are cited in the notes:

- `docs/tier_notes/tier19.md:10` and `:11`: Lane (1870), Emden (1907), Eddington (1926): the models named by their authors.
- `docs/tier_notes/tier19.md:13`: Bahcall et al. (2001), the standard solar model's 1.5696 × 10⁷ K (Table 5, arXiv:astro-ph/0010346).
- `docs/tier_notes/tier19.md:193` to `:196`: Payne (1925, p. 86) on the Balmer maximum, quoted from a scanned book.
- `docs/tier_notes/tier19.md:203`: χ = 13.598 eV, the Rydberg energy with the reduced mass, "CODATA 2018": a constant
  written in prose with its edition named.
- `docs/tier_notes/tier19.md:228`: ATLAS9 (Castelli and Kurucz) for the atmosphere's pressure range; cited, and the text is not checked here.
- `docs/tier_notes/tier19.md:253` to `:261`: Saha (1920, 1921), Fowler and Milne (1923), Payne (1925), Inglis and Teller
  (1939): the history of the ionisation argument. The notes say Fowler and Milne's text "was not read".
- `docs/tier_notes/tier19.md:271`: X_init = 0.7077 (Bahcall et al. 2001, Table 5), the Sun's composition.
- `docs/tier_notes/tier19.md:326`: Pecaut and Mamajek (2013, arXiv:1307.2657), A0V at 9700 K, "read in its updated form" at
  a personal page: a source read from a non-archival URL.
- `docs/tier_notes/tier19.md:330`: the Sun's luminosity 3.828 × 10²⁶ W is stated "as in `engine/tier19_stars/units.py`" (the
  prose gives 3.83 × 10²⁶ at `:5`), and the 100 solar-mass luminosity is "illustrative and unsourced".
- `docs/tier_notes/tier19.md:299` to `:302`: Chandrasekhar (1939) "not read", Eddington (1926) confirmed by Crossref.
- The Sun's record `simulation/datasets/sun.py` holds the mass and radius; the central temperature and the composition
  are in the notes only.

### (c) Dimension mismatches

Checked, none failing: the hydrostatic pressure scale P ~ GM²/R⁴ (`docs/tier_notes/tier19.md:40`, Pa: J/m³, with G M² / R⁴
in N·m⁻²); the central temperature T = μ m_u P/(k ρ), with P in Pa, ρ in kg/m³, k in J/K, m_u in kg: K (`:104`); the
opacity κ = σ_T/(μ_e m_u) (`:153`, m²/kg); the Eddington luminosity 4πGMc/κ (`:167`, W, with κ in m²/kg); the Saha
factor (`:224`, a dimensionless fraction).

Engine: `engine/tier19_stars/units.py` names the constants with their units. No mismatch found by a check of each line's
units.

## Gate review (2026-10-17, item 110)

Fixed on `prep/tier19`: Pecaut and Mamajek's table is archived as a dated file (`files/EEM_dwarf_UBVIJHK_colors_Teff_2026-10-17.txt`, version 2022.04.16, with its NOTE) and read by the record STELLAR_TYPES, in place of the live URL; the Sun's composition and central temperature are SUN's records, and a test checks the engine's constants against them; `SOLAR_MASS` is labelled an estimate (G's 2.2e-5 not carried); the lesson labels its engine figures binary64 estimates. Checked: no dimension error. Open sprints: the floats as Quantities; χ from CODATA 2022's record (CODATA 2018 here); Fowler and Milne and Chandrasekhar 1939 to be read; the 100 solar-mass luminosity's source.
