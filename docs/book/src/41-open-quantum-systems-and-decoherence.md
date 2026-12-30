# Open quantum systems and decoherence

In 1946, independently at Stanford and Harvard, Felix Bloch and Edward Purcell coaxed nuclear spins inside bulk water and paraffin into precessing coherently inside a radio-frequency coil—the birth of nuclear magnetic resonance (NMR). Unitary Schrödinger evolution predicted that once tipped into the transverse plane, a spin superposition should precess forever without shrinking. Real signals decayed on two sharply distinct timescales: longitudinal population relaxed back toward thermal equilibrium at rate 1 / T₁, while transverse phase coherence vanished faster at rate 1 / T₂ ≤ 1 / (2 T₁) + 1 / T_φ. Half a century later, in 1996, Serge Haroche's Paris group trapped a mesoscopic superposition of coherent microwave photons inside a superconducting cavity and watched its interference fringes fade in real time—directly proportional to the average photon count n̄ leaking out into the cavity walls.

Closed quantum mechanics assumes a universe containing nothing except the system under study. No real atom, qubit, or molecule enjoys that isolation. Coupling a quantum system S to an uncontrolled bath E entangles the two; once environmental degrees of freedom go unobserved, tracing them out converts a pure vector |ψ⟩ into a mixed *density operator* ρ_S, turns reversible Schrödinger evolution into an irreversible Markovian master equation, and explains simultaneously how NMR signals decay, why macroscopic superpositions evaporate in fractions of a second, and what error-correction threshold a real quantum computer must clear to fight decoherence back.

## Density operators, purity, and entanglement entropy {#sec:density-matrix}

A classical statistical mixture of pure states {|ψ_k⟩} prepared with probabilities p_k ≥ 0 (∑_k p_k = 1)—or equivalently a subsystem of a larger entangled state—is fully characterized by the *density operator*

ρ = ∑_k p_k |ψ_k⟩⟨ψ_k|.  {#eq:rho-def}

Every physical density operator obeys three defining axioms:
1. Hermiticity: ρ† = ρ, guaranteeing real eigenvalues and real expectation values.
2. Unit trace: tr ρ = 1, enforcing total probability unity.
3. Positive semidefiniteness: ⟨φ| ρ |φ⟩ ≥ 0 for every state |φ⟩, ensuring non-negative measurement probabilities.

For any observable Ô, Born's rule takes the basis-independent trace form

⟨Ô⟩ = ∑_k p_k ⟨ψ_k| Ô |ψ_k⟩ = tr(Ô ρ).  {#eq:born-trace}

How does a density matrix distinguish a genuine quantum *superposition* from a classical coin-flip *mixture*? Consider a spin-½ qubit in the diagonal state |+⟩ = (|0⟩ + |1⟩) / √2 versus an equal classical mixture of |0⟩ and |1⟩:

ρ_pure = |+⟩⟨+| = ((½, ½), (½, ½)),   ρ_mix = ½ |0⟩⟨0| + ½ |1⟩⟨1| = ((½, 0), (0, ½)).

Both give identical probabilities (½, ½) when measured along σ_z, yet ρ_pure carries non-zero *off-diagonal coherences* ρ₀₁ = ρ₁₀ = ½ that produce 100% visibility when measured along σ_x, whereas ρ_mix gives complete randomness along every axis. Two scalar invariants quantify that loss of purity:
- The *purity* P(ρ) = tr(ρ²) lies in [1/d, 1] for a d-dimensional Hilbert space, reaching P = 1 if and only if ρ is a pure projector (ρ² = ρ), and P = 1/d for the maximally mixed state I / d.
- The *von Neumann entropy* S(ρ) = −tr(ρ ln ρ) = −∑_j λ_j ln λ_j (summing over the eigenvalues {λ_j} of ρ) vanishes for every pure state and peaks at ln d for I / d.

When a bipartite pure state |Ψ⟩ lives on H_A ⊗ H_B, an observer restricted to subsystem A computes expectations of Ô_A ⊗ I_B via the *partial trace* ρ_A = tr_B(|Ψ⟩⟨Ψ|). By the Schmidt decomposition |Ψ⟩ = ∑_k √p_k |a_k⟩ ⊗ |b_k⟩, both reduced states ρ_A and ρ_B share the exact same nonzero eigenvalues {p_k}. Thus a pure whole can have mixed parts: for a Bell singlet |Ψ⁻⟩ = (|↑↓⟩ − |↓↑⟩) / √2, the global entropy is S(|Ψ⁻⟩⟨Ψ⁻|) = 0, while each individual electron sits in the maximally mixed state ρ_A = ½ I₂ with entanglement entropy S(ρ_A) = ln 2.

::: example ch41-ex1 Coherence, purity, and entropy across partial dephasing
Take a qubit initially in |+⟩ whose off-diagonal entries decay by a factor v ∈ [0, 1]: ρ(v) = ½ ((1, v), (v, 1)). Its eigenvalues are λ_± = ½ (1 ± v). Therefore:
- Purity: P(v) = λ₊² + λ₋² = ½ (1 + v²), falling smoothly from 1 (v = 1) to ½ (v = 0).
- von Neumann entropy: S(v) = −λ₊ ln λ₊ − λ₋ ln λ₋, rising monotonically from 0 to ln 2 = 0.6931 nats.
- Fringe visibility along σ_x: ⟨σ_x⟩ = tr(σ_x ρ) = v.

At v = 0.5 (half coherence remaining), purity has already dropped to P = 0.625 and entropy has climbed to S = 0.562 nats—81% of its maximum mixedness.
:::

## Kraus operators and the GKSL Lindblad master equation {#sec:lindblad}

Let a system S start uncorrelated with its environment E in the product state ρ_S(0) ⊗ |e₀⟩⟨e₀|, and let the combined universe evolve unitarily under U(t) = exp(−i Ĥ_tot t / ħ). Tracing out the environment in any orthonormal basis {|e_k⟩} yields a linear map E_t: ρ_S(0) ↦ ρ_S(t) in *Kraus operator-sum form*:

ρ_S(t) = tr_E [U(t) (ρ_S(0) ⊗ |e₀⟩⟨e₀|) U†(t)] = ∑_k K_k(t) ρ_S(0) K_k†(t),   ∑_k K_k† K_k = I,  {#eq:kraus}

where K_k(t) = ⟨e_k| U(t) |e₀⟩ acts exclusively on S. Every map of the form {{num:eq:kraus}} is *completely positive* (it keeps ρ positive even when S is entangled with an untouched spectator system R) and *trace preserving* (tr E_t(ρ) = tr(∑ K_k† K_k ρ) = tr ρ).

When the bath's correlation time τ_E is far shorter than the system's relaxation time τ_S (a memoryless or *Markovian* environment), the evolution composes as a semigroup E_{t+dt} = E_{dt} ∘ E_t. In 1976, Vittorio Gorini, Andrzej Kossakowski, E. C. G. Sudarshan, and independently Göran Lindblad determined the most general differential generator that guarantees complete positivity and trace preservation for all times.

::: proof Derivation of the GKSL Lindblad master equation from Kraus maps
Consider an infinitesimal Markovian step ρ(t + dt) = ∑_{k=0}^M K_k(dt) ρ(t) K_k†(dt) that approaches the identity map ρ(t) as dt → 0. Without loss of generality, take K₀ to contain the identity and expand K₀ and the remaining jump operators K_k (k ≥ 1) to order dt:

K₀ = I + (−i Ĥ / ħ + G) dt + O(dt²),   K_k = √(γ_k dt) L_k + O(dt^{3/2})   (k ≥ 1),

where Ĥ = Ĥ† and G = G† are Hermitian operators (any general operator splits uniquely into Hermitian and anti-Hermitian parts) and γ_k ≥ 0 are real non-negative decay rates. Enforce trace preservation ∑_{k=0}^M K_k† K_k = I:

K₀† K₀ = (I + (i Ĥ / ħ + G) dt)(I + (−i Ĥ / ħ + G) dt) = I + 2 G dt + O(dt²),

∑_{k ≥ 1} K_k† K_k = (∑_{k ≥ 1} γ_k L_k† L_k) dt + O(dt²).

The Hamiltonian terms ±i Ĥ / ħ cancel identically inside K₀† K₀. Setting the order-dt coefficient to zero determines G uniquely:

2 G + ∑_{k ≥ 1} γ_k L_k† L_k = 0   ⇒   G = −½ ∑_{k ≥ 1} γ_k L_k† L_k.

Now substitute K₀, K₀†, and K_k back into the evolution map:

ρ(t + dt) = ρ + (−i / ħ) [Ĥ, ρ] dt + {G, ρ} dt + ∑_{k ≥ 1} γ_k L_k ρ L_k† dt + O(dt²).

Insert G = −½ ∑ γ_k L_k† L_k, subtract ρ, divide by dt, and take dt → 0 to obtain the *GKSL Lindblad master equation*:

dρ / dt = −(i / ħ) [Ĥ, ρ] + ∑_k γ_k (L_k ρ L_k† − ½ {L_k† L_k, ρ}).  {#eq:lindblad}

The first term generates coherent unitary evolution; the second (the *dissipator*) splits cleanly into a *quantum jump* term L_k ρ L_k† feeding population into target states and an anti-commutator term −½ {L_k† L_k, ρ} damping amplitudes out of source states so that tr(dρ/dt) = 0 identically.
:::

## Bloch-sphere decoherence: T₁ relaxation, T₂ dephasing, and cat states {#sec:bloch-decoherence}

For a single two-level qubit (a spin-½ electron, a trapped ion, or a transmon superconducting circuit), every Hermitian unit-trace 2 × 2 matrix maps one-to-one onto a point inside the unit *Bloch ball* |𝐬| ≤ 1:

ρ = ½ (I + s_x σ_x + s_y σ_y + s_z σ_z),   P(ρ) = ½ (1 + |𝐬|²).  {#eq:bloch-rho}

Pure states lie on the outer unit sphere (|𝐬| = 1); mixed states live inside the interior; the maximally mixed state sits at the origin 𝐬 = 0. Take a qubit with precession Hamiltonian Ĥ = ½ ħ ω σ_z coupled to two independent Markovian channels:
1. Energy relaxation (spontaneous emission into a zero-temperature bath): jump operator L₁ = σ_− = |1⟩⟨0| (with L₁† L₁ = |0⟩⟨0| = ½(I + σ_z)) at rate γ₁ = 1 / T₁.
2. Pure dephasing (elastic random phase kicks from bath fluctuations that exchange zero energy): jump operator L₂ = σ_z (with L₂† L₂ = I) at rate ½ γ_φ.

Evaluating tr(σ_j dρ/dt) from {{num:eq:lindblad}} component by component produces the exact *optical Bloch equations*:

ds_x / dt = −ω s_y − (γ₁ / 2 + γ_φ) s_x,

ds_y / dt = +ω s_x − (γ₁ / 2 + γ_φ) s_y,

ds_z / dt = −γ₁ (s_z + 1).  {#eq:bloch-eqs}

Here s_z relaxes exponentially toward the ground state s_z = −1 at rate 1 / T₁ = γ₁, while the transverse coherence vector √(s_x² + s_y²) spirals inward at the total transverse decoherence rate

1 / T₂ = 1 / (2 T₁) + γ_φ.  {#eq:t2-bound}

Even when elastic dephasing vanishes completely (γ_φ = 0), spontaneous emission still bounds coherence time strictly by T₂ ≤ 2 T₁—the exact identity confirmed across NMR, MRI, trapped-ion clocks, and superconducting qubits.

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

What happens when the same master equation acts on a *mesoscopic* superposition rather than a single qubit? In a damped harmonic oscillator of damping rate κ (jump operator L = â, γ = κ) prepared in a Schrödinger-cat superposition |ψ_cat⟩ ∝ |+α⟩ + |−α⟩ of two coherent states separated by distance Δx ∝ 2 |α| (with mean photon number n̄ = |α|²), a single photon leaking out into the environment reveals which branch the cavity held. Evaluating the dissipator on the off-diagonal interference term |+α⟩⟨−α| gives an effective decoherence rate

Γ_dec = 2 n̄ κ.  {#eq:cat-dec}

The identical quadratic scaling governs a free particle of mass m moving through a dilute gas or black-body radiation bath (Joos–Zeh / Caldeira–Leggett collisional decoherence). Expanding the Lindblad jump operator for momentum kicks 𝐪 (L_𝐪 = e^{i 𝐪 · 𝐱̂ / ħ}) in the small-recoil limit |𝐪 · (𝐱 − 𝐱')| ≪ ħ gives e^{i 𝐪 · (𝐱 − 𝐱')/ħ} − 1 ≈ i 𝐪 · (𝐱 − 𝐱')/ħ − ½ (𝐪 · (𝐱 − 𝐱')/ħ)². Averaging isotropically over incident bath particles kills the linear term and leaves the exact position-space master equation

∂_t ρ(x, x', t) = −(i / ħ) ⟨x| [Ĥ, ρ] |x'⟩ − Λ (x − x')² ρ(x, x', t),  {#eq:collisional-dec}

where the localization rate Λ = (k_eff² / 3) Γ_scat combines the total scattering rate Γ_scat with the squared momentum transfer k_eff². Off-diagonal spatial coherence between two wavepacket branches separated by Δx = |x − x'| collapses exponentially as exp(−Λ (Δx)² t). For a 10 μm dust grain at room temperature (300 K) sitting even in empty intergalactic space bathed only by the 2.725 K cosmic microwave background, Λ ≈ 10⁶ m⁻² s⁻¹ destroys a 10 μm superposition in milliseconds; in ordinary laboratory air, Λ ≈ 10³⁶ m⁻² s⁻¹ erases the same superposition in 10⁻²⁶ s.

In 1996, Serge Haroche, Michel Brune, and Jean-Michel Raimond prepared exactly such mesoscopic microwave cats inside a high-Q niobium resonator in Paris and sent pairs of Rydberg rubidium atoms through the cavity to probe interference contrast versus delay time. As n̄ grew from 0 to 10 photons, coherence vanished faster and faster in exact agreement with {{num:eq:cat-dec}}—demonstrating quantitatively why an everyday dust grain (n̄ ∼ 10²⁰) loses all quantum interference faster than light can cross an atomic nucleus.

## Decoherence and quantum error correction {#sec:open-close}

Equation {{num:eq:cat-dec}} poses a formidable challenge for any quantum processor. If a single photon or phonon escaping into a bath projects a superposition into a classical mixture, no raw physical qubit can hold arbitrary quantum coherence for millions of gate cycles. In 1995 Peter Shor and Andrew Steane showed how to defeat decoherence without cloning unknown states (which linearity forbids) and without reading the logical state directly: encode one logical qubit inside a collective entangled subspace of multiple physical qubits, measure only *parity syndromes* that reveal which error occurred while revealing zero information about the encoded amplitudes (α, β), and apply a targeted recovery gate.

::: proof Three-qubit bit-flip error correction without measuring the logical state
Encode an arbitrary single-qubit state α |0⟩ + β |1⟩ redundantly across three physical qubits:

|ψ_L⟩ = α |000⟩ + β |111⟩.

Suppose a Markovian environment flips at most one qubit with independent probability p (Kraus operators K₀ = √(1 − p) I, K₁ = √p X₁, K₂ = √p X₂, K₃ = √p X₃). Check the corrupted states:
- No error (I): α |000⟩ + β |111⟩.
- Flip on qubit 1 (X₁): α |100⟩ + β |011⟩.
- Flip on qubit 2 (X₂): α |010⟩ + β |101⟩.
- Flip on qubit 3 (X₃): α |001⟩ + β |110⟩.

Notice that all four two-dimensional error subspaces are mutually orthogonal! Measure the two Hermitian parity *stabilizer* operators S₁ = Z₁ Z₂ and S₂ = Z₂ Z₃ (using ancillary qubits so neither α nor β is disturbed). Read off the eigenvalues (s₁, s₂) ∈ {+1, −1}²:
- (s₁, s₂) = (+1, +1) on both |000⟩ and |111⟩: no error; leave state untouched.
- (s₁, s₂) = (−1, +1) on both |100⟩ and |011⟩: apply X₁ to restore |ψ_L⟩.
- (s₁, s₂) = (−1, −1) on both |010⟩ and |101⟩: apply X₂ to restore |ψ_L⟩.
- (s₁, s₂) = (+1, −1) on both |001⟩ and |110⟩: apply X₃ to restore |ψ_L⟩.

Because both basis states inside each error subspace share the identical syndrome eigenvalue pair, the measurement collapses only the discrete *error channel*, never the logical superposition α |000⟩ + β |111⟩. An uncorrectable logical error occurs only when two or three qubits flip simultaneously, with probability P_fail = 3 p² (1 − p) + p³ = 3 p² − 2 p³. Whenever the physical error rate satisfies p < ½ (breakeven), encoding strictly lowers the error rate from p to 3 p². Concatenating with the Hadamard-rotated phase-flip code (the nine-qubit Shor code) or embedding stabilizers on a 2D lattice (Kitaev's surface code) corrects arbitrary single-qubit Lindblad errors—relaxation, dephasing, and coherent drift alike.
:::

::: sim
The arbitrary-dimension pure-Python GKSL solver `LindbladSolver` lives in `simulation/solvers/lindblad.py`. Run `worlds/frontier/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene` to verify exact trace preservation (|Tr ρ − 1| < 10⁻¹²), purity decay, von Neumann entropy growth, and Bloch-sphere evolution across arbitrary relaxation, dephasing, and Rabi drive regimes.
:::

Equation {{num:eq:cat-dec}} explains the classical appearance of the macroscopic world without adding any ad-hoc collapse postulate to Schrödinger's equation: environmental entanglement acts selectively, destroying superpositions between macroscopically distinct states while leaving classical pointer states intact, while stabilizer codes prove that coherence can nonetheless be defended arbitrarily long below the physical error threshold.

One last arena remains where entanglement, horizons, and thermodynamic entropy collide at the ultimate edge of known physics. If tracing out an ordinary laboratory bath turns a pure state into a thermal mixed state, what happens when the "bath" is the hidden interior behind a black hole's event horizon? Chapter 42 confronts black-hole thermodynamics, Hawking radiation, and the numerical-relativity breakthrough required to simulate colliding black holes from first principles.

## Problems

::: problem ch41-p1 derivation
Compute tr(dρ/dt) directly from the GKSL Lindblad equation {{num:eq:lindblad}} using linearity and cyclic invariance tr(A B) = tr(B A) to prove d(tr ρ)/dt = 0 for arbitrary Hermitian Ĥ and arbitrary jump operators L_k.
::: shows
First, tr([Ĥ, ρ]) = tr(Ĥ ρ) − tr(ρ Ĥ) = 0. For each dissipator term, tr(L_k ρ L_k†) = tr(L_k† L_k ρ) and tr(½ {L_k† L_k, ρ}) = ½ tr(L_k† L_k ρ) + ½ tr(ρ L_k† L_k) = tr(L_k† L_k ρ), so their difference cancels identically.
:::

::: problem ch41-p2 derivation
Solve {{num:eq:bloch-eqs}} explicitly for a qubit initially in |+⟩ (s_x(0) = 1, s_y(0) = s_z(0) = 0) under pure dephasing (γ₁ = 0, γ_φ > 0) and prove that the off-diagonal coherence decays as |ρ₀₁(t)| = ½ exp(−γ_φ t) while populations ρ₀₀ = ρ₁₁ = ½ stay strictly constant.
::: shows
With γ₁ = 0, ds_z/dt = 0 ⇒ s_z(t) = 0 (ρ₀₀ = ρ₁₁ = ½). Combining s_+ = s_x + i s_y gives ds_+/dt = (i ω − γ_φ) s_+, so s_+(t) = exp((i ω − γ_φ) t) and |ρ₀₁(t)| = ½ |s_+(t)| = ½ exp(−γ_φ t).
:::

::: problem ch41-p3 estimate
Using {{num:eq:cat-dec}}, estimate the decoherence time t_dec = 1 / (2 n̄ κ) for a microwave cavity cat state with photon lifetime 1 / κ = 1.0 ms and mean photon count n̄ = 5, then scale to a 1 mg harmonic pendulum of frequency 1 Hz and amplitude 1 mm oscillating in air (n̄ = E / (ħ ω), Q = ω / κ = 10⁶).
::: shows
For the cavity cat state, t_dec = 1.0 ms / 10 = 100 μs (directly observable with Rydberg atoms). For the 1 mg pendulum, E = ½ m ω² A² ≈ 2 × 10⁻⁸ J, giving n̄ ≈ 3 × 10²⁶ and t_dec ≈ 1 / (2 × 3 × 10²⁶ × 6.3 × 10⁻⁶) ≈ 3 × 10⁻²² s—immeasurably short.
:::

::: problem ch41-p4 computational
Run `worlds/frontier/FRONTIER_LINDBLAD_QUBIT_DECOHERENCE.scene` with `drive 0.0` and verify that the extracted decay rate of √(s_x² + s_y²) matches ½ γ_relax + γ_dephase to four significant digits.
::: shows
With `drive = 0`, the exact envelope decays as exp(−(0.5 * gamma_relax + gamma_dephase) * t), matching `LindbladSolver`'s RK4 step to 10⁻⁸ or better at small Δt.
:::

## Notes and references

- F. Bloch, "Nuclear Induction", *Phys. Rev.* 70, 460–474 (1946).
- V. Gorini, A. Kossakowski, and E. C. G. Sudarshan, "Completely positive dynamical semigroups of N-level systems", *J. Math. Phys.* 17, 821–825 (1976).
- G. Lindblad, "On the generators of quantum dynamical semigroups", *Commun. Math. Phys.* 48, 119–130 (1976).
- M. Brune et al., "Observing the Progressive Decoherence of the 'Meter' in a Quantum Measurement", *Phys. Rev. Lett.* 77, 4887–4890 (1996).
- M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information* (Cambridge Univ. Press, 2010).
