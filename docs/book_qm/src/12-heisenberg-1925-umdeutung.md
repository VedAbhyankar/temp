# Heisenberg's 1925 Umdeutung of the anharmonic oscillator

Episode 25 walks step by step through Werner Heisenberg's revolutionary July 1925 paper (*Über quantentheoretische Umdeutung kinematischer und mechanischer Beziehungen*)—written on the island of Helgoland—which discarded unobservable electron orbits entirely and invented the non-commutative multiplication rule of quantum mechanics using a single anharmonic oscillator.

## Discarding orbits for observable transition arrays {#sec:qm12-umdeut}

Classically, a periodic coordinate x(t) expands in a Fourier series x(t) = Σ_α a_α(n) exp(i α ω(n) t). Heisenberg demanded that every kinematic quantity involve only observable transition frequencies ω(n, n − α) = (E_n − E_{n−α}) / ħ and transition amplitudes x(n, n − α) exp(i ω(n, n − α) t).

Rydberg–Ritz combination law states that transition frequencies add telescopically:

ω(n, n − α) + ω(n − α, n − β) = ω(n, n − β).

## Heisenberg's multiplication rule {#sec:qm12-mult}

To solve the nonlinear anharmonic equation of motion
ẍ + ω₀² x + λ x³ = 0,  (12.1)
Heisenberg had to define the square x² (and cube x³) of a transition table!

::: proof Step-by-step derivation of Heisenberg's product and quantization rule
Match the oscillation frequency of a product term: multiplying x(n, k) exp(i ω(n, k) t) by x(k, m) exp(i ω(k, m) t) yields the Ritz frequency exp(i (ω(n, k) + ω(k, m)) t) = exp(i ω(n, m) t). Summing over all intermediate states k produces matrix multiplication:
(x y)(n, m) = Σ_k x(n, k) y(k, m).  (12.2)
Next, Heisenberg reformulated the Bohr–Sommerfeld action integral ∮ p dx = n h by writing the classical identity 1 = dJ / dJ = 2π m Σ_α α (∂/∂J)(|a_α|² α ω) and replacing the derivative ∂/∂J by the finite difference Δ/ħ across neighboring quantum states (Thomas–Kuhn sum rule):
ħ = 2 m Σ_k [ |x(n, k)|² ω(k, n) − |x(n, k)|² ω(n, k) ].  (12.3)
For the pure harmonic oscillator (x(n, n−1) ≠ 0 only), (12.3) yields |x(n, n−1)|² = n ħ / (2 m ω₀) and E_n = (n + ½) ħω₀—deriving zero-point energy automatically from first principles!
:::

::: figure qm12-phase
{{svg:qm12.anharmonic_phase}}
Classical phase-space trajectory comparing the harmonic oscillator (ellipse) against the quartic anharmonic oscillator of Heisenberg's 1925 Umdeutung.
:::

::: sim
Execute `worlds/qm_series/QM_25_HEISENBERG_ANHARMONIC.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_25_HEISENBERG_ANHARMONIC.scene --out artifacts/qm12 --no-video`
:::


Replacing unobservable orbits with transition amplitudes yielded the zero-point floor and a non-commuting product rule. Chapter 13 shows how Born, Jordan, and Heisenberg forged that rule into matrix mechanics.

## Problems

1. *(★, derivation)* Substitute the harmonic ansatz x(n, n−1) = √(n ħ / (2 m ω₀)) into the matrix equation ẍ + ω₀² x = 0 and verify that every entry vanishes identically.
2. *(★★, estimate)* Using first-order perturbation of (12.1) with λ x³ force (potential ¼ λ x⁴), estimate the leading energy shift ΔE_n ∝ (λ / ω₀²) (n² + n + ½).
3. *(★★★, computational)* Double the quartic coefficient in `QM_25_HEISENBERG_ANHARMONIC.scene` and measure the shift in oscillation frequency.
