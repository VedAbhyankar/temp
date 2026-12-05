# Tier 17b's quantum electrodynamics as calculators: the audit's starting list for the gate

Written 2026-10-17 for the gate (`docs/project/plans/rigor_sweep.md`, section 7, the row for the tier; item 110, point 3). It
lists the rigour tool's rows for the code of 17b, and what the gate reviewer asks about and the tool does not check.
It is a starting list: no verdict is given here, and nothing in it is fixed.

The code audited is the tier's files at the head of its prep branch: the engine package, the tier's presets, the tests
`tests/test_tier17b_*.py`, and the lesson `docs/notes/tier_notes/tier17b.md`. A search of `simulation/` and `viz/` for the tier's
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

18 rows for the tier's files: 8 R1, 1 R2, 7 R3, 2 R5.

| Rule | File | Line | Code | Reason |
|---|---|---:|---|---|
| R3 | `physics/fields/qed/anomaly.py` | 20 | `_A3 = 1.181241456` | 1.181241456 has 10 significant digits: a figure, to be a dataset record with its source |
| R1 | `physics/fields/qed/anomaly.py` | 31 | `return 2.5 * total, 2.5 * first_omitted` | returns arithmetic on a bare float |
| R1 | `physics/fields/qed/anomaly.py` | 37 | `return 197 / 144 + math.pi**2 / 12 - (math.pi**2 / 2) * math.log(2) + 0.75 * z3` | math.log returns a bare float |
| R1 | `physics/fields/qed/anomaly.py` | 37 | `return 197 / 144 + math.pi**2 / 12 - (math.pi**2 / 2) * math.log(2) + 0.75 * z3` | returns arithmetic on a bare float |
| R3 | `physics/fields/qed/anomaly.py` | 37 | `return 197 / 144 + math.pi**2 / 12 - (math.pi**2 / 2) * math.log(2) + 0.75 * z3` | 144 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/fields/qed/anomaly.py` | 37 | `return 197 / 144 + math.pi**2 / 12 - (math.pi**2 / 2) * math.log(2) + 0.75 * z3` | 197 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/fields/qed/constants.py` | 8 | `ALPHA_INVERSE = 137.035999177` | 137.035999177 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/fields/qed/constants.py` | 9 | `ALPHA_INVERSE_UNCERTAINTY = 0.000000021` | 0.000000021 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/fields/qed/constants.py` | 13 | `HBAR_C_MEV_FM = 197.3269804` | 197.3269804 has 10 significant digits: a figure, to be a dataset record with its source |
| R3 | `physics/fields/qed/constants.py` | 14 | `ELECTRON_REST_ENERGY_MEV = 0.51099895069` | 0.51099895069 has 11 significant digits: a figure, to be a dataset record with its source |
| R2 | `physics/fields/qed/klein_nishina.py` | 30 | `if abs(term) < 1e-18:` | the tolerance 1e-18 names no derivation on its line |
| R1 | `physics/fields/qed/klein_nishina.py` | 32 | `return total` | returns total, a name bound to a bare float |
| R1 | `physics/fields/qed/klein_nishina.py` | 33 | `return 2.0 * (1.0 + k) / (1.0 + 2.0 * k) - math.log1p(2.0 * k) / k` | math.log1p returns a bare float |
| R1 | `physics/fields/qed/klein_nishina.py` | 33 | `return 2.0 * (1.0 + k) / (1.0 + 2.0 * k) - math.log1p(2.0 * k) / k` | returns arithmetic on a bare float |
| R1 | `physics/fields/qed/klein_nishina.py` | 43 | `second = math.log1p(2.0 * k) / (2.0 * k) - (1.0 + 3.0 * k) / ((1.0 + 2.0 * k) ** 2)` | math.log1p returns a bare float |
| R1 | `physics/fields/qed/klein_nishina.py` | 44 | `return 2 * math.pi * (first + second)` | returns arithmetic on a bare float |
| R5 | `physics/fields/qed/klein_nishina.py` | 47 | `def klein_nishina_cross_section(photon_energy_mev):` | klein_nishina_cross_section (cross): the operation is defined in 8 modules: physics/electromagnetism/fields_that_move/field_momentum.py, physics/electromagnetism/fields_that_move/retarded.py, physics/electromagnetism/optics/scattering.py, physics/fields/qed/klein_nishina.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |
| R5 | `physics/fields/qed/klein_nishina.py` | 52 | `def thomson_cross_section():` | thomson_cross_section (cross): the operation is defined in 8 modules: physics/electromagnetism/fields_that_move/field_momentum.py, physics/electromagnetism/fields_that_move/retarded.py, physics/electromagnetism/optics/scattering.py, physics/fields/qed/klein_nishina.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |

## For the gate

Point 3 of item 110 asks three things of a tier whose code the gate reads. Each is answered by a location, with no fix.

### (a) Figures computed in floats and not labelled an estimate

Presets and explainers: Tier 17b's figures are in its lesson `docs/notes/tier_notes/tier17b.md` and in the module
`physics/fields/qed/`; the only Tier 17b preset in `simulation/presets/` is none (a search finds the anomaly only in
`simulation/presets/tier2.py` and `simulation/neptune.py`, which use it as a value). Figures in the lesson, each a float
with no uncertainty stated on its line unless noted:

- `docs/notes/tier_notes/tier17b.md:7`: a_e = 0.001 159 652 180 59 with a standard uncertainty 1.3e-13, printed to the record's
  digits. The uncertainty is the record's, stated.
- `docs/notes/tier_notes/tier17b.md:11`: "8.9e9 sigma away": a float ratio.
- `docs/notes/tier_notes/tier17b.md:24`: alpha/pi = 0.002 32 and "about 400 times smaller", floats.
- `docs/notes/tier_notes/tier17b.md:39` and `:41`: the propagated sigma 2.2e-13 and "about 1.78e-13", float estimates of the
  alpha uncertainty's effect, stated as computed values.
- `docs/notes/tier_notes/tier17b.md:45` to `:48`: the table of predictions (0.001 161 409 732, 0.001 159 637 427,
  0.001 159 652 231) and gaps (7.97e6, 6.7e4, 230 sigma), floats.
- `docs/notes/tier_notes/tier17b.md:50` to `:61`: the residuals −0.9e-13 and "−0.4 sigma"; the terms 6.675 (192), 1.692 7 (120)e-12
  and 0.030 53 (23)e-12 carry their record's uncertainties in parentheses, so they are labelled.
- `docs/notes/tier_notes/tier17b.md:61` and `:62`: "The agreement is in part built in": the claim is stated, the figure is not
  computed with an error bound.
- `docs/notes/tier_notes/tier17b.md:75` to `:79`: the Klein–Nishina cross section in floats; the tests "check to 0.2 per cent at
  k = 1e4"; the B(k) sum below k = 0.25 is "its own" series, with no error bound on the line.
- Engine: `physics/fields/qed/constants.py:8` to `:14`: `ALPHA_INVERSE = 137.035999177` and its uncertainty as floats, with
  the propagated uncertainty of alpha written in the comment at `:11`; `ELECTRON_REST_ENERGY_MEV = 0.51099895069` a float
  in MeV (the record's digits).

### (b) Historical figures not in a dataset record

Historical figures in the lesson and the code, with the record they should be in:

- `docs/notes/tier_notes/tier17b.md:15`: Schwinger (Phys. Rev. 73, 416, 1948), the first correction; no dataset record.
- `docs/notes/tier_notes/tier17b.md:26`: A2 = 197/144 + π²/12 − (π²/2) ln 2 + (3/4) ζ(3), Petermann (Nucl. Phys. 5, 677, 1958) and
  Sommerfield (Phys. Rev. 107, 328, 1957); the value −0.328 478 965 579 193 is quoted from the closed form, with no record.
- `docs/notes/tier_notes/tier17b.md:29`: A3 = 1.181 241 456, the decimal of Laporta and Remiddi (1996), taken as printed.
- `docs/notes/tier_notes/tier17b.md:51`: A4 = −1.912 245 764, Laporta (2017) as Aoyama, Kinoshita and Nio list it (PRD 97,
  036001, 2018, eq. 9).
- `docs/notes/tier_notes/tier17b.md:56`: A5 = 6.675 (192), "its abstract prints 6.678": two printed values of one quantity, the
  notes choose one.
- `docs/notes/tier_notes/tier17b.md:59`: the hadronic term +1.692 7 (120)e-12 and the weak term +0.030 53 (23)e-12 (eq. 17 of the
  same paper).
- `docs/notes/tier_notes/tier17b.md:70`: Klein and Nishina (Z. Phys. 52, 853, 1929), the cross section.
- The electron's anomaly a_e (Fan et al. 2023, PRL 130, 071801) is a record in `simulation/datasets/electron_anomaly.py`,
  and Tier 16b's `physics/quantum/fine_structure/constants.py:33` holds CODATA 2018's 1.15965218128e-3 for the same
  quantity: two editions across tiers, both written in code.
- The coefficients A2 to A5 and the hadronic and weak terms are not dataset records: they appear only in
  `docs/notes/tier_notes/tier17b.md` and the engine's constants, with their sources in the notes' bibliography (lines 87 to 96).

### (c) Dimension mismatches

Checked, none failing: the anomaly term as a dimensionless series in α/π (`docs/notes/tier_notes/tier17b.md:24`, `:45`); the
Klein–Nishina cross section σ/r_e² = 2π[...] (`:72`), a ratio of areas over r_e², dimensionless; the Thomson limit
σ_T = 8πr_e²/3 (`:77`), an area; the one-loop α/2π (`:46`), dimensionless; the gap in σ (`:43`), dimensionless.

Engine: `physics/fields/qed/constants.py:13` is `HBAR_C_MEV_FM = 197.3269804`, in MeV fm, consistent with its name; the
electron rest energy `:14` in MeV. The unit of α's uncertainty (`:9`, a count on the last digit) is dimensionless. No
mismatch found by a check of each line's units.

## Gate review (2026-10-17, item 110)

Fixed on `prep/tier17b`: kind 1, the lesson gave order alpha^3 as disagreeing by 230 sigma with no model error; each truncation now carries its first omitted term (item 72), -1.77e-6, +1.48e-8 and -5.57e-11, each the size of its gap, and the table's gaps are labelled as before the model error. Kind 2, the lesson's figures are labelled binary64 estimates. Checked: alpha is CODATA 2022's; the theory's sigma from alpha's is combined with the measured; no dimension error. Open sprints: the coefficients A2 to A5 and the hadronic and weak terms as records; A5's two printed values (6.675 and 6.678); a_e's two editions across 16b and 17b; the floats as Quantities; the Klein-Nishina B(k) series' bound on its line.
