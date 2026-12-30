# Condensed matter and solid-state physics

A macroscopic crystal holds roughly 10²³ atoms locked into a periodic lattice. Two collective phenomena immediately emerge from translational symmetry: lattice vibrations quantize into *phonons* whose dispersion curves bend away from the continuum wave limit near the Brillouin-zone edge, and electron wavefunctions form allowed *energy bands* separated by forbidden gaps that explain why copper conducts electricity while diamond insulates. This chapter establishes both theorems explicitly and demonstrates the discrete-to-continuum bridge quantitatively.

## Phonons and the discrete-to-continuum bridge {#sec:phonons}

Consider a one-dimensional Bravais lattice of identical masses m spaced by lattice constant a, coupled to nearest neighbors by harmonic springs of stiffness K. The displacement u_n(t) of atom n satisfies

m d²u_n / dt² = K (u_{n+1} − 2 u_n + u_{n-1}).  {#eq:chain}

Seeking a travelling normal mode u_n(t) = A exp(i (k n a − ω t)) and dividing out A exp(i(k n a − ω t)) yields

−m ω² = K (e^{i k a} − 2 + e^{−i k a}) = −4 K sin²(k a / 2),

and therefore the exact *Brillouin dispersion relation*

ω(k) = 2 √(K / m) |sin(k a / 2)|.  {#eq:brillouin}

Because replacing k → k + 2π / a leaves exp(i k n a) unchanged at every lattice site n, all physically distinct wavevectors lie inside the *first Brillouin zone* −π/a < k ≤ π/a. At long wavelengths (|k a| ≪ 1), Taylor-expanding sin(k a / 2) = (k a / 2) − (k a)³ / 48 + … recovers the non-dispersive continuum acoustic wave equation ∂²u/∂t² = c² ∂²u/∂x² with sound speed c = a √(K / m). The relative fractional dispersion error between the discrete crystal and its continuum PDE limit is

δ_disp(k) = |c k − ω(k)| / (c k) = 1 − [2 / (k a)] |sin(k a / 2)| ≈ (k a)² / 24.  {#eq:disp-err}

At the Brillouin zone boundary k = π / a, the group velocity v_g = dω/dk = a √(K/m) cos(k a / 2) vanishes identically: Bragg reflection locks the lattice vibration into a standing wave, whereas the continuum wave equation continues propagating without cutoff.

::: figure phonon-brillouin-bridge
{{svg:ch40.phonon_brillouin_dispersion}}
First Brillouin zone phonon dispersion ω(k) = 2√(K/m)|sin(ka/2)| compared with the continuum wave limit ω = c k, overlaid with live mode checks from `SpringWaveBridge`.
:::

## Bloch's theorem and electronic energy bands {#sec:bloch}

An electron moving in a crystalline ion potential satisfies V(𝐫 + 𝐑) = V(𝐫) for every Bravais lattice translation vector 𝐑. Define the unitary translation operator T_𝐑 acting on wavefunctions by (T_𝐑 ψ)(𝐫) = ψ(𝐫 + 𝐑). Because V is periodic, the Hamiltonian Ĥ = −(ħ²/(2m)) ∇² + V(𝐫) commutes with every T_𝐑, and translations commute among themselves: T_𝐑 T_{𝐑'} = T_{𝐑 + 𝐑'}.

::: proof Bloch's theorem from commuting translation operators
Because {Ĥ, T_𝐑} is a mutually commuting family of normal operators, they share a complete simultaneous eigenbasis ψ. Let T_𝐑 ψ = c(𝐑) ψ. Unitarity forces |c(𝐑)| = 1, and the group law T_𝐑 T_{𝐑'} = T_{𝐑 + 𝐑'} forces c(𝐑) c(𝐑') = c(𝐑 + 𝐑'). Expressing 𝐑 = n₁ 𝐚₁ + n₂ 𝐚₂ + n₃ 𝐚₃ in primitive lattice vectors gives c(𝐑) = exp(i 𝐤 · 𝐑) for a real crystal wavevector 𝐤 in the first Brillouin zone. Define u_𝐤(𝐫) = exp(−i 𝐤 · 𝐫) ψ_𝐤(𝐫). Then

u_𝐤(𝐫 + 𝐑) = e^{−i 𝐤 · (𝐫 + 𝐑)} ψ_𝐤(𝐫 + 𝐑) = e^{−i 𝐤 · (𝐫 + 𝐑)} e^{i 𝐤 · 𝐑} ψ_𝐤(𝐫) = u_𝐤(𝐫),

proving that every energy eigenstate of a periodic crystal has the Bloch form

ψ_{n, 𝐤}(𝐫) = e^{i 𝐤 · 𝐫} u_{n, 𝐤}(𝐫),   u_{n, 𝐤}(𝐫 + 𝐑) = u_{n, 𝐤}(𝐫).  {#eq:bloch}
:::

In the *tight-binding limit*, an electron hops between nearest-neighbor atomic orbitals |n⟩ with amplitude −t and on-site energy E₀: Ĥ = ∑_n E₀ |n⟩⟨n| − t ∑_n (|n+1⟩⟨n| + |n⟩⟨n+1|). Substituting the Bloch ansatz |ψ_k⟩ = N⁻¹/² ∑_n exp(i k n a) |n⟩ yields the exact band dispersion

E(k) = E₀ − 2 t cos(k a),  {#eq:tight-binding}

with bandwidth 4 t and effective mass at the band minimum m* = ħ² / (d²E/dk²) at k = 0, equal to ħ² / (2 t a²). In a 1D crystal with N unit cells, Pauli exclusion accommodates 2 N electrons per band (factor of 2 for spin). A monovalent metal half-fills its band and conducts freely under an infinitesimal electric field; a divalent solid fills the band completely and becomes a band insulator when the gap E_g exceeds k_B T.

## Superconductivity: Landau–Ginzburg order parameter {#sec:superconductivity}

Below a critical temperature T_c, phonon-mediated attraction binds opposite-spin, opposite-momentum electrons near the Fermi surface into Cooper pairs of charge q* = −2e that condense into a single macroscopic quantum wavefunction Ψ(𝐫). Near T_c, the Landau–Ginzburg free energy functional in a magnetic vector potential 𝐀 (𝐁 = ∇ × 𝐀) is

F[Ψ, 𝐀] = ∫ [α(T) |Ψ|² + ½ β |Ψ|⁴ + (1 / (2 m*)) |(−i ħ ∇ − q* 𝐀) Ψ|² + B² / (2 μ₀)] d³r,  {#eq:lg-free-energy}

with β > 0 and α(T) = α₀ (T − T_c). For T < T_c, α(T) < 0 shifts the minimum from Ψ = 0 to |Ψ₀|² = −α(T) / β. Varying F with respect to 𝐀 gives the London supercurrent 𝐉_s = −(q*² |Ψ₀|² / m*) 𝐀 (in London gauge ∇ · 𝐀 = 0), and taking the curl of Ampère's law produces ∇²𝐁 = λ_L⁻² 𝐁 with the *London penetration depth* λ_L = √(m* / (μ₀ q*² |Ψ₀|²)): magnetic fields are exponentially expelled from the bulk (the Meissner effect).

::: sim
The discrete-to-continuum phonon dispersion bridge `SpringWaveBridge` lives in `simulation/solvers/bridges.py`, and the nonlinear Gross–Pitaevskii condensate solver `GrossPitaevskii1D`/`2D` lives in `simulation/solvers/quantum.py`. Run `worlds/frontier/FRONTIER_BRIDGE_SPRING_WAVE.scene` and `worlds/frontier/FRONTIER_GPE_SOLITON_BEC.scene` to inspect Brillouin dispersion discrepancies and macroscopic quantum condensate dynamics directly.
:::

## Problems

1. *(Derivation)* Generalize {{num:eq:chain}} to a diatomic chain with alternating masses m₁ ≠ m₂ connected by equal springs K, and derive both the acoustic branch (ω → 0 as k → 0) and the gapped optical branch (ω(0) = √(2 K (m₁ + m₂)/(m₁ m₂))).
2. *(Estimate)* Using {{num:eq:disp-err}}, find the shortest wavelength λ / a for which a continuum wave PDE reproduces discrete lattice phase speed to better than 1%.
3. *(Derivation)* Minimize {{num:eq:lg-free-energy}} for a real 1D order parameter Ψ(x) with 𝐀 = 0 and boundary conditions Ψ(0) = 0, Ψ(∞) = Ψ₀ to show that Ψ(x) = Ψ₀ tanh(x / (√2 ξ)) where ξ = √(ħ² / (2 m* |α|)) is the coherence length.
