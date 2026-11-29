# Tier 16b's fine structure and the Lamb shift: the audit's starting list for the gate

Written 2026-10-17 for the gate (`docs/project/plans/rigor_sweep.md`, section 7, the row for the tier; item 110, point 3). It
lists the rigour tool's rows for the code of 16b, and what the gate reviewer asks about and the tool does not check.
It is a starting list: no verdict is given here, and nothing in it is fixed.

The code audited is the tier's files at the head of its prep branch: the engine package, the tier's presets, the tests
`tests/test_tier16b_*.py`, and the lesson `docs/notes/tier_notes/tier16b.md`. A search of `simulation/` and `viz/` for the tier's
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

20 rows for the tier's files: 8 R1, 11 R3, 1 R4.

| Rule | File | Line | Code | Reason |
|---|---|---:|---|---|
| R3 | `physics/quantum/fine_structure/constants.py` | 9 | `LIGHT_CM_PER_S = 2.99792458e10  # cm/s, exact (SI 2019)` | 2.99792458e10 has 9 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/quantum/fine_structure/constants.py` | 15 | `LEVEL_2P12_CM = 82258.9191133  # standard uncertainty 0.0000003 cm^-1` | 82258.9191133 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/quantum/fine_structure/constants.py` | 16 | `LEVEL_2P32_CM = 82259.2850014  # standard uncertainty 0.0000004 cm^-1` | 82259.2850014 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/quantum/fine_structure/constants.py` | 17 | `LEVEL_2S12_CM = 82258.9543992821  # standard uncertainty 0.0000000010 cm^-1` | 82258.9543992821 has 15 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/quantum/fine_structure/constants.py` | 22 | `LEVEL_3P12_CM = 97492.211200` | 97492.211200 has 11 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/quantum/fine_structure/constants.py` | 23 | `LEVEL_3P32_CM = 97492.319611` | 97492.319611 has 11 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/quantum/fine_structure/constants.py` | 29 | `NIST_SPLITTING_SIGMA_CM = 5e-7` | 5e-7 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/quantum/fine_structure/constants.py` | 33 | `ELECTRON_ANOMALY = 1.15965218128e-3` | 1.15965218128e-3 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/quantum/fine_structure/constants.py` | 40 | `LAMB_SHIFT_MHZ = 1057.845` | 1057.845 has 7 significant digits: a figure, to be a dataset record with its source |
| R4 | `physics/quantum/fine_structure/constants.py` | 43 | `# m_e / m_p, CODATA 2018 (A16b.1); the recoil scale of the splitting is (m_e / m_p)^2 alpha^4 m_e c^2 / h c.` | cites A16b.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/quantum/fine_structure/dirac.py` | 31 | `return delta` | returns delta, a name bound to a bare float |
| R1 | `physics/quantum/fine_structure/dirac.py` | 36 | `return 2.0 * rydberg_m / (ALPHA * ALPHA) * 0.01` | returns arithmetic on a bare float |
| R1 | `physics/quantum/fine_structure/dirac.py` | 42 | `root = math.sqrt(delta * delta - alpha * alpha)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/fine_structure/dirac.py` | 44 | `s = math.sqrt(1.0 + x)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/fine_structure/dirac.py` | 45 | `return -mc2_cm * x / (s * (1.0 + s))` | returns arithmetic on a bare float |
| R1 | `physics/quantum/fine_structure/dirac.py` | 51 | `return -mc2_cm * (alpha * alpha / (2.0 * n * n) + alpha ** 4 / (2.0 * n ** 3) * (1.0 / delta - 3.0 / (4.0 * n)))` | returns arithmetic on a bare float |
| R3 | `physics/quantum/fine_structure/fine_structure.py` | 85 | `at_two = anomaly * ALPHA ** 4 * mu_over_m ** 3 * electron_rest_cm(RYDBERG_CONSTANT_M) / 16.0` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R1 | `physics/quantum/fine_structure/fine_structure.py` | 86 | `return at_two * 8.0 / n ** 3` | returns arithmetic on a bare float |
| R1 | `physics/quantum/fine_structure/fine_structure.py` | 102 | `return cm * LIGHT_CM_PER_S * 1e-6` | returns arithmetic on a bare float |
| R3 | `simulation/presets/tier16b_fine_structure.py` | 129 | `return measured("2S1/2 - 2P1/2, ASD levels", repr(hertz(cm)), repr(hertz(3.0e-7)), FREQUENCY, ASD,` | 3.0e-7 has 2 significant digits: a figure, to be a dataset record with its source |

## For the gate

Point 3 of item 110 asks three things of a tier whose code the gate reads. Each is answered by a location, with no fix.

### (a) Figures computed in floats and not labelled an estimate

Presets and explainers: `simulation/presets/tier16b_fine_structure.py` has three presets (HYDROGEN_FINE_STRUCTURE,
HYDROGEN_RESIDUAL_BUDGET, LAMB_SHIFT_RESIDUAL). Their figures are the explainers' text, which states values from the
engine's closed forms (`physics/quantum/fine_structure/dirac.py`) with no estimate label and no uncertainty on the line:

- `simulation/presets/explainers/HYDROGEN_FINE_STRUCTURE.md:11`: 0.3650421 cm⁻¹ and 10 943.688 MHz, the Dirac splitting
  with μ; a float closed form, its range not stated.
- `HYDROGEN_FINE_STRUCTURE.md:13`: 25.353 MHz (the anomaly at n = 2), 0.3658878 cm⁻¹ and 10 969.041 MHz.
- `HYDROGEN_FINE_STRUCTURE.md:17`: 0.1081608 cm⁻¹ (3242.578 MHz) and 0.1084113 cm⁻¹ (3250.090 MHz), n = 3.
- `HYDROGEN_FINE_STRUCTURE.md:32` to `36`: the level table, offsets −0.2723, −0.2370, −0.2715, −0.2720, −0.2717 cm⁻¹,
  differences of floats.
- `HYDROGEN_FINE_STRUCTURE.md:44`: 7.512 MHz at n = 3; `:46`: "about −0.272 cm⁻¹ (8.1 GHz)"; `:50`: the ratio 0.2963.
- `HYDROGEN_RESIDUAL_BUDGET.md:11` to `13`: the three lines in MHz and in σ (−7.3 × 10⁵ σ, −1692 σ, −0.53 σ). The σ are
  NIST's uncertainty combined in quadrature (`:42`): a statistical quantity stated as a fact, and not labelled an estimate.
- `HYDROGEN_RESIDUAL_BUDGET.md:15`: the recoil term 3.4665 × 10⁻⁶ cm⁻¹ (104 kHz), of order (m/M)² α⁴ mc²: a float.
- `LAMB_SHIFT_RESIDUAL.md:11`: 0.0352860 cm⁻¹ from the ASD levels; `:13`: "117 538 standard uncertainties" and "0.24
  standard uncertainties", both float ratios.

In the lesson `docs/notes/tier_notes/tier16b.md`: line 49, `10 943.32 MHz` (the leading term, a float); line 51, the exact
Dirac value `10 943.69 MHz` and the relative difference 3.3 × 10⁻⁵ "of order α²", a float comparison; line 85, `7.512 MHz`.

Engine: the float constants `physics/quantum/fine_structure/constants.py:8` (`ALPHA = FINE_STRUCTURE`, a float; its
CODATA 2018 value is in the comment) and `:9` (`LIGHT_CM_PER_S`, exact in SI) are read as floats by the closed forms.

### (b) Historical figures not in a dataset record

These are measured or tabulated figures written in code or prose, with no dataset record in `simulation/datasets/`:

- `physics/quantum/fine_structure/constants.py:15` to `:23`: NIST ASD 5.12 level energies (`LEVEL_2P12_CM` 82258.9191133,
  `LEVEL_2P32_CM`, `LEVEL_2S12_CM`, `LEVEL_3P12_CM`, `LEVEL_3P32_CM`) with their uncertainties in comments. The source is
  cited in the comment (Kramida et al., ASD 5.12, reference L15291). No record in `simulation/datasets/` holds them;
  `hydrogen_lines.py` holds Balmer's air wavelengths only.
- `physics/quantum/fine_structure/constants.py:40` to `:41`: `LAMB_SHIFT_MHZ = 1057.845` and `LAMB_SHIFT_SIGMA_MHZ = 0.009`,
  Lundeen and Pipkin (1981) as CODATA quotes it, cited in the comment at lines 35 to 39. Not a dataset record.
- `physics/quantum/fine_structure/constants.py:33`: `ELECTRON_ANOMALY = 1.15965218128e-3`, CODATA 2018, "taken as measured
  here". Not a dataset record. Tier 17b reads the same quantity from `simulation/datasets/electron_anomaly.py` as
  0.00115965218059 (Fan et al. 2023): two editions of one measurement across tiers.
- `simulation/presets/explainers/LAMB_SHIFT_RESIDUAL.md:43`: Lundeen and Pipkin's paper "was not read"; the value is taken
  as CODATA 2018 quotes it.
- `docs/notes/tier_notes/tier16b.md:91`: "1057.845 MHz (Lundeen and Pipkin 1981 ...)" and Lamb and Retherford (1947), the first
  microwave measurement. The figure is the record of `constants.py:40`.
- `simulation/presets/explainers/HYDROGEN_RESIDUAL_BUDGET.md:42`: the ASD uncertainties 3 × 10⁻⁷ and 4 × 10⁻⁷ cm⁻¹ "as the ASD
  prints them", combined in quadrature. Stated in prose, with no record.

### (c) Dimension mismatches

Checked, none failing: the MHz–cm⁻¹ conversion (`HYDROGEN_FINE_STRUCTURE.md:11`, 0.3650421 cm⁻¹ = 10 943.688 MHz at
29 979.2458 MHz per cm⁻¹); the anomaly term a_e α⁴ μ³c²/(16m²) (`docs/notes/tier_notes/tier16b.md:81`, an energy); the recoil
scale (m/M)² α⁴ mc² (`HYDROGEN_RESIDUAL_BUDGET.md:15`, an energy); the splitting ratio (2/3)³ = 8/27
(`HYDROGEN_FINE_STRUCTURE.md:50`, dimensionless).

Engine: `physics/quantum/fine_structure/constants.py:9`, `LIGHT_CM_PER_S = 2.99792458e10`, a float in cm/s, with its unit in
the name and the comment. The closed forms mix cm⁻¹ and MHz; `docs/notes/tier_notes/tier16b.md:3` states the convention (cm⁻¹
for levels, SI for constants), and each conversion appears in prose at `HYDROGEN_FINE_STRUCTURE.md:11`, `:13` and `:17`.
No mismatch found by a check of each line's units.

## Gate review (2026-10-17, item 110)

Labelled on `prep/tier16b` (kind 2): the figures of the three explainers and the lesson are named binary64 estimates of the closed forms, and their σ distances statistical; `dirac.py` says its returns carry no range. Checked and holding: the evidence rows set each theory with its recoil and radiative scales beside NIST's figures as records with their sources (`ASD`, `LUNDEEN`), so the verdicts carry the model error; no dimension error (section (c)). Open sprints: the ASD levels, the Lamb shift and the anomaly as dataset records read by the code (section (b)); the anomaly's two editions across tiers (CODATA 2018 here, Fan et al. 2023 in 17b); α from CODATA 2022's record; `LIGHT_CM_PER_S` from the SI record; A16b.1's line with no check (R4); the closed forms as Quantities (R1).

## The merge into `main` (2026-10-17, owner item 110)

`prep/tier16b` (c15dadb9, lane B's gate review) merged by the merge lane. Done at the merge, under gate point 3: NIST's
n = 2 and n = 3 levels and Lundeen and Pipkin's Lamb shift moved out of `constants.py` into the record `HYDROGEN_LEVELS`
(`simulation/datasets/hydrogen_lines.py`), and `fine_structure.py`'s residuals take the measured figure from the
caller, which reads the record; the anomaly is Tier 0's one record, Fan and colleagues' of 2023, where the branch held
CODATA 2018's (17b reads the same record); the explainers and the lesson cite it.

Open, as sprints on `main`: the CODATA 2018 constants of Tier 14b that 16b reads (α, R∞, m_p/m_e) from the CODATA 2022
records, the R1 and R4 rows, the Quantities with their dimensions, and an Opus audit.

