# Open quantum systems and decoherence

In 1946, independently at Stanford and Harvard, Felix Bloch and Edward Purcell coaxed nuclear spins inside bulk water and paraffin into precessing coherently inside a radio-frequency coil—the birth of nuclear magnetic resonance (NMR). Unitary Schrödinger evolution predicted that once tipped into the transverse plane, a spin superposition should precess forever without shrinking. Real signals decayed on two sharply distinct timescales: longitudinal population relaxed toward thermal equilibrium at rate 1 / T₁, while transverse phase coherence vanished faster at rate 1 / T₂ ≤ 1 / (2 T₁) + 1 / T_φ. Half a century later, in 1996, Serge Haroche's Paris group trapped a mesoscopic superposition of coherent microwave photons inside a superconducting cavity and watched its interference fringes fade in real time—in exact proportion to the average photon count n̄ leaking out into the cavity walls.

Chapter 40 described collective solids and condensates either in stationary thermal equilibrium or under closed unitary evolution. Closed quantum mechanics posits a universe containing nothing outside the system under study, yet no real atom, qubit, molecule, or grain of dust enjoys that isolation. Coupling a quantum system S to an uncontrolled bath E entangles the two; once the environmental degrees of freedom go unobserved, tracing them out converts a pure vector |ψ⟩ into a mixed *density operator* ρ_S, turns reversible Schrödinger evolution into an irreversible Markovian master equation, and explains simultaneously how NMR signals decay, why macroscopic superpositions evaporate in fractions of a second, and what physical error threshold a quantum computer must clear to defend coherence against noise.

## Density operators, purity, partial trace, and entanglement entropy {#sec:density-matrix}

A classical statistical mixture of normalized pure states {|ψ_k⟩} prepared with probabilities p_k ≥ 0 (∑_k p_k = 1)—or equivalently a subsystem of a larger entangled state—is completely represented by the *density operator*

ρ = ∑_k p_k |ψ_k⟩⟨ψ_k|.  {#eq:rho-def}

Every physical density operator obeys three axioms:
1. Hermiticity: ρ† = ρ, guaranteeing real eigenvalues {λ_j} and real expectation values.
2. Unit trace: tr ρ = ∑_k p_k ⟨ψ_k|ψ_k⟩ = ∑_k p_k = 1, enforcing total probability unity.
3. Positive semidefiniteness: ⟨φ| ρ |φ⟩ = ∑_k p_k |⟨φ|ψ_k⟩|² ≥ 0 for every state |φ⟩, ensuring non-negative measurement probabilities.

For any observable Ô, Born's rule takes the basis-independent trace form

⟨Ô⟩ = ∑_k p_k ⟨ψ_k| Ô |ψ_k⟩ = ∑_k p_k ∑_m ⟨m|ψ_k⟩ ⟨ψ_k| Ô |m⟩ = tr(Ô ρ),  {#eq:born-trace}

inserting a complete orthonormal basis {|m⟩}. Crucially, the map from preparation ensemble {(p_k, |ψ_k⟩)} to density operator ρ is many-to-one. For example, an equal mixture of |0⟩ and |1⟩ gives ½ |0⟩⟨0| + ½ |1⟩⟨1| = ½ I₂, while an equal mixture of |+⟩ = (|0⟩ + |1⟩) / √2 and |−⟩ = (|0⟩ − |1⟩) / √2 gives ½ (|+⟩⟨+| + |−⟩⟨−|) = ½ I₂ as well. Because {{num:eq:born-trace}} depends solely on ρ, no local measurement of any observable can ever distinguish the two preparations.

How then does a density matrix distinguish a coherent quantum *superposition* from a classical *mixture*? Compare the pure state |+⟩ against the equal mixture of |0⟩ and |1⟩:

ρ_pure = |+⟩⟨+| = ((½, ½), (½, ½)),   ρ_mix = ½ |0⟩⟨0| + ½ |1⟩⟨1| = ((½, 0), (0, ½)).

Both produce identical probabilities (½, ½) along σ_z, yet ρ_pure carries *off-diagonal coherences* ρ₀₁ = ρ₁₀ = ½ yielding ⟨σ_x⟩ = +1 (100% interference visibility), whereas ρ_mix gives ⟨σ_x⟩ = ⟨σ_y⟩ = ⟨σ_z⟩ = 0. Two basis-independent scalar invariants measure the departure from purity in a d-dimensional Hilbert space (with eigenvalues λ_j ≥ 0, ∑_{j=1}^d λ_j = 1):
- The *purity* P(ρ) = tr(ρ²) = ∑_{j=1}^d λ_j² obeys 1 / d ≤ P(ρ) ≤ 1. The upper bound follows from λ_j² ≤ λ_j (equality if and only if one λ_j = 1 and all others vanish, i.e. ρ² = ρ, a pure state). The lower bound follows from Cauchy–Schwarz applied to (λ₁, …, λ_d) and (1, …, 1): 1 = (∑ λ_j)² ≤ d ∑ λ_j² (equality if and only if λ_j = 1 / d for all j, i.e. ρ = I / d).
- The *von Neumann entropy* S(ρ) = −tr(ρ ln ρ) = −∑_{j=1}^d λ_j ln λ_j (taking 0 ln 0 = 0) obeys 0 ≤ S(ρ) ≤ ln d. Non-negativity holds since −ln λ_j ≥ 0. For the upper bound, apply Gibbs's inequality (ln x ≤ x − 1 for all x > 0) to x = 1 / (d λ_j):

  S(ρ) − ln d = ∑_j λ_j ln(1 / (d λ_j)) ≤ ∑_j λ_j [1 / (d λ_j) − 1] = 1 − 1 = 0,

  with equality if and only if ρ = I / d.

When a bipartite pure state |Ψ⟩ lives on H_A ⊗ H_B, an observer with access strictly to subsystem A measures observables of the form Ô_A ⊗ I_B. Expanding |Ψ⟩ = ∑_{i,j} c_{ij} |i⟩_A ⊗ |j⟩_B and summing over an orthonormal basis {|j⟩_B} defines the *partial trace* ρ_A ≡ tr_B(|Ψ⟩⟨Ψ|), with matrix elements

(ρ_A)_{ii'} = ∑_j c_{ij} c_{i'j}∗ = (C C†)_{ii'},   (ρ_B)_{jj'} = ∑_i c_{ij} c_{ij'}∗ = (C† C)^T_{jj'}.

::: proof Schmidt decomposition and equality of bipartite entanglement entropies
Apply the singular value decomposition to the complex coefficient matrix C = U D V†, where U and V are unitary and D is diagonal with non-negative real singular values {√p_k} (normalized by ∑_k p_k = tr(C C†) = ⟨Ψ|Ψ⟩ = 1). Define rotated orthonormal bases |a_k⟩ = ∑_i U_{ik} |i⟩_A on H_A and |b_k⟩ = ∑_j V_{jk}* |j⟩_B on H_B. Substituting C_{ij} = ∑_k U_{ik} √p_k V_{jk}* casts any bipartite pure state into the single-sum *Schmidt decomposition*:

|Ψ⟩ = ∑_k √p_k |a_k⟩ ⊗ |b_k⟩.

Taking partial traces directly gives

ρ_A = ∑_k p_k |a_k⟩⟨a_k|,   ρ_B = ∑_k p_k |b_k⟩⟨b_k|.

Both reduced density operators share the exact same non-zero eigenvalue spectrum {p_k}. Consequently, S(ρ_A) = S(ρ_B) = −∑_k p_k ln p_k identically for any bipartite pure state, even when H_A and H_B have wildly different dimensions. For a maximally entangled Bell singlet |Ψ⁻⟩ = (|↑↓⟩ − |↓↑⟩) / √2, global entropy is S(|Ψ⁻⟩⟨Ψ⁻|) = 0, while each electron individually sits in the maximally mixed state ρ_A = ½ I₂ with entanglement entropy S(ρ_A) = ln 2.
:::

::: example ch41-ex1 Coherence, purity, and entropy across partial dephasing
Take a qubit initially in |+⟩ whose off-diagonal entries decay by a factor v ∈ [0, 1]: ρ(v) = ½ ((1, v), (v, 1)). Solve det(ρ − λ I) = (½ − λ)² − (v / 2)² = 0 to find eigenvalues λ_± = ½ (1 ± v). Therefore:
- Purity: P(v) = λ₊² + λ₋² = ¼ [(1 + v)² + (1 − v)²] = ½ (1 + v²), falling smoothly from 1 (v = 1) to ½ (v = 0).
- von Neumann entropy: S(v) = −λ₊ ln λ₊ − λ₋ ln λ₋, rising monotonically from 0 to ln 2 = 0.6931 nats.
- Fringe visibility along σ_x: ⟨σ_x⟩ = tr(σ_x ρ) = v.

At v = 0.5 (half the interference coherence remaining), purity has already dropped to P = 0.6250 and entropy has climbed to S = 0.5623 nats—81.1% of its maximum mixedness.
:::

## Kraus operators, complete positivity, and the GKSL Lindblad master equation {#sec:lindblad}

Let a system S start uncorrelated with its environment E in the product state ρ_S(0) ⊗ |e₀⟩⟨e₀| (a general mixed bath state ρ_E = ∑_α w_α |e_α⟩⟨e_α| adds an outer sum over α). Let the combined universe evolve unitarily under U(t) = exp(−i Ĥ_tot t / ħ). Tracing out the environment in any orthonormal basis {|e_k⟩} produces a linear map E_t: ρ_S(0) ↦ ρ_S(t) in *Kraus operator-sum form*:

ρ_S(t) = tr_E [U(t) (ρ_S(0) ⊗ |e₀⟩⟨e₀|) U†(t)] = ∑_k K_k(t) ρ_S(0) K_k†(t),   K_k(t) ≡ ⟨e_k| U(t) |e₀⟩.  {#eq:kraus}

Check trace preservation directly using completeness ∑_k |e_k⟩⟨e_k| = I_E and unitarity U† U = I_{SE}:

∑_k K_k† K_k = ∑_k ⟨e₀| U† |e_k⟩⟨e_k| U |e₀⟩ = ⟨e₀| U† U |e₀⟩ = I_S,

so tr(E_t(ρ)) = tr(∑_k K_k† K_k ρ) = tr ρ. Moreover, E_t is *completely positive* (CP): even when S is entangled with an untouched spectator system R, the extended map (E_t ⊗ I_R)(ρ_{SR}) = ∑_k (K_k ⊗ I_R) ρ_{SR} (K_k† ⊗ I_R) preserves positivity because for any vector |Φ⟩ ∈ H_S ⊗ H_R, setting |Φ_k⟩ = (K_k† ⊗ I_R) |Φ⟩ gives ⟨Φ| (E_t ⊗ I_R)(ρ_{SR}) |Φ⟩ = ∑_k ⟨Φ_k| ρ_{SR} |Φ_k⟩ ≥ 0. Complete positivity is strictly stronger than ordinary positivity: the matrix *transpose map* T(ρ) = ρ^T preserves eigenvalues of every single-qubit state, yet applied to one half of the Bell state |Φ⁺⟩ = (|00⟩ + |11⟩) / √2, (T ⊗ I)(|Φ⁺⟩⟨Φ⁺|) equals ½ times the swap operator, whose antisymmetric singlet eigenvector |Ψ⁻⟩ carries negative eigenvalue −½.

When the environment's memory correlation time τ_E is far shorter than the system's relaxation timescale τ_S (a *Markovian* bath), the maps compose as a one-parameter dynamical semigroup E_{t+dt} = E_{dt} ∘ E_t. In 1976, Vittorio Gorini, Andrzej Kossakowski, E. C. G. Sudarshan, and independently Göran Lindblad determined the most general differential generator preserving Hermiticity, trace, and complete positivity for all t ≥ 0.

::: proof Derivation of the GKSL Lindblad master equation from Kraus maps
Write an infinitesimal step ρ(t + dt) = ∑_{k=0}^M K_k(dt) ρ(t) K_k†(dt) approaching the identity map as dt → 0. Absorb the identity component into K₀ and expand to order dt:

K₀ = I + (−i Ĥ / ħ + G) dt + O(dt²),   K_k = √(γ_k dt) L_k + O(dt^{3/2})   (k ≥ 1),

where Ĥ = Ĥ† and G = G† are Hermitian operators (splitting any coefficient of dt uniquely into anti-Hermitian and Hermitian parts) and γ_k ≥ 0 are real non-negative rates. Expand the trace-preservation condition ∑_{k=0}^M K_k† K_k = I:

K₀† K₀ = (I + (i Ĥ / ħ + G) dt)(I + (−i Ĥ / ħ + G) dt) = I + 2 G dt + O(dt²),

∑_{k ≥ 1} K_k† K_k = (∑_{k ≥ 1} γ_k L_k† L_k) dt + O(dt²).

The Hamiltonian terms ±i Ĥ / ħ cancel identically inside K₀† K₀. Vanishing of the order-dt term fixes G uniquely:

2 G + ∑_{k ≥ 1} γ_k L_k† L_k = 0   ⇒   G = −½ ∑_{k ≥ 1} γ_k L_k† L_k.

Substitute K₀, K₀†, and K_k back into the evolution map:

ρ(t + dt) = ρ + (−i / ħ) (Ĥ ρ − ρ Ĥ) dt + (G ρ + ρ G) dt + ∑_{k ≥ 1} γ_k L_k ρ L_k† dt + O(dt²).

Inserting G = −½ ∑_k γ_k L_k† L_k, subtracting ρ, dividing by dt, and taking dt → 0 delivers the *GKSL Lindblad master equation*:

dρ / dt = −(i / ħ) [Ĥ, ρ] + ∑_k γ_k (L_k ρ L_k† − ½ {L_k† L_k, ρ}).  {#eq:lindblad}

Verify both Hermiticity and trace preservation directly. Taking the Hermitian conjugate flips (−i/ħ)[Ĥ, ρ]† = +(i/ħ)[ρ, Ĥ] = −(i/ħ)[Ĥ, ρ], leaves (L_k ρ L_k†)† = L_k ρ L_k†, and preserves {L_k† L_k, ρ}† = {L_k† L_k, ρ}. Taking the trace annihilates tr([Ĥ, ρ]) = 0 and cancels tr(L_k ρ L_k†) − ½ tr(L_k† L_k ρ + ρ L_k† L_k) = 0 by cyclic invariance. Note also the gauge symmetry: shifting L_k → L_k + c_k I while shifting Ĥ → Ĥ + (ħ / (2 i)) ∑_k γ_k (c_k* L_k − c_k L_k†) leaves {{num:eq:lindblad}} invariant identically.
:::

How do the decay rates γ_k relate to a real thermal bath at temperature T? Consider a weak system–bath coupling Ĥ_int = λ ∑_α A_α ⊗ B_α in the interaction picture (operators marked with tildes). Iterating the von Neumann equation dρ̃_tot / dt = −(i / ħ) [Ĥ̃_int(t), ρ̃_tot(t)] once and tracing over the bath (assuming zero mean bath force tr_E(B̃_α(t) ρ_E) = 0 and the Born factorization ρ̃_tot(t) ≈ ρ̃_S(t) ⊗ ρ_E) yields

dρ̃_S / dt = −(1 / ħ²) ∫_0^t ds tr_E [Ĥ̃_int(t), [Ĥ̃_int(s), ρ̃_S(s) ⊗ ρ_E]].

In the Markov limit (setting τ = t − s, replacing ρ̃_S(t − τ) → ρ̃_S(t), and extending the upper integration limit to ∞ because the bath correlation function C_{αβ}(τ) = tr_E(B̃_α(τ) B̃_β(0) ρ_E) decays rapidly over τ_E ≪ τ_S), expanding in eigenoperators of Ĥ_S and dropping rapidly oscillating counter-rotating terms (the *secular approximation*) recovers the exact GKSL form {{num:eq:lindblad}}. Its decay rates equal the one-sided Fourier transforms of the bath correlation function evaluated at system transition frequencies ±ω:

γ_↓ = (λ² / ħ²) ∫_{−∞}^{∞} e^{+i ω τ} C(τ) dτ,   γ_↑ = (λ² / ħ²) ∫_{−∞}^{∞} e^{−i ω τ} C(τ) dτ.

For a bath in canonical equilibrium ρ_E = Z⁻¹ exp(−Ĥ_E / (k_B T)), cyclicity of the trace yields the exact Kubo–Martin–Schwinger (KMS) relation C(τ − i ħ / (k_B T)) = C(−τ). Fourier-transforming immediately fixes the exact *detailed-balance ratio*:

γ_↓ / γ_↑ = exp(+ħ ω / (k_B T)).

For a harmonic-oscillator bath with mean thermal occupation n̄(ω) = [exp(ħ ω / (k_B T)) − 1]⁻¹, this produces γ_↓ = γ₀ (n̄ + 1) (spontaneous plus stimulated emission) and γ_↑ = γ₀ n̄ (thermal absorption), guaranteeing that the steady state of {{num:eq:lindblad}} equals the exact Gibbs thermal state ρ_eq ∝ exp(−Ĥ_S / (k_B T)).

## Bloch-sphere decoherence: T₁, T₂, saturation, and cat states {#sec:bloch-decoherence}

For a single two-level qubit, every Hermitian unit-trace 2 × 2 matrix maps one-to-one onto a point inside the unit *Bloch ball* |𝐬| ≤ 1:

ρ = ½ (I + s_x σ_x + s_y σ_y + s_z σ_z),   s_j = tr(σ_j ρ),   P(ρ) = ½ (1 + |𝐬|²).  {#eq:bloch-rho}

Pure states sit on the outer sphere (|𝐬| = 1), mixed states fill the interior, and the maximally mixed state lies at the origin 𝐬 = 0. Take a qubit with precession Hamiltonian Ĥ = ½ ħ ω σ_z coupled to three Markovian channels:
1. Downward relaxation (spontaneous plus stimulated emission): L_↓ = σ_− = |1⟩⟨0| = ½ (σ_x − i σ_y) at rate γ_↓ = γ₀ (n̄ + 1).
2. Upward thermal excitation: L_↑ = σ_+ = |0⟩⟨1| = ½ (σ_x + i σ_y) at rate γ_↑ = γ₀ n̄.
3. Pure dephasing (elastic random phase kicks exchanging zero energy): L_φ = σ_z at rate ½ γ_φ.

Evaluate ds_j / dt = tr(σ_j dρ / dt) explicitly component by component using [σ_j, σ_k] = 2 i ε_{jkl} σ_l and {σ_j, σ_k} = 2 δ_{jk} I (with σ_+ σ_− = ½ (I + σ_z), σ_− σ_+ = ½ (I − σ_z), and σ_z² = I):
- *Unitary precession:* −(i ω / 2) tr(σ_j [σ_z, ρ]) gives −ω s_y for j = x, +ω s_x for j = y, and 0 for j = z.
- *Pure dephasing:* (γ_φ / 2) tr(σ_j (σ_z ρ σ_z − ρ)) equals 0 for j = z (since σ_z commutes with σ_z) and −γ_φ s_j for j = x, y (since σ_z anticommutes with σ_x, σ_y: σ_z σ_x σ_z − σ_x = −2 σ_x).
- *Relaxation L_↓ = σ_−:* Compute σ_+ σ_j σ_− − ½ {σ_+ σ_−, σ_j} explicitly. For j = x: σ_+ σ_x σ_− = 0 and ½ {½ (I + σ_z), σ_x} = ½ σ_x, contributing −½ γ_↓ s_x (and identically −½ γ_↓ s_y for j = y). For j = z: σ_+ σ_z σ_− = −σ_+ σ_− = −½ (I + σ_z) and −½ {½ (I + σ_z), σ_z} = −½ (I + σ_z), giving −γ_↓ (s_z + 1).
- *Thermal excitation L_↑ = σ_+:* By symmetry (σ_z → −σ_z), this contributes −½ γ_↑ s_x, −½ γ_↑ s_y, and −γ_↑ (s_z − 1).

Summing all contributions yields the exact finite-temperature *optical Bloch equations*:

ds_x / dt = −ω s_y − [½ (γ_↓ + γ_↑) + γ_φ] s_x,

ds_y / dt = +ω s_x − [½ (γ_↓ + γ_↑) + γ_φ] s_y,

ds_z / dt = −(γ_↓ + γ_↑) (s_z − s_z^{eq}),   s_z^{eq} = −(γ_↓ − γ_↑) / (γ_↓ + γ_↑) = −tanh(ħ ω / (2 k_B T)).  {#eq:bloch-eqs}

Define the longitudinal relaxation rate 1 / T₁ ≡ γ_↓ + γ_↑ = γ₀ (2 n̄ + 1) and the transverse decoherence rate 1 / T₂. Reading directly off {{num:eq:bloch-eqs}} establishes the exact universal identity

1 / T₂ = 1 / (2 T₁) + γ_φ.  {#eq:t2-bound}

Even at zero temperature (n̄ = 0, γ_↓ = γ₁ = 1 / T₁, s_z^{eq} = −1) and zero elastic dephasing (γ_φ = 0), spontaneous emission enforces the strict ceiling T₂ ≤ 2 T₁—verified quantitatively across NMR, MRI, trapped-ion clocks, and superconducting transmon qubits. Adding a resonant or detuned coherent Rabi drive Ĥ_rot = ½ ħ (Δ σ_z + Ω σ_x) in the rotating frame (at T = 0, s_z^{eq} = −1) sets ds_x/dt = −Δ s_y − s_x / T₂, ds_y/dt = Δ s_x − Ω s_z − s_y / T₂, and ds_z/dt = Ω s_y − (s_z + 1) / T₁. Setting all three time derivatives to zero solves directly for the power-broadened Lorentzian steady-state inversion used throughout atomic and NMR spectroscopy:

s_z^{ss} = −1 / [1 + Ω² T₁ T₂ / (1 + Δ² T₂²)].

::: figure lindblad-decoherence-fig
{{svg:ch42.lindblad_decoherence}}
GKSL Lindblad time evolution of a driven damped qubit (`LindbladSolver`), showing the monotonic drop in purity Tr(ρ²) below 1, corresponding growth in von Neumann entropy S(ρ), and damped Rabi oscillation of ⟨σ_z⟩.
:::

::: figure bloch-t1-t2-fig
{{svg:ch42.bloch_t1_t2_spiral}}
Direct comparison of longitudinal population decay ½(⟨σ_z⟩ + 1) (rate γ₁ = 1/T₁) against transverse coherence |s_⊥(t)| from initial state |+⟩ with zero pure dephasing (decaying at ½ γ₁, confirming the fundamental bound T₂ = 2 T₁) and with added pure dephasing γ_φ = 0.5 (rate ½ γ₁ + γ_φ).
:::

::: figure bloch-applet
{{applet:ch41.bloch}}
Interactive Bloch-sphere Lindblad simulator. Adjust relaxation time T₁, pure dephasing rate γ_φ, Rabi drive Ω, and initial state to watch the Bloch vector spiral inward from the pure unit sphere (|s| = 1) into the mixed interior while population inversion s_z(t), transverse coherence |s_⊥(t)|, purity Tr(ρ²), and von Neumann entropy S(ρ) evolve in real time under the exact bound T₂ ≤ 2 T₁.
:::

Now ask what happens when the identical Lindblad equation acts on a *mesoscopic* superposition of many photons. Take a damped harmonic oscillator with photon-loss jump operator L = â at rate γ = κ, prepared in a Schrödinger-cat state |ψ_cat⟩ = N (|+α⟩ + |−α⟩) combining two coherent states of opposite phase (with mean photon number n̄ = |α|², eigenvalue equation â |±α⟩ = ±α |±α⟩, and overlap ⟨+α|−α⟩ = exp(−2 |α|²)). Evaluate the dissipator D[â] acting on the off-diagonal coherence operator |+α⟩⟨−α|:

â (|+α⟩⟨−α|) â† = (+α)(−α*) |+α⟩⟨−α| = −|α|² |+α⟩⟨−α|,

−½ {â† â, |+α⟩⟨−α|} = −½ (|α|² + |α|²) |+α⟩⟨−α| = −|α|² |+α⟩⟨−α| + (small terms proportional to ⟨+α|−α⟩ = e^{−2 n̄}).

Adding both pieces together shows that the interference term decays at twice the photon-loss rate times the mean photon count (for n̄ ≫ 1, exact damping exponent exp[−2 n̄ (1 − e^{−κ t})] ≈ exp(−2 n̄ κ t) at early times κ t ≪ 1):

Γ_dec = 2 n̄ κ.  {#eq:cat-dec}

The same quadratic separation scaling governs a free particle of mass m immersed in a dilute gas or black-body radiation bath (Joos–Zeh / Caldeira–Leggett collisional decoherence). A bath particle scattering with momentum transfer 𝐪 acts on the particle via the unitary kick operator L_𝐪 = exp(i 𝐪 · 𝐱̂ / ħ), satisfying L_𝐪† L_𝐪 = I identically. Taking matrix elements ⟨x| D[L_𝐪] ρ |x'⟩ gives

Γ_scat [exp(i 𝐪 · (𝐱 − 𝐱') / ħ) − 1] ρ(x, x', t).

In the small-recoil limit |𝐪 · (𝐱 − 𝐱')| ≪ ħ, Taylor-expand the exponential to second order: 1 + i 𝐪 · Δ𝐱 / ħ − ½ (𝐪 · Δ𝐱 / ħ)² − 1. Averaging isotropically over all incident bath directions cancels the linear term and replaces ⟨(𝐪 · Δ𝐱)²⟩ by (1 / 3) ⟨q²⟩ (Δx)², leaving the exact position-space master equation

∂_t ρ(x, x', t) = −(i / ħ) ⟨x| [Ĥ, ρ] |x'⟩ − Λ (x − x')² ρ(x, x', t),  {#eq:collisional-dec}

where the *localization rate* is Λ = Γ_scat ⟨q²⟩ / (6 ħ²). Off-diagonal spatial coherence between two branches separated by Δx = |x − x'| collapses exponentially as exp(−Λ (Δx)² t).

::: example ch41-ex2 From cavity photon cats to dust grains in air
1. Microwave cavity cat state (Haroche group regime): With cavity photon lifetime 1 / κ = 1.0 ms and mean photon count n̄ = 5, {{num:eq:cat-dec}} yields decoherence time t_dec = 1 / (2 × 5 × 10³ s⁻¹) = 100 μs—long enough to watch progressively in real time as Rydberg rubidium atoms traverse the high-Q niobium resonator.
2. Macroscopic dust grain (radius a = 10 μm, Δx = a): In empty intergalactic space bathed solely by 2.725 K cosmic microwave background photons, Λ ≈ 10⁶ m⁻² s⁻¹ destroys the spatial superposition in t_dec = 1 / (Λ a²) ≈ 10⁴ s (nearly three hours); in 300 K thermal radiation, Λ rises to ~10¹² m⁻² s⁻¹ and shortens t_dec to ~10⁻² s. In ordinary laboratory air at 300 K and 1 atm, gas collisions drive Λ ≈ 10³⁶ m⁻² s⁻¹, collapsing the same 10 μm superposition in t_dec ≈ 10⁻²⁶ s—twelve orders of magnitude faster than light crosses an atomic nucleus.
:::

In 1996, Serge Haroche, Michel Brune, and Jean-Michel Raimond verified {{num:eq:cat-dec}} directly in Paris: as n̄ increased from 0 to 10 microwave photons, the Ramsey interference contrast of probing Rydberg atom pairs fell progressively faster in exact agreement with Γ_dec = 2 n̄ κ, demonstrating quantitatively how environmental entanglement creates the classical appearance of the macroscopic world.

## Decoherence and quantum error correction {#sec:open-close}

Equation {{num:eq:cat-dec}} poses a stark engineering obstacle: because a single escaping photon or phonon leaks which-path information, no unencoded physical qubit can retain arbitrary quantum coherence across millions of gate cycles. In 1995 Peter Shor and Andrew Steane showed how to defeat decoherence without cloning unknown states (forbidden by linearity) and without reading the logical state itself: encode one logical qubit inside a collective entangled subspace of multiple physical qubits, measure only *parity stabilizers* that diagnose which error struck while revealing zero information about the encoded amplitudes (α, β), and apply a targeted recovery gate.

::: proof Three-qubit bit-flip and nine-qubit Shor error correction
Encode an arbitrary single-qubit state α |0⟩ + β |1⟩ redundantly across three physical qubits:

|ψ_L⟩ = α |000⟩ + β |111⟩.

Suppose a Markovian channel flips at most one qubit independently with probability p (Kraus operators K₀ = √(1 − p) I, K₁ = √p X₁, K₂ = √p X₂, K₃ = √p X₃). Examine the four corrupted states:
- No error (I): α |000⟩ + β |111⟩.
- Flip on qubit 1 (X₁): α |100⟩ + β |011⟩.
- Flip on qubit 2 (X₂): α |010⟩ + β |101⟩.
- Flip on qubit 3 (X₃): α |001⟩ + β |110⟩.

All four two-dimensional subspaces are mutually orthogonal. Measure the two commuting Hermitian parity *stabilizers* S₁ = Z₁ Z₂ and S₂ = Z₂ Z₃ via ancilla qubits (never measuring Z₁, Z₂, or Z₃ individually):
- (s₁, s₂) = (+1, +1) on both |000⟩ and |111⟩: apply I.
- (s₁, s₂) = (−1, +1) on both |100⟩ and |011⟩: apply X₁ to restore |ψ_L⟩.
- (s₁, s₂) = (−1, −1) on both |010⟩ and |101⟩: apply X₂ to restore |ψ_L⟩.
- (s₁, s₂) = (+1, −1) on both |001⟩ and |110⟩: apply X₃ to restore |ψ_L⟩.

Because both basis states inside each error subspace share the identical eigenvalue pair (s₁, s₂), the measurement projects only the discrete *error channel*, leaving the superposition α |000⟩ + β |111⟩ untouched. An uncorrectable logical error occurs only when two or three qubits flip simultaneously, with probability P_fail = 3 p² (1 − p) + p³ = 3 p² − 2 p³. Whenever p < ½ (breakeven), encoding strictly lowers logical error probability from p to 3 p².

What about phase-flip errors Z? Applying a Hadamard gate H to every qubit rotates Z = H X H into X, so encoding |±_L⟩ = |±±±⟩ (where |±⟩ = (|0⟩ ± |1⟩) / √2) and measuring X₁ X₂ and X₂ X₃ detects and repairs any single phase flip identically. Concatenating the two layers produces Shor's nine-qubit code,

|0_L⟩ = 2^{−3/2} (|000⟩ + |111⟩)^⊗3,   |1_L⟩ = 2^{−3/2} (|000⟩ − |111⟩)^⊗3.

Because {I, X, Y, Z} forms a complete linear basis for all 2 × 2 operators (with Y = i X Z), correcting every single-qubit X and Z error automatically discretizes and corrects *any* continuous single-qubit Lindblad error—spontaneous emission, dephasing, and coherent rotation drift alike.
:::

::: sim
The arbitrary-dimension pure-Python GKSL solver `LindbladSolver` lives in `simulation/solvers/lindblad.py`. Run `worlds/general/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene` to verify exact trace preservation (|Tr ρ − 1| < 10⁻¹²), purity decay, von Neumann entropy growth, and Bloch-sphere evolution across relaxation, dephasing, and Rabi drive regimes. Paired multi-physics quantum showcases live in `worlds/films/OPUS_ACT1_QUANTUM_GPE_LINDBLAD.scene` and `worlds/films/SUPERFLUID_VORTEX_AND_QUBIT_ECHO.scene`.
:::

Environmental entanglement turns closed unitary evolution into an effective classical arrow at macroscopic scales without adding any ad-hoc collapse postulate to Schrödinger's equation, while stabilizer codes prove that coherence can be defended arbitrarily long below the physical error threshold.

One final arena remains where entanglement, horizons, and thermodynamic entropy meet at the boundary of known physics. If tracing out a laboratory bath turns a pure quantum state into a thermal mixed state, what happens when the inaccessible "bath" is the interior hidden behind a black hole's event horizon? Chapter 42 confronts black-hole thermodynamics, Hawking radiation, and the numerical-relativity breakthrough required to simulate colliding black holes from first principles.

## Problems

::: problem ch41-p1 derivation
Compute tr(dρ / dt) directly from the GKSL Lindblad equation {{num:eq:lindblad}} using linearity and cyclic invariance tr(A B) = tr(B A) to prove d(tr ρ) / dt = 0 for arbitrary Hermitian Ĥ and arbitrary jump operators L_k.
::: shows
First, tr([Ĥ, ρ]) = tr(Ĥ ρ) − tr(ρ Ĥ) = 0. For each dissipator term, tr(L_k ρ L_k†) = tr(L_k† L_k ρ) and tr(½ {L_k† L_k, ρ}) = ½ tr(L_k† L_k ρ) + ½ tr(ρ L_k† L_k) = tr(L_k† L_k ρ), so their difference cancels identically.
:::

::: problem ch41-p2 derivation
Solve {{num:eq:bloch-eqs}} explicitly for a qubit initially in |+⟩ (s_x(0) = 1, s_y(0) = s_z(0) = 0) under pure dephasing (γ_↓ = γ_↑ = 0, γ_φ > 0) and prove that the off-diagonal coherence decays as |ρ₀₁(t)| = ½ exp(−γ_φ t) while populations ρ₀₀ = ρ₁₁ = ½ stay strictly constant.
::: shows
With γ_↓ = γ_↑ = 0, ds_z / dt = 0 ⇒ s_z(t) = 0 (ρ₀₀ = ρ₁₁ = ½). Combining s_+ = s_x + i s_y gives ds_+ / dt = (i ω − γ_φ) s_+, so s_+(t) = exp((i ω − γ_φ) t) and |ρ₀₁(t)| = ½ |s_+(t)| = ½ exp(−γ_φ t).
:::

::: problem ch41-p3 derivation
Verify explicitly that the transpose map T(ρ) = ρ^T on a single qubit is positive (it preserves every eigenvalue of ρ) yet fails complete positivity by computing the four eigenvalues of (T ⊗ I)(|Φ⁺⟩⟨Φ⁺|), where |Φ⁺⟩ = (|00⟩ + |11⟩) / √2.
::: shows
Because det(ρ^T − λ I) = det((ρ − λ I)^T) = det(ρ − λ I), T preserves eigenvalues and positivity. On |Φ⁺⟩⟨Φ⁺| = ½ (|00⟩⟨00| + |00⟩⟨11| + |11⟩⟨00| + |11⟩⟨11|), applying T to the first qubit swaps |0⟩⟨1| ↔ |1⟩⟨0|, yielding ½ (|00⟩⟨00| + |10⟩⟨01| + |01⟩⟨10| + |11⟩⟨11|) = ½ SWAP. Its symmetric triplet states have eigenvalue +½ (multiplicity 3) and its antisymmetric singlet |Ψ⁻⟩ has eigenvalue −½ < 0.
:::

::: problem ch41-p4 estimate
Using {{num:eq:cat-dec}}, estimate the decoherence time t_dec = 1 / (2 n̄ κ) for a microwave cavity cat state with photon lifetime 1 / κ = 1.0 ms and mean photon count n̄ = 5, then scale to a 1 mg harmonic pendulum of frequency 1 Hz and amplitude 1 mm oscillating in air (n̄ = E / (ħ ω), Q = ω / κ = 10⁶).
::: shows
For the cavity cat state, t_dec = 1.0 ms / 10 = 100 μs (directly observable with Rydberg atoms). For the 1 mg pendulum, E = ½ m ω² A² ≈ 2 × 10⁻⁸ J, giving n̄ ≈ 3 × 10²⁶ and t_dec ≈ 1 / (2 × 3 × 10²⁶ × 6.3 × 10⁻⁶) ≈ 3 × 10⁻²² s—immeasurably short.
:::

::: problem ch41-p5 computational
Run `worlds/general/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene` with `drive 0.0` and verify that the extracted decay rate of √(s_x² + s_y²) matches ½ γ_relax + γ_dephase to four significant digits.
::: shows
With `drive = 0`, the exact envelope decays as exp(−(0.5 * gamma_relax + gamma_dephase) * t), matching `LindbladSolver`'s RK4 step to 10⁻⁸ or better at small Δt.
:::

## Notes and references

- F. Bloch, "Nuclear Induction", *Phys. Rev.* 70, 460–474 (1946); E. M. Purcell, H. C. Torrey, and R. V. Pound, *Phys. Rev.* 69, 37–38 (1946).
- V. Gorini, A. Kossakowski, and E. C. G. Sudarshan, "Completely positive dynamical semigroups of N-level systems", *J. Math. Phys.* 17, 821–825 (1976).
- G. Lindblad, "On the generators of quantum dynamical semigroups", *Commun. Math. Phys.* 48, 119–130 (1976).
- E. Joos and H. D. Zeh, "The emergence of classical properties through interaction with the environment", *Z. Phys. B* 59, 223–243 (1985).
- M. Brune et al., "Observing the Progressive Decoherence of the 'Meter' in a Quantum Measurement", *Phys. Rev. Lett.* 77, 4887–4890 (1996).
- P. W. Shor, "Scheme for reducing decoherence in quantum computer memory", *Phys. Rev. A* 52, R2493–R2496 (1995).
- M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information* (Cambridge Univ. Press, 2010).
