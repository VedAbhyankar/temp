# Review of build/phase-a-s27 (17c, the abelian Higgs model in the London limit), 2026-10-20

Verdict: fail on the identity of the length the slice measures. The rest passes. The branch stays off `main` until the
items below are done. The same rung with these notes will do.

## What passes

- The action and its map (β = 1/(e²a²), κ = K, the hop as 2 − 2 Re(φ* U φ)), re-derived.
- Gauge invariance of the full action under a random local α: held to 1e-12 per site in the test, to the last bit of
  the sum on the 8 by 8 configuration of the notes.
- Elitzur's zero on the ensemble: the single-flip chain at κ = 1.5 gives ⟨Re φ⟩ = −0.0044 ± 0.0065.
- The ids A17c.8 to A17c.12 follow main's A17c.6 and A17c.7 (s19, merged 2026-10-20).
- Mermin and Wagner, Elitzur and Fradkin–Shenker are listed in TO_READ and cited as provisional.

## The defect: the measured ξ is not a screening length

`higgs.screening_length` (physics/fields/lattice/higgs.py, line 231) fits C(r) = ⟨Re(φ_x* U_0(x)…U_0(x+(r−1)e_0) φ_{x+r})⟩.
In the unitary gauge (φ = 1) this is ⟨cos(θ_0(x) + … + θ_0(x+r−1))⟩, an open Wilson line of r links. At β = 0 there is no
gauge dynamics and no photon. The links are then independent with weight e^{κ cos θ}, and C(r) = (I_1(κ)/I_0(κ))^r exactly,
so the length is −1/ln(I_1(κ)/I_0(κ)). It grows with κ because the hop pins each link's angle. The reviewer's run (8 by 8,
β = 0, 3000 sweeps, seed 11, orbit moves) gives C(1..4) = 0.4527, 0.2060, 0.0942, 0.0417 (errors 0.0034 to 0.0038)
against q^r = 0.4464, 0.1993, 0.0889, 0.0397 at κ = 1, and a fitted ξ of 1.269 against −1/ln q = 1.240. At κ = 3 the fit
gives 4.79 against 4.75. The β = 1 table of the notes (0.52 to 7.26 sites) is this same length, lengthened by the
plaquettes. It is the decay length of a line operator, set by the spread of the link angles. It is no correlator of two
local operators, and it carries no mass. The photon's tree-level length √(β/κ) falls with κ; the two trends disagree
because they measure different things, and the notes' "the run does not resolve the disagreement" (tier17c.md, end of
"The screening length") is resolved by this.

## Exact instructions for the next attempt

1. Rename the reading for what it is, in code, tests, A17c.11 and the notes: `line_decay_length` (or similar), "the decay
   length of the gauge-invariant Wilson line with the scalar at its ends". State the β = 0 closed form C(r) = (I_1(κ)/I_0(κ))^r
   with its derivation (unitary gauge, independent links), and add a test at β = 0 that holds the chain's C(1), C(2) to
   it within three standard errors (u1_lattice.infinite_lattice_plaquette(κ) gives I_1/I_0 at argument κ as a range).
   Drop every use of "screening length" and "screening" for this ξ (higgs.py lines 37, 231 to 255; assumptions.py lines
   107, 145 to 165; tests/test_tier17c_higgs.py lines 7, 29, 141 to 191; tools/higgs_runs.py line 49; tier17c.md from
   "### The screening length" on).
2. The photon's screening length is a separate measurement. Either measure it, with the connected correlator between time
   slices of a gauge-invariant local operator that carries the photon's quantum numbers (the plaquette angle summed over
   a slice, or Im(φ_x* U_1(x) φ_{x+e_1}) summed over a slice), fitted to a cosh on the torus, beside the tree-level
   √(β/κ) and its model error; or name it as open, one line in the notes' "Limits" and one row in the sweep's backlog
   (`docs/project/plans/rigor_sweep.md`). No text may call the line's length the photon's.
3. The passage (A17c.12, higgs.py lines 280 to 291). The continuum passage here is β → ∞ at fixed κ, with m_γ a = √(κ/β)
   going to zero; its criterion is read on a physical length, which the line's length is not. Remove the "passage
   criterion" column of the notes' table, or read it on the photon's length if item 2 measures it. The thresholds
   (3 sites, 4 lengths): state each with the order it bounds, as labelled orders: the lattice artefact (a/ξ)² is 0.11 at
   ξ = 3 sites, and the torus's leading finite-size term e^{−L/ξ} is e^{−4} = 0.018 at L = 4ξ. Or keep them as choices,
   labelled in the code and the notes as now; a tolerance with neither a derivation nor a label is not allowed.
4. Elitzur's zero (tier17c.md, line 173). With `orbit_moves` the chain adds a uniform constant angle to every scalar after
   each sweep, so ⟨Re φ⟩ = 0 holds there by construction and tests nothing about the ensemble. The test of Elitzur's zero
   is the single-flip row (−0.0044 ± 0.0065). State it, and drop "the orbit moves are the reason the zero is shown with a
   small error". The orbit average of `elitzur_orbit_mean` (3.4e-17) is the trigonometric identity
   Σ_k cos(φ + 2πk/n) = 0 for n ≥ 2: name it as that.
5. Mermin and Wagner (higgs.py line 34, A17c.11): in this model the constant phase rotation of the scalar is a gauge
   transformation, so Elitzur's statement already covers it; Mermin and Wagner's theorem is about the ungauged global
   U(1), and there is no temperature in this two-dimensional Euclidean system. Say "in two dimensions" and drop "at finite
   temperature", or cite Mermin and Wagner only for the ungauged XY limit (β → ∞, where the links are a pure gauge up to the torus's two holonomies and the
   model is the XY model at coupling κ).
6. The runs: save the β = 1 table's chains as a record with its code hash (as tools/phi4_crossing.py does), with a test that
   reruns one chain bit for bit, so the notes' figures are read from a record. The slice has no presets; a family (the
   base case at β = 1, the β = 0 exact case, a κ sweep, the XY limit) belongs to it (docs/project/plans/phase_a_rest.md, intro;
   item 69), or the notes say it is open.
