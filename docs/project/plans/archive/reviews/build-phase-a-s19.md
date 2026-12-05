# Review of build/phase-a-s19 (17c.2, φ⁴ on the lattice), 2026-10-20

Verdict: fail on the correlation length; the crossing passes. The branch stays off `main` until the items below are done.

## What passes

- The action, its map to the standard lattice Lagrangian (m0² = 2((1 − 2λ)/κ − 2), g = λ/κ², re-derived), the Ising
  limit K = κ, the Metropolis sweep, ΔS from the four neighbours.
- The record and its reproduction: `python tools/phi4_crossing.py --analyse` prints κ_c(8,16) = 0.6772 ± 0.0026 and
  κ_c(16,32) = 0.6850 ± 0.0081 (jackknife), ± 0.0094 inflated by τ = 1792, drift +0.0078, as the notes say.
- Schaich and Loinaz's 10.8 kept in their normalisation, its map "to read".

## The defect: ξ = 1/ln(C(1)/C(2)) is not a correlation length here

`phi4.correlation_length` (physics/fields/monte_carlo/phi4.py, line 129) uses the full correlator
C(r) = ⟨φ_x φ_{x+r}⟩, which on a finite lattice holds the disconnected part ⟨m²⟩. In and near the ordered phase that part
dominates, C(1)/C(2) → 1 and the "ξ" grows without bound. The record shows it:

| L | κ | C(1) | C(2) | ⟨m²⟩ | ξ by the branch |
|---|---|---|---|---|---|
| 8 | 0.76 | 0.8438 | 0.8130 | 0.8124 | 26.93 (on a lattice of 8 sites) |
| 32 | 0.70 | 0.6646 | 0.6021 | 0.5557 | 10.13 |

A correlation length of 27 on an 8-site torus, the same at 8, 16 and 32 sites, and rising without a peak through the
crossing into the ordered phase, all come from ⟨m²⟩; with ⟨m²⟩ subtracted from C(1) and C(2), the same ratio gives 0.25 to 2.3 across the runs (a rough reading by the reviewer, from the record's block means). The true ξ peaks at
κ_c and is bounded there by L.

Its reading is also inverted. The continuum limit of a lattice theory is taken by tuning κ to κ_c, where ξ/a diverges
in infinite volume. "At κ_c the criterion ξ/a ≥ 10 fails" and "a finer lattice does not raise ξ/a at fixed κ" are both
artefacts of the estimator. On a lattice of side L near κ_c, ξ is limited by L. At the crossing the binding limit is
finite size (ξ ~ L); the spacing does not bind there.

## Exact instructions for the next attempt

1. Replace the estimator with the second-moment correlation length on the torus:
   ξ₂ = (1 / (2 sin(π/L))) √(χ / F − 1), with χ = V⟨m²⟩ (m the mean of φ) and F = ⟨|φ̃(2π/L, 0)|²⟩ / V. Average F over
   the two axes. (Cite a source you have read that gives this formula, with its page. Until one is read, list it in
   docs/project/sources/TO_READ.md as "to read" and give no citation.) In the symmetric phase, the alternative is the
   connected zero-momentum time-slice correlator fitted to a cosh.
2. Record F (or the slice sums) in `run_chain` and `reduce_run`, rerun `tools/phi4_crossing.py` (the code hash changes, so
   the record and the bit-for-bit check are rewritten), and report ξ₂/L at each κ and size. At the crossing, ξ₂/L should
   be about the same for L = 16 and 32 (that is the crossing's own meaning).
3. Rewrite A17c.3. The continuum passage is reached by κ → κ_c, with ξ/a ≥ 10 the criterion for the O(a²) error, read
   where ξ is finite and below L/4 (the symmetric phase short of κ_c). At the crossing itself the limit is finite size,
   carried by the drift. Change `continuum_check`'s callers and the test
   `test_the_continuum_criterion_is_a_ratio_of_the_correlation_length_to_the_spacing` with it.
4. Rewrite the notes' "The continuum passage" section (docs/notes/tier_notes/tier17c.md), the explainer
   `PHI4_CORRELATION_LENGTH.md` (its "What it shows", including the 40-site claim), the evidence rows of
   `simulation/presets/tier17c_phi4.py::_correlation_evidence`, and line 23 of `PHI4_CRITICAL_COUPLING.md`, from the new
   readings. Drop "the breakdown of the lattice description at this coupling".
5. Keep the crossing, the inflation and the drift-as-model-error unchanged. The ids change: s20 merged first (owner note 130) and
   holds A17c.2 to A17c.5 on main, so renumber this branch's A17c.2 and A17c.3 to A17c.6 and A17c.7 in code, tests,
   notes and the fixture, after merging main (fc1d4375 or later).

The brief's premise ("ξ/a ≈ 6.8 at the crossing fails the criterion of 10") came from this estimator and is withdrawn.

## Second review, 2026-10-20 (a1f3bff2): pass, with the reviewer's fixes

- χ is V⟨m²⟩, the sample mean not subtracted. The action is even in φ, so ⟨φ⟩ = 0 exactly on a finite torus and the
  connected correlator is the full one. The sample ⟨m⟩ measures the chain's stay in one vacuum (0.74 to 0.88 on the
  32-site chains above κ = 0.69), and subtracting it dropped those readings to about 1. With V⟨m²⟩, ξ₂/L at κ = 0.68 is
  0.862 ± 0.019, 0.862 ± 0.036 and 0.811 ± 0.061 on 8, 16 and 32 sites, and the 16 and 32 ratios cross between κ 0.68
  and 0.70, beside the Binder crossing 0.6850 ± 0.0094. The notes, the explainer and the code say the same.
- The Gaussian check made reproducible: twenty seeded chains of 30 000 sweeps on 8 sites give 0.4074 with a standard
  error of the mean of 0.013 against 0.4082, their spread 0.059 matching the jackknife's 0.062.
- The record: the chains at (8, 0.70) and (32, 0.68) rerun bit for bit on all seven series, m and F included, and the
  slow tests (check chain, (8, 0.62)) pass; run_chain has no branch on the side or κ, so the record stands, and its code
  field is re-hashed for the change to correlation_length, which the chains do not call. The slow test now compares m
  and F as well.
