# Tier 17c's critical point of the two-dimensional Ising model: the audit's starting list for the gate

Written 2026-10-17 for the gate (`docs/project/plans/rigor_sweep.md`, section 7, the row for the tier; item 110, point 3). It
lists the rigour tool's rows for the code of 17c, and what the gate reviewer asks about and the tool does not check.
It is a starting list: no verdict is given here, and nothing in it is fixed.

The code audited is the tier's files at the head of its prep branch: the engine package, the tier's presets, the tests
`tests/test_tier17c_*.py`, and the lesson `docs/notes/tier_notes/tier17c.md`. A search of `simulation/` and `viz/` for the tier's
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

11 rows for the tier's files: 3 R1, 1 R2, 6 R4, 1 R5.

| Rule | File | Line | Code | Reason |
|---|---|---:|---|---|
| R4 | `physics/assumptions/tier17c.py` | 12 | `Assumption(` | id A17c.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R1 | `physics/fields/monte_carlo/criticality.py` | 31 | `return 1.0 - m4 / (3.0 * m2 * m2)` | returns arithmetic on a bare float |
| R4 | `physics/fields/monte_carlo/criticality.py` | 41 | `if temperature <= 0.0:  # A17c.1: the chain samples a temperature above zero` | cites A17c.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `physics/fields/monte_carlo/criticality.py` | 43 | `if settle < 0 or sweeps < 2:  # A17c.1: the samples follow the settling sweeps` | cites A17c.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R2 | `physics/fields/monte_carlo/criticality.py` | 48 | `spins = [1 if uniforms() < 0.5 else -1 for _ in range(side * side)]` | the tolerance 0.5 names no derivation on its line |
| R4 | `physics/fields/monte_carlo/criticality.py` | 51 | `for _ in range(settle):  # A17c.1: equilibrium is taken after the settling sweeps` | cites A17c.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R5 | `physics/fields/monte_carlo/criticality.py` | 78 | `def log_slope(sizes, means):` | log_slope (log): the operation is defined in 9 modules: mathematics/numbers.py, mathematics/elementary.py, mathematics/exponential.py, physics/thermodynamics/ising_exact.py, mathematics/hyperbolic.py, physics/fields/monte_carlo/criticality.py, physics/momentum/rocket.py, mathematics/functions.py, simulation/constraints.py |
| R4 | `physics/fields/monte_carlo/criticality.py` | 81 | `if len(sizes) < 2 or len(set(sizes)) != len(sizes):  # A17c.1: two or more distinct sizes` | cites A17c.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/fields/monte_carlo/criticality.py` | 83 | `xs = [math.log(side) for side in sizes]` | math.log returns a bare float |
| R1 | `physics/fields/monte_carlo/criticality.py` | 84 | `ys = [math.log(m) for m in means]` | math.log returns a bare float |
| R4 | `physics/fields/monte_carlo/criticality.py` | 95 | `if len(pair) != 2 or pair[0] == pair[1]:  # A17c.1: a crossing reads two distinct sizes` | cites A17c.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

## For the gate

Point 3 of item 110 asks three things of a tier whose code the gate reads. Each is answered by a location, with no fix.

### (a) Figures computed in floats and not labelled an estimate

Presets and explainers: Tier 17c has no preset in `simulation/presets/` and no explainer; its figures are in the module
`physics/fields/monte_carlo/criticality.py` and in the tests `tests/test_tier17c_criticality.py`, which print them. Figures
from the Monte Carlo runs are floats from a seeded chain; the module's docstring says each statistic takes its standard
error from the jackknife (A12.62), so the run's own figures are labelled. The figures a reader would see:

- `tests/test_tier17c_criticality.py:5`: "puts kT_c/J at 2/ln(1 + sqrt 2) = 2.269185 and beta at 1/8, with nu = 1": the
  exact values, written to six digits in prose.
- `tests/test_tier17c_criticality.py:26`: `MEAN_FIELD = 2.0 * 2`, the Weiss value 4, a float literal in a test.
- `tests/test_tier17c_criticality.py:27` to `:28`: the temperature grids `2.20` to `2.34` and `2.20` to `2.32`, floats,
  with 0.02 steps; no uncertainty on the grid itself, which is the design.
- `physics/fields/monte_carlo/criticality.py:94`: the crossing and exponent estimators return floats with the jackknife error
  as a second value; the labelling is in the docstring, and no type carries it.
- `physics/fields/monte_carlo/criticality.py:13`: "Onsager's kT_c/J ... and Yang's magnetization ... are the exact values set
  beside these numbers in the tests": the comparison is stated, the figure is in the test file.
- The notes: `docs/notes/tier_notes/tier12.md:557` quotes "kT_c/J = 2/ln(1 + √2) = 2.269185" for the same Onsager value. The
  Tier 17c notes file does not exist (section (c) of the gate and the notes' coverage: see the finding in `For the gate`
  below).

### (b) Historical figures not in a dataset record

Historical figures in the module's docstring and tests, with no dataset record in `simulation/datasets/`:

- `physics/fields/monte_carlo/criticality.py:7`: Binder (K. Binder, Z. Phys. B 43, 119, 1981), the cumulant U_4.
- `physics/fields/monte_carlo/criticality.py:12`: Onsager (L. Onsager, Phys. Rev. 65, 117, 1944), kT_c/J = 2/ln(1 + √2).
- `physics/fields/monte_carlo/criticality.py:13`: Yang (C. N. Yang, Phys. Rev. 85, 808, 1952), the magnetization. Its exact
  value is set in the tests; no record holds it.
- `tests/test_tier17c_criticality.py:26`: "Weiss: kT_c/J = 2d = 4", a mean-field value named by its author and not sourced
  beyond the name.
- `docs/notes/tier_notes/tier12.md:557`: Kaufman (1949), the finite torus, cited in Tier 12's notes.

None of these is in `simulation/datasets/`. Onsager's value is a closed form, so it needs no record; Binder's and Yang's
sources have no record.

For the gate, a finding not in the tool's rows: there is no `docs/notes/tier_notes/tier17c.md`, although `CLAUDE.md` rule 7 and
the Tier 17c tests' assumptions (`physics/assumptions/tier17c.py`) cite the notes' sections. The gate reads the
lesson, so it has nothing to read for this tier.

### (c) Dimension mismatches

Checked, none failing: the Binder cumulant U_4 = 1 − ⟨m⁴⟩/(3⟨m²⟩²) (`physics/fields/monte_carlo/criticality.py:27`), a
dimensionless ratio of moments of a dimensionless magnetization per site; the exponent slope d ln⟨|m|⟩/d ln L, whose
negative is β/ν (`criticality.py:9`), dimensionless; the temperatures in kT_c/J (`tests/test_tier17c_criticality.py:26`
and `:27`), dimensionless in units of J.

No Quantity appears in the module: its temperatures and couplings are bare floats in units of J, stated in the
docstring. That is the tool's R1 rows; the units are consistent with each other. No mismatch found by a check of each
line's units.

## The merge into `main` (2026-10-17, owner item 110)

`prep/tier17c` (06e04146) merged engine-only by the merge lane, as Tier 11b went to `main`: `physics/fields/lattice/`
and `tests/test_tier17c_criticality.py`, which pass. The registry finds A17c.1 by discovery (`TIER = "17c"`,
`LAYER = "engine"`), and the discovery fixture holds it. Onsager's kT_c/J and Yang's exponent are closed forms, no
measured figures, so section (b) asks no record of them; the Monte Carlo's figures carry their jackknife errors,
statistical estimates, as the module's docstring says.

### Sprint: the notes and the presets built around the run (open)

1. `docs/notes/tier_notes/tier17c.md`: the trigger (Tier 12's single lattice gives no sharp transition, and the mean field's
   kT_c/J = 4 is far from Onsager's), Binder's cumulant and its crossing, finite-size scaling of ⟨|m|⟩, the jackknife
   over blocks, Onsager (1944), Yang (1952) and Binder (1981) with their pages, and the run's figures read from the run.
2. Presets, each a world first (item 69): the lattices of 8, 16 and 32 sites a side at the grid of temperatures, with
   the Binder curves drawn and their crossing read from the run; the run's crossing set beside Onsager's critical
   coupling kT_c/J = 2/ln(1 + √2) in its jackknife σ (a prediction exact in form beside a statistical estimate, the
   verdict statistical, A0.40); the exponent's slope beside Yang's 1/8 the same way; the mean field's 4 as the
   breakdown preset.
3. Explainers for each, their figures read from the runs (`tools/run_preset.py`), with tests that pin them.

