# Condensed matter, phase transitions, and renormalization

At the turn of the twentieth century, classical equipartition predicted that every solid should hold a constant molar heat capacity C_V = 3 R ≈ 24.94 J mol⁻¹ K⁻¹ regardless of temperature—the empirical Dulong–Petit law. Yet when Heinrich Weber measured diamond at low temperature in 1875, its heat capacity plunged toward zero; by 1911 Walther Nernst and his Berlin group had confirmed the same collapse across every metal and crystal down to liquid-hydrogen temperatures. That same year in Leiden, Heike Kamerlingh Onnes cooled purified mercury below 4.19 K and watched its electrical resistance drop abruptly from a few hundredths of an ohm to zero—an unheralded macroscopic quantum state that baffled theorists for forty-six years.

Across a century of confrontation between precision low-temperature measurements and theory, a crystal of 10²³ coupled atoms revealed two profound structural truths. First, periodic symmetry quantizes lattice vibrations into *phonons* and turns electron states into Bloch *energy bands*, explaining simultaneously why heat capacities vanish, why copper conducts, and why silicon forms a semiconductor. Second, near continuous phase transitions—whether a magnet losing its field at the Curie point or liquid helium turning superfluid at 2.1768 K—microscopic details cancel completely: fluctuations correlate across every scale, forcing physics to replace fixed-scale effective equations by Kenneth Wilson's renormalization group.

## Phonons and the discrete-to-continuum bridge {#sec:phonons}

Consider a one-dimensional Bravais lattice of identical atoms of mass m spaced by lattice constant a, linked to nearest neighbors by harmonic springs of stiffness K. Writing u_n(t) for the displacement of atom n from equilibrium gives Newton's equation for the crystal chain:

m d²u_n / dt² = K (u_{n+1} − 2 u_n + u_{n−1}).  {#eq:chain}

Seeking a travelling normal mode u_n(t) = A exp(i (k n a − ω t)) and dividing out the common phase factor yields −m ω² = K (e^{i k a} − 2 + e^{−i k a}) = −4 K sin²(k a / 2), establishing the exact *Brillouin dispersion relation*:

ω(k) = 2 √(K / m) |sin(k a / 2)|.  {#eq:brillouin}

Because shifting k → k + 2π / a leaves exp(i k n a) identical at every lattice site n, all physically distinct vibrational modes lie inside the *first Brillouin zone*, −π/a < k ≤ π/a. At long wavelengths (|k a| ≪ 1), Taylor-expanding sin(k a / 2) = (k a / 2) − (k a)³ / 48 + … recovers the non-dispersive continuum acoustic wave equation ∂²u/∂t² = c² ∂²u/∂x² of Chapter 31 with sound speed c = a √(K / m). The fractional discrepancy between the discrete atomic chain and its continuum PDE limit is

δ_disp(k) = |c k − ω(k)| / (c k) = 1 − [2 / (k a)] |sin(k a / 2)| ≈ (k a)² / 24.  {#eq:disp-err}

At the Brillouin-zone edge k = π / a, the group velocity v_g = dω/dk = a √(K / m) cos(k a / 2) vanishes completely: Bragg reflection locks the vibration into a standing wave, imposing a strict ultraviolet cutoff ω_max = 2 √(K / m) that no continuum wave equation possesses. Quantizing each normal mode as a harmonic oscillator (energy ħ ω(k) (n_k + ½)) yields *phonons*. Below the Debye temperature Θ_D = ħ ω_D / k_B, modes with ħ ω ≫ k_B T freeze out exponentially; integrating the 3D linear acoustic branch gives Debye's celebrated T³ law, C_V = (12 π⁴ / 5) R (T / Θ_D)³, resolving Nernst's low-temperature heat-capacity puzzle to better than one per cent.

::: proof Exact derivation of Debye's T³ crystal heat capacity
In a three-dimensional crystal of volume V containing N atoms (3 N vibrational modes total across one longitudinal and two transverse acoustic polarizations, approximated with effective sound speed c_s), periodic boundary conditions place modes at density V / (2π)³ in k-space. Integrating over a spherical shell of radius k = ω / c_s gives the phonon density of states

g(ω) dω = 3 · [V / (2π)³] · 4π k² dk = [3 V / (2π² c_s³)] ω² dω,   0 ≤ ω ≤ ω_D,

where the Debye cutoff frequency ω_D is fixed by preserving the exact total mode count ∫_0^{ω_D} g(ω) dω = 3 N, yielding ω_D³ = 6π² (N / V) c_s³ and g(ω) = 9 N ω² / ω_D³. Weighting each mode by the Bose–Einstein thermal energy ħ ω / (e^{ħ ω / (k_B T)} − 1) gives the total vibrational energy

U(T) = (9 N / ω_D³) ∫_0^{ω_D} [ħ ω³ / (e^{ħ ω / (k_B T)} − 1)] dω = 9 N k_B T (T / Θ_D)³ ∫_0^{Θ_D / T} [x³ / (e^x − 1)] dx,

using the dimensionless substitution x = ħ ω / (k_B T) and Θ_D = ħ ω_D / k_B.
- *High-temperature limit (T ≫ Θ_D):* x ≪ 1 across the interval, so x³ / (e^x − 1) ≈ x², ∫_0^{Θ_D/T} x² dx = ⅓ (Θ_D / T)³, giving U = 3 N k_B T and C_V = 3 N k_B = 3 R (Dulong–Petit).
- *Low-temperature limit (T ≪ Θ_D):* The upper limit Θ_D / T → ∞ with exponentially small error O(e^{−Θ_D / T}). Expand (e^x − 1)⁻¹ = ∑_{m=1}^∞ e^{−m x} and integrate term by term using ∫_0^∞ x³ e^{−m x} dx = 6 / m⁴:

  ∫_0^∞ [x³ / (e^x − 1)] dx = 6 ∑_{m=1}^∞ 1/m⁴ = 6 ζ(4) = 6 (π⁴ / 90) = π⁴ / 15.

Therefore U(T) = (3π⁴ / 5) N k_B T⁴ / Θ_D³, and differentiating with respect to T yields Debye's exact low-temperature heat capacity:

C_V = (∂U / ∂T)_V = (12 π⁴ / 5) N k_B (T / Θ_D)³.  {#eq:debye-t3}
:::

::: figure phonon-brillouin-bridge
{{svg:ch40.phonon_brillouin_dispersion}}
First Brillouin zone phonon dispersion ω(k) = 2√(K/m)|sin(ka/2)| compared with the continuum wave limit ω = c k, overlaid with live mode checks from `SpringWaveBridge`.
:::

## Bloch's theorem, energy bands, and superconductivity {#sec:bloch}

The same discrete translational symmetry dictates how electrons move through a crystal. In a periodic ion potential V(𝐫 + 𝐑) = V(𝐫) for every Bravais lattice vector 𝐑, define the unitary translation operator T_𝐑 acting by (T_𝐑 ψ)(𝐫) = ψ(𝐫 + 𝐑). Because the single-electron Hamiltonian Ĥ = −(ħ² / (2 m)) ∇² + V(𝐫) commutes with every T_𝐑, and translations commute among themselves, all share a common eigenbasis.

::: proof Bloch's theorem from commuting lattice translations
Let ψ be a simultaneous eigenstate of Ĥ and all T_𝐑 with eigenvalues T_𝐑 ψ = c(𝐑) ψ. Unitarity demands |c(𝐑)| = 1, and the composition law T_𝐑 T_{𝐑'} = T_{𝐑 + 𝐑'} forces c(𝐑) c(𝐑') = c(𝐑 + 𝐑'). Expanding 𝐑 = n₁ 𝐚₁ + n₂ 𝐚₂ + n₃ 𝐚₃ in primitive lattice vectors gives c(𝐑) = exp(i 𝐤 · 𝐑) for a real crystal wavevector 𝐤 restricted to the first Brillouin zone. Define u_𝐤(𝐫) = exp(−i 𝐤 · 𝐫) ψ_𝐤(𝐫). Then

u_𝐤(𝐫 + 𝐑) = e^{−i 𝐤 · (𝐫 + 𝐑)} ψ_𝐤(𝐫 + 𝐑) = e^{−i 𝐤 · (𝐫 + 𝐑)} e^{i 𝐤 · 𝐑} ψ_𝐤(𝐫) = u_𝐤(𝐫),

proving that every stationary electronic state in a crystal takes the Bloch form

ψ_{n, 𝐤}(𝐫) = e^{i 𝐤 · 𝐫} u_{n, 𝐤}(𝐫),   u_{n, 𝐤}(𝐫 + 𝐑) = u_{n, 𝐤}(𝐫).  {#eq:bloch}
:::

Bloch's 1928 theorem solved a paradox that had crippled Drude's classical electron gas: why can a valence electron glide past billions of tightly packed nuclei in pure copper at 4 K with a mean free path exceeding a millimetre? Because a Bloch wave is already an exact stationary eigenstate of the perfectly periodic lattice; only deviations from periodicity—thermal phonons, vacancies, or impurities—scatter it.

In the *tight-binding limit*, an electron hops between nearest-neighbor atomic orbitals |n⟩ with amplitude −t and site energy E₀: Ĥ = ∑_n E₀ |n⟩⟨n| − t ∑_n (|n+1⟩⟨n| + |n⟩⟨n+1|). Substituting the Bloch superposition |ψ_k⟩ = N⁻¹/² ∑_n exp(i k n a) |n⟩ produces the cosine energy band

E(k) = E₀ − 2 t cos(k a),  {#eq:tight-binding}

spanning bandwidth 4 t with effective mass m* = ħ² / (2 t a²) near k = 0. Counting spin degeneracy (two states per k-value) fills each band with 2 N electrons. A monovalent metal leaves its band half-full, enabling empty states infinitesimally above the Fermi level to carry current; a divalent solid fills the band completely, turning into an insulator whenever the Bragg gap E_g exceeds k_B T.

For metals cooled near absolute zero, however, even weak phonon-mediated attraction reshapes the Fermi sea. Following Kamerlingh Onnes's 1911 discovery of zero resistance in mercury, Walther Meissner and Robert Ochsenfeld showed in 1933 that a superconductor is more than a perfect conductor: it actively *expels* magnetic flux from its interior during cooling across T_c. Before the microscopic Bardeen–Cooper–Schrieffer pairing theory arrived in 1957, Vitaly Ginzburg and Lev Landau (1950) wrote down the macroscopic free-energy functional for a complex order parameter Ψ(𝐫) (later identified as the Cooper-pair condensate wavefunction of charge q* = −2 e):

F[Ψ, 𝐀] = ∫ [α(T) |Ψ|² + ½ β |Ψ|⁴ + (1 / (2 m*)) |(−i ħ ∇ − q* 𝐀) Ψ|² + B² / (2 μ₀)] d³r,  {#eq:lg-free-energy}

with β > 0 and α(T) = α₀ (T − T_c). For T < T_c, α(T) < 0 shifts the equilibrium minimum from Ψ = 0 to |Ψ₀|² = −α(T) / β. Varying F with respect to 𝐀 gives the London supercurrent 𝐉_s = −(q*² |Ψ₀|² / m*) 𝐀 (in London gauge ∇ · 𝐀 = 0). Taking the curl of Ampère's law ∇ × 𝐁 = μ₀ 𝐉_s produces ∇²𝐁 = λ_L⁻² 𝐁 with the *London penetration depth*

λ_L = √(m* / (μ₀ q*² |Ψ₀|²)),

forcing magnetic fields to decay exponentially into the bulk—the Meissner effect emerging directly from broken U(1) gauge symmetry.

::: example ch40-ex1 Brillouin dispersion error and London penetration depth
1. Continuum wave accuracy in a crystal: From {{num:eq:disp-err}}, demanding fractional error δ_disp ≈ (k a)² / 24 < 0.01 requires k a < √0.24 = 0.490 rad, or wavelength λ / a = 2π / (k a) > 12.8 lattice spacings. Shorter acoustic waves feel atomic discreteness directly and require the full Brillouin branch {{num:eq:brillouin}}.
2. Tin superconductor penetration depth: With Cooper-pair density |Ψ₀|² ≈ 1.8 × 10²⁸ m⁻³, effective mass m* = 2 m_e = 1.822 × 10⁻³⁰ kg, and q* = −2 e = −3.204 × 10⁻¹⁹ C, London's formula yields λ_L = √(1.822 × 10⁻³⁰ / (1.257 × 10⁻⁶ × 1.027 × 10⁻³⁷ × 1.8 × 10²⁸)) ≈ 28 nm, setting the microscopic skin thickness across which supercurrents screen out an external magnetic field.
:::

## Critical phenomena and Onsager's exact Ising solution {#sec:ising-transfer}

The Ginzburg–Landau functional treats Ψ(𝐫) as a smooth average value, ignoring thermal fluctuations δΨ(𝐫) about its minimum. Away from T_c that saddle-point approximation works superbly. Right near a continuous phase transition—water at its critical opalescence point, iron at its Curie temperature, or liquid ⁴He at its lambda cusp T_λ = 2.1768 K—the correlation length ξ ∼ |T − T_c|⁻ᵛ diverges to macroscopic size, and fluctuations across every length scale shatter naive mean-field predictions.

To see the breakdown cleanly, assign a binary spin s_i ∈ {−1, +1} to every site of a d-dimensional hypercubic lattice with ferromagnetic nearest-neighbor coupling J > 0 and magnetic field h:

H[s] = −J ∑_{⟨i,j⟩} s_i s_j − h ∑_i s_i,   Z = ∑_s exp(−β H[s]).  {#eq:ising-ham}

In one dimension on a periodic ring of N sites, Z_N factors exactly into the trace of the N-th power of a 2 × 2 *transfer matrix* T(s, s') = exp(β J s s' + ½ β h (s + s')), yielding Z_N = λ₊^N + λ₋^N with eigenvalues

λ_± = e^{β J} cosh(β h) ± √(e^{2 β J} sinh²(β h) + e^{−2 β J}).

At zero field (h = 0), λ₊ = 2 cosh(β J) strictly exceeds λ₋ = 2 sinh(β J) at every finite temperature T > 0. The free energy per spin f = −(1 / β) ln(2 cosh(β J)) stays analytic everywhere, proving that a 1D chain with short-range forces cannot sustain a finite-temperature phase transition; its spin correlations decay exponentially over correlation length ξ = a / ln(coth(β J)).

The same 1D chain furnishes the simplest exact realization of real-space *renormalization-group decimation* (Kadanoff 1966): write K = β J and sum Z = ∑ exp(K ∑_n s_n s_{n+1}) over every odd-numbered spin s_{2j+1} = ±1 while holding the even spins s_{2j}, s_{2j+2} fixed. For each odd spin,

∑_{s_{2j+1} = ±1} exp[K s_{2j+1} (s_{2j} + s_{2j+2})] = 2 cosh[K (s_{2j} + s_{2j+2})] = C(K) exp(K' s_{2j} s_{2j+2}).

Matching both possible cases (s_{2j} = s_{2j+2} gives 2 cosh(2 K) = C e^{K'}; s_{2j} = −s_{2j+2} gives 2 = C e^{−K'}) and dividing eliminates C immediately:

e^{2 K'} = cosh(2 K)   ⟹   K' = ½ ln cosh(2 K),   tanh K' = tanh² K.  {#eq:ising-1d-rg}

Doubling the lattice spacing (b = 2) maps every finite coupling 0 < K < ∞ strictly downward (since tanh² K < tanh K < 1) toward the high-temperature disordered fixed point K* = 0; only the zero-temperature ordered state K* = ∞ is an unstable fixed point, confirming dynamically why 1D Ising spins order only at T = 0.

In two dimensions, physicists long assumed mean-field theory would fix the magnetization exponent at β_MF = ½. In 1944, Lars Onsager stunned statistical mechanics by solving the 2D zero-field Ising model analytically, pinpointing the exact critical coupling sinh(2 β_c J) = 1 (β_c J = ½ ln(1 + √2) ≈ 0.440 687) and establishing the spontaneous magnetization law

⟨|M|⟩ = (1 − sinh⁻⁴(2 β J))^{1/8}   (β > β_c),  {#eq:onsager}

whose exponent β_mag = ⅛ lies far below the mean-field value ½. Experiment backed Onsager decisively: precision measurements on uniaxial magnets, binary fluid mixtures, and Lipa et al.'s (2003) microgravity Space Shuttle measurement of the ⁴He specific-heat cusp (α = −0.0127 ± 0.0003) confirmed non-mean-field exponents that depend solely on spatial dimension d and order-parameter symmetry—never on microscopic lattice chemistry.

::: figure ising-onsager-mc
{{svg:ch41.ising_phase_transition}}
Spontaneous magnetization ⟨|M|⟩ of the 2D square-lattice Ising model: Onsager's exact thermodynamic limit {{num:eq:onsager}} compared against finite-size 10 × 10 Metropolis Monte Carlo runs from `LatticeFieldBridge`, showing finite-size rounding near β_c ≈ 0.441.
:::

## Wilson's momentum-shell renormalization group {#sec:wilson-rg}

Why do boiling water, a uniaxial crystal magnet, and a binary alloy share the exact same critical exponents to four significant figures? Coarse-graining spins over blocks of side b a (with a ≪ b a ≪ ξ) washes away atomic detail and produces a continuum Euclidean Landau–Ginzburg–Wilson φ⁴ field theory:

S_E[φ] = ∫ d^d x [½ (∇φ)² + ½ r φ² + (u / 4!) φ⁴ − h φ],   Z = ∫ Dφ exp(−S_E[φ]).  {#eq:phi4-action}

At the saddle point (mean-field theory), r φ + (u/6) φ³ = 0 gives φ₀² = −6 r / u ∼ |r| for r < 0 (β_MF = ½, ν_MF = ½). To test when fluctuations overwhelm that saddle point, compute the variance ⟨(δφ)²⟩ integrated over a correlation volume ξ^d using the Gaussian propagator G(𝐪) = (q² + r)⁻¹ (the *Ginzburg criterion*):

⟨(δφ)²⟩ ∼ ∫^{ξ⁻¹} d^d q / (q² + ξ⁻²) ∼ ξ^{2 − d} ∼ |r|^{(d − 2)/2}   ⇒   ⟨(δφ)²⟩ / φ₀² ∼ u |r|^{(d − 4)/2}.

Whenever the spatial dimension falls below the *upper critical dimension* d_c = 4, that fluctuation ratio diverges as r → 0, invalidating mean-field theory in both d = 2 and d = 3.

Kenneth Wilson (1971) resolved the divergence by turning scale change itself into a dynamical flow. Split the Fourier modes of φ(𝐪) (|𝐪| < Λ) into slow modes φ_<(𝐪) (|𝐪| < Λ / b, b > 1) and fast modes φ_>(𝐪) (Λ / b < |𝐪| < Λ), integrate out the fast shell, and rescale lengths 𝐱' = 𝐱 / b and fields φ'(𝐱') = b^{(d − 2 + η)/2} φ_<(𝐱) to keep the kinetic term fixed. Repeatedly zooming out moves the theory's parameters along trajectories in coupling space; universal critical exponents are read directly from the eigenvalues of the linearized flow at the infrared *fixed point*.

::: proof One-loop RG flow and the Wilson–Fisher fixed point in d = 4 − ε
Under tree-level rescaling (b = e^{δℓ}), dimensional analysis scales r' = b² r and u' = b^{4 − d} u = b^ε u, where ε = 4 − d. Expanding exp(−S_int) to second order in u and contracting fast propagators G_>(𝐪) = (q² + r)⁻¹ across the thin momentum shell Λ / b < |𝐪| < Λ introduces the angular shell factor K_d = S_d / (2π)^d (with S_d the unit-sphere area in d dimensions), producing the one-loop renormalization-group flow equations:

dr / dℓ = 2 r + ½ K_d Λ^d u / (Λ² + r),

du / dℓ = ε u − (3 / 2) K_d Λ^d u² / (Λ² + r)².  {#eq:wilson-fisher}

For d > 4 (ε < 0), u flows straight to zero at the *Gaussian fixed point* (r* = 0, u* = 0), confirming why mean-field exponents hold strictly above four dimensions. For d < 4 (ε > 0), the Gaussian fixed point turns unstable along u, and the flow drives every system—regardless of its microscopic bare coupling u₀ > 0—toward the unique *Wilson–Fisher fixed point*:

u* = 2 ε / (3 K₄) + O(ε²),   r* = −(ε / 6) Λ² + O(ε²).

Linearizing {{num:eq:wilson-fisher}} around (r*, u*) yields the relevant thermal eigenvalue y_t = 2 − ε / 3 + O(ε²) and the irrelevant coupling eigenvalue y_u = −ε + O(ε²). Because ξ diverges as |r − r*|^(−1/y_t), the correlation-length exponent becomes

ν = 1 / y_t = ½ + ε / 12 + O(ε²).

Setting ε = 1 (d = 3) already shifts ν from the mean-field 0.500 to 0.583, approaching the measured and conformal-bootstrap 3D Ising value ν = 0.629 97; higher-loop ε-expansions match experiment to four significant figures.
:::

## From crystals to open quantum matter {#sec:condensed-close}

::: sim
The discrete-to-continuum phonon dispersion bridge `SpringWaveBridge` and the Ising/RG bridge `LatticeFieldBridge` live in `simulation/solvers/bridges.py`. Nonlinear Gross–Pitaevskii condensates live in `simulation/solvers/quantum.py`, and Euclidean φ⁴ lattice sampling (`FieldEnsemble`) lives in `simulation/solvers/field_ensemble.py`. Representative runs include `worlds/frontier/FRONTIER_BRIDGE_SPRING_WAVE.scene`, `worlds/frontier/FRONTIER_GPE_SOLITON_BEC.scene`, `worlds/frontier/FRONTIER_EUCLIDEAN_PHI4_LATTICE.scene`, and `worlds/frontier/FRONTIER_Z2_ISING_GAUGE_PLAQUETTE.scene`.
:::

Lattice phonons, Bloch bands, Meissner screening, and Wilson's fixed point share a single moral: the right variables at large scale rarely resemble the bare coordinates at small scale, and the renormalization group tells us precisely which microscopic details survive and which evaporate. Yet every quantum condensate and lattice Hamiltonian in this chapter has still been treated either in perfect thermal equilibrium or under closed unitary evolution. Real quantum devices—nuclear spins in a spectrometer, atoms inside a mirrored cavity, or superconducting qubits on a silicon wafer—sit immersed in thermal baths that continuously leak phase information and destroy superpositions. Chapter 41 develops the exact mathematics of open quantum systems and decoherence.

## Problems

::: problem ch40-p1 derivation
Generalize the monatomic lattice chain {{num:eq:chain}} to a diatomic crystal with alternating masses m₁ ≠ m₂ linked by equal springs K at spacing a, and derive both the gapless acoustic branch (ω → 0 as k → 0) and the gapped optical branch (ω(0) = √(2 K (m₁ + m₂) / (m₁ m₂))).
::: shows
Writing u_n and v_n for the two sublattices gives a 2 × 2 eigenvalue problem whose determinant yields m₁ m₂ ω⁴ − 2 K (m₁ + m₂) ω² + 4 K² sin²(k a) = 0, splitting into ω_±² = K (1/m₁ + 1/m₂) ± K √((1/m₁ + 1/m₂)² − 4 sin²(k a) / (m₁ m₂)).
:::

::: problem ch40-p2 derivation
Minimize the 1D Ginzburg–Landau free energy {{num:eq:lg-free-energy}} for a real order parameter Ψ(x) in zero magnetic field (𝐀 = 0) with boundary conditions Ψ(0) = 0 and Ψ(∞) = Ψ₀ = √(−α / β) to prove that Ψ(x) = Ψ₀ tanh(x / (√2 ξ)), where ξ = √(ħ² / (2 m* |α|)) is the coherence length.
::: shows
The Euler–Lagrange equation −ξ² f'' − f + f³ = 0 (with f = Ψ / Ψ₀) admits the first integral ξ² (f')² = ½ (1 − f²)², which integrates directly to f(x) = tanh(x / (√2 ξ)).
:::

::: problem ch40-p3 derivation
For the 1D zero-field Ising ring {{num:eq:ising-ham}}, prove that the two-point spin correlation function equals ⟨s₀ s_r⟩ = (λ₋ / λ₊)^r = (tanh(β J))^r in the thermodynamic limit N → ∞, and verify that ξ = −a / ln(tanh(β J)) diverges only as T → 0.
::: shows
Inserting σ_z = diag(1, −1) at sites 0 and r gives ⟨s₀ s_r⟩ = tr(σ_z T^r σ_z T^{N−r}) / tr(T^N). In the eigenbasis of T, σ_z flips the even and odd eigenvectors, so taking N → ∞ leaves (λ₋ / λ₊)^r = (tanh(β J))^r.
:::

::: problem ch40-p4 computational
Use `LatticeFieldBridge` at lattice sizes L = 6, 10, and 14 across β ∈ [0.35, 0.55] to measure the rounding of the magnetization curve ⟨|M|⟩ around Onsager's exact critical coupling β_c = 0.440 687.
::: shows
Increasing L sharpens the drop of ⟨|M|⟩ above T_c and pulls the finite-size inflection point steadily closer to β_c = 0.440 687.
:::

## Notes and references

- F. Bloch, "Über die Quantenmechanik der Elektronen in Kristallgittern", *Z. Phys.* 52, 555–600 (1928).
- L. Onsager, "Crystal Statistics. I. A Two-Dimensional Model with an Order-Disorder Transition", *Phys. Rev.* 65, 117–149 (1944).
- V. L. Ginzburg and L. D. Landau, "On the Theory of Superconductivity", *Zh. Eksp. Teor. Fiz.* 20, 1064–1082 (1950).
- K. G. Wilson, "Renormalization Group and Critical Phenomena. I & II", *Phys. Rev. B* 4, 3174–3205 (1971).
- J. A. Lipa et al., "Specific heat of liquid helium in zero gravity very near the lambda point", *Phys. Rev. B* 68, 174518 (2003).
