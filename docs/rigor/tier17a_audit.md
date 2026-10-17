# Tier 17a's fields: the Casimir effect on a lattice: the audit's starting list for the gate

Written 2026-10-17 for the gate (`docs/plans/rigor_sweep.md`, section 7, the row for the tier; item 110, point 3). It
lists the rigour tool's rows for the code of 17a, and what the gate reviewer asks about and the tool does not check.
It is a starting list: no verdict is given here, and nothing in it is fixed.

The code audited is the tier's files at the head of its prep branch: the engine package, the tier's presets, the tests
`tests/test_tier17a_*.py`, and the lesson `docs/tier_notes/tier17a.md`. A search of `simulation/` and `viz/` for the tier's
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

9 rows for the tier's files: 4 R1, 3 R3, 1 R4, 1 R6.

| Rule | File | Line | Code | Reason |
|---|---|---:|---|---|
| R4 | `engine/tier17a_fields/assumptions.py` | 12 | `Assumption(` | id A17a.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R1 | `engine/tier17a_fields/casimir.py` | 90 | `return spacing * float(count + 1)` | returns arithmetic on a bare float |
| R1 | `engine/tier17a_fields/casimir.py` | 99 | `return bulk, surface` | returns bulk, a name bound to a bare float |
| R6 | `engine/tier17a_fields/casimir.py` | 109 | `def continuum_casimir_energy(length):` | parameter length (a physical quantity) is passed to math or has .value accessed |
| R1 | `engine/tier17a_fields/casimir.py` | 115 | `return (PI * HBAR * LIGHT) * (-1.0) / (24.0 * length)` | returns arithmetic on a bare float |
| R3 | `engine/tier17a_fields/casimir.py` | 115 | `return (PI * HBAR * LIGHT) * (-1.0) / (24.0 * length)` | 24.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R1 | `engine/tier17a_fields/casimir.py` | 120 | `return (PI * HBAR * LIGHT) * (-1.0) / (24.0 * length * length)` | returns arithmetic on a bare float |
| R3 | `engine/tier17a_fields/casimir.py` | 120 | `return (PI * HBAR * LIGHT) * (-1.0) / (24.0 * length * length)` | 24.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier17a_fields/units.py` | 14 | `_PLANCK = 6.62607015e-34  # h, exact` | 6.62607015e-34 has 9 significant digits: a figure, to be a dataset record with its source |

## For the gate

Point 3 of item 110 asks three things of a tier whose code the gate reads. Each is answered by a location, with no fix.

### (a) Figures computed in floats and not labelled an estimate

Presets and explainers: `simulation/presets/tier17a.py` has one preset, CASIMIR_LATTICE, with its explainer
`simulation/presets/explainers/CASIMIR_LATTICE.md`. The explainer's figures are the engine's closed forms and the
mode sums, printed as floats; a figure with a range states the range, and these figures have none:

- `CASIMIR_LATTICE.md:11` to `:13`: the energies −2.058921931 × 10⁻²⁰ J, −1.032027413 × 10⁻²⁰ J and −5.166578203 × 10⁻²¹ J
  from the mode sum, and the continuum values beside them; the deviation column (1.01784 × 10⁻⁶, 2.55359 × 10⁻⁷,
  6.56694 × 10⁻⁸) and the predicted column are floats with no uncertainty in the table.
- `CASIMIR_LATTICE.md:15`: "Its interval radius is 1.1 × 10⁻⁹ at N = 200, 7.1 × 10⁻⁹ at 400 and 4.5 × 10⁻⁸ at 800":
  stated as a radius, so labelled, but the three radii are float figures.
- `CASIMIR_LATTICE.md:17`: E/A = −4.33375 × 10⁻¹⁰ J/m² and F/A = −1.30013 × 10⁻³ Pa at d = 1 μm: float values of the
  closed forms (−π²ħc/720d³ and −π²ħc/240d⁴) with no range stated.
- `CASIMIR_LATTICE.md:35`: "the pressure rises by 10⁴, to 13 Pa" at a 100 nm separation: a float, the scaling stated.
- `docs/tier_notes/tier17a.md:83`: the table of the lattice energies, the same floats with a radius column.
- `docs/tier_notes/tier17a.md:41`: the Euler–Maclaurin sum, with its terms given as numbers in the proof's own text.

Engine: `engine/tier17a_fields/casimir.py` evaluates the sum and the Euler–Maclaurin terms as floats (the tool's rows
name them); `engine/tier17a_fields/units.py:14` is `_PLANCK = 6.62607015e-34`, an exact SI value written as a float.

### (b) Historical figures not in a dataset record

These are historical figures or sources written in prose or code, with no dataset record in `simulation/datasets/`
(a search of that directory for Casimir or Lamoreaux finds nothing):

- `docs/tier_notes/tier17a.md:122`: Lamoreaux (1997), Phys. Rev. Lett. 78, 5–8, the 0.6 to 6 μm range: the measurement the
  notes name as data; no record holds its figures.
- `docs/tier_notes/tier17a.md:123`: Casimir (1948), Proc. K. Ned. Akad. Wet. 51, 793: "Not opened; the formulas above are
  checked" (the notes' own words).
- `docs/tier_notes/tier17a.md:124`: Abramowitz and Stegun (1964), chapter 23, for the Euler–Maclaurin formula and the
  Bernoulli numbers: "not opened for this tier".
- `docs/tier_notes/tier17a.md:125`: the notes state that the Literature Map has no entry for the Casimir effect.
- `simulation/presets/explainers/CASIMIR_LATTICE.md:31`: "The plates' pressure is the same effect in three dimensions"
  and the sign's physical reading, with no citation on the line.

### (c) Dimension mismatches

Checked, none failing: the lattice energy scale ħc/a (`CASIMIR_LATTICE.md:7`, an energy); the Casimir term −πħc/(24L)
(`CASIMIR_LATTICE.md:8`, an energy over a length times ħc: an energy); the plate energy per area −π²ħc/(720 d³)
(`CASIMIR_LATTICE.md:17`, J/m², since ħc is J·m); the pressure −π²ħc/(240 d⁴) (`:17`, Pa); the rescaling to 100 nm,
a factor 10⁴ (`:35`, pressure ∝ d⁻⁴, dimensionless).

Engine: `engine/tier17a_fields/units.py:3` names ħ in J s, and `:14` gives h as a float in J s, consistent with the name.
No mismatch found by a check of each line's units.

## Gate review (2026-10-17, item 110)

Labelled on `prep/tier17a` (kind 2): the explainer names its closed-form columns and the plates' figures binary64 estimates, beside the mode sums' interval radii. Checked: no dimension error (section (c)); `HBAR` carries a radius enclosing h's rounding and the division; Lamoreaux's figures (the lens radius, δ = 0.01 ± 0.05) appear only in the literature's account of a paper read, and no comparison uses them, so they are no kind-1 defect. Added at the gate: Lamoreaux's figures (δ, the lens radius, the closest approach) are records in `simulation/datasets/casimir.py`, held as statements until the paper's ± convention is read, and Casimir 1948 is the record's source of the formula. Open sprints: the ± convention read; the closed forms as Quantities (R1); the notes' table labelled the same way; Casimir 1948 and Abramowitz and Stegun to be opened.
