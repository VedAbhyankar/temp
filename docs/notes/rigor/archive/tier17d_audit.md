# Tier 17d's standard model: the Z width, the W mass, and the neutrino count: the audit's starting list for the gate

Written 2026-10-17 for the gate (`docs/project/plans/rigor_sweep.md`, section 7, the row for the tier; item 110, point 3). It
lists the rigour tool's rows for the code of 17d, and what the gate reviewer asks about and the tool does not check.
It is a starting list: no verdict is given here, and nothing in it is fixed.

The code audited is the tier's files at the head of its prep branch: the engine package, the tier's presets, the tests
`tests/test_tier17d_*.py`, and the lesson `docs/notes/tier_notes/tier17d.md`. A search of `simulation/` and `viz/` for the tier's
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

19 rows for the tier's files: 11 R1, 1 R3, 7 R4.

| Rule | File | Line | Code | Reason |
|---|---|---:|---|---|
| R1 | `physics/fields/standard_model/widths.py` | 23 | `return g_v, fermion.t3` | returns g_v, a name bound to a bare float |
| R1 | `physics/fields/standard_model/widths.py` | 28 | `return fermi_constant * z_energy**3 / (12.0 * math.sqrt(2.0) * math.pi)` | math.sqrt returns a bare float |
| R1 | `physics/fields/standard_model/widths.py` | 28 | `return fermi_constant * z_energy**3 / (12.0 * math.sqrt(2.0) * math.pi)` | returns arithmetic on a bare float |
| R3 | `physics/fields/standard_model/widths.py` | 28 | `return fermi_constant * z_energy**3 / (12.0 * math.sqrt(2.0) * math.pi)` | 12.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R4 | `physics/fields/standard_model/widths.py` | 34 | `x = (fermion.mass / z_energy) ** 2  # m² / m_Z², the final fermion's mass ratio (A17d.1)` | cites A17d.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `physics/fields/standard_model/widths.py` | 37 | `)  # the phase space and helicity factor of a massive pair (A17d.1)` | cites A17d.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/fields/standard_model/widths.py` | 43 | `/ (6.0 * math.sqrt(2.0) * math.pi)` | math.sqrt returns a bare float |
| R4 | `physics/fields/standard_model/widths.py` | 45 | `if fermion.quark and alpha_s is not None:  # A17d.1: the QCD factor, first order in α_s` | cites A17d.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/fields/standard_model/widths.py` | 47 | `return width` | returns width, a name bound to a bare float |
| R4 | `physics/fields/standard_model/widths.py` | 55 | `lepton = FERMIONS[0]  # the electron; its mass ratio (m_e/m_Z)² ≈ 3e-11 is left out (A17d.1)` | cites A17d.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `physics/fields/standard_model/widths.py` | 65 | `if fermion.mass < z_energy / 2.0:  # A17d.1: the cut at m_Z/2 on the rest energy` | cites A17d.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/fields/standard_model/widths.py` | 90 | `return total + neutrino_width(z_energy, fermi_constant) * float(kinds)` | returns arithmetic on a bare float |
| R1 | `physics/fields/standard_model/wmass.py` | 22 | `a_big = alpha * (math.pi / math.sqrt(2.0)) / fermi_constant  # A, in J²` | math.sqrt returns a bare float |
| R1 | `physics/fields/standard_model/wmass.py` | 32 | `a_big = alpha_zero * (math.pi / math.sqrt(2.0)) / fermi_constant  # A, in J², at α(0)` | math.sqrt returns a bare float |
| R1 | `physics/fields/standard_model/wmass.py` | 35 | `return (tree_side - a_big) / tree_side  # A17d.1: 1 − A/tree_side, the loops' Δr` | returns arithmetic on a bare float |
| R4 | `physics/fields/standard_model/wmass.py` | 35 | `return (tree_side - a_big) / tree_side  # A17d.1: 1 − A/tree_side, the loops' Δr` | cites A17d.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier17d_standard_model.py` | 40 | `SIN2_EFF = ELECTROWEAK["sin2 theta eff"].value.value  # 0.23153, the effective angle (A17d.1)` | cites A17d.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `simulation/presets/tier17d_standard_model.py` | 95 | `return ELECTROWEAK["R_inv"].value.value / neutrino_lepton_ratio(sin2)` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `simulation/presets/tier17d_standard_model.py` | 108 | `Quantity(math.hypot(sigma_r, sigma_angle), DIMENSIONLESS),` | math.hypot returns a bare float |

## For the gate

Point 3 of item 110 asks three things of a tier whose code the gate reads. Each is answered by a location, with no fix.

### (a) Figures computed in floats and not labelled an estimate

Presets and explainers: `simulation/presets/tier17d_standard_model.py` has three presets, COUNTING_NEUTRINOS, Z_WIDTH_BUDGET
and W_MASS_AT_TREE_LEVEL, with explainers of the same names in `simulation/presets/explainers/`. Their figures are the
engine's tree-level closed forms and the table of the explainers; few state a range, and none labels an estimate on
its line:

- `Z_WIDTH_BUDGET.md:9`: the channel widths Γ_ff = N_c G_F m_Z³ [...]/(6√2π) as a formula; the table `:13` to `:15` gives
  the widths 83.394, 83.393 and 83.205 MeV as floats.
- `Z_WIDTH_BUDGET.md:46`: "the charged lepton's relative gap, 0.709%" and the total's "0.59%": floats computed from the
  tree and the measured widths; the measured width's ± is given in the notes, and is absent from this line.
- `docs/notes/tier_notes/tier17d.md:12`: Γ_νν = 165.88 MeV, floats.
- `docs/notes/tier_notes/tier17d.md:14`: Γ_inv / Γ_νν = 3.008 ± 0.009, stated with its σ, labelled by the sigma's source
  ("the invisible width's own 1.5 MeV"): the uncertainty is labelled, the quotient is a float.
- `docs/notes/tier_notes/tier17d.md:25` and `:26`: N_ν = 5.943 / 1.98915 = 2.9877 ± 0.0080 "(0.00805 before rounding)": the
  rounding shown in the text, the division a float, the σ a propagated figure.
- `docs/notes/tier_notes/tier17d.md:28` and `:31`: LEP's 2.9840 ± 0.0082 and the reanalysis 2.9963 ± 0.0074: the reanalysis is
  cited and is not recomputed here.
- `docs/notes/tier_notes/tier17d.md:99` to `:108`: the tree total short by 14.7 MeV, "0.59%", "a gap of 6.4σ", and "between 5σ
  and 7σ" as floats.
- `docs/notes/tier_notes/tier17d.md:118` to `:123`: m_W = 79.829 GeV and 80.939 GeV, the residual −0.534 GeV "a labelled residual of
  69σ", and Δr = 0.0364, floats from the closed forms; the residual is labelled as a residual.
- Engine: `physics/fields/standard_model/widths.py` and `wmass.py` compute these as floats; the tool's rows name them.

### (b) Historical figures not in a dataset record

Historical and measured figures. Some are in `simulation/datasets/electroweak.py` (checked), the rest only in the notes:

- `simulation/datasets/electroweak.py`: a dataset file holds the electroweak measurements (the file's name and its use in
  the tier's code are the record). Figures from the notes that are not in it are listed below.
- `docs/notes/tier_notes/tier17d.md:5`: m_Z c² = 91.1876 GeV, the Z mass (the notes' source line names none on the line).
- `docs/notes/tier_notes/tier17d.md:20`: LEP's R_inv = 5.943 ± 0.016 (eq. 7.7) and `:28`: N_ν = 2.9840 ± 0.0082 (eq. 7.8): the
  LEP paper's equations cited by number; the paper is not in a record in this tier.
- `docs/notes/tier_notes/tier17d.md:23`: the Standard Model's 1.99125 ± 0.00083 "of the LEP paper".
- `docs/notes/tier_notes/tier17d.md:30` and `:31`: the reanalysis of the LEP luminosity (PDG 2026, section 10.4.7, ref. [215])
  raising Γ_Z to 2495.5 ± 2.3 MeV: a source read as cited, no record here.
- `docs/notes/tier_notes/tier17d.md:46` to `:53`: PDG 2026 Table 10.2 (on-shell 0.22342, MS-bar 0.23122, effective 0.23154) and
  SLD's sin²θ_eff = 0.23153 ± 0.00016 (arXiv:hep-ex/0509008, eq. 7.11). Not in a record.
- `docs/notes/tier_notes/tier17d.md:80`: the b quark mass 4.183 ± 0.004 GeV (PDG 2026, eq. 10.38); `:90`: α_s(m_Z) = 0.1177 ± 0.0009
  (PDG 2026, eq. 10.41); `:96`: LEP's Table 7.1 for Γ_ℓℓ = 83.985 ± 0.086 MeV. Not in a record.
- `docs/notes/tier_notes/tier17d.md:103`: "the full Standard Model gives Γ_Z = 2494.56 ± 0.73 MeV (PDG 2026, Table 10.4)".
- `docs/notes/tier_notes/tier17d.md:118`: α(m_Z) = 1/127.930 (PDG 2024, MS-bar); `:119`: α(0) = 1/137.035999 (CODATA 2018): two
  editions of α in one tier, the notes use both.
- `docs/notes/tier_notes/tier17d.md:122`: the measured world average without the CDF value, 80.3625 ± 0.0077 GeV (PDG 2026, eq. 10.33).
- `docs/notes/tier_notes/tier17d.md:124`: A₀ = 37.28038 GeV (PDG 2026, eq. 10.42b).
- `docs/notes/tier_notes/tier17d.md:59`: the neutrino count's "LEP's SM Γ_inv, 501.7 MeV" in the table at `:96`.

Each is cited with its document and equation; none is a dataset record with its source and least count, except as the
electroweak file holds them.

### (c) Dimension mismatches

Checked, none failing: the channel width G_F m_Z³/(12√2π) (`docs/notes/tier_notes/tier17d.md:12`, an energy: G_F in GeV⁻², m_Z³
in GeV³); the quotient Γ_inv/Γ_νν (`:14`, dimensionless); the residual −0.534 GeV in an energy-valued mass (`:123`, GeV);
A₀ = (πα/√2 G_F)^½ in GeV (`:124`, √(GeV²) = GeV, consistent with the stated 37.28038 GeV); the width's relative gap
(`Z_WIDTH_BUDGET.md:46`, dimensionless).

Engine: `physics/fields/standard_model/constants.py` and `widths.py`: the tool's R6 row names a float where a dimensioned
quantity is required (see the table above); the closed forms are dimensionally consistent by the check of each line.
No mismatch found by a check of each line's units.

## Gate review (2026-10-17, item 110)

Fixed on `prep/tier17d`: kind 1, the tree-level evidence rows gave verdicts with no model error (item 72): the tree Γ_Z now carries the full Standard Model's correction, |2494.56 − 2480.5| MeV, as its model error, a sourced estimate, and agrees; the charged lepton's tree width and the three W rows give no verdict, since no theory value of their loops is recorded, and the explainers state their σ distances as residuals before the model error. Records: G_F, m_Z, the on-shell and MS-bar angles of Table 10.2, m_b, A₀, the reanalysed Γ_Z and N_ν, and the SM width ratio 1.99125 are in `datasets/electroweak.py` with their sources and uncertainties, and a test checks the engine's inputs against them; α(0) is CODATA 2022's record. Open sprints: the engine's inputs as Quantities with their uncertainties carried; the one-loop corrections computed.

## The merge into `main` (2026-10-17, owner item 110)

`prep/tier17d` (c126ab0d, lane B's gate review) merged by the merge lane on the registry split: the registry is found
by discovery, A17d.1 joins the discovery fixture, and the record `electroweak` is found by module. The three presets
run. Open beside the audit's findings: COUNTING_NEUTRINOS sets the tree-level invisible width, 3 × Γ_νν = 497.6 MeV,
beside LEP's 499.0 ± 1.5 MeV with a verdict ("agrees", 0.90σ) and no model error, while the tree-level Γ_Z row carries
the full model's correction; the same treatment (a sourced full-model Γ_inv, or no verdict) is the next sprint.

