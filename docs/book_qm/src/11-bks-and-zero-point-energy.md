# BKS theory and the origin of zero-point energy

Episodes 23 and 24 examine two bold conceptual gambles on the eve of matrix mechanics: the Bohr–Kramers–Slater (BKS) proposal that surrendered exact microscopic energy conservation to eliminate the photon (promptly refuted by Bothe–Geiger and Compton–Simon), and the persistent ½ hν zero-point energy term that survived from Planck's second theory into exact quantum mechanics.

## The BKS gamble and its experimental refutation {#sec:qm11-bks}

In 1924 Bohr, Kramers, and Slater proposed that atoms interact exclusively via continuous "virtual radiation fields," so energy and momentum were conserved only *statistically* across large ensembles—not in individual Compton scattering events. Under BKS, the recoiling electron and the scattered X-ray photon would be emitted independently without strict simultaneity.

In 1925 Walther Bothe and Hans Geiger placed two Geiger counters on opposite sides of a hydrogen-filled X-ray scattering cell and recorded exact coincident clicks between the scattered photon and the recoil electron, ruling out statistical independence by many standard deviations. Compton and Simon simultaneously photographed correlated cloud-chamber tracks. Strict event-by-event conservation of energy and momentum triumphed.

## Zero-point energy from Planck's second theory to QM {#sec:qm11-zpe}

Planck's 1911 "second theory" allowed oscillators to absorb energy continuously while emitting only in discrete multiples of hν. Averaging over phase space inside each cell [n hν, (n + 1) hν] raised every oscillator's mean energy by exactly ½ hν:
⟨E⟩ = hν / (exp(hν / (k_B T)) − 1) + ½ hν = ½ hν coth(hν / (2 k_B T)).  (11.1)
::: proof Exact derivation of the zero-point floor from Heisenberg uncertainty
For any 1D harmonic oscillator with Hamiltonian H = p² / (2m) + ½ m ω² x² and symmetric state (⟨x⟩ = ⟨p⟩ = 0), the expectation energy equals
⟨H⟩ = (Δp)² / (2m) + ½ m ω² (Δx)².
Apply the canonical uncertainty inequality Δx · Δp ≥ ħ / 2, so (Δp)² ≥ ħ² / (4 (Δx)²):
⟨H⟩ ≥ ħ² / (8 m (Δx)²) + ½ m ω² (Δx)².
Differentiating with respect to u = (Δx)² and setting d⟨H⟩ / du = 0 gives u_min = ħ / (2 m ω). Substituting u_min yields the exact lower bound:
⟨H⟩_min = ħω / 4 + ħω / 4 = ½ ħω = ½ hν.  (11.2)
Zero-point energy is therefore not a bookkeeping artifact of cavity fields—it is an irreducible dynamical consequence of non-commuting position and momentum.
:::

::: figure qm11-zpe
{{svg:qm11.zero_point_energy}}
Mean harmonic oscillator energy ⟨E⟩ / hν comparing Planck's second theory (zero-point floor 1/2), Planck's first theory, and classical equipartition.
:::

::: sim
Run `worlds/qm_series/QM_23_BKS_ENERGY_DRIFT.scene` and `worlds/qm_series/QM_24_ZERO_POINT_ENERGY.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_24_ZERO_POINT_ENERGY.scene --out artifacts/qm11 --no-video`
:::


The refutation of BKS restored strict energy conservation in every single collision while sharpening the puzzle of zero-point energy. Chapter 12 follows Heisenberg to Helgoland and his 1925 reinterpretation of kinematics.

## Problems

1. *(★, derivation)* Verify that (11.1) approaches k_B T + (hν)² / (12 k_B T) as k_B T ≫ hν.
2. *(★★, estimate)* Calculate the zero-point vibrational energy of a diatomic H₂ molecule (ν ≈ 1.32 × 10¹⁴ Hz) in eV and compare to k_B T at 300 K.
3. *(★★★, computational)* Inspect `QM_24_ZERO_POINT_ENERGY.scene` and verify the numerical ratio E₁ / E₀ = 3.000 within discretization error.
