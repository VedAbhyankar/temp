# Tier 15d's gravitational waves: the gate's audit

Written 2026-10-17 by the merge lane for the gate of owner item 110 (`docs/project/plans/owner_notes_2026-10-11.md`; point 4:
for a tier not yet audited, the tool's rows stand as the audit). Tier 15d has no Opus audit. It covers
`physics/relativity/general/` (`inspiral.py`, `chirp.py`, `assumptions.py`), the records `simulation/datasets/hulse_taylor.py`
and `simulation/datasets/gw150914.py`, the presets `simulation/presets/tier15d.py` with their two explainers, the tests
`tests/test_tier15d_*.py` and the lesson `docs/notes/tier_notes/tier15d.md`, at the head of `prep/tier15d` (51dacc9f)
merged onto `main`.

## 1. The tool's rows

`python tools/rigor_audit.py scan` on the merged tree gives 94 rows for this code before the merge's fix: 21 R1 (bare
floats from `math.*` and `**`), 41 R3 (figures written in code), 7 R4 (an id cited on a line that does not refuse), 19 R5
(operations defined in more than one module: `hypot`, the propagation of a relative error), 6 R6 (functions taking
plain numbers for dimensioned quantities: `period_derivative`, `cumulative_periastron_shift`,
`timing_period_derivative`). The rows are in `docs/notes/RIGOR_AUDIT.md` when it is next rebuilt.

## 2. For the gate

- Figures without records (kind 1). `physics/relativity/general/hulse_taylor.py` held Weisberg and Huang's masses, P_b, e,
  ω̇, γ and the intrinsic Ṗ_b as engine constants beside the record `HULSE_TAYLOR` that holds the same rows, and the
  presets and tests read the engine's copy. Fixed at the merge: the module is gone, and the record's module gives each
  figure as the range its row implies (`MASS_PULSAR`, `PERIOD`, `ADVANCE` and the rest, read from the rows), which the
  presets and tests now read. The other R3 rows are the formulas' exact rationals (743/252, 192π/5, 73/24, 37/96) and
  the Julian year, which are definitions and no measured figures; `GW_FREQUENCY = 35.0` Hz in the preset is a choice
  of where the signal starts, named on its line.
- Unlabelled float figures (kind 2). The predictions of `inspiral.py` are `Quantity`s whose radius is three standard
  uncertainties propagated to first order from the measured inputs (A0.40's statistical range, labelled so in each
  docstring: "an estimate" in `timing_period_derivative`). The rounding of the float evaluation, near 10⁻¹⁵ of the
  value, is left out of a radius near 10⁻³ of it. No figure is shown as a proven enclosure.

## 3. Open, as sprints on `main`

1. The figures of `chirp.py` and `simulation/datasets/gw150914.py` (the R1 rows) as typed results; the R5 duplicates
   folded into one propagation function (`mathematics_advanced.md`, the statistics family of Tier 12).
2. The quadrupole formula's model error (item 72): the first omitted term, the 1PN correction to Peters and Mathews'
   rate, set beside the 0.17 % of the measured σ.
3. The R4 rows: `MAX_FIRST_CORRECTION`, `MAX_COMPACTNESS` and the elapsed-time check through `enforce` with their ids.
4. The R6 rows: the inspiral's functions take and return `Quantity`s with their dimensions checked.
5. An Opus audit of the tier, by the method of the other tiers' audits.
