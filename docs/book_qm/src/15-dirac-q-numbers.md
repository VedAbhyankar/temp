# Dirac's q-numbers and Poisson brackets

Episode 28 captures Paul Dirac's remarkable October 1925 epiphany during a Sunday walk in Cambridge: recognizing that the non-commutative Heisenberg difference p q − q p was the exact quantum analog of the classical Poisson bracket {u, v}.

## Classical Poisson brackets {#sec:qm15-pb}

For any two classical phase-space observables u(q, p) and v(q, p), the canonical Poisson bracket is defined by
{u, v} = Σ_k (∂u / ∂q_k · ∂v / ∂p_k − ∂u / ∂p_k · ∂v / ∂q_k).  (15.1)
It satisfies antisymmetry, bilinearity, the Leibniz product rule, and the Jacobi identity, plus the fundamental relations {q_j, p_k} = δ_{jk} and {q_j, q_k} = {p_j, p_k} = 0.

::: proof Dirac's derivation of {u, v} → [u, v] / (iħ)
Evaluate the commutator [u₁ u₂, v₁ v₂] in two distinct ways using only the associative Leibniz rule [A, B C] = [A, B] C + B [A, C]:
1. Expand u₁ u₂ first:
   [u₁ u₂, v₁ v₂] = [u₁, v₁] v₂ u₂ + … + u₁ [u₂, v₁] v₂ + u₁ v₁ [u₂, v₂].
2. Expand v₁ v₂ first:
   [u₁ u₂, v₁ v₂] = v₁ [u₁, v₂] u₂ + u₁ v₁ [u₂, v₂] + …
Subtracting both expansions forces every operator pair to satisfy
[u₁, v₁] [u₂, v₂] = [u₂, v₂] [u₁, v₁]
whenever the ratio [A, B] / {A, B} is a single universal central constant κ independent of A and B! Comparing against Born–Jordan–Heisenberg's [q, p] = iħ fixes κ = iħ uniquely:
[u, v] = iħ {u, v}.  (15.2)
:::

## From q-numbers to the relativistic spinor {#sec:qm15-spinor}

Dirac called non-commuting observables q-numbers and ordinary scalars c-numbers. Three years later, seeking a first-order Lorentz-covariant wave equation linear in both ∂_t and ∇, Dirac discovered the four-component relativistic spinor equation
iħ ∂_t ψ = (−iħ c 𝛂 · ∇ + β m c²) ψ,  (15.3)
where α_i and β are anticommuting matrices satisfying {α_i, α_j} = 2 δ_{ij} I, {α_i, β} = 0, and β² = I. Intrinsic spin s = ½ and gyromagnetic ratio g = 2 emerged effortlessly without a single ad-hoc postulate.

::: figure qm15-dirac
{{svg:qm15.dirac_spinor_density}}
Pure-Python 1+1D Dirac spinor wavepacket evolution showing unitary probability propagation.
:::

::: sim
Execute `worlds/qm_series/QM_28_DIRAC_Q_NUMBERS.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_28_DIRAC_Q_NUMBERS.scene --out artifacts/qm15 --no-video`
:::


Dirac’s q-number algebra completed the formal scaffolding of quantum mechanics. The final three chapters test that framework against the real spectroscopic puzzles of external fields—beginning with Faraday’s search and the Zeeman effect in Chapter 16.

## Problems

1. *(★, derivation)* Show directly from (15.3) that squaring H_D = c 𝛂 · 𝐩 + β m c² yields H_D² = c² p² + m² c⁴.
2. *(★★, estimate)* Prove Ehrenfest's theorem d⟨A⟩ / dt = (1 / (iħ)) ⟨[A, H]⟩ + ⟨∂A / ∂t⟩ for a time-dependent operator.
3. *(★★★, computational)* Vary `step_height` in `QM_28_DIRAC_Q_NUMBERS.scene` across the Klein threshold 2 m c² and inspect norm conservation.
