### The question

A field that takes every real value, in a double well, has no spins to flip. Does the same Binder crossing that found Onsager's coupling for two-valued spins find a critical coupling for it, on lattices of 8, 16 and 32 sites a side, and how far does the crossing move as the lattice grows?

### The calculator's answer

The model is the lattice action S = Σₓ [−κ Σ_μ φₓφₓ₊μ + φₓ² + λ(φₓ² − 1)²], with the bond counted once, at λ = 1. It has no closed form for its critical κ, so the calculator gives the Ising limit as a reference only: as λ grows the field is pinned to ±1 and the action becomes Ising's with coupling K = κ, whose critical value is K_c = ½ ln(1 + √2) = 0.440687 (Onsager, 1944). At λ = 1 the field is not pinned, so this reference is not a prediction for the λ of the runs.

### In the scene

The Scene has no view of a real field yet, so this world is the figures alone. Each lattice is a chain of single-site Metropolis moves, one sweep for each site: a site proposes φ + (2u − 1) and keeps it with probability min(1, e^(−ΔS)). Each chain runs 5 000 settling sweeps and then 200 000 sampled sweeps, and its seed is 1000 L + round(1000 κ). The chains are at κ = 0.62 to 0.76 in steps of 0.02, and the magnetisation m = Σφ/V gives Binder's U₄ = 1 − ⟨m⁴⟩/(3⟨m²⟩²) at each κ.

### What it shows

The curves of U₄ for 8 and 16 sites cross at κ = 0.6772 ± 0.0026 (the jackknife over 20 blocks), and the autocorrelation time of the runs, up to 287 sweeps there, inflates that error to ± 0.0027. The curves for 16 and 32 sites cross at κ = 0.6850 ± 0.0081, which the autocorrelation time of up to 1 792 sweeps inflates to ± 0.0094.

The two crossings differ by +0.0078. That drift is the finite-size shift, and it is larger than the (8, 16) error, so the (8, 16) error is too small to stand alone. Taking the drift as the model error, the 1/L extrapolation for Ising's exponent ν = 1 gives κ_c = 0.6928 at infinite size. The statement is therefore κ_c = 0.685 ± 0.009 (statistical) ± 0.008 (finite size) on the 16 and 32 pair, with 0.693 as the infinite-size reading. Both are labelled estimates, and neither is compared with the continuum value of the paper, whose normalisation is still to read.

The crossing sits at a coupling 0.24 above the Ising reference of 0.4407, as it must: the field's fluctuations away from ±1 make the hopping more expensive. The reference does not bound the answer.

### Try

Load [the correlation length at this coupling](preset:PHI4_CORRELATION_LENGTH). The second-moment length is about 14 lattice spacings at the crossing, larger than a quarter of the box, so the box sets the reading and it is not a continuum value.

### Build it yourself

```python
scene.stop_at_time(decimal("1e-9", SECOND))
```

The runs come from tools/phi4_crossing.py, saved as simulation/presets/runs/PHI4_CRITICAL_COUPLING.json with the SHA-256 of the code that made them. The check chain in that file reruns bit for bit (tests/test_tier17c_phi4_runs.py, marked slow).

### Sources

K. Binder, Z. Phys. B 43, 119 (1981), the cumulant U₄ and its crossing. L. Onsager, Phys. Rev. 65, 117 (1944), the exact square-lattice Ising coupling K_c = ½ ln(1 + √2), the λ → ∞ reference. D. Schaich and W. Loinaz, Phys. Rev. D 79, 056008 (2009), arXiv:0902.0045, read in its abstract only: λ_crit = 10.8 (+0.10, −0.05) in its normalisation, the lattice table still to read. The runs are this project's, from physics/fields/monte_carlo/phi4.py.
