# Condensed matter, phase transitions, and renormalization

At the turn of the twentieth century, classical equipartition predicted that every solid should hold a constant molar heat capacity C_V = 3 R ≈ 24.94 J mol⁻¹ K⁻¹ regardless of temperature—the empirical Dulong–Petit law. Yet when Heinrich Weber measured diamond at low temperature in 1875, its heat capacity plunged toward zero; by 1911 Walther Nernst and his Berlin group had confirmed the same collapse across every metal and crystal down to liquid-hydrogen temperatures. That same year in Leiden, Heike Kamerlingh Onnes cooled purified mercury below 4.19 K and watched its electrical resistance drop abruptly from a few hundredths of an ohm to zero—an unheralded macroscopic quantum state that defied microscopic explanation for forty-six years.

Chapter 39 showed how long-range Coulomb coupling transforms a dilute gas of free charges into a plasma supporting collective oscillations, Alfvén waves, and shock sheets invisible to any single trajectory. Moving from a tenuous ionized gas to a dense cold crystal of 10²³ atoms in periodic order sharpens those collective laws still further. Across a century of confrontation between low-temperature measurement and theory, solids established two structural truths. First, discrete translational symmetry quantizes lattice vibrations into *phonons* and shapes electron states into Bloch *energy bands*, explaining simultaneously why heat capacities vanish, why copper conducts, why silicon acts as a semiconductor, and why superconducting rings trap magnetic flux in exact multiples of h / (2 e). Second, near continuous phase transitions—whether a magnet losing its field at the Curie point or liquid helium turning superfluid at 2.1768 K—microscopic chemistry cancels completely: fluctuations correlate across every scale, compelling physics to replace fixed-scale effective equations by Kenneth Wilson's renormalization group.

## Phonons, Einstein's cutoff, and the Debye T³ law {#sec:phonons}

Consider a one-dimensional Bravais lattice of identical atoms of mass m spaced by lattice constant a, linked to nearest neighbors by harmonic springs of stiffness K. Writing u_n(t) for the displacement of atom n from equilibrium gives Newton's equation for the crystal chain:

m d²u_n / dt² = K (u_{n+1} − 2 u_n + u_{n−1}).  {#eq:chain}

Seeking a travelling normal mode u_n(t) = A exp(i (k n a − ω t)), substituting into {{num:eq:chain}}, and dividing out the common factor A exp(i (k n a − ω t)) gives

−m ω² = K (e^{i k a} − 2 + e^{−i k a}) = 2 K (cos(k a) − 1) = −4 K sin²(k a / 2).

Taking the positive square root yields the exact *Brillouin dispersion relation*:

ω(k) = 2 √(K / m) |sin(k a / 2)|.  {#eq:brillouin}

Because shifting k → k + 2π / a leaves exp(i k n a) identical at every lattice site n (since exp(2π i n) = 1 for every integer n), all physically distinct vibrational modes lie inside the *first Brillouin zone*, −π / a < k ≤ π / a. Differentiating {{num:eq:brillouin}} for 0 < k < π / a gives the group velocity

v_g(k) = dω / dk = a √(K / m) cos(k a / 2).

At long wavelengths (|k a| ≪ 1), Taylor-expanding sin(k a / 2) = (k a / 2) − (k a)³ / 48 + … recovers the non-dispersive continuum acoustic wave equation ∂²u / ∂t² = c² ∂²u / ∂x² of Chapter 31 with sound speed c = a √(K / m). The fractional discrepancy between the discrete atomic chain and its continuum PDE limit is

δ_disp(k) = |c k − ω(k)| / (c k) = 1 − [2 / (k a)] |sin(k a / 2)| ≈ (k a)² / 24.  {#eq:disp-err}

At the Brillouin-zone boundary k = π / a, the group velocity v_g vanishes completely: adjacent atoms oscillate exactly out of phase (u_{n+1} = −u_n), Bragg reflection locks the motion into a standing wave, and the discrete lattice enforces an ultraviolet frequency cutoff ω_max = 2 √(K / m) that no continuum wave equation possesses.

Quantizing each normal mode as a harmonic oscillator with energies E_{n_k} = ħ ω(k) (n_k + ½) introduces *phonons*. In 1907 Albert Einstein first explained the vanishing of solid heat capacities by assigning all 3 N modes a single shared frequency ω_E, giving mean thermal energy U_E = 3 N ħ ω_E / (e^{Θ_E / T} − 1) (with Θ_E = ħ ω_E / k_B) and heat capacity

C_V^{Einstein}(T) = 3 N k_B (Θ_E / T)² e^{Θ_E / T} / (e^{Θ_E / T} − 1)².

Einstein's model captured the qualitative drop toward zero, yet Nernst's low-temperature measurements on copper and diamond fell off far more slowly than the exponential factor exp(−Θ_E / T). Peter Debye (1912) diagnosed the missing physics immediately: long-wavelength acoustic phonons have arbitrarily small energies ħ ω = ħ c_s k → 0, so they remain thermally excited at every temperature T > 0.

::: proof Exact derivation of Debye's T³ law and high-temperature correction
In a three-dimensional crystal of volume V containing N atoms (3 N vibrational modes total across one longitudinal and two transverse acoustic polarizations, approximated with effective sound speed c_s), periodic boundary conditions place allowed wavevectors at density V / (2π)³ in k-space. Integrating over a spherical shell of radius k = ω / c_s yields the phonon density of states

g(ω) dω = 3 · [V / (2π)³] · 4π k² dk = [3 V / (2π² c_s³)] ω² dω,   0 ≤ ω ≤ ω_D.

Determine the Debye cutoff frequency ω_D by enforcing the exact total mode count ∫_0^{ω_D} g(ω) dω = 3 N:

[3 V / (2π² c_s³)] · (ω_D³ / 3) = 3 N   ⇒   ω_D³ = 6π² (N / V) c_s³,   g(ω) = 9 N ω² / ω_D³.

Weighting each mode by its Bose–Einstein thermal energy ħ ω / (e^{ħ ω / (k_B T)} − 1) gives the total vibrational energy (omitting the temperature-independent zero-point term):

U(T) = (9 N / ω_D³) ∫_0^{ω_D} [ħ ω³ / (e^{ħ ω / (k_B T)} − 1)] dω = 9 N k_B T (T / Θ_D)³ ∫_0^{Θ_D / T} [x³ / (e^x − 1)] dx,

after changing variables to x = ħ ω / (k_B T) and defining the Debye temperature Θ_D = ħ ω_D / k_B.

- *High-temperature expansion (T ≫ Θ_D):* For small x, e^x − 1 = x (1 + x / 2 + x² / 6 + …), so inverting gives

  x / (e^x − 1) = 1 − x / 2 + x² / 12 + O(x⁴).

  Multiply by x² and integrate term by term from 0 to y ≡ Θ_D / T:

  ∫_0^y [x³ / (e^x − 1)] dx = y³ / 3 − y⁴ / 8 + y⁵ / 60 + O(y⁷).

  Substitute into U(T) = 9 N k_B T y⁻³ [y³ / 3 − y⁴ / 8 + y⁵ / 60] = 3 N k_B T [1 − (3 / 8) (Θ_D / T) + (1 / 20) (Θ_D / T)²]. Differentiating with respect to T annihilates the constant −(3 / 8) Θ_D term and yields the exact leading quantum departure from Dulong–Petit:

  C_V = (∂U / ∂T)_V = 3 N k_B [1 − (1 / 20) (Θ_D / T)² + O((Θ_D / T)⁴)].

- *Low-temperature limit (T ≪ Θ_D):* The upper limit y = Θ_D / T → ∞ with exponentially small error O(y³ e^{−y}). Expand (e^x − 1)⁻¹ = e^{−x} / (1 − e^{−x}) = ∑_{m=1}^∞ e^{−m x} and integrate term by term using ∫_0^∞ x³ e^{−m x} dx = 3! / m⁴ = 6 / m⁴:

  ∫_0^∞ [x³ / (e^x − 1)] dx = 6 ∑_{m=1}^∞ 1 / m⁴ = 6 ζ(4) = 6 (π⁴ / 90) = π⁴ / 15.

  Hence U(T) = (3π⁴ / 5) N k_B T⁴ / Θ_D³, and differentiating with respect to T delivers Debye's exact low-temperature heat capacity:

  C_V = (∂U / ∂T)_V = (12 π⁴ / 5) N k_B (T / Θ_D)³.  {#eq:debye-t3}
:::

::: figure phonon-brillouin-bridge
{{svg:ch40.phonon_brillouin_dispersion}}
First Brillouin zone phonon dispersion ω(k) = 2√(K/m)|sin(ka/2)| compared with the continuum wave limit ω = c k, overlaid with live mode checks from `SpringWaveBridge`.
:::

## Bloch's theorem, energy bands, superconductivity, and quantized Hall resistance {#sec:bloch}

The same discrete translational symmetry governs electrons moving through a crystal. In a periodic ion potential V(𝐫 + 𝐑) = V(𝐫) for every Bravais lattice vector 𝐑 = n₁ 𝐚₁ + n₂ 𝐚₂ + n₃ 𝐚₃, define the unitary lattice-translation operator T_𝐑 acting by (T_𝐑 ψ)(𝐫) = ψ(𝐫 + 𝐑). Because the single-electron Hamiltonian Ĥ = −(ħ² / (2 m)) ∇² + V(𝐫) commutes with every T_𝐑, and translations commute among themselves (T_𝐑 T_{𝐑'} = T_{𝐑'} T_𝐑 = T_{𝐑 + 𝐑'}), all share a common eigenbasis.

::: proof Bloch's theorem from commuting lattice translations
Let ψ be a simultaneous eigenstate of Ĥ and all T_𝐑 with eigenvalues T_𝐑 ψ = c(𝐑) ψ. Unitarity demands |c(𝐑)| = 1, and composition forces c(𝐑) c(𝐑') = c(𝐑 + 𝐑'). For each primitive vector 𝐚_j, write c(𝐚_j) = exp(2π i x_j) with real x_j ∈ [−½, ½). Introducing the *reciprocal lattice vectors* 𝐛_j satisfying 𝐚_i · 𝐛_j = 2π δ_{ij} and setting 𝐤 = x₁ 𝐛₁ + x₂ 𝐛₂ + x₃ 𝐛₃ yields c(𝐑) = exp(i 𝐤 · 𝐑) for every lattice vector 𝐑. Now define u_𝐤(𝐫) = exp(−i 𝐤 · 𝐫) ψ_𝐤(𝐫) and shift by 𝐑:

u_𝐤(𝐫 + 𝐑) = e^{−i 𝐤 · (𝐫 + 𝐑)} ψ_𝐤(𝐫 + 𝐑) = e^{−i 𝐤 · 𝐫} e^{−i 𝐤 · 𝐑} e^{i 𝐤 · 𝐑} ψ_𝐤(𝐫) = u_𝐤(𝐫).

Therefore every stationary electronic state in a crystal assumes the Bloch form

ψ_{n, 𝐤}(𝐫) = e^{i 𝐤 · 𝐫} u_{n, 𝐤}(𝐫),   u_{n, 𝐤}(𝐫 + 𝐑) = u_{n, 𝐤}(𝐫).  {#eq:bloch}
:::

Bloch's 1928 theorem dissolved a paradox that had crippled Paul Drude's classical electron gas: why can a valence electron glide past billions of tightly packed nuclei in pure copper at 4 K with a mean free path exceeding a millimetre? Because a Bloch wave is already an exact stationary eigenstate of the perfectly periodic lattice; only departures from periodicity—thermal phonons, vacancies, or impurities—scatter it.

Where do insulating energy gaps come from? Expand a weak 1D periodic potential in its Fourier series V(x) = ∑_G V_G e^{i G x} over reciprocal lattice vectors G = 2π m / a. Away from the Brillouin-zone edge, V shifts the free-electron parabola E₀(k) = ħ² k² / (2 m) only at second order. At the zone boundary k = G / 2, however, the two plane waves |+G / 2⟩ and |−G / 2⟩ are strictly degenerate, E₀(+G / 2) = E₀(−G / 2) = ħ² G² / (8 m), and the potential Fourier component V_G = V_{−G}* mixes them directly. Degenerate two-state perturbation theory diagonalizes the 2 × 2 block

((E₀ − E, V_G), (V_G*, E₀ − E))   ⇒   (E₀ − E)² = |V_G|²   ⇒   E_± = ħ² G² / (8 m) ± |V_G|.

Taking V_G real and positive, the two standing-wave eigenstates are ψ_−(x) ∝ sin(G x / 2) (piling electron density between the attractive ions, or onto positive ions when V_G < 0) and ψ_+(x) ∝ cos(G x / 2), separated by a Bragg *band gap* ΔE = 2 |V_G| containing zero allowed states.

In the opposite *tight-binding limit*, an electron hops between nearest-neighbor localized atomic orbitals |n⟩ with amplitude −t and site energy E₀:

Ĥ = ∑_n E₀ |n⟩⟨n| − t ∑_n (|n + 1⟩⟨n| + |n⟩⟨n + 1|).

Substituting the Bloch sum |ψ_k⟩ = N⁻¹/² ∑_n e^{i k n a} |n⟩ (assuming ⟨m|n⟩ = δ_{mn}) and applying Ĥ explicitly gives

Ĥ |ψ_k⟩ = N⁻¹/² ∑_n [E₀ e^{i k n a} − t (e^{i k (n − 1) a} + e^{i k (n + 1) a})] |n⟩ = [E₀ − 2 t cos(k a)] |ψ_k⟩,

establishing the cosine energy band

E(k) = E₀ − 2 t cos(k a).  {#eq:tight-binding}

The band spans width 4 t, carries group velocity v_g(k) = ħ⁻¹ dE/dk = (2 t a / ħ) sin(k a), and exhibits effective mass

m*(k) = ħ² (d²E / dk²)⁻¹ = ħ² / (2 t a² cos(k a)).

Near the bottom of the band (k = 0), m* > 0 behaves like an ordinary particle; near the top of the band (k = ±π / a), cos(k a) < 0 flips the effective mass *negative*, so an electric field accelerates a nearly full band as a sparse collection of positively charged *holes*. Counting two spin states per allowed k-value fills each band with 2 N electrons: monovalent solids remain half-filled metals, while divalent solids fill the band completely and turn into insulators whenever the Bragg gap exceeds k_B T.

When metals cool near absolute zero, weak phonon-mediated attraction reshapes the Fermi sea altogether. Following Kamerlingh Onnes's 1911 discovery of zero resistance in mercury, Walther Meissner and Robert Ochsenfeld demonstrated in 1933 that a superconductor actively *expels* magnetic flux when cooled across T_c, distinguishing it fundamentally from a mere ideal conductor. Before Bardeen, Cooper, and Schrieffer unveiled pairing theory in 1957, Vitaly Ginzburg and Lev Landau (1950) formulated the macroscopic free-energy functional for a complex order parameter Ψ(𝐫) (the Cooper-pair condensate wavefunction of effective charge q* = −2 e):

F[Ψ, 𝐀] = ∫ [α(T) |Ψ|² + ½ β |Ψ|⁴ + (1 / (2 m*)) |(−i ħ ∇ − q* 𝐀) Ψ|² + B² / (2 μ₀)] d³r,  {#eq:lg-free-energy}

with β > 0 and α(T) = α₀ (T − T_c). For T < T_c, α(T) < 0 moves the uniform equilibrium minimum from Ψ = 0 to |Ψ₀|² = −α(T) / β. Let us vary {{num:eq:lg-free-energy}} explicitly with respect to the vector potential 𝐀 → 𝐀 + δ𝐀 (with δ𝐁 = ∇ × δ𝐀, integrating the magnetic term by parts using ∇ · (δ𝐀 × 𝐁) = 𝐁 · (∇ × δ𝐀) − δ𝐀 · (∇ × 𝐁)):

δF_A = ∫ δ𝐀 · [(1 / μ₀) ∇ × 𝐁 − (q* ħ / (2 i m*)) (Ψ* ∇Ψ − Ψ ∇Ψ*) + (q*² / m*) |Ψ|² 𝐀] d³r = 0.

Setting the bracket to zero yields Ampère's law ∇ × 𝐁 = μ₀ 𝐉_s with the exact gauge-invariant supercurrent

𝐉_s = (q* ħ / (2 i m*)) (Ψ* ∇Ψ − Ψ ∇Ψ*) − (q*² / m*) |Ψ|² 𝐀.

Write the condensate in polar form Ψ(𝐫) = |Ψ₀| exp(i θ(𝐫)). Then Ψ* ∇Ψ − Ψ ∇Ψ* = 2 i |Ψ₀|² ∇θ, simplifying the supercurrent to

𝐉_s = (q* |Ψ₀|² / m*) (ħ ∇θ − q* 𝐀).  {#eq:supercurrent}

Two remarkable experimental consequences drop straight out of {{num:eq:supercurrent}}:
1. *Meissner screening:* In a simply connected bulk in London gauge (∇ · 𝐀 = 0, θ = const), 𝐉_s = −(q*² |Ψ₀|² / m*) 𝐀. Taking the curl of Ampère's law ∇ × 𝐁 = μ₀ 𝐉_s and using ∇ × (∇ × 𝐁) = −∇²𝐁 (since ∇ · 𝐁 = 0) yields ∇²𝐁 = λ_L⁻² 𝐁 with the *London penetration depth*

   λ_L = √(m* / (μ₀ q*² |Ψ₀|²)),

   driving magnetic fields exponentially to zero inside the superconductor.
2. *Magnetic flux quantization:* Around any closed contour C buried deep inside a superconducting ring (many λ_L from the surface), 𝐉_s = 0, forcing 𝐀 = (ħ / q*) ∇θ. Integrating around C and applying Stokes's theorem gives

   Φ = ∮_C 𝐀 · d𝐥 = (ħ / q*) ∮_C ∇θ · d𝐥 = (ħ / q*) (2π n) = n (h / |q*|),   n ∈ ℤ,

   since Ψ must be single-valued (θ changes by an integer multiple of 2π). In 1961 Bascom Deaver and William Fairbank (and independently Robert Doll and Martin Näbauer) measured trapped flux in superconducting cylinders and found steps of Φ₀ = h / (2 e) = 2.0678 × 10⁻¹⁵ Wb, directly confirming |q*| = 2 e—electron pairing.

Two decades later, Klaus von Klitzing, Gerhard Dorda, and Michael Pepper (1980) discovered an even sharper macroscopic quantum quantization inside a two-dimensional electron gas cooled to 1.5 K in an 18 T perpendicular magnetic field 𝐁 = B 𝐳̂. Choose the Landau gauge 𝐀 = (0, B x, 0). The Schrödinger Hamiltonian Ĥ = (p̂_x² + (p̂_y − e B x)²) / (2 m*) commutes with p̂_y, so writing ψ(x, y) = e^{i k_y y} φ(x) reduces the motion along x to a shifted harmonic oscillator centered at x₀ = ħ k_y / (e B) with cyclotron frequency ω_c = e B / m*:

E_n = ħ ω_c (n + ½),   n = 0, 1, 2, ….

For a sample of sides L_x × L_y, periodic boundary conditions space k_y by 2π / L_y, and requiring 0 ≤ x₀ ≤ L_x limits the number of degenerate states per Landau level to N_L = (L_y / (2π)) (e B L_x / ħ) = e B A / h (flux quanta piercing the sample). When exactly ν integer Landau levels are completely filled (electron sheet density n_e = ν e B / h), the classical Hall relation R_{xy} = B / (n_e e) locks rigidly onto exact plateaus independent of sample geometry or disorder:

R_{xy} = h / (ν e²) = R_K / ν,   R_K = h / e² = 25 812.807 46 Ω  (exact in SI 2019).

::: example ch40-ex1 Brillouin dispersion error and London penetration depth
1. Continuum wave accuracy in a crystal: From {{num:eq:disp-err}}, demanding fractional error δ_disp ≈ (k a)² / 24 < 0.01 requires k a < √0.24 = 0.490 rad, or wavelength λ / a = 2π / (k a) > 12.8 lattice spacings. Shorter acoustic waves feel atomic discreteness directly and require the full Brillouin branch {{num:eq:brillouin}}.
2. Tin superconductor penetration depth: With Cooper-pair density |Ψ₀|² ≈ 1.8 × 10²⁸ m⁻³, effective mass m* = 2 m_e = 1.822 × 10⁻³⁰ kg, and q* = −2 e = −3.204 × 10⁻¹⁹ C, London's formula yields λ_L = √(1.822 × 10⁻³⁰ / (1.257 × 10⁻⁶ × 1.027 × 10⁻³⁷ × 1.8 × 10²⁸)) = 28.0 nm, setting the microscopic skin thickness across which supercurrents screen out an external magnetic field.
:::

## Critical phenomena, mean-field breakdown, and Onsager's exact Ising solution {#sec:ising-transfer}

The Ginzburg–Landau functional treats Ψ(𝐫) as a smooth average value, ignoring thermal fluctuations δΨ(𝐫) around its minimum. Away from T_c that saddle-point approximation succeeds impressively. Right near a continuous phase transition—water at its critical opalescence point, iron at its Curie temperature, or liquid ⁴He at its lambda cusp T_λ = 2.1768 K—the correlation length ξ ∼ |T − T_c|⁻ᵛ diverges to macroscopic size, and fluctuations across every length scale shatter naive mean-field predictions.

To study that breakdown cleanly, assign a binary spin s_i ∈ {−1, +1} to every site of a d-dimensional hypercubic lattice (coordination number z = 2 d) with ferromagnetic nearest-neighbor coupling J > 0 and magnetic field h:

H[s] = −J ∑_{⟨i,j⟩} s_i s_j − h ∑_i s_i,   Z = ∑_s exp(−β H[s]).  {#eq:ising-ham}

First compute the *Curie–Weiss mean-field approximation*. Write s_i = m + δs_i around the uniform magnetization m = ⟨s_i⟩ and drop the quadratic fluctuation term δs_i δs_j, turning s_i s_j ≈ m (s_i + s_j) − m². Each spin then feels the effective field h_eff = z J m + h, giving the self-consistency equation m = tanh(β (z J m + h)). At h = 0, expanding tanh u = u − u³ / 3 + O(u⁵) yields

m (1 − β z J) + (1 / 3) (β z J)³ m³ = 0,

pinpointing the mean-field critical temperature k_B T_c^{MF} = z J. Letting t ≡ (T − T_c^{MF}) / T_c^{MF} gives the four classic *mean-field critical exponents*:
- Spontaneous magnetization (t < 0, h = 0): m ≈ √(3 |t|) ⇒ β_MF = ½.
- Zero-field susceptibility (t > 0, m ≈ β h + β z J m): χ = (∂m / ∂h)_{h=0} = β / (1 − T_c / T) ∝ |t|⁻¹ ⇒ γ_MF = 1.
- Critical isotherm (t = 0, h ≠ 0): (1 / 3) m³ ≈ β_c h ⇒ m ∝ h^{1/3} ⇒ δ_MF = 3.
- Specific heat (h = 0): energy per spin u = −½ z J m² = −(3 / 2) k_B T_c |t| for t < 0 and 0 for t > 0, producing a finite step jump ΔC = (3 / 2) N k_B ⇒ α_MF = 0.

Now test those predictions against exact solutions. In one dimension on a periodic ring of N sites, write the partition function as the trace of the N-th power of a 2 × 2 *transfer matrix* T(s, s') = exp(β J s s' + ½ β h (s + s')):

T = ((e^{β (J + h)}, e^{−β J}), (e^{−β J}, e^{β (J − h)})),   Z_N = ∑_{s_1,…,s_N} T_{s_1 s_2} T_{s_2 s_3} … T_{s_N s_1} = tr(T^N) = λ₊^N + λ₋^N.

Its characteristic equation (e^{β J} e^{β h} − λ)(e^{β J} e^{−β h} − λ) − e^{−2 β J} = 0 simplifies to λ² − 2 e^{β J} cosh(β h) λ + 2 sinh(2 β J) = 0, yielding eigenvalues

λ_± = e^{β J} cosh(β h) ± √(e^{2 β J} sinh²(β h) + e^{−2 β J}).

At zero field (h = 0), λ₊ = 2 cosh(β J) strictly exceeds λ₋ = 2 sinh(β J) at every finite temperature T > 0. In the thermodynamic limit N → ∞, the free energy per spin f = −(1 / β) ln(2 cosh(β J)) stays infinitely differentiable everywhere: a 1D chain with short-range interactions cannot undergo a finite-temperature phase transition. Its correlation length ξ = −a / ln(tanh(β J)) diverges only as T → 0.

The same 1D chain supplies the cleanest exact realization of real-space *renormalization-group decimation* (Leo Kadanoff 1966). Write K = β J and sum Z = ∑ exp(K ∑_n s_n s_{n+1}) over every odd-numbered spin s_{2j+1} = ±1 while holding the even spins s_{2j}, s_{2j+2} fixed:

∑_{s_{2j+1} = ±1} exp[K s_{2j+1} (s_{2j} + s_{2j+2})] = 2 cosh[K (s_{2j} + s_{2j+2})] = C(K) exp(K' s_{2j} s_{2j+2}).

Check both possible values of the product s_{2j} s_{2j+2}:
- Parallel (s_{2j} = s_{2j+2}): 2 cosh(2 K) = C e^{K'}.
- Antiparallel (s_{2j} = −s_{2j+2}): 2 = C e^{−K'}.

Dividing eliminates C and multiplying eliminates K':

e^{2 K'} = cosh(2 K)   ⟹   K' = ½ ln cosh(2 K),   tanh K' = tanh² K,   C(K) = 2 √(cosh(2 K)).  {#eq:ising-1d-rg}

(Verify tanh K' = (e^{2 K'} − 1) / (e^{2 K'} + 1) = (cosh(2 K) − 1) / (cosh(2 K) + 1) = 2 sinh² K / (2 cosh² K) = tanh² K.) Doubling the lattice spacing (b = 2) maps every finite coupling 0 < K < ∞ strictly downward toward the disordered high-temperature fixed point K* = 0; only T = 0 (K* = ∞) is an unstable fixed point, confirming dynamically why 1D short-range spins order only at absolute zero.

In two dimensions on a square lattice, Hendrik Kramers and Gregory Wannier (1941) located the exact critical coupling before the model was even solved, by discovering an exact *high-temperature/low-temperature duality*. At high temperature, expand each bond weight using e^{K s_i s_j} = cosh K (1 + v s_i s_j) with v ≡ tanh K. When summed over s_i = ±1, only closed polygons (even degree at every vertex) survive:

Z(K) = 2^N (cosh K)^{2 N} ∑_{closed polygons} v^{L_p}.

At low temperature, every configuration differs from the all-up ground state by closed domain-wall polygons on the *dual* square lattice, each unit wall edge costing energy 2 J (weight e^{−2 K}):

Z(K*) = 2 e^{2 N K*} ∑_{closed polygons} (e^{−2 K*})^{L_p}.

Matching the polygon weights v = e^{−2 K*} gives tanh K = e^{−2 K*}. Applying the hyperbolic identity sinh(2 K*) = ½ (e^{2 K*} − e^{−2 K*}) = ½ (coth K − tanh K) = 1 / sinh(2 K) yields the exact duality relation

sinh(2 K) sinh(2 K*) = 1.

Assuming a single unique transition, the critical point must be self-dual (K = K* = K_c): sinh(2 K_c) = 1, giving β_c J = ½ ln(1 + √2) ≈ 0.440 687 (far below the mean-field prediction 1 / z = 0.250). Three years later, Lars Onsager (1944) solved the 2D zero-field Ising model completely, demonstrating a logarithmic specific-heat divergence (α = 0, log cusp) and the exact spontaneous magnetization law

⟨|M|⟩ = (1 − sinh⁻⁴(2 β J))^{1/8}   (β > β_c),  {#eq:onsager}

whose exponent β = ⅛ lies a factor of four below the mean-field prediction ½. Precision experiments vindicated non-mean-field universality across every dimension and symmetry: uniaxial 2D magnets reproduced β = ⅛, binary fluids and 3D uniaxial magnets matched 3D Ising exponents, and John Lipa et al.'s (2003) microgravity Space Shuttle measurement of the superfluid ⁴He lambda cusp measured α = −0.0127 ± 0.0003—matching the 3D XY (n = 2) universality class, in sharp contrast to mean-field theory's α = 0 jump.

::: figure ising-onsager-mc
{{svg:ch41.ising_phase_transition}}
Spontaneous magnetization ⟨|M|⟩ of the 2D square-lattice Ising model: Onsager's exact thermodynamic limit {{num:eq:onsager}} compared against finite-size 10 × 10 Metropolis Monte Carlo runs from `LatticeFieldBridge`, showing finite-size rounding near β_c ≈ 0.441.
:::

## Wilson's momentum-shell renormalization group {#sec:wilson-rg}

Why do boiling water, a uniaxial crystal magnet, and a binary alloy share the exact same critical exponents to four significant figures? Coarse-graining spins over blocks of side b a (with a ≪ b a ≪ ξ) erases atomic chemistry and produces a continuum Euclidean Landau–Ginzburg–Wilson φ⁴ field theory:

S_E[φ] = ∫ d^d x [½ (∇φ)² + ½ r φ² + (u / 4!) φ⁴ − h φ],   Z = ∫ Dφ exp(−S_E[φ]).  {#eq:phi4-action}

At the saddle point (mean-field theory), r φ + (u / 6) φ³ = 0 gives φ₀² = −6 r / u ∼ |r| for r < 0 (β_MF = ½, ν_MF = ½). To test when fluctuations overwhelm that saddle point, compute the variance ⟨(δφ)²⟩ integrated over a correlation volume ξ^d using the Gaussian propagator G(𝐪) = (q² + r)⁻¹ (the *Ginzburg criterion*):

⟨(δφ)²⟩ ∼ ∫^{ξ⁻¹} [d^d q / (2π)^d] / (q² + ξ⁻²) ∼ ξ^{2 − d} ∼ |r|^{(d − 2) / 2}   ⇒   ⟨(δφ)²⟩ / φ₀² ∼ u |r|^{(d − 4) / 2}.

Whenever spatial dimension falls below the *upper critical dimension* d_c = 4, that fluctuation ratio diverges as r → 0, invalidating mean-field theory in both d = 2 and d = 3.

Kenneth Wilson (1971) turned scale change itself into a dynamical flow. Split the Fourier modes of φ(𝐪) (|𝐪| < Λ) into slow modes φ_<(𝐪) (|𝐪| < Λ / b, b = e^{δℓ} > 1) and fast modes φ_>(𝐪) (Λ / b < |𝐪| < Λ), integrate out the fast shell, and rescale coordinates 𝐱' = 𝐱 / b (𝐪' = b 𝐪) and fields φ'(𝐱') = b^{(d − 2 + η) / 2} φ_<(𝐱) to keep the gradient term ½ (∇' φ')² normalized. Repeatedly zooming out moves the couplings along trajectories in parameter space; universal critical exponents are read directly from the eigenvalues of the linearized flow at the infrared *fixed point*.

::: proof One-loop RG flow and the Wilson–Fisher fixed point in d = 4 − ε
Split φ = φ_< + φ_> and substitute into the quartic term φ⁴ = φ_<⁴ + 4 φ_<³ φ_> + 6 φ_<² φ_>² + 4 φ_< φ_>³ + φ_>⁴. Average over the Gaussian fast modes with ⟨φ_>(𝐪) φ_>(𝐪')⟩_> = (2π)^d δ^d(𝐪 + 𝐪') G_>(𝐪), where G_>(𝐪) = (q² + r)⁻¹ for Λ / b < |𝐪| < Λ. Using the cumulant expansion ⟨e^{−S_int}⟩_> = exp(−⟨S_int⟩_> + ½ (⟨S_int²⟩_> − ⟨S_int⟩_>²) + …):

1. *First-order (tadpole) shift to r:* Contracting φ_>² inside (u / 4!) · 6 φ_<² φ_>² = (u / 4) φ_<² φ_>² shifts ½ r φ_<² by +½ (½ u I₁) φ_<², giving δr = ½ u I₁, where the shell integral is

   I₁ = ∫_{Λ / b}^Λ [d^d q / (2π)^d] / (q² + r) = K_d Λ^d δℓ / (Λ² + r),   K_d = S_d / (2π)^d,

   with S_d the surface area of the unit sphere in d dimensions (in d = 4, S₄ = 2π², so K₄ = 1 / (8π²)).

2. *Second-order (bubble) shift to u:* Contracting two pairs of fast fields between two vertices (u / 4) φ_<² φ_>² carries combinatorial factor ½ × (u / 4)² × 2 = u² / 16 (two distinct Wick contractions pairing the two fast fields). Since the effective quartic term is (u / 24) φ_<⁴, subtracting δ(u / 24) = −(u² / 16) I₂ yields δu = −(3 / 2) u² I₂, where

   I₂ = ∫_{Λ / b}^Λ [d^d q / (2π)^d] / (q² + r)² = K_d Λ^d δℓ / (Λ² + r)².

3. *Rescaling:* Under b = e^{δℓ} with η = 0 at one loop (no momentum-dependent self-energy arises from the momentum-independent tadpole), dimensional analysis scales r' = b² (r + δr) ≈ (1 + 2 δℓ)(r + δr) and u' = b^{4 − d} (u + δu) ≈ (1 + ε δℓ)(u + δu), where ε ≡ 4 − d.

Dividing by δℓ → 0 produces the one-loop Wilson–Fisher flow equations:

dr / dℓ = 2 r + ½ K_d Λ^d u / (Λ² + r),

du / dℓ = ε u − (3 / 2) K_d Λ^d u² / (Λ² + r)².  {#eq:wilson-fisher}

For d > 4 (ε < 0), u decays exponentially to the *Gaussian fixed point* (r* = 0, u* = 0), confirming mean-field exponents above four dimensions. For d < 4 (ε > 0), the Gaussian fixed point becomes unstable along u, and every bare coupling u₀ > 0 flows into the unique infrared-stable *Wilson–Fisher fixed point*. Setting dr/dℓ = 0 and du/dℓ = 0 to leading order in ε (so K_d ≈ K₄ and Λ² + r ≈ Λ²) gives

u* = 2 ε / (3 K₄) + O(ε²),   r* = −¼ K₄ Λ² u* = −(ε / 6) Λ² + O(ε²).

Linearize {{num:eq:wilson-fisher}} around (r*, u*) in perturbations (δr, δu) to order ε. The 2 × 2 Jacobian stability matrix is

M = ((∂ṙ/∂r, ∂ṙ/∂u), (∂u̇/∂r, ∂u̇/∂u)) = ((2 − ½ K₄ u*, ½ K₄ Λ²), (0, ε − 3 K₄ u*)) + O(ε²) = ((2 − ε / 3, ½ K₄ Λ²), (0, −ε)).

Because M is upper triangular to order ε, its eigenvalues read straight off the diagonal: the relevant thermal eigenvalue y_t = 2 − ε / 3 + O(ε²) and the irrelevant coupling eigenvalue y_u = −ε + O(ε²). Since correlation length scales as ξ(r) = b ξ(r') ∼ |r − r*|^(−1 / y_t), its critical exponent becomes

ν = 1 / y_t = 1 / (2 − ε / 3) = ½ + ε / 12 + O(ε²).

Setting ε = 1 (d = 3) shifts ν from the mean-field value 0.500 to 0.583; higher-loop ε-expansions converge steadily to the observed 3D Ising value ν = 0.629 97.
:::

| Universality class | Dimension d, components n | α (heat capacity) | β (order parameter) | ν (correlation length) |
|---|---|---|---|---|
| Mean-field (Landau) | d ≥ 4, any n | 0 (jump) | 0.500 | 0.500 |
| 2D Ising (Onsager exact) | d = 2, n = 1 | 0 (log cusp) | 0.125 | 1.000 |
| 3D Ising (bootstrap / exp.) | d = 3, n = 1 | 0.110 | 0.326 | 0.630 |
| 3D XY / ⁴He λ-point (Lipa 2003) | d = 3, n = 2 | −0.0127 ± 0.0003 | 0.349 | 0.672 |

## From crystals to open quantum matter {#sec:condensed-close}

::: sim
The discrete-to-continuum phonon dispersion bridge `SpringWaveBridge` and the Ising/RG bridge `LatticeFieldBridge` live in `simulation/solvers/bridges.py`. Nonlinear Gross–Pitaevskii condensates live in `simulation/solvers/quantum.py`, and Euclidean φ⁴ lattice sampling (`FieldEnsemble`) lives in `simulation/solvers/field_ensemble.py`. Representative runs include `worlds/general/FRONTIER_BRIDGE_SPRING_WAVE.scene`, `worlds/general/FRONTIER_GPE_SOLITON_BEC.scene`, `worlds/general/FRONTIER_EUCLIDEAN_PHI4_LATTICE.scene`, `worlds/general/FRONTIER_Z2_ISING_GAUGE_PLAQUETTE.scene`, `worlds/general/HE4_LAMBDA_SCALING.scene`, and `worlds/general/QUANTUM_HALL_PLATEAUS.scene`.
:::

Lattice phonons, Bloch bands, Meissner flux quanta, Landau levels, and Wilson's fixed point share a single principle: the effective variables at macroscopic scales rarely resemble the bare coordinates at atomic scales, and the renormalization group identifies precisely which microscopic details survive and which vanish. Yet every quantum condensate and lattice Hamiltonian in this chapter has still been treated either in perfect thermal equilibrium or under closed unitary evolution. Real quantum devices—nuclear spins in a spectrometer, photons inside a mirrored cavity, or superconducting qubits on a silicon wafer—sit immersed in thermal baths that continuously leak phase information and erode superpositions. Chapter 41 develops the exact mathematics of open quantum systems and decoherence.

## Problems

::: problem ch40-p1 derivation
Generalize the monatomic lattice chain {{num:eq:chain}} to a diatomic crystal with alternating masses m₁ ≠ m₂ linked by equal springs K at spacing a, and derive both the gapless acoustic branch (ω → 0 as k → 0) and the gapped optical branch (ω(0) = √(2 K (m₁ + m₂) / (m₁ m₂))), together with the forbidden frequency gap at the Brillouin-zone edge k = π / (2 a).
::: shows
Writing u_n and v_n for the two sublattices gives a 2 × 2 eigenvalue problem whose determinant yields m₁ m₂ ω⁴ − 2 K (m₁ + m₂) ω² + 4 K² sin²(k a) = 0, splitting into ω_±² = K (1/m₁ + 1/m₂) ± K √((1/m₁ + 1/m₂)² − 4 sin²(k a) / (m₁ m₂)). At k = π / (2 a), the two zone-edge frequencies equal √(2 K / m₁) and √(2 K / m₂), separated by a forbidden frequency band.
:::

::: problem ch40-p2 derivation
Minimize the 1D Ginzburg–Landau free energy {{num:eq:lg-free-energy}} for a real order parameter Ψ(x) in zero magnetic field (𝐀 = 0) with boundary conditions Ψ(0) = 0 and Ψ(∞) = Ψ₀ = √(−α / β) to prove that Ψ(x) = Ψ₀ tanh(x / (√2 ξ)), where ξ = √(ħ² / (2 m* |α|)) is the coherence length.
::: shows
The Euler–Lagrange equation −ξ² f'' − f + f³ = 0 (with f = Ψ / Ψ₀) admits the first integral ξ² (f')² = ½ (1 − f²)², which integrates directly to f(x) = tanh(x / (√2 ξ)).
:::

::: problem ch40-p3 derivation
For the 1D zero-field Ising ring {{num:eq:ising-ham}}, prove that the two-point spin correlation function equals ⟨s₀ s_r⟩ = (λ₋ / λ₊)^r = (tanh(β J))^r in the thermodynamic limit N → ∞, and verify that ξ = −a / ln(tanh(β J)) diverges only as T → 0.
::: shows
Inserting σ_z = diag(1, −1) at sites 0 and r gives ⟨s₀ s_r⟩ = tr(σ_z T^r σ_z T^{N−r}) / tr(T^N). In the eigenbasis of T, σ_z swaps the even and odd eigenvectors, so taking N → ∞ leaves (λ₋ / λ₊)^r = (tanh(β J))^r.
:::

::: problem ch40-p4 derivation
Derive the exact free-energy recursion relation for the 1D Kadanoff decimation {{num:eq:ising-1d-rg}}: prove that f(K) = −(1 / 2) ln(2 √(cosh(2 K))) + (1 / 2) f(K') (where f = −(1 / N) ln Z is the dimensionless free energy per spin), and verify that Onsager's exact 2D critical coupling K_c = ½ ln(1 + √2) obeys the Kramers–Wannier self-duality relation sinh(2 K_c) = 1.
::: shows
Tracing out N/2 odd spins gives Z_N(K) = [C(K)]^{N/2} Z_{N/2}(K'). Taking −(1 / N) ln of both sides gives f(K) = −½ ln C(K) + ½ f(K') with C(K) = 2 √(cosh(2 K)). For K_c = ½ ln(1 + √2), e^{2 K_c} = 1 + √2 and e^{−2 K_c} = √2 − 1, so sinh(2 K_c) = ½ [(1 + √2) − (√2 − 1)] = 1 identically.
:::

::: problem ch40-p5 computational
Use `LatticeFieldBridge` at lattice sizes L = 6, 10, and 14 across β ∈ [0.35, 0.55] to measure the rounding of the magnetization curve ⟨|M|⟩ around Onsager's exact critical coupling β_c = 0.440 687.
::: shows
Increasing L sharpens the drop of ⟨|M|⟩ above T_c and pulls the finite-size inflection point steadily closer to β_c = 0.440 687.
:::

## Notes and references

- P. Debye, "Zur Theorie der spezifischen Wärmen", *Ann. Phys.* 344, 789–839 (1912).
- F. Bloch, "Über die Quantenmechanik der Elektronen in Kristallgittern", *Z. Phys.* 52, 555–600 (1928).
- H. A. Kramers and G. H. Wannier, "Statistics of the Two-Dimensional Ferromagnet. Part I", *Phys. Rev.* 60, 252–262 (1941).
- L. Onsager, "Crystal Statistics. I. A Two-Dimensional Model with an Order-Disorder Transition", *Phys. Rev.* 65, 117–149 (1944).
- V. L. Ginzburg and L. D. Landau, "On the Theory of Superconductivity", *Zh. Eksp. Teor. Fiz.* 20, 1064–1082 (1950).
- B. S. Deaver and W. M. Fairbank, *Phys. Rev. Lett.* 7, 43–46 (1961); K. von Klitzing, G. Dorda, and M. Pepper, *Phys. Rev. Lett.* 45, 494–497 (1980).
- K. G. Wilson, "Renormalization Group and Critical Phenomena. I & II", *Phys. Rev. B* 4, 3174–3205 (1971).
- J. A. Lipa et al., "Specific heat of liquid helium in zero gravity very near the lambda point", *Phys. Rev. B* 68, 174518 (2003).
