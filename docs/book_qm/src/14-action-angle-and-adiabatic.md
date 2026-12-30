# Action–angle variables and adiabatic invariants

Episode 27 explains why classical celestial mechanics—specifically Poincaré's three-body problem and canonical action–angle variables (J_i, θ_i)—simultaneously powered Bohr–Sommerfeld quantization and exposed the exact mathematical boundary where the old quantum theory collapsed.

## Canonical action–angle variables {#sec:qm14-aa}

For an integrable Hamiltonian H(q, p) with n degrees of freedom, introduce the conserved action variables as closed phase-space integrals:
J_k = ∮ p_k dq_k = 2π I_k,   k = 1, …, n.  (14.1)
The Hamiltonian depends strictly on the actions alone, H = H(J₁, …, J_n). Hamilton's equations in action–angle coordinates become trivial:

dJ_k / dt = −∂H / ∂θ_k = 0,   dθ_k / dt = ∂H / ∂J_k = ω_k(J) = const.

## Ehrenfest's adiabatic invariance theorem {#sec:qm14-ehren}

When an external parameter λ(t) varies slowly compared to the orbital period T = 2π / ω (|λ̇ / λ| ≪ ω), energy E(t) is not conserved because external work is performed—yet the action integral J = ∮ p dq remains invariant to all algebraic orders in the slowness parameter!

::: proof Proof of adiabatic invariance J = E / ω for a slowly tuned harmonic oscillator
Write the Hamiltonian H(q, p, λ) = p² / (2m) + ½ m ω(λ)² q². Along a trajectory, the energy changes at rate:
dE / dt = ∂H / ∂λ · λ̇ = m ω ω̇ q².
Average over one fast oscillation period, where the virial theorem gives ⟨½ m ω² q²⟩ = ½ E, so ⟨m ω q²⟩ = E / ω:
⟨dE / dt⟩ = (E / ω) ω̇.
Therefore:
d(E / ω) / dt = (1 / ω) ⟨dE / dt⟩ − (E / ω²) ω̇ = 0!  (14.2)
Because the ratio J = E / ω is strictly invariant under slow deformations, quantum rules that quantize J = n h remain consistent under smooth experimental changes of electric or magnetic fields.
:::

## Poincaré's non-integrability barrier {#sec:qm14-chaos}

As Poincaré proved in 1890 for the gravitational three-body problem, generic coupled systems (including the two-electron helium atom!) lack a complete set of globally defined isolating integrals. Invariant tori break apart in resonance zones, making the Bohr–Sommerfeld action integral ∮ p dq undefined—proving mathematically that a new mechanics (matrix/wave mechanics) was unavoidable.

::: figure qm14-adiab
{{svg:qm14.adiabatic_invariant}}
Slowly stiffened harmonic oscillator verifying that energy E(t) rises linearly with ω(t) while the adiabatic action J = E(t)/ω(t) stays constant.
:::

::: sim
Execute `worlds/qm_series/QM_27_ACTION_ANGLE_THREE_BODY.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_27_ACTION_ANGLE_THREE_BODY.scene --out artifacts/qm14 --no-video`
:::


Non-integrable resonances doomed classical action–angle quantization on anything richer than hydrogen. Chapter 15 follows Dirac’s algebraic shortcut from classical Poisson brackets straight to quantum commutators.

## Problems

1. *(★, derivation)* Evaluate J = ∮ p dq for a particle bouncing elastically in a 1D infinite box of width L and show E_n = J² / (8 m L²) = n² h² / (8 m L²).
2. *(★★, estimate)* A simple pendulum of length L = 1 m is shortened adiabatically to L = 0.25 m. By what factor do its frequency ω and oscillation energy E change?
3. *(★★★, computational)* Run `QM_27_ACTION_ANGLE_THREE_BODY.scene` and inspect sensitivity to small velocity perturbations.
