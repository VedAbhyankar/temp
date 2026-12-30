# Wave–particle duality of light

Episodes 13 and 14 synthesize Einstein's 1909 fluctuation formula—the first equation in history uniting waves and particles in one variance expression—and outline the canonical quantum mechanics literature bridging historical intuition and modern mathematical formalism.

## Einstein's 1909 radiation fluctuation formula {#sec:qm07-fluct}

Consider a small subvolume V inside a blackbody cavity at temperature T exchanging energy freely with a thermal reservoir. From statistical mechanics, the variance of the energy E_ν in a narrow frequency band [ν, ν + dν] follows directly from the derivative of the mean energy ⟨E_ν⟩ with respect to temperature:
⟨(ΔE_ν)²⟩ = k_B T² ∂⟨E_ν⟩ / ∂T.  (7.1)
::: proof Exact derivation of Einstein's wave + particle variance formula
Write the mean energy in frequency band dν using Planck's law (1.5):
⟨E_ν⟩ = V g(ν) dν · hν / (exp(hν / (k_B T)) − 1),   g(ν) = 8π ν² / c³.
Differentiate with respect to T:
∂⟨E_ν⟩ / ∂T = V g(ν) dν · (hν)² / (k_B T²) · exp(hν / (k_B T)) / (exp(hν / (k_B T)) − 1)².
Rewrite exp(x) / (exp(x) − 1)² = 1 / (exp(x) − 1) + 1 / (exp(x) − 1)² and substitute into (7.1):
⟨(ΔE_ν)²⟩ = hν ⟨E_ν⟩ + (c³ / (8π ν² V dν)) ⟨E_ν⟩².  (7.2)
The first term, hν ⟨E_ν⟩ = (hν)² ⟨n⟩, is exact Poisson shot noise for independent particles of energy hν (Wien limit). The second term, proportional to ⟨E_ν⟩², is exact classical electromagnetic wave interference noise inside V (Rayleigh–Jeans limit). Thermal radiation is neither pure wave nor pure particle—it carries both variance terms simultaneously!
:::

## Interference and complementarity {#sec:qm07-interf}

In two-slit interference with equal slit amplitudes ψ₁ and ψ₂, the total intensity contains a cross-term 2 Re(ψ₁* ψ₂) that produces alternating bright and dark fringes:

I(θ) = |ψ₁ + ψ₂|² = |ψ₁|² + |ψ₂|² + 2 |ψ₁| |ψ₂| cos(δ),   δ = k d sin θ.

When which-path information destroys the relative phase coherence between the two arms, the interference cross-term averages to zero and the pattern collapses to the classical sum |ψ₁|² + |ψ₂|².

::: figure qm07-two-slit
{{svg:qm07.two_slit_interference}}
Double-slit coherent interference intensity contrasted against the classical incoherent sum of both slits.
:::

::: sim
Run `worlds/qm_series/QM_13_DUALITY_MAXWELL_WAVE.scene` and `worlds/qm_series/QM_14_DOUBLE_WELL_BENCHMARK.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_13_DUALITY_MAXWELL_WAVE.scene --out artifacts/qm07 --no-video`
:::


Fluctuations and double-slit contrast showed that light refuses to be strictly particle or strictly wave. Chapter 8 asks what follows if massive particles carry the same dual character.

## Problems

1. *(★, derivation)* Show that ⟨(Δn)²⟩ = ⟨n⟩ (1 + ⟨n⟩) for Bose–Einstein cavity modes by dividing (7.2) by (hν)².
2. *(★★, estimate)* Find the crossover frequency ratio hν / (k_B T) where particle shot noise equals classical wave interference noise in (7.2).
3. *(★★★, computational)* Run `QM_13_DUALITY_MAXWELL_WAVE.scene` with `absorbing` and `pec` boundaries and compare cavity energy confinement.
