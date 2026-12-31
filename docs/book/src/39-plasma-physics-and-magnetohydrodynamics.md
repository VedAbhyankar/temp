# Plasmas and magnetohydrodynamics

In June 1908, George Ellery Hale aimed the sixty-foot tower telescope on Mount Wilson at a dark sunspot crossing the solar disk and placed a polarizing prism in front of his spectrograph. The spectral lines of iron split into doublets and triplets whose polarization flipped between right- and left-circular across opposite sides of the spot—the exact Zeeman signature Pieter Zeeman had observed in Leiden twelve years earlier. Hale had detected magnetic fields of several thousand gauss arching out of incandescent solar gas. Nearly twenty years later, inside glass mercury-arc discharge tubes at General Electric, Irving Langmuir and Lewi Tonks watched ionized vapor oscillate coherently at gigahertz frequencies far too fast for neutral-gas sound waves, coining the word *plasma* for matter whose free charges move collectively under long-range electromagnetic fields.

Part IX followed fundamental laws wherever particles act alone or in clean pairs—inside a hydrogen atom, an atomic nucleus, a colliding electron pair, or the smooth expanding fluid of the cosmos. Yet nearly all visible baryonic matter in stars, solar flares, accretion disks, and laboratory fusion devices exists as ionized plasma, where every charge sits inside the simultaneous Coulomb reach of thousands of neighbors. Unlike the neutral gases of Chapter 22—where short-range collisions last instants and leave molecules ballistic in between—a plasma organizes itself through long-range self-consistent fields. Two complementary frameworks govern this collective medium, each forged in a sharp clash between calculation and experiment. At short scales and fast frequencies, kinetic theory follows the distribution function f(𝐱, 𝐯, t) in six-dimensional phase space and predicts Lev Landau's collisionless damping, argued over for eighteen years before laboratory confirmation. At macroscopic lengths and slow times, magnetohydrodynamics (MHD) welds fluid mechanics to Faraday's and Ampère's laws, revealing Hannes Alfvén's magnetic waves, razor-thin reconnection sheets, and the compound shock structures that carve solar storms and interstellar clouds.

## Debye shielding, quasineutrality, and the plasma frequency {#sec:debye}

A neutral gas admits arbitrary local density ripples without generating long-range restoring forces. Place a single positive test charge +Q inside a hot, quasineutral electron–ion plasma of mean number density n₀ and electron temperature T, and the mobile electrons immediately crowd around +Q while the much heavier ions barely move on electron timescales. In local thermal equilibrium at temperature T, each electron carries electrostatic potential energy −e φ(𝐫), so the electron density obeys the Boltzmann factor

n_e(𝐫) = n₀ exp(+e φ(𝐫) / (k_B T)),

while the background ion density remains fixed at n_i = n₀. Writing Gauss's law in potential form (∇ · 𝐄 = ρ_charge / ε₀ with 𝐄 = −∇φ) for the total charge density ρ_charge = e (n_i − n_e) + Q δ³(𝐫) gives the nonlinear Poisson–Boltzmann equation:

∇²φ = −(e / ε₀) [n₀ − n₀ exp(+e φ / (k_B T))] − (Q / ε₀) δ³(𝐫).

In the weakly coupled regime where thermal energy dominates electrostatic potential energy (e |φ| ≪ k_B T), Taylor-expanding exp(u) = 1 + u + O(u²) cancels the uniform background n₀ identically and leaves the linear screened Helmholtz equation

(∇² − λ_D⁻²) φ(𝐫) = −(Q / ε₀) δ³(𝐫),   λ_D = √(ε₀ k_B T / (n₀ e²)).  {#eq:debye}

Let us solve {{num:eq:debye}} explicitly for a spherically symmetric potential φ = φ(r). Away from the origin (r > 0), the spherical Laplacian is ∇²φ = (1 / r) d²(r φ) / dr². Setting u(r) = r φ(r) reduces {{num:eq:debye}} to the ordinary differential equation

d²u / dr² − λ_D⁻² u = 0,

whose general solution is u(r) = A exp(−r / λ_D) + B exp(+r / λ_D). Requiring the potential to decay as r → ∞ sets B = 0. Matching the short-distance limit r ≪ λ_D to Coulomb's unscreened law φ(r) → Q / (4π ε₀ r) fixes A = Q / (4π ε₀), yielding the Yukawa-screened potential

φ(r) = (Q / (4π ε₀ r)) exp(−r / λ_D).  {#eq:yukawa-plasma}

Check directly that the screening cloud cancels the test charge completely. The induced electron charge density is δρ_e(r) = −e (n_e − n₀) ≈ −(n₀ e² / (k_B T)) φ(r) = −(ε₀ / λ_D²) φ(r). Integrating over all space gives

Q_cloud = ∫_0^∞ 4π r² δρ_e(r) dr = −(Q / λ_D²) ∫_0^∞ r e^{−r / λ_D} dr.

Changing variables to x = r / λ_D (so r dr = λ_D² x dx) and using ∫_0^∞ x e^{−x} dx = 1 yields Q_cloud = −Q identically. Beyond a few *Debye lengths* λ_D, the surrounding cloud cancels the test charge exponentially.

This statistical derivation rests on the continuum assumption that the screening cloud holds many electrons—that is, that the *plasma parameter* (the number of electrons inside one Debye sphere) satisfies

N_D = (4π / 3) n₀ λ_D³ ≫ 1.

When N_D ≫ 1, collective mean fields overwhelm discrete binary scattering, and *quasineutrality* (n_e ≈ n_i) holds automatically across every macroscopic length L ≫ λ_D. (By contrast, inside white-dwarf interiors or strongly compressed laser pellets where N_D ≤ 1, discrete Coulomb correlations dominate and mean-field screening breaks down.)

To see how tightly quasineutrality is enforced in time, displace an entire slab of electrons rigidly by a small distance ξ(t) along x relative to the momentarily frozen ions. A thin sheet of uncompensated surface charge σ = +n₀ e ξ appears on one face and −n₀ e ξ on the opposite face, generating a uniform restoring electric field E_x = σ / ε₀ = n₀ e ξ / ε₀ inside the slab (Chapter 18). Every electron feels the linear restoring force F_x = −e E_x = −(n₀ e² / ε₀) ξ, so Newton's second law m_e d²ξ/dt² = −(n₀ e² / ε₀) ξ produces exact harmonic oscillation at the *electron plasma frequency*

ω_p = √(n₀ e² / (ε₀ m_e)).  {#eq:plasma-freq}

If ions of mass m_i and charge +e also move freely, their displacement ξ_i satisfies m_i d²ξ_i/dt² = +e E_x with E_x = n₀ e (ξ_e − ξ_i) / ε₀. Subtracting the ion acceleration from the electron acceleration yields d²(ξ_e − ξ_i)/dt² = −(ω_{pe}² + ω_{pi}²) (ξ_e − ξ_i), replacing m_e by the reduced mass μ = m_e m_i / (m_e + m_i); because m_e / m_i ≤ 1/1836, the electron term supplies more than 99.9% of the restoring stiffness. Notice the exact structural link between space, time, and temperature: multiplying ω_p by λ_D cancels n₀, e, and ε₀ identically, leaving the one-dimensional electron thermal speed:

ω_p λ_D = √(n₀ e² / (ε₀ m_e)) · √(ε₀ k_B T / (n₀ e²)) = √(k_B T / m_e) = v_th.  {#eq:vth-identity}

The Debye length is the distance a thermal electron travels during one radian of a plasma oscillation.

::: proof Why binary collisions vanish relative to ω_p when N_D ≫ 1
A thermal electron of speed v ~ v_th passing an ion at impact parameter b undergoes a 90° Coulomb deflection when its electrostatic interaction energy equals its kinetic energy, e² / (4π ε₀ b₀) ≈ m_e v², fixing the Landau length

b₀ = e² / (4π ε₀ m_e v²) = 1 / (4π n₀ λ_D²) = 1 / (3 (4π / 3) n₀ λ_D²) · λ_D = λ_D / (3 N_D).

More distant grazing encounters between b₀ and the screening cutoff λ_D deflect the electron by small random angles Δθ ≈ 2 b₀ / b. Because independent random kicks add in variance, the cumulative mean-square deflection per unit path length integrates over all impact parameters b ∈ [b₀, λ_D]:

d⟨(Δθ)²⟩ / ds = ∫_{b₀}^{λ_D} n₀ (2π b db) (2 b₀ / b)² = 8π n₀ b₀² ln(λ_D / b₀).

Setting Λ = λ_D / b₀ ≈ 3 N_D defines the *Coulomb logarithm* ln Λ (typically 10 to 20 across astrophysical and fusion plasmas). The effective 90° electron–ion collision frequency is therefore ν_{ei} ≈ v d⟨(Δθ)²⟩ / ds ≈ 8π n₀ v b₀² ln Λ. Substituting b₀ = λ_D / (3 N_D) and v = ω_p λ_D yields the dimensionless ratio

ν_{ei} / ω_p ≈ (8π / 9) (n₀ λ_D³) (ln Λ) / N_D² = (2 / 3) (ln Λ) / N_D.

Since ln Λ grows only logarithmically while N_D spans 10⁴ to 10¹⁰, ν_{ei} / ω_p ≪ 1 automatically: thousands of plasma oscillations elapse before a single electron suffers one large-angle deflection.
:::

::: example ch39-ex1 Characteristic scales from the ionosphere to a tokamak core
Evaluate λ_D, f_p = ω_p / (2π), and N_D across three distinct cosmic and laboratory plasmas using ε₀ = 8.854 × 10⁻¹² F/m, e = 1.602 × 10⁻¹⁹ C, m_e = 9.109 × 10⁻³¹ kg, and k_B = 1.381 × 10⁻²³ J/K:

1. Earth's ionosphere (n₀ = 10¹² m⁻³, T = 1000 K):
   λ_D = √(8.854 × 10⁻¹² × 1.381 × 10⁻²⁰ / (10¹² × 2.567 × 10⁻³⁸)) = 2.18 mm.
   f_p = 8.98 √(n₀ / m⁻³) Hz = 8.98 MHz (explaining why AM radio below f_p reflects from the ionosphere while FM around 100 MHz passes into space).
   N_D = (4π / 3) (10¹²) (2.182 × 10⁻³)³ = 4.35 × 10⁴ ≫ 1, giving ν_{ei} / ω_p ~ 1.7 × 10⁻⁴.
2. Solar corona (n₀ = 10¹⁵ m⁻³, T = 10⁶ K):
   λ_D = 2.18 mm, f_p = 284 MHz, N_D = 4.35 × 10⁷, and ν_{ei} / ω_p ~ 2.9 × 10⁻⁷.
3. Fusion tokamak core (n₀ = 10²⁰ m⁻³, T = 10⁸ K ≈ 8.6 keV):
   λ_D = 69.0 μm, f_p = 89.8 GHz, N_D = 1.38 × 10⁸, and ν_{ei} / ω_p ~ 1.0 × 10⁻⁷.

Across eight decades in density and five decades in temperature, N_D spans 10⁴ to 10⁸, validating the collisionless mean-field approximation to high precision.
:::

## The Vlasov–Poisson equation, Landau damping, and kinetic instabilities {#sec:vlasov}

When ν_{ei} / ω_p ≪ 1, binary collisions drop out completely and electrons glide smoothly through phase space under the self-consistent electric field generated by all particles together. By Liouville's theorem (Chapter 17), phase-space density f(𝐱, 𝐯, t) stays constant along Hamiltonian trajectories, df / dt = ∂_t f + 𝐯 · ∇_x f + 𝐚 · ∇_v f = 0. Restricting to one spatial and one velocity coordinate (1D1V) with an immobile neutralizing ion background n₀ produces the collisionless *Vlasov–Poisson system*:

∂_t f + v ∂_x f − (e / m_e) E(x, t) ∂_v f = 0,   ∂_x E = (e / ε₀) (n₀ − ∫_{−∞}^{∞} f(x, v, t) dv).  {#eq:vlasov}

In 1938 Anatoly Vlasov linearized {{num:eq:vlasov}} for electrostatic waves proportional to exp(i (k x − ω t)) and encountered a pole at the resonant velocity v = ω / k, where electrons surf steadily alongside the wave crest. Vlasov took the Cauchy principal value across the singularity and concluded that electrostatic plasma waves oscillate indefinitely without damping.

Eight years later, Lev Landau demonstrated that taking a principal value bypasses the initial-value problem. Solving {{num:eq:vlasov}} causally by a Laplace transform in time forces the complex integration contour to detour beneath the pole v = ω / k. Out dropped a strictly negative imaginary frequency γ < 0: electrostatic waves decay exponentially even inside a completely frictionless, time-reversible plasma. Many physicists remained skeptical of "damping without collisions" until 1964, when John Malmberg and Charles Wharton launched electrostatic waves down a magnetized cylindrical plasma column in San Diego and measured exponential damping rates matching Landau's formula across two orders of magnitude.

::: proof Causal Laplace derivation of Bohm–Gross dispersion and Landau damping
Perturb a spatially uniform equilibrium f₀(v) with a single spatial Fourier mode (k > 0): f(x, v, t) = f₀(v) + δf(v, t) exp(i k x) and E(x, t) = δE(t) exp(i k x). Drop the quadratic term δE ∂_v δf to obtain

∂_t δf + i k v δf = (e / m_e) δE(t) f₀'(v),   i k δE(t) = −(e / ε₀) ∫_{−∞}^{∞} δf(v, t) dv.

Define the Laplace transform g̃(s) = ∫_0^∞ e^{−s t} g(t) dt, convergent for Re s > σ₀ (writing s = −i ω, so convergence begins in the upper half-plane Im ω > σ₀). Integrating ∂_t δf by parts yields s δf̃(v, s) − δf(v, 0), so

(s + i k v) δf̃(v, s) = δf(v, 0) + (e / m_e) δẼ(s) f₀'(v).

Factor s + i k v = i k (v − ω / k), divide through, and substitute δf̃ into the transformed Poisson equation i k δẼ = −(e / ε₀) ∫ δf̃ dv:

i k δẼ(ω) = −(e / (i k ε₀)) ∫_{−∞}^{∞} [δf(v, 0) / (v − ω / k)] dv − [e² / (i k ε₀ m_e)] δẼ(ω) ∫_{−∞}^{∞} [f₀'(v) / (v − ω / k)] dv.

Divide both sides by i k (using −1 / (i k)² = +1 / k²) and collect δẼ(ω) on the left:

ε(k, ω) δẼ(ω) = [e / (ε₀ k²)] ∫_{−∞}^{∞} [δf(v, 0) / (v − ω / k)] dv,

where the kinetic dielectric function is defined for Im ω > 0 by

ε(k, ω) = 1 − (e² / (ε₀ m_e k²)) ∫_C [f₀'(v) / (v − ω / k)] dv.  {#eq:landau-disp}

Because the Laplace integral starts with Im ω > 0, the pole v_p = ω / k originates above the real v-axis. Inverting the transform shifts the Bromwich contour downward across the poles of δẼ(ω) = N(k, ω) / ε(k, ω), picking up the slowest-decaying zero ω = ω_r + i γ of the analytically continued function ε(k, ω). Analytic continuation into Im ω < 0 drags the velocity contour C underneath the pole v_p (the *Landau contour*).

In the weakly damped limit |γ| ≪ ω_r, let v_φ = ω_r / k and evaluate the contour integral by the Sokhotski–Plemelj identity as Im v_p → 0⁺:

∫_C [f₀'(v) / (v − v_φ)] dv = P.V. ∫_{−∞}^{∞} [f₀'(v) / (v − v_φ)] dv + i π f₀'(v_φ).

Separate ε(k, ω_r) = Re ε(k, ω_r) + i Im ε(k, ω_r) using ω_p² = n₀ e² / (ε₀ m_e):

Re ε(k, ω_r) = 1 − (ω_p² / (n₀ k²)) P.V. ∫_{−∞}^{∞} [f₀'(v) / (v − v_φ)] dv,

Im ε(k, ω_r) = −π (ω_p² / (n₀ k²)) f₀'(v_φ).

Integrate Re ε by parts once (the boundary terms vanish for decaying tails):

P.V. ∫_{−∞}^{∞} [f₀'(v) / (v − v_φ)] dv = P.V. ∫_{−∞}^{∞} [f₀(v) / (v − v_φ)²] dv.

Take a Maxwellian equilibrium f₀(v) = n₀ (2π v_th²)⁻¹/² exp(−v² / (2 v_th²)) at long wavelengths (k λ_D ≪ 1, so v_φ ≫ v_th). Expand the kernel geometrically in powers of v / v_φ:

1 / (v − v_φ)² = (1 / v_φ²) (1 − v / v_φ)⁻² = (1 / v_φ²) [1 + 2 (v / v_φ) + 3 (v / v_φ)² + 4 (v / v_φ)³ + …].

Using the Gaussian moments n₀⁻¹ ∫ f₀ dv = 1, ⟨v⟩ = 0, ⟨v²⟩ = v_th², and ⟨v³⟩ = 0, the real part evaluates to

Re ε(k, ω_r) ≈ 1 − (ω_p² / (k² v_φ²)) [1 + 3 v_th² / v_φ²] = 1 − (ω_p² / ω_r²) (1 + 3 k² v_th² / ω_r²).

Setting Re ε(k, ω_r) = 0 and iterating once (replacing ω_r² ≈ ω_p² in the small correction term and recalling v_th = ω_p λ_D) gives the *Bohm–Gross* thermal dispersion relation:

ω_r² ≈ ω_p² (1 + 3 k² λ_D²).  {#eq:bohm-gross}

Now expand ε(k, ω_r + i γ) ≈ Re ε(k, ω_r) + i [γ (∂ Re ε / ∂ω_r) + Im ε(k, ω_r)] = 0. To leading order in k λ_D ≪ 1, ∂ Re ε / ∂ω_r ≈ 2 ω_p² / ω_r³ ≈ 2 / ω_p. Solving for γ yields

γ = −Im ε(k, ω_r) / (∂ Re ε / ∂ω_r) ≈ (π / 2) (ω_p³ / (n₀ k²)) f₀'(v_φ).

Evaluate the Maxwellian derivative f₀'(v_φ) / n₀ = −(v_φ / v_th²) (2π v_th²)⁻¹/² exp(−v_φ² / (2 v_th²)). Substituting v_φ = ω_r / k ≈ ω_p / k and v_th = ω_p λ_D turns the prefactor into

−(π / (2 √(2π))) [ω_p³ · ω_p / (k³ v_th³)] = −√(π / 8) [ω_p / (k λ_D)³].

In the exponent, retain the Bohm–Gross frequency shift {{num:eq:bohm-gross}}, which contributes an O(1) factor because −1 / (2 k² λ_D²) is large:

−ω_r² / (2 k² v_th²) ≈ −[ω_p² (1 + 3 k² λ_D²)] / (2 k² ω_p² λ_D²) = −1 / (2 k² λ_D²) − 3/2.

Combining prefactor and exponent establishes *Landau's damping rate*:

γ = −√(π / 8) [ω_p / (k λ_D)³] exp(−1 / (2 k² λ_D²) − 3/2).  {#eq:landau-gamma}

For k λ_D = 0.3, {{num:eq:bohm-gross}} gives ω_r = 1.127 ω_p and {{num:eq:landau-gamma}} gives γ = −0.0200 ω_p, a crisp observable decay within a few wave periods.
:::

Notice the decisive role of the sign of f₀'(v_φ). Near a monotonically falling Maxwellian tail, f₀'(v_φ) < 0, so slightly more electrons travel just slower than the wave crest (taking net forward energy from E) than just faster (returning energy to E), driving γ < 0. Conversely, whenever a distribution has a sufficiently deep minimum with f₀'(v_φ) > 0, the sign flips and the wave grows exponentially.

::: example ch39-ex2 Exact solution of the cold two-stream instability
Consider two equal cold electron beams drifting at opposite speeds +v₀ and −v₀ with individual plasma frequency ω_b (so total density gives ω_p² = 2 ω_b²):

f₀(v) = ½ n₀ [δ(v − v₀) + δ(v + v₀)].

Insert f₀ into {{num:eq:landau-disp}} and integrate by parts once (∫ δ(v ∓ v₀) / (v − ω/k)² dv = 1 / (v₀ ∓ ω/k)²):

ε(k, ω) = 1 − ω_b² / (ω − k v₀)² − ω_b² / (ω + k v₀)² = 0.

Multiply through by (ω² − k² v₀²)² and expand:

(ω² − k² v₀²)² − ω_b² [(ω + k v₀)² + (ω − k v₀)²] = 0.

Notice that the cross terms ±2 ω k v₀ cancel, leaving a quadratic equation in Ω² ≡ ω²:

Ω⁴ − 2 (k² v₀² + ω_b²) Ω² + k² v₀² (k² v₀² − 2 ω_b²) = 0.

Solving via the quadratic formula yields

ω² = k² v₀² + ω_b² ± ω_b √(ω_b² + 4 k² v₀²).

The upper (+) branch is strictly positive (stable oscillations). The lower (−) branch turns negative—producing a purely growing unstable mode ω = +i γ—whenever k² v₀² < 2 ω_b², equivalently k v₀ < √2 ω_b = ω_p. Maximizing γ² = ω_b √(ω_b² + 4 k² v₀²) − k² v₀² − ω_b² with respect to x = k² v₀² / ω_b² sets 2 / √(1 + 4 x) − 1 = 0, giving x = 3/4 (k v₀ = (√3 / 2) ω_b) and peak growth rate γ_max = ω_b / 2. Free kinetic energy of counter-streaming beams converts rapidly into electrostatic fields until particles trap inside the wave troughs.
:::

::: figure vlasov-landau-decay
{{svg:ch39.vlasov_landau_damping}}
Logarithmic electrostatic energy log₁₀ E_elec(t) computed directly by the 1D1V Cheng–Knorr Strang-split semi-Lagrangian Vlasov–Poisson solver, showing damped Langmuir oscillations at ω ≈ ω_p.
:::

How does exact time reversibility square with exponential damping? Because the phase-space flow 𝐮 = (v, −e E / m_e) is strictly incompressible (∂_x v + ∂_v (−e E / m_e) = 0), every Casimir functional ∫ C(f) dx dv—including fine-grained entropy −∫ f ln f dx dv and the L² norm ∫ f² dx dv—is conserved identically for all time. When the macroscopic field E(x, t) damps away, its perturbation survives as ballistic free-streaming ripples δf(v, t) ∝ exp(i k x − i k v t) sheared ever more finely in velocity space; integrating over v averages those rapid oscillations to zero by the Riemann–Lebesgue lemma. In 1968, Malmberg, Wharton, Gould, and O'Neil proved experimentally that the buried phase memory remains intact: launching a first wave pulse of wavenumber k₁ at t = 0 and a second pulse of wavenumber k₂ > k₁ at t = τ couples them nonlinearly into a beat perturbation proportional to exp[i (k₂ − k₁) x − i (k₂ (t − τ) − k₁ t) v]. The velocity-dependent phase vanishes identically at the *echo time*

t_echo = k₂ τ / (k₂ − k₁),

causing a spontaneous macroscopic *plasma-wave echo* to rise out of thermal noise long after both original waves vanished.

## Single-fluid MHD, Alfvén waves, shocks, and magnetic reconnection {#sec:mhd}

On astrophysical and fusion scales where lengths vastly exceed λ_D and timescales vastly exceed ω_p⁻¹, tracking individual electron and ion velocities yields diminishing returns. Write the continuity and momentum equations for electrons (mass m_e, charge −e, density n_e, pressure p_e, velocity 𝐮_e) and singly charged ions (m_i, +e, n_i, p_i, 𝐮_i) coupled by collisional friction ±𝐑_{ei}:

∂_t (n_s m_s) + ∇ · (n_s m_s 𝐮_s) = 0,

n_s m_s (∂_t 𝐮_s + (𝐮_s · ∇) 𝐮_s) = −∇p_s + q_s n_s (𝐄 + 𝐮_s × 𝐁) + 𝐑_s   (s = e, i).

Assume quasineutrality n_e ≈ n_i ≡ n, and define the total mass density ρ = n (m_i + m_e), center-of-mass fluid velocity 𝐯 = (m_i 𝐮_i + m_e 𝐮_e) / (m_i + m_e), total scalar pressure p = p_i + p_e, and electric current density 𝐉 = n e (𝐮_i − 𝐮_e). Sum the two continuity equations to get ∂_t ρ + ∇ · (ρ 𝐯) = 0. Sum the two momentum equations: the internal friction cancels by Newton's third law (𝐑_{ei} + 𝐑_{ie} = 0), the electric forces ±n e 𝐄 cancel by quasineutrality, and the magnetic terms combine into 𝐉 × 𝐁, leaving (to leading order in m_e / m_i ≪ 1)

ρ (∂_t 𝐯 + (𝐯 · ∇) 𝐯) = −∇p + 𝐉 × 𝐁.

For non-relativistic bulk flows (v ≪ c), Maxwell's displacement current scales relative to ∇ × 𝐁 as (ε₀ μ₀ ∂_t 𝐄) / (∇ × 𝐁) ~ (v / c)² ≪ 1, so Ampère's law simplifies to ∇ × 𝐁 = μ₀ 𝐉. Expand the Lorentz force using the vector identity (∇ × 𝐁) × 𝐁 = (𝐁 · ∇) 𝐁 − ½ ∇(B²):

𝐉 × 𝐁 = (1 / μ₀) (∇ × 𝐁) × 𝐁 = (1 / μ₀) (𝐁 · ∇) 𝐁 − ∇(B² / (2 μ₀)).

Because ∇ · 𝐁 = 0, the directional derivative writes in pure divergence form (𝐁 · ∇) 𝐁 = ∇ · (𝐁 𝐁). Combining continuity, momentum, Faraday's law ∂_t 𝐁 = −∇ × 𝐄, and resistive Ohm's law 𝐄 + 𝐯 × 𝐁 = η 𝐉 (where η is electrical resistivity, giving ∇ × 𝐄 = −∇ × (𝐯 × 𝐁) + (η / μ₀) ∇ × (∇ × 𝐁) = −∇ × (𝐯 × 𝐁) − (η / μ₀) ∇²𝐁) yields the conservative *magnetohydrodynamics (MHD)* system:

∂_t ρ + ∇ · (ρ 𝐯) = 0,

∂_t (ρ 𝐯) + ∇ · [ρ 𝐯 𝐯 + (p + B² / (2 μ₀)) I − 𝐁 𝐁 / μ₀] = 0,

∂_t 𝐁 = ∇ × (𝐯 × 𝐁) + (η / μ₀) ∇²𝐁,   ∇ · 𝐁 = 0.  {#eq:mhd}

The Maxwell magnetic stress splits cleanly into an isotropic *magnetic pressure* p_B = B² / (2 μ₀) pushing perpendicular to field lines and an anisotropic *magnetic tension* B² / μ₀ pulling along curved field lines like stretched elastic cords. Comparing the convective term |∇ × (𝐯 × 𝐁)| ~ v B / L against the resistive diffusion term |(η / μ₀) ∇²𝐁| ~ η B / (μ₀ L²) defines the dimensionless *magnetic Reynolds number*

R_m = μ₀ v L / η.

When R_m ≫ 1 (ideal MHD), the fluid dominates diffusion; when R_m ≪ 1, the induction equation reduces to the pure vector diffusion PDE ∂_t 𝐁 = (η / μ₀) ∇²𝐁 (Chapter 30), erasing field gradients over the resistive timescale τ_diff = μ₀ L² / η.

::: proof Alfvén's frozen-in flux theorem and transverse MHD wave speed
Compute the rate of change of magnetic flux Φ_B = ∫_{S(t)} 𝐁 · d𝐒 through any material surface S(t) carried by the plasma velocity 𝐯. In time dt, a boundary line element d𝐥 sweeps out an area (𝐯 dt) × d𝐥, adding flux ∫_{∂S} 𝐁 · [(𝐯 × d𝐥)] dt = −∫_{∂S} (𝐯 × 𝐁) · d𝐥 dt. Applying Stokes's theorem and combining with the local rate ∂_t 𝐁 (using ∇ · 𝐁 = 0) gives

dΦ_B / dt = ∫_{S(t)} [∂_t 𝐁 − ∇ × (𝐯 × 𝐁)] · d𝐒.

Substitute the induction equation from {{num:eq:mhd}}:

dΦ_B / dt = (η / μ₀) ∫_{S(t)} (∇²𝐁) · d𝐒.

In the ideal limit (η → 0, or R_m ≫ 1), dΦ_B / dt = 0 identically for every moving surface: magnetic field lines are *frozen into* the conducting fluid and dragged wherever the plasma flows.

Now perturb a uniform static magnetized plasma (ρ₀, p₀, 𝐁₀ = B₀ 𝐱̂, 𝐯₀ = 0) by a small incompressible transverse shear displacement δ𝐯 = v_y(x, t) ŷ and δ𝐁 = b_y(x, t) ŷ (satisfying δρ = δp = 0 and ∇ · δ𝐁 = 0 identically). Linearizing {{num:eq:mhd}} at η = 0 gives

ρ₀ ∂_t v_y = (B₀ / μ₀) ∂_x b_y,   ∂_t b_y = B₀ ∂_x v_y.

Differentiate the first equation in time and substitute the second:

∂_t² v_y = v_A² ∂_x² v_y,   v_A = B₀ / √(μ₀ ρ₀).  {#eq:alfven}

The exact wave speed v_A equals the speed √(T / μ) of a plucked string carrying tension T = B₀² / μ₀ and linear mass density ρ₀.
:::

When Hannes Alfvén announced these magnetic waves in *Nature* in 1942, leading authorities dismissed them because Maxwell's vacuum equations hold no such low-frequency mode; eight years later, Stig Lundquist observed them in liquid mercury, and spacecraft later measured them streaming continuously through the solar wind—earning Alfvén the 1970 Nobel Prize.

In a compressible plasma with adiabatic sound speed c_s = √(γ p₀ / ρ₀), magnetic pressure and gas pressure cooperate and compete, splitting wave propagation at angle θ to 𝐁₀ into fast and slow *magnetosonic* branches:

v_{f,s}² = ½ [c_s² + v_A² ± √((c_s² + v_A²)² − 4 c_s² v_A² cos² θ)].  {#eq:magnetosonic}

::: proof Exact derivation of the three ideal MHD wave branches
Perturb the uniform equilibrium (ρ₀, p₀, 𝐁₀ = B₀ 𝐳̂, 𝐯₀ = 0) by a plane wave proportional to exp(i (𝐤 · 𝐱 − ω t)) with wavevector 𝐤 = (k sin θ, 0, k cos θ) in the x–z plane. Linearizing continuity, adiabatic closure δp = c_s² δρ, induction ∂_t δ𝐁 = ∇ × (δ𝐯 × 𝐁₀), and momentum ρ₀ ∂_t δ𝐯 = −∇δp + (∇ × δ𝐁) × 𝐁₀ / μ₀ yields

ω δρ = ρ₀ (𝐤 · δ𝐯),   ω δ𝐁 = −𝐤 × (δ𝐯 × 𝐁₀) = B₀ [(𝐤 · δ𝐯) 𝐳̂ − k_z δ𝐯],

using the vector triple product 𝐚 × (𝐛 × 𝐜) = (𝐚 · 𝐜) 𝐛 − (𝐚 · 𝐛) 𝐜 with 𝐤 · 𝐁₀ = k_z B₀. Write out the momentum equation in Fourier space:

ω ρ₀ δ𝐯 = 𝐤 δp − (1 / μ₀) (𝐤 × δ𝐁) × 𝐁₀ = 𝐤 c_s² (ρ₀ / ω)(𝐤 · δ𝐯) + (1 / μ₀) [(𝐁₀ · 𝐤) δ𝐁 − (𝐁₀ · δ𝐁) 𝐤].

Multiply by ω and substitute ω δ𝐁 = B₀ [(𝐤 · δ𝐯) 𝐳̂ − k_z δ𝐯] (noting 𝐁₀ · δ𝐁 = B₀² k_x δv_x / ω and v_A² = B₀² / (μ₀ ρ₀)):

- *y-component (perpendicular to both 𝐤 and 𝐁₀):* Because k_y = 0, both pressure and magnetic-pressure terms drop out identically, leaving

  (ω² − k² v_A² cos² θ) δv_y = 0,

  the pure incompressible shear Alfvén mode propagating at phase speed v_φ = v_A |cos θ|.

- *x–z coupled block:* Collecting coefficients of δv_x and δv_z produces the symmetric 2 × 2 matrix equation

  [ω² − k² (c_s² sin² θ + v_A²)] δv_x − (k² c_s² sin θ cos θ) δv_z = 0,

  −(k² c_s² sin θ cos θ) δv_x + (ω² − k² c_s² cos² θ) δv_z = 0.

Setting the determinant to zero gives

ω⁴ − k² (c_s² + v_A²) ω² + k⁴ c_s² v_A² cos² θ = 0.

Here the cross terms k⁴ c_s⁴ sin² θ cos² θ cancel cleanly against the product term k⁴ c_s⁴ sin² θ cos² θ. Solving this quadratic in v_φ² = (ω / k)² yields {{num:eq:magnetosonic}} identically. Moreover, evaluating the characteristic polynomial P(u) = u² − (c_s² + v_A²) u + c_s² v_A² cos² θ at u = v_A² cos² θ yields P(v_A² cos² θ) = −v_A⁴ sin² θ cos² θ ≤ 0, proving the exact phase-speed ordering 0 ≤ v_s ≤ v_A |cos θ| ≤ v_f for every angle θ. At θ = π / 2, the slow mode stalls (v_s = 0) and the fast mode combines pressures in quadrature: v_f = √(c_s² + v_A²).
:::

::: figure mhd-friedrichs-applet
{{applet:ch39.mhd_waves}}
Interactive MHD Friedrichs phase-speed polar diagram. Sweep the acoustic-to-Alfvén ratio c_s / v_A (and plasma beta β_p = (2 / γ)(c_s / v_A)²) and propagation angle θ relative to B₀ to inspect all three ideal MHD branches—fast magnetosonic v_f(θ) (blue), shear Alfvén v_A |cos θ| (green dashed), and slow magnetosonic v_s(θ) (pink)—verifying v_s ≤ v_A |cos θ| ≤ v_f across every direction.
:::

::: example ch39-ex3 Solar corona Alfvén speed, plasma beta, and resistive timescales
In a typical active solar coronal loop, hydrogen proton density is n₀ = 10¹⁵ m⁻³ (ρ₀ = n₀ m_p = 1.673 × 10⁻¹² kg/m³), temperature is T = 2 × 10⁶ K (two-species thermal pressure p₀ = 2 n₀ k_B T = 5.52 × 10⁻² Pa, sound speed c_s = √(γ p₀ / ρ₀) = 235 km/s for γ = 5/3), and magnetic field strength is B₀ = 5 × 10⁻³ T (50 gauss).

1. *Alfvén speed:* v_A = B₀ / √(μ₀ ρ₀) = 5 × 10⁻³ / √(1.257 × 10⁻⁶ × 1.673 × 10⁻¹²) = 3450 km/s—nearly fifteen times faster than the acoustic speed.
2. *Plasma beta (ratio of gas pressure to magnetic pressure):*
   β_p = p₀ / (B₀² / (2 μ₀)) = 2 μ₀ p₀ / B₀² = (2 × 1.257 × 10⁻⁶ × 5.523 × 10⁻²) / (2.5 × 10⁻⁵) = 5.55 × 10⁻³ ≪ 1.
   Magnetic pressure overwhelms gas pressure by a factor of 180, locking coronal plasma onto the rigid magnetic archways seen in extreme-ultraviolet solar images.
3. *Magnetic Reynolds number and diffusion time:* Spitzer resistivity at 2 × 10⁶ K is η ≈ 2 × 10⁻⁷ Ω·m. Across a loop of scale L = 10⁷ m moving at v = 10⁵ m/s, R_m = μ₀ v L / η ≈ 6.3 × 10¹². Global resistive diffusion takes τ_diff = μ₀ L² / η ≈ 2.0 × 10⁷ years, whereas an Alfvén wave crosses the loop in τ_A = L / v_A ≈ 2.9 s—justifying ideal frozen-in MHD everywhere outside razor-thin current sheets.
:::

Those razor-thin current sheets resolve a long-standing solar paradox: if global diffusion takes twenty million years, how does a solar flare release 10²⁵ J of magnetic energy in minutes? Inside a narrow *Sweet–Parker reconnection layer* of half-length L and half-thickness δ ≪ L separating oppositely directed fields ±B₀, three elementary conservation laws govern steady-state inflow at speed v_in and outflow at speed v_out:
1. Steady induction balance (flux swept in equals flux diffused away): v_in B₀ = (η / μ₀) B₀ / δ ⇒ v_in δ = η / μ₀.
2. Mass conservation (incompressible sheet): v_in L = v_out δ ⇒ v_in / v_out = δ / L.
3. Magnetic-to-kinetic energy conversion: ½ ρ v_out² = B₀² / (2 μ₀) ⇒ v_out = v_A.

Multiplying the first two relations gives v_in² = (η / (μ₀ L)) v_A, or in terms of the dimensionless *Lundquist number* S ≡ μ₀ v_A L / η:

v_in / v_A = δ / L = S^{−1/2}.  {#eq:sweet-parker}

For our coronal loop (S = 2.2 × 10¹⁴), {{num:eq:sweet-parker}} predicts v_in = 0.23 m/s and reconnection timescale τ_SP = τ_A √S ≈ 494 days—far faster than twenty million years, yet still four orders of magnitude slower than observed solar flares. At high S > 10⁴, the thin Sweet–Parker sheet shatters via the *plasmoid instability* into chains of magnetic islands that drive fast reconnection independent of resistivity.

Finite-amplitude MHD waves also steepen into shock discontinuities far richer than ordinary gas dynamics (Chapter 16). Writing [[Q]] = Q_2 − Q_1 for the jump across a stationary planar shock at x = 0 (with constant normal field B_x demanded by ∇ · 𝐁 = 0), the conservative divergence structure of {{num:eq:mhd}} enforces exact *MHD Rankine–Hugoniot jump conditions*:

[[ρ v_x]] = 0,   [[ρ v_x² + p + B_y² / (2 μ₀)]] = 0,   [[ρ v_x v_y − B_x B_y / μ₀]] = 0,   [[v_x B_y − v_y B_x]] = 0,

together with total energy flux continuity. Unlike a pure acoustic shock, where only one compression jump exists, coupling transverse field B_y and flow v_y admits fast shocks, slow shocks, rotational discontinuities (where |𝐁| and ρ remain constant while 𝐁 rotates), and *compound shocks* in which B_y reverses sign across a slow shock attached to a rarefaction fan—the hallmark structure of the Brio–Wu Riemann problem.

::: figure mhd-brio-wu
{{svg:ch39.mhd_brio_wu_shock}}
1D Brio–Wu magnetohydrodynamic shock tube solved by the conservative Rusanov finite-volume MHD solver (`MHD1D`), resolving the fast rarefaction, compound slow shock, contact discontinuity, and transverse magnetic field reversal Bᵧ(x).
:::

## Collective plasma behavior in context {#sec:plasma-close}

::: sim
Pure-Python plasma solvers `MHD1D` (including `MHD1D.set_brio_wu()` for the Riemann shock tube) and `VlasovPoisson1D` live in `simulation/solvers/plasma.py`. Run `worlds/general/FRONTIER_PLASMA_MHD_ALFVEN.scene` to verify Alfvén wave energy conservation and resistive decay, `worlds/general/FRONTIER_VLASOV_LANDAU_DAMPING.scene` for kinetic Landau damping in 1D1V phase space, and `worlds/films/OPUS_ACT3_BRIDGE_LATTICE_VLASOV.scene` for paired discrete-lattice and kinetic-plasma phase-space evolution.
:::

From Hale's sunspot doublets to Malmberg's plasma echoes, Alfvén's magnetic waves, and Sweet–Parker reconnection sheets, ionized matter teaches a single lesson: microscopic laws remain simple and time-reversible, yet long-range coupling across millions of bodies breeds collective modes, collisionless damping, and sharp shocks invisible to any single-particle trajectory. When the same collective question shifts from a tenuous ionized gas to a dense, cold crystal—where 10²³ atoms lock into periodic order and electrons obey Pauli exclusion—emergent laws sharpen further still, forcing physics to confront how macroscopic phases change abruptly at critical points. Chapter 40 takes up that crystalline and statistical frontier.

## Problems

::: problem ch39-p1 estimate
Compute the Debye length λ_D, plasma frequency f_p = ω_p / (2π), and Debye sphere count N_D for the solar wind at 1 AU (n₀ = 5 × 10⁶ m⁻³, T = 10⁵ K) and for an inertial-confinement fusion pellet (n₀ = 10³⁰ m⁻³, T = 5 × 10⁷ K). In which regime is the weakly coupled Vlasov approximation better satisfied?
::: shows
For the solar wind, λ_D = 9.76 m, f_p = 20.1 kHz, and N_D = 1.95 × 10¹⁰ ≫ 1 (deeply weakly coupled). For the ICF pellet, λ_D = 4.88 × 10⁻¹⁰ m, f_p = 9.0 PHz, and N_D = 4.9 × 10² (still > 1, though Coulomb collisions become frequent).
:::

::: problem ch39-p2 derivation
Verify that the nonlinear Vlasov–Poisson system {{num:eq:vlasov}} conserves total particle count ∫ f dx dv, total kinetic plus electrostatic energy ∫ ½ m_e v² f dx dv + ½ ε₀ ∫ E² dx, and every Casimir functional ∫ C(f) dx dv (such as fine-grained entropy −∫ f ln f dx dv) for periodic boundary conditions in x and decaying tails in v.
::: shows
Because the phase-space flow (v, −e E / m_e) is divergence-free (∂_x v + ∂_v (−e E / m_e) = 0), integrating ∂_t C(f) = −∇_{x,v} · (u C(f)) over the domain vanishes identically by the divergence theorem. Energy balance follows by multiplying {{num:eq:vlasov}} by ½ m_e v², integrating by parts in v, and eliminating J = −e ∫ v f dv via Ampère's law ε₀ ∂_t E = −J.
:::

::: problem ch39-p3 derivation
Linearize the ideal MHD equations {{num:eq:mhd}} (η = 0) with adiabatic closure p / ρ^γ = const about a uniform equilibrium (ρ₀, p₀, 𝐁₀ = B₀ 𝐱̂, 𝐯₀ = 0) for a plane wave propagating at angle θ to 𝐁₀ in the x–y plane, and verify that the eigenvalue problem splits into the pure transverse Alfvén mode ω² = k² v_A² cos² θ and the fast/slow magnetosonic quadratic yielding {{num:eq:magnetosonic}}.
::: shows
The z-component decouples directly into ω² = k² v_A² cos² θ. Eliminating δρ, δp, and δ𝐁 in the x–y plane gives a 2 × 2 symmetric matrix whose determinant (ω² − k² c_s²)(ω² − k² v_A²) − k⁴ c_s² v_A² sin² θ = 0 yields {{num:eq:magnetosonic}} via the quadratic formula.
:::

::: problem ch39-p4 derivation
Using the cold two-stream dispersion relation from Example `ch39-ex2`, verify that at the exact threshold of marginal stability k v₀ = √2 ω_b, the lower branch satisfies ω = 0 with a double root in ω, and derive the exact width of the unstable wavenumber band and peak growth rate γ_max = ω_b / 2 by differentiating ω²(k) with respect to k².
::: shows
At k² v₀² = 2 ω_b², the constant term k² v₀²(k² v₀² − 2 ω_b²) vanishes identically, leaving ω² [ω² − 6 ω_b²] = 0. Differentiating ω² = x + 1 − √(1 + 4 x) (with x = k² v₀² / ω_b²) sets 1 − 2 / √(1 + 4 x) = 0 ⇒ x = 3/4, where ω² = 3/4 + 1 − 2 = −1/4 ⇒ γ_max = ω_b / 2.
:::

::: problem ch39-p5 computational
Run `VlasovPoisson1D` in `mode two_stream` and measure the exponential growth rate of `electric_energy()` during the linear phase before vortex trapping saturates the field amplitude.
::: shows
With `nx=24, nv=24, length=12.56637`, the two-stream mode grows exponentially across t ≈ 2–12 (slope of ln E_elec equals 2 γ) before rolling over into phase-space BGK holes.
:::

## Notes and references

- G. E. Hale, "On the Probable Existence of a Magnetic Field in Sun-Spots", *Astrophys. J.* 28, 315–343 (1908).
- L. Tonks and I. Langmuir, "Oscillations in Ionized Gases", *Phys. Rev.* 33, 195–210 (1929).
- H. Alfvén, "Existence of Electromagnetic-Hydrodynamic Waves", *Nature* 150, 405–406 (1942).
- L. D. Landau, "On the Vibrations of the Electronic Plasma", *J. Phys. (USSR)* 10, 25–34 (1946).
- J. H. Malmberg and C. B. Wharton, "Collisionless Damping of Electrostatic Plasma Waves", *Phys. Rev. Lett.* 13, 184–186 (1964); J. H. Malmberg, C. B. Wharton, R. W. Gould, and T. M. O'Neil, *Phys. Rev. Lett.* 20, 95–97 (1968).
- E. N. Parker, "Sweet's Mechanism for Merging Magnetic Fields in Conducting Fluids", *J. Geophys. Res.* 62, 509–520 (1957).
- M. Brio and C. C. Wu, "An Upwind Differencing Scheme for the Equations of Ideal Magnetohydrodynamics", *J. Comput. Phys.* 75, 400–422 (1988).
