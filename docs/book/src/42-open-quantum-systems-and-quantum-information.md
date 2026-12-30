# Open quantum systems and quantum information

Isolated quantum systems evolve unitarily under Schrödinger's equation: pure states stay pure, coherence never decays, and information is never lost. No real atom, superconducting qubit, or macroscopic body is strictly isolated. Coupling a system S to an uncontrolled environment E entangles the two; tracing out the environmental degrees of freedom turns a pure state into a mixed density operator ρ_S, drives irreversible decoherence, and produces the fundamental framework of quantum information theory.

## Density operators, purity, and von Neumann entropy {#sec:density-matrix}

A statistical ensemble of states {|ψ_k⟩} occurring with classical probabilities p_k ≥ 0 (∑_k p_k = 1) is represented by the *density operator*

ρ = ∑_k p_k |ψ_k⟩⟨ψ_k|,  {#eq:rho-def}

which satisfies three defining axioms: Hermiticity (ρ† = ρ), unit trace (tr ρ = 1), and positive semidefiniteness (⟨φ|ρ|φ⟩ ≥ 0 for every |φ⟩). The expectation value of any observable Ô is ⟨Ô⟩ = tr(Ô ρ).

Two scalar functionals measure how mixed a state is:
- The *purity* P(ρ) = tr(ρ²) satisfies 1/d ≤ P(ρ) ≤ 1 in a d-dimensional Hilbert space, attaining P = 1 if and only if ρ is a pure projector |ψ⟩⟨ψ|, and P = 1/d for the maximally mixed state I/d.
- The *von Neumann entropy* S(ρ) = −tr(ρ ln ρ) = −∑_j λ_j ln λ_j (where {λ_j} are the eigenvalues of ρ) vanishes for every pure state and reaches its maximum ln d for I/d.

For a bipartite pure state |Ψ⟩ on A ⊗ B, the reduced density matrix ρ_A = tr_B(|Ψ⟩⟨Ψ|) has identical nonzero eigenvalues to ρ_B = tr_A(|Ψ⟩⟨Ψ|) (by Schmidt decomposition). Its von Neumann entropy S(ρ_A) is the exact *entanglement entropy* between subsystems A and B: S = 0 for a product state and S = ln 2 for a maximally entangled Bell singlet.

## Kraus operators and the GKSL Lindblad master equation {#sec:lindblad}

Let the combined system-plus-environment start in a product state ρ_S(0) ⊗ |e₀⟩⟨e₀| and evolve under a joint unitary operator U(t). Tracing out the environment in an orthonormal basis {|e_k⟩} produces a completely positive, trace-preserving (CPTP) *quantum channel* in Kraus form:

ρ_S(t) = tr_E [U(t) (ρ_S(0) ⊗ |e₀⟩⟨e₀|) U†(t)] = ∑_k K_k(t) ρ_S(0) K_k†(t),   ∑_k K_k† K_k = I,  {#eq:kraus}

where K_k(t) = ⟨e_k|U(t)|e₀⟩ acts solely on the system Hilbert space.

::: proof Derivation of the Gorini–Kossakowski–Sudarshan–Lindblad equation
Assume Markovian evolution over an infinitesimal interval dt: the channel ρ(t + dt) = ∑_{k=0}^M K_k(dt) ρ(t) K_k†(dt) must reduce to the identity as dt → 0. Expanding the no-jump operator K₀ and the jump operators K_k (k ≥ 1) to order dt gives

K₀ = I + (−i Ĥ / ħ + G) dt + O(dt²),   K_k = √(γ_k dt) L_k + O(dt^{3/2})   (k ≥ 1),

where Ĥ = Ĥ† and G = G† are Hermitian. Enforcing the trace-preservation condition ∑_{k=0}^M K_k† K_k = I to order dt yields

K₀† K₀ + ∑_{k ≥ 1} K_k† K_k = I + (2 G + ∑_{k ≥ 1} γ_k L_k† L_k) dt + O(dt²) = I,

which uniquely fixes G = −½ ∑_{k ≥ 1} γ_k L_k† L_k. Substituting K₀ and K_k back into ρ(t + dt) = K₀ ρ K₀† + ∑_{k ≥ 1} K_k ρ K_k†, dropping O(dt²), and dividing by dt produces the *GKSL Lindblad master equation*:

dρ / dt = −(i / ħ) [Ĥ, ρ] + ∑_k γ_k (L_k ρ L_k† − ½ {L_k† L_k, ρ}),  {#eq:lindblad}

with γ_k ≥ 0 guaranteeing complete positivity and exact trace preservation tr(dρ/dt) = 0 at every instant.
:::

## Bloch-sphere decoherence: T₁ relaxation and T₂ dephasing {#sec:bloch-decoherence}

Any two-level qubit density matrix can be written uniquely in terms of the real *Bloch vector* 𝐬 = (s_x, s_y, s_z) with |𝐬| ≤ 1:

ρ = ½ (I + s_x σ_x + s_y σ_y + s_z σ_z),   P(ρ) = ½ (1 + |𝐬|²).

Take Hamiltonian Ĥ = ½ ħ ω σ_z, spontaneous emission jump L₁ = σ_− = |1⟩⟨0| at rate γ₁ = 1 / T₁, and pure dephasing jump L₂ = σ_z at rate ½ γ_φ. Substituting into {{num:eq:lindblad}} gives the exact optical Bloch equations:

ds_x / dt = −ω s_y − (γ₁ / 2 + γ_φ) s_x,

ds_y / dt = +ω s_x − (γ₁ / 2 + γ_φ) s_y,

ds_z / dt = −γ₁ (s_z + 1).  {#eq:bloch-eqs}

Population decays exponentially at rate 1/T₁ = γ₁, while off-diagonal coherence decays at the transverse decoherence rate 1/T₂ = 1/(2 T₁) + γ_φ, proving the universal inequality T₂ ≤ 2 T₁.

::: figure lindblad-decoherence-fig
{{svg:ch42.lindblad_decoherence}}
GKSL Lindblad time evolution of a driven damped qubit (`LindbladSolver`), showing the monotonic drop in purity Tr(ρ²) below 1, corresponding growth in von Neumann entropy S(ρ), and damped Rabi oscillation of ⟨σ_z⟩.
:::

::: sim
The arbitrary-dimension pure-Python GKSL solver `LindbladSolver` lives in `simulation/solvers/lindblad.py`. Run `worlds/frontier/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene` to verify exact trace preservation (|Tr ρ − 1| < 10⁻¹²), purity decay, von Neumann entropy growth, and Bloch-sphere cinema playback.
:::

## Problems

1. *(Derivation)* Compute the trace of the right-hand side of {{num:eq:lindblad}} directly using cyclic invariance tr(A B) = tr(B A) to prove d(tr ρ)/dt = 0 for arbitrary jump operators L_k.
2. *(Derivation)* Prove from {{num:eq:bloch-eqs}} that a pure superposition state |+⟩ = (|0⟩ + |1⟩)/√2 under pure dephasing (γ₁ = 0, γ_φ > 0) loses all off-diagonal coherence exponentially as ρ₀₁(t) = ½ exp(−γ_φ t) while keeping populations ρ₀₀ = ρ₁₁ = ½ unchanged.
3. *(Computational)* Run `worlds/frontier/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene` with `drive 0.0` and verify that the numerical decay rate of √(s_x² + s_y²) equals ½ γ_relax + γ_dephase to 4 significant digits.
