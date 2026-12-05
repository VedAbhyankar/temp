# Tier 18a's cosmology: the expanding universe and the supernovae: the audit's starting list for the gate

Written 2026-10-17 for the gate (`docs/project/plans/rigor_sweep.md`, section 7, the row for the tier; item 110, point 3). It
lists the rigour tool's rows for the code of 18a, and what the gate reviewer asks about and the tool does not check.
It is a starting list: no verdict is given here, and nothing in it is fixed.

The code audited is the tier's files at the head of its prep branch: the engine package, the tier's presets, the tests
`tests/test_tier18a_*.py`, and the lesson `docs/notes/tier_notes/tier18a.md`. A search of `simulation/` and `viz/` for the tier's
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

85 rows for the tier's files: 37 R1, 5 R2, 31 R3, 11 R4, 1 R5.

| Rule | File | Line | Code | Reason |
|---|---|---:|---|---|
| R4 | `physics/assumptions/tier18a.py` | 13 | `Assumption(` | id A18.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `physics/assumptions/tier18a.py` | 26 | `Assumption(` | id A18.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `physics/cosmology/expansion/expansion.py` | 24 | `# A18.1: the expansion is flat unless curvature is stated; densities() checks that the sum is one` | cites A18.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/cosmology/expansion/expansion.py` | 31 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `physics/cosmology/expansion/expansion.py` | 32 | `return 2.0 * u**3 / math.sqrt(Or + Om * u * u + OL * u**8)` | math.sqrt returns a bare float |
| R1 | `physics/cosmology/expansion/expansion.py` | 32 | `return 2.0 * u**3 / math.sqrt(Or + Om * u * u + OL * u**8)` | returns arithmetic on a bare float |
| R1 | `physics/cosmology/expansion/expansion.py` | 39 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `physics/cosmology/expansion/expansion.py` | 40 | `value, _ = integrate(lambda u: _age_integrand(u, Omega_r, Om, OL), 0.0, math.sqrt(a))` | math.sqrt returns a bare float |
| R1 | `physics/cosmology/expansion/expansion.py` | 49 | `return 0.0` | returns a float literal, a number with no enclosure |
| R2 | `physics/cosmology/expansion/expansion.py` | 59 | `if hi - lo <= 1e-15 * hi:` | the tolerance 1e-15 names no derivation on its line |
| R1 | `physics/cosmology/expansion/expansion.py` | 61 | `return (0.5 * (lo + hi)) ** 2` | returns arithmetic on a bare float |
| R4 | `physics/cosmology/expansion/expansion.py` | 70 | `# A18.1: the Friedmann step's check, H^2 positive at every scale factor computed` | cites A18.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/cosmology/expansion/expansion.py` | 73 | `return H0 * math.sqrt(e2)` | math.sqrt returns a bare float |
| R1 | `physics/cosmology/expansion/expansion.py` | 80 | `return (0.5 * Om * a**-3 + Omega_r * a**-4 - OL) / e2` | returns arithmetic on a bare float |
| R1 | `physics/cosmology/expansion/expansion.py` | 88 | `return 0.5 * Om * (1 + z) ** 3 + Omega_r * (1 + z) ** 4 - OL` | returns arithmetic on a bare float |
| R2 | `physics/cosmology/expansion/expansion.py` | 101 | `if hi - lo <= 1e-15 * hi:` | the tolerance 1e-15 names no derivation on its line |
| R1 | `physics/cosmology/expansion/expansion.py` | 103 | `return 0.5 * (lo + hi)` | returns arithmetic on a bare float |
| R3 | `physics/cosmology/expansion/expansion.py` | 118 | `lo, hi = -0.99, z_emit` | 0.99 has 2 significant digits: a figure, to be a dataset record with its source |
| R2 | `physics/cosmology/expansion/expansion.py` | 127 | `if hi - lo <= 1e-13:` | the tolerance 1e-13 names no derivation on its line |
| R1 | `physics/cosmology/expansion/expansion.py` | 129 | `return 0.5 * (lo + hi)` | returns arithmetic on a bare float |
| R3 | `physics/cosmology/expansion/expansion.py` | 147 | `H_per_second = hubble_at(a, H0, Omega_m, Omega_Lambda, Omega_r) * 1000.0 / MEGAPARSEC_M` | 1000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R1 | `physics/cosmology/expansion/expansion.py` | 149 | `return a, a * H_per_second, -q * a * H_per_second * H_per_second` | returns arithmetic on a bare float |
| R4 | `physics/cosmology/expansion/fit.py` | 27 | `# A18.2: diagonal errors only; the off-diagonal covariance is not in this sum` | cites A18.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/cosmology/expansion/fit.py` | 35 | `return sum_wr2 - sum_wr * sum_wr / sum_w` | returns arithmetic on a bare float |
| R3 | `physics/cosmology/expansion/fit.py` | 38 | `def scan_flat_lcdm(zs, observed, sigmas, omega_grid, H0=70.0):` | 70.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/cosmology/expansion/fit.py` | 47 | `def chi2_at(zs, observed, sigmas, Om, OL, H0=70.0):` | 70.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/cosmology/expansion/friedmann.py` | 14 | `C_KM_S = 299792.458  # the metre and the second are exact (SI), so c is exact in km/s` | 299792.458 has 9 significant digits: a figure, to be a dataset record with its source |
| R4 | `physics/cosmology/expansion/friedmann.py` | 19 | `# A18.1: the densities of matter and radiation are not negative` | cites A18.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `physics/cosmology/expansion/friedmann.py` | 23 | `Ok, OL = 0.0, 1.0 - Om - Or  # A18.1: flat unless stated` | cites A18.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `physics/cosmology/expansion/friedmann.py` | 28 | `# A18.1: the Friedmann equation at z = 0 fixes the total density to one` | cites A18.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R2 | `physics/cosmology/expansion/friedmann.py` | 29 | `elif abs(Om + Or + OL + Ok - 1.0) > 1e-12:` | the tolerance 1e-12 names no derivation on its line |
| R1 | `physics/cosmology/expansion/friedmann.py` | 31 | `return Or, Om, Ok, OL` | returns Ok, a name bound to a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 44 | `return H0 * math.sqrt(e2)` | math.sqrt returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 49 | `return integrate(lambda x: 1.0 / math.sqrt(_e_squared(x, Om, OL, Or, Ok)), 0.0, z)` | math.sqrt returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 55 | `return I, 1.0` | returns a float literal, a number with no enclosure |
| R4 | `physics/cosmology/expansion/friedmann.py` | 56 | `# A18.1: Omega_k > 0 is open space (negative curvature), whose transverse distance is a sinh;` | cites A18.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/cosmology/expansion/friedmann.py` | 59 | `s = math.sqrt(Ok)` | math.sqrt returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 60 | `return math.sinh(s * I) / s, math.cosh(s * I)` | math.cosh returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 60 | `return math.sinh(s * I) / s, math.cosh(s * I)` | math.sinh returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 60 | `return math.sinh(s * I) / s, math.cosh(s * I)` | returns arithmetic on a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 61 | `s = math.sqrt(-Ok)` | math.sqrt returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 62 | `return math.sin(s * I) / s, math.cos(s * I)` | math.cos returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 62 | `return math.sin(s * I) / s, math.cos(s * I)` | math.sin returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 62 | `return math.sin(s * I) / s, math.cos(s * I)` | returns arithmetic on a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 80 | `return 5.0 * math.log10(luminosity_distance(z, H0, Om, OL, Or, Ok)) + 25.0` | math.log10 returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 80 | `return 5.0 * math.log10(luminosity_distance(z, H0, Om, OL, Or, Ok)) + 25.0` | returns arithmetic on a bare float |
| R3 | `physics/cosmology/expansion/friedmann.py` | 80 | `return 5.0 * math.log10(luminosity_distance(z, H0, Om, OL, Or, Ok)) + 25.0` | 25.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R1 | `physics/cosmology/expansion/friedmann.py` | 93 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `physics/cosmology/expansion/friedmann.py` | 94 | `return 2.0 * u**3 / math.sqrt(Or + Om * u * u + Ok * u**4 + OL * u**8)` | math.sqrt returns a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 94 | `return 2.0 * u**3 / math.sqrt(Or + Om * u * u + Ok * u**4 + OL * u**8)` | returns arithmetic on a bare float |
| R1 | `physics/cosmology/expansion/friedmann.py` | 103 | `return 0.5 * (Om + 2 * Or) - OL` | returns arithmetic on a bare float |
| R1 | `mathematics/quadrature.py` | 23 | `return p, dp` | returns dp, a name bound to a bare float |
| R1 | `mathematics/quadrature.py` | 29 | `x = math.cos(math.pi * (i - 0.25) / (n + 0.5))` | math.cos returns a bare float |
| R2 | `mathematics/quadrature.py` | 34 | `if abs(step) < 1e-16:` | the tolerance 1e-16 names no derivation on its line |
| R1 | `mathematics/quadrature.py` | 52 | `return total * h / 2.0` | returns arithmetic on a bare float |
| R5 | `mathematics/quadrature.py` | 55 | `def integrate(f, a, b, panels=PANELS):` | integrate (integrate): the operation is defined in 2 modules: physics/quantum/statistics/lane_emden.py, mathematics/quadrature.py |
| R1 | `mathematics/quadrature.py` | 58 | `return 0.0, 0.0` | returns a float literal, a number with no enclosure |
| R3 | `physics/cosmology/expansion/units.py` | 12 | `ASTRONOMICAL_UNIT_M = 149597870700.0  # IAU 2012 B2, exact` | 149597870700.0 has 13 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/cosmology/expansion/units.py` | 13 | `PARSEC_M = 648000.0 / math.pi * ASTRONOMICAL_UNIT_M  # IAU 2015 B2 note, exact in definition` | 648000.0 has 7 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/cosmology/expansion/units.py` | 15 | `JULIAN_YEAR_S = 365.25 * 86400.0` | 365.25 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/cosmology/expansion/units.py` | 15 | `JULIAN_YEAR_S = 365.25 * 86400.0` | 86400.0 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/cosmology/expansion/units.py` | 17 | `INVERSE_SECONDS_PER_KM_S_PER_MPC = 1000.0 / MEGAPARSEC_M` | 1000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/cosmology/expansion/units.py` | 19 | `GYR_PER_INVERSE_HUBBLE = MEGAPARSEC_M / 1000.0 / JULIAN_YEAR_S / 1.0e9` | 1000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 39 | `PLANCK_OMEGA_R = 9.1e-5  # photons and three massless neutrinos at h = 0.674 (docs/notes/tier_notes/tier18a.md)` | 9.1e-5 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 43 | `BINS = ((0.01, 0.1), (0.1, 0.2), (0.2, 0.4), (0.4, 0.8), (0.8, 1.5), (1.5, 2.3))  # redshift bins` | 2.3 has 2 significant digits: a figure, to be a dataset record with its source |
| R1 | `simulation/presets/tier18a.py` | 48 | `return record.value.value / KM_PER_S_PER_MPC.value` | returns arithmetic on .value, a float with no enclosure of its own |
| R4 | `simulation/presets/tier18a.py` | 55 | `# --- the supernova fit (A18.2: diagonal errors, the offset marginalised) ---------------------------------------` | cites A18.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R3 | `simulation/presets/tier18a.py` | 99 | `"Einstein–de Sitter": lambda z: distance_modulus(z, H0=70.0, Om=1.0, OL=0.0),` | 70.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 100 | `"Milne (empty, open)": lambda z: distance_modulus(z, H0=70.0, Om=0.0, OL=0.0),` | 70.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 101 | `"flat ΛCDM, fitted Ω_m": lambda z: distance_modulus(z, H0=70.0, Om=fit_om, OL=1.0 - fit_om),` | 70.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 171 | `_hubble_flow(scene, (("Near host", 50.0), ("Middle host", 500.0), ("Far host", 2000.0)), h0, 1.0 / h0)` | 2000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 171 | `_hubble_flow(scene, (("Near host", 50.0), ("Middle host", 500.0), ("Far host", 2000.0)), h0, 1.0 / h0)` | 50.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 171 | `_hubble_flow(scene, (("Near host", 50.0), ("Middle host", 500.0), ("Far host", 2000.0)), h0, 1.0 / h0)` | 500.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 177 | `_hubble_flow(scene, (("Near host", 50.0), ("Far host", 2000.0)), h0, _si(PLANCK_AGE))` | 2000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 177 | `_hubble_flow(scene, (("Near host", 50.0), ("Far host", 2000.0)), h0, _si(PLANCK_AGE))` | 50.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 185 | `_hubble_flow(scene, (("SH0ES near", -100.0), ("SH0ES far", -1000.0)), shoes, 1.0 / h0)` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 185 | `_hubble_flow(scene, (("SH0ES near", -100.0), ("SH0ES far", -1000.0)), shoes, 1.0 / h0)` | 1000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 186 | `_add_hosts(scene, (("Planck near", 100.0), ("Planck far", 1000.0)), h0)` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a.py` | 186 | `_add_hosts(scene, (("Planck near", 100.0), ("Planck far", 1000.0)), h0)` | 1000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a_expansion.py` | 16 | `H0 = 67.36  # km/s/Mpc, Planck 2018 (Aghanim et al. 2020, Table 2); the same H0 in every universe here` | 67.36 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a_expansion.py` | 17 | `OMEGA_R = 9.1e-5  # photons and three massless neutrinos (docs/notes/tier_notes/tier18a.md)` | 9.1e-5 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a_expansion.py` | 18 | `PLANCK = (0.3153, 1.0 - 0.3153 - OMEGA_R, OMEGA_R)  # (Omega_m, Omega_Lambda, Omega_r): flat (A18.1)` | 0.3153 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier18a_expansion.py` | 18 | `PLANCK = (0.3153, 1.0 - 0.3153 - OMEGA_R, OMEGA_R)  # (Omega_m, Omega_Lambda, Omega_r): flat (A18.1)` | 0.3153 has 4 significant digits: a figure, to be a dataset record with its source |
| R4 | `simulation/presets/tier18a_expansion.py` | 18 | `PLANCK = (0.3153, 1.0 - 0.3153 - OMEGA_R, OMEGA_R)  # (Omega_m, Omega_Lambda, Omega_r): flat (A18.1)` | cites A18.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R3 | `simulation/presets/tier18a_expansion.py` | 24 | `SPACING = 250.0  # Mpc, the comoving spacing of the grid` | 250.0 has 4 significant digits: a figure, to be a dataset record with its source |

## For the gate

Point 3 of item 110 asks three things of a tier whose code the gate reads. Each is answered by a location, with no fix.

### (a) Figures computed in floats and not labelled an estimate

Presets and explainers: `simulation/presets/tier18a.py` builds the expansion, the supernova and the tension runs; their
explainers are `EXPANDING_UNIVERSE.md`, `EXPANDING_EINSTEIN_DE_SITTER.md`, `EXPANDING_LAMBDA_HALF.md`,
`EXPANDING_LAMBDA_NINETY.md`, `SUPERNOVAE_ACCELERATE.md` and `HUBBLE_TENSION.md`. Their figures are the engine's floats,
and the ones that carry a range state it; the rest have no estimate label:

- `HUBBLE_TENSION.md:3`: H₀ = 67.36 ± 0.54 (Planck) and 73.04 ± 1.04 (SH0ES) km s⁻¹ Mpc⁻¹, with their σ: labelled.
- `HUBBLE_TENSION.md:7`: "the difference, SH0ES less Planck: 73.04 ...", a float difference, the σ propagated in quadrature.
- `HUBBLE_TENSION.md:17`: "4.85 σ, in tension": a float ratio, the convention stated at `:9` (A0.40).
- `HUBBLE_TENSION.md:23`: "With SH0ES's error doubled to 2.08 km s⁻¹ Mpc⁻¹, the difference is 2.6 σ": a float sensitivity figure.
- `SUPERNOVAE_ACCELERATE.md:14`: "The fitted Ω_m is 0.3493, with a one-sigma interval from 0.3303 to 0.3683, so σ = 0.0190. The minimum is χ² = 684.6":
  floats from the grid and the parabola, the interval labelled as one-sigma.
- `SUPERNOVAE_ACCELERATE.md:18`: "Δχ² = 1 about the minimum holds 68.3 % of the probability": the 68.3 % is the one-sigma probability of a Gaussian, a
  stated convention.
- `SUPERNOVAE_ACCELERATE.md:20`: Milne's χ² of 36.5 "against the flat minimum", with "no fixed number of degrees of freedom": a float with the
  degrees of freedom's absence stated.
- `docs/notes/tier_notes/tier18a.md:10` and `:11`: the distance moduli +0.388 mag and +0.579 mag at z = 0.5 and 1.0 (computed in
  `physics/cosmology/expansion/friedmann.py`): floats.
- `docs/notes/tier_notes/tier18a.md:81`: the age box "13.60 to 13.98 Gyr" from H₀ ± 0.5 and Ω_m ± 0.007, a float range stated as a range.
- `docs/notes/tier_notes/tier18a.md:82`: "(13.79 − 13.787)/0.020 ≈ 0.15σ": a float.
- `docs/notes/tier_notes/tier18a.md:139`: Ω_m = 0.349 with Δχ² = 1 at 0.330 and 0.368 (σ = 0.019), labelled.
- `docs/notes/tier_notes/tier18a.md:146`: the Milne fit's minimum χ² = 684.14 near Ω_m = 0.30, Ω_Λ = 0.59, "a grid of steps 0.004 and 0.006": a grid float.
- `docs/notes/tier_notes/tier18a.md:150`: the published Ω_m = 0.334 ± 0.018 (Brout et al. 2022, the abstract): a quoted measurement.
- Engine: `physics/cosmology/expansion/friedmann.py`, `fit.py` and `quadrature.py` compute the moduli, the fit and the
  integrals as floats; the tool's rows name the floats.

### (b) Historical figures not in a dataset record

Historical and measured figures. Two are dataset records: `simulation/datasets/cosmology.py` and
`simulation/datasets/pantheon_plus.py` hold the cosmological figures and the supernova table (checked). The rest are
cited in the notes:

- `docs/notes/tier_notes/tier18a.md:5`: Hubble (1929), v = H₀d, PNAS 15, 168 (checked by Crossref in the notes).
- `docs/notes/tier_notes/tier18a.md:9`: Riess et al. (1998) and Perlmutter et al. (1999), the accelerating expansion.
- `docs/notes/tier_notes/tier18a.md:21`: Friedmann (1922) and Lemaître (1927), Bruxelles A47, 49–59 "not on Crossref"; cited on
  the 1931 English translation's authority.
- `docs/notes/tier_notes/tier18a.md:76` to `:78`: Planck 2018 (Aghanim et al. 2020) Table 2: H₀ = 67.36 ± 0.54, Ω_m = 0.3153 ±
  0.0073, age 13.787 ± 0.020 Gyr, "the age's column not checked against the header"; this is a measurement recorded in
  the notes, and the notes say one column is unchecked.
- `docs/notes/tier_notes/tier18a.md:85` to `:86`: SH0ES (Riess et al. 2022), H₀ = 73.04 ± 1.04.
- `docs/notes/tier_notes/tier18a.md:117`: the supernova compilation, Pantheon+ and Brout et al. (2022), ApJ 938, 110, arXiv:2202.04077.
- `docs/notes/tier_notes/tier18a.md:120` and `:122`: Hogg (1999) and the IAU constants (IAU 2012 and 2015 Resolution B2, as
  restated in Prsa et al. 2016); "the iau.org PDFs returned 404 this session": the constants' source was read second-hand.
- `docs/notes/tier_notes/tier18a.md:127`: the release table (Scolnic et al. 2022; Brout et al. 2022), retrieved 2026-10-12 from a
  public repository: the retrieval date and source are stated, the file is a dataset record.
- `docs/notes/tier_notes/tier18a.md:150`: Brout et al. (2022) Ω_m = 0.334 ± 0.018, "abstract, read 2026-10-12".
- `docs/notes/tier_notes/tier18a.md:101` to `:111`: the bibliography, checked by Crossref or "read" on given dates.

### (c) Dimension mismatches

Checked, none failing: the Hubble law v = H₀d, with H₀ in km s⁻¹ Mpc⁻¹ converted to s⁻¹ by 977.79 / (H₀/...) (`docs/notes/tier_notes/
tier18a.md:71`): the megaparsec in metres is exact by the IAU definitions, the conversion is dimensionally consistent;
the Friedmann equation in H² = (8πG/3)ρ − k c²/a² + Λc²/3 (`:21`): each term an inverse time squared; the distance modulus
(`:10`, a magnitude, a logarithm of a distance ratio, dimensionless); the age 1/H₀ scaling (`:81`, a time).

Engine: `physics/cosmology/expansion/units.py` holds the megaparsec and the conversion; the names carry the units. No
mismatch found by a check of each line's units.

## Gate review (2026-10-17, item 110)

Fixed on `prep/tier18a`: kind 1, Planck's age was Table 2's +BAO column (13.787 ± 0.020 Gyr) beside the TT,TE,EE+lowE+lensing column's H₀ and Ω_m; read against the header (arXiv:1807.06209, Table 2, 2026-10-17), the same column prints 13.797 ± 0.023 Gyr, now the record, with the notes, explainer, DATA.md and test following (the calculator's 13.795 is 0.09 σ from it). Kind 2, the lesson labels its engine figures binary64 estimates unless a range is stated. Checked: the H₀ figures and the tension's σ carry their records; no dimension error. Open sprints: Hubble 1929, Riess 1998, Perlmutter 1999, Friedmann and Lemaître as records where a figure of theirs is shown; the IAU constants read first-hand; the engine's floats as Quantities; GROWING_G's use of the +BAO age (another tier's explainer).
