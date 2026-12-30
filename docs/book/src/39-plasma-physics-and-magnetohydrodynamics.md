# Plasmas and magnetohydrodynamics

In June 1908, George Ellery Hale aimed the sixty-foot tower telescope on Mount Wilson at a dark sunspot crossing the solar disk and placed a polarizing prism in front of his spectrograph. The spectral lines of iron split cleanly into doublets and triplets whose polarization flipped between right- and left-circular across opposite sides of the spot—the exact Zeeman signature Pieter Zeeman had observed in Leiden twelve years earlier. Hale had detected magnetic fields of several thousand gauss arching out of incandescent solar gas. Nearly twenty years later, inside glass mercury-arc discharge tubes at General Electric, Irving Langmuir and Lewi Tonks watched ionized vapor oscillate coherently at gigahertz frequencies far too fast for neutral-gas sound waves, coining the word *plasma* for matter whose free charges move collectively under long-range electromagnetic fields.

Unlike the neutral gases of Chapter 22—where billiard-ball collisions last instants and leave particles straight-line ballistic in between—a plasma places every charge inside the simultaneous Coulomb reach of thousands of neighbors. Two complementary frameworks govern this collective medium, each born of a striking clash between calculation and experiment. At short scales and fast frequencies, kinetic theory follows the distribution function f(𝐱, 𝐯, t) in phase space and predicts Landau's astonishing collisionless damping, argued over for eighteen years before laboratory verification. At macroscopic lengths and slow times, magnetohydrodynamics (MHD) welds fluid mechanics to Faraday's and Ampère's laws, revealing Hannes Alfvén's magnetic waves and the sharp shock structures that carve solar storms and interstellar clouds.

## Debye shielding, quasineutrality, and the plasma frequency {#sec:debye}

A neutral gas admits arbitrary local density ripples without generating long-range restoring forces. Place a single positive test charge +Q inside a hot, quasineutral electron–ion plasma of mean density n₀ and electron temperature T, and the mobile electrons immediately crowd around +Q while ions drift only negligibly on electron timescales. In thermal equilibrium at temperature T, the electron density follows the Boltzmann weight n_e(𝐫) = n₀ exp(+e φ(𝐫) / (k_B T)). Writing Poisson's equation with fixed background ions n₀ and the point charge +Q gives

∇²φ = −(ρ_charge / ε₀) = −(e / ε₀) [n₀ − n₀ exp(+e φ / (k_B T))] − (Q / ε₀) δ³(𝐫).

In the weak-coupling regime where thermal energy dominates electrostatic potential energy (e |φ| ≪ k_B T), Taylor-expanding exp(u) ≈ 1 + u cancels the background density n₀ and produces the screened Helmholtz equation

(∇² − λ_D⁻²) φ(𝐫) = −(Q / ε₀) δ³(𝐫),   λ_D = √(ε₀ k_B T / (n₀ e²)).  {#eq:debye}

Its spherically symmetric decaying solution is the Yukawa-screened potential

φ(r) = (Q / (4π ε₀ r)) exp(−r / λ_D).  {#eq:yukawa-plasma}

Beyond a few *Debye lengths* λ_D, the surrounding cloud cancels the test charge exponentially. Notice that this statistical derivation works only when the cloud contains many electrons rather than a fraction of one—that is, when the plasma parameter

N_D = (4π / 3) n₀ λ_D³ ≫ 1.

When N_D ≫ 1, the plasma is weakly coupled, collective mean fields dominate discrete binary scattering, and charge neutrality holds automatically on every scale L ≫ λ_D. (By contrast, inside white-dwarf interiors or dense laser-compressed pellets where N_D ≤ 1, discrete Coulomb correlations return.)

Now test what happens when quasineutrality is momentarily broken. Imagine shifting an entire slab of electrons rigidly by a small distance ξ along x relative to the heavier, momentarily frozen ions. A thin sheet of uncompensated surface charge σ = +n₀ e ξ appears on one face and −n₀ e ξ on the opposite face, generating a uniform restoring electric field E_x = n₀ e ξ / ε₀ inside the slab. Every electron experiences the linear Hooke-like force −e E_x = −(n₀ e² / ε₀) ξ, so Newton's second law m_e d²ξ/dt² = −(n₀ e² / ε₀) ξ yields exact harmonic oscillation at the *electron plasma frequency*

ω_p = √(n₀ e² / (ε₀ m_e)).  {#eq:plasma-freq}

Notice the exact structural bridge linking space, time, and temperature: multiplying ω_p by the Debye length λ_D cancels n₀, e, and ε₀ identically, leaving the electron thermal speed:

ω_p λ_D = √(n₀ e² / (ε₀ m_e)) · √(ε₀ k_B T / (n₀ e²)) = √(k_B T / m_e) = v_th.  {#eq:vth-identity}

The Debye length is simply the distance a thermal electron travels during one radian of a plasma oscillation.

::: example ch39-ex1 Characteristic scales from the ionosphere to a tokamak core
Evaluate λ_D, f_p = ω_p / (2π), and N_D across three distinct cosmic and laboratory plasmas using ε₀ = 8.854 × 10⁻¹² F/m, e = 1.602 × 10⁻¹⁹ C, m_e = 9.109 × 10⁻³¹ kg, and k_B = 1.381 × 10⁻²³ J/K:

1. Earth's ionosphere (n₀ = 10¹² m⁻³, T = 1000 K):
   λ_D = √(8.854 × 10⁻¹² × 1.381 × 10⁻²⁰ / (10¹² × 2.567 × 10⁻³⁸)) = 2.18 mm.
   f_p = 8.98 √(n₀ / m⁻³) Hz = 8.98 MHz (explaining why AM radio bounces off the ionosphere while FM passes straight into space).
   N_D = (4π / 3) (10¹²) (2.18 × 10⁻³)³ ≈ 4.3 × 10⁴ ≫ 1.
2. Solar corona (n₀ = 10¹⁵ m⁻³, T = 10⁶ K):
   λ_D = 2.18 mm, f_p = 284 MHz, N_D ≈ 4.3 × 10⁷.
3. Fusion tokamak core (n₀ = 10²⁰ m⁻³, T = 10⁸ K ≈ 8.6 keV):
   λ_D = 69 μm, f_p = 89.8 GHz, N_D ≈ 1.4 × 10⁸.

In all three regimes N_D spans 10⁴ to 10⁸, validating the collisionless mean-field approximation to high precision.
:::

## The Vlasov–Poisson equation and Landau damping {#sec:vlasov}

When N_D ≫ 1, the ratio of the binary collision frequency ν_ei to the plasma oscillation frequency ω_p scales as (ln N_D) / N_D ≪ 1. Ignoring binary collisions entirely leaves particles gliding smoothly through 6D phase space (𝐱, 𝐯) under the self-consistent electric field generated by all particles together. By Liouville's theorem (Chapter 17), the phase-space density f(𝐱, 𝐯, t) stays constant along particle trajectories, yielding the collisionless *Vlasov–Poisson system* (written here in 1D1V with an immobile neutralizing ion background n₀):

∂_t f + v ∂_x f − (e / m_e) E(x, t) ∂_v f = 0,   ∂_x E = (e / ε₀) (n₀ − ∫_{−∞}^{∞} f(x, v, t) dv).  {#eq:vlasov}

In 1938 Anatoly Vlasov linearized {{num:eq:vlasov}} for electrostatic waves proportional to exp(i(k x − ω t)) and encountered an awkward singularity at the resonant velocity v = ω / k where electrons surf steadily alongside the wave crest. Vlasov simply took the Cauchy principal value and concluded that plasma waves oscillate without damping.

Eight years later, Lev Landau pointed out that a principal value ignores the initial-value problem. Treating {{num:eq:vlasov}} strictly as a causal Laplace transform in time—never guessing exp(−i ω t) directly—forced the complex integration contour to detour beneath the pole v = ω / k. Out dropped a strictly negative imaginary frequency γ < 0: electrostatic waves decay exponentially even in a completely frictionless, time-reversible plasma. Many plasma physicists doubted the mathematical reality of "damping without collisions" until 1964, when John Malmberg and Charles Wharton launched electrostatic waves down a magnetized cylindrical plasma column in San Diego and measured exponential damping rates matching Landau's formula across two orders of magnitude.

::: proof Causal Laplace derivation of Bohm–Gross frequency and Landau damping
Perturb a spatially uniform equilibrium f₀(v) with a small Fourier mode f(x, v, t) = f₀(v) + δf(v, t) exp(i k x) and E(x, t) = δE(t) exp(i k x). Drop the quadratic term δE ∂_v δf and take the Laplace transform g̃(s) = ∫_0^∞ e^{−s t} g(t) dt (valid for Re s > 0, setting s = −i ω so Im ω > 0 initially):

(s + i k v) δf̃(v, s) = δf(v, 0) + (e / m_e) δẼ(s) f₀'(v).

Divide by s + i k v = i k (v − ω / k) and substitute into the Laplace-transformed Poisson equation i k δẼ(s) = −(e / ε₀) ∫ δf̃(v, s) dv. Collecting δẼ(s) on the left yields

ε(k, ω) δẼ(ω) = [i e / (ε₀ k)] ∫_{−∞}^{∞} [δf(v, 0) / (s + i k v)] dv,

where the kinetic dielectric function is

ε(k, ω) = 1 − (e² / (ε₀ m_e k²)) ∫_C [f₀'(v) / (v − ω / k)] dv.  {#eq:landau-disp}

Because the transform was defined for Im ω > 0, the pole v_p = ω / k starts in the upper half-plane. Analytic continuation into the lower half-plane (Im ω < 0) drags the integration contour C underneath the pole (the Landau contour). For weak damping |γ| ≪ ω_r (ω = ω_r + i γ), evaluate the real axis integral using the Sokhotski–Plemelj identity:

∫_C [f₀'(v) / (v − v_φ)] dv = P.V. ∫_{−∞}^{∞} [f₀'(v) / (v − v_φ)] dv + i π f₀'(v_φ).

Take a Maxwellian equilibrium f₀(v) = n₀ (2π v_th²)⁻¹/² exp(−v² / (2 v_th²)) at long wavelengths (v_φ ≫ v_th, equivalently k λ_D ≪ 1). Expand (v − v_φ)⁻¹ = −v_φ⁻¹ [1 + v/v_φ + (v/v_φ)² + (v/v_φ)³ + …], integrate by parts once on the principal value to turn f₀'(v) into f₀(v) / (v − v_φ)², and keep moments ⟨1⟩ = 1, ⟨v⟩ = 0, ⟨v²⟩ = v_th²:

Re ε(k, ω_r) ≈ 1 − (ω_p² / ω_r²) (1 + 3 k² v_th² / ω_r²) = 0   ⇒   ω_r² ≈ ω_p² (1 + 3 k² λ_D²),

the *Bohm–Gross* thermal dispersion relation. Setting Im ε(k, ω_r + i γ) ≈ γ (∂ Re ε / ∂ω_r) + Im ε(k, ω_r) = 0 with ∂ Re ε / ∂ω_r ≈ 2 / ω_p and Im ε = −π (ω_p² / k²) (f₀'(v_φ) / n₀) yields

γ = −√(π / 8) [ω_p / (k λ_D)³] exp(−1 / (2 k² λ_D²) − 3/2).  {#eq:landau-gamma}

For any monotonically decreasing Maxwellian tail, f₀'(v_φ) < 0, so γ < 0: slightly more electrons travel just below the wave's phase speed v_φ (receiving a net forward push from E) than just above it (giving energy to E). Total energy is strictly conserved—the lost field energy passes into ever-finer velocity-space filaments of δf(x, v, t), preserving the Casimir invariant ∫ f² dx dv identically. Conversely, when two counter-streaming beams produce a local minimum with f₀'(v_φ) > 0, the sign flips to γ > 0 and drives the explosive *two-stream instability*.
:::

::: figure vlasov-landau-decay
{{svg:ch39.vlasov_landau_damping}}
Logarithmic electrostatic energy log₁₀ E_elec(t) computed directly by the 1D1V Cheng–Knorr Strang-split semi-Lagrangian Vlasov–Poisson solver, showing damped Langmuir oscillations at ω ≈ ω_p.
:::

How does exact time reversibility square with exponential damping? In 1968, Malmberg, Wharton, Gould, and O'Neil proved experimentally that the information never vanished: launching a second wave pulse at a different wavenumber *re-phased* the buried velocity-space filaments, causing a spontaneous *plasma-wave echo* to rise out of noise long after both original waves had damped away.

## Ideal and resistive magnetohydrodynamics (MHD) {#sec:mhd}

On astrophysical and fusion scales where lengths vastly exceed λ_D and timescales vastly exceed ω_p⁻¹, tracking individual electron and ion velocities yields diminishing returns. Summing the two-fluid momentum and continuity equations eliminates the fast plasma oscillation and produces single-fluid *magnetohydrodynamics (MHD)*. Neglecting the displacement current in Ampère's law (valid for non-relativistic bulk flows v ≪ c) gives ∇ × 𝐁 = μ₀ 𝐉; pairing the momentum equation (driven by gas pressure gradient −∇p and Lorentz force 𝐉 × 𝐁) with Faraday's law ∂_t 𝐁 = −∇ × 𝐄 and resistive Ohm's law 𝐄 + 𝐯 × 𝐁 = η 𝐉 produces the conservative MHD system:

∂_t ρ + ∇ · (ρ 𝐯) = 0,

∂_t (ρ 𝐯) + ∇ · [ρ 𝐯 𝐯 + (p + B² / (2 μ₀)) I − 𝐁 𝐁 / μ₀] = 0,

∂_t 𝐁 = ∇ × (𝐯 × 𝐁) + (η / μ₀) ∇²𝐁,   ∇ · 𝐁 = 0.  {#eq:mhd}

The magnetic stress tensor inside {{num:eq:mhd}} splits cleanly into two intuitive mechanical forces: an isotropic *magnetic pressure* B² / (2 μ₀) pushing perpendicular to field lines, and a *magnetic tension* B² / μ₀ pulling along curved field lines like stretched elastic cords.

::: proof Alfvén's frozen-in flux theorem and transverse MHD wave speed
Compute the rate of change of magnetic flux Φ_B = ∫_{S(t)} 𝐁 · d𝐒 through any material surface S(t) carried along with the plasma velocity 𝐯. By Reynolds's transport theorem (combining local ∂_t 𝐁 with flux swept across the moving boundary curve ∂S(t) using ∇ · 𝐁 = 0 and Stokes's theorem):

dΦ_B / dt = ∫_{S(t)} [∂_t 𝐁 − ∇ × (𝐯 × 𝐁)] · d𝐒.

Substitute the induction equation from {{num:eq:mhd}}:

dΦ_B / dt = (η / μ₀) ∫_{S(t)} (∇²𝐁) · d𝐒.

In the ideal limit (η → 0, or high magnetic Reynolds number R_m = μ₀ v L / η ≫ 1), dΦ_B / dt = 0 identically for every moving surface: magnetic field lines are *frozen into* the conducting fluid and dragged wherever the plasma flows.

Now perturb a uniform static magnetized plasma (ρ₀, p₀, 𝐁₀ = B₀ 𝐱̂, 𝐯₀ = 0) by a small incompressible transverse shear displacement δ𝐯 = v_y(x, t) ŷ and δ𝐁 = b_y(x, t) ŷ (with δρ = δp = 0 and ∇ · δ𝐁 = 0 identically). Linearizing {{num:eq:mhd}} at η = 0 gives

ρ₀ ∂_t v_y = (B₀ / μ₀) ∂_x b_y,   ∂_t b_y = B₀ ∂_x v_y.

Differentiate the first equation in time and substitute the second:

∂_t² v_y = v_A² ∂_x² v_y,   v_A = B₀ / √(μ₀ ρ₀).  {#eq:alfven}

The exact wave speed v_A is identical to the speed √(T / μ) of a plucked violin string with tension T = B₀² / μ₀ and linear mass density ρ₀.
:::

When Hannes Alfvén announced these magnetic waves in *Nature* in 1942, leading authorities dismissed them because Maxwell's vacuum equations hold no such low-frequency mode; eight years later, Lundquist (1949) observed them in liquid mercury, and spacecraft later measured them coursing continuously through the solar wind—earning Alfvén the 1970 Nobel Prize.

In a compressible plasma with sound speed c_s = √(γ p₀ / ρ₀), magnetic pressure and gas pressure cooperate and compete, splitting wave propagation at angle θ to 𝐁₀ into fast and slow *magnetosonic* branches:

v_{f,s}² = ½ [c_s² + v_A² ± √((c_s² + v_A²)² − 4 c_s² v_A² cos² θ)].  {#eq:magnetosonic}

::: proof Exact derivation of the three ideal MHD wave branches
Perturb the uniform equilibrium (ρ₀, p₀, 𝐁₀ = B₀ 𝐳̂, 𝐯₀ = 0) by a plane wave proportional to exp(i(𝐤 · 𝐱 − ω t)) with wavevector 𝐤 = (k sin θ, 0, k cos θ) lying in the x–z plane. Linearizing continuity, adiabatic state δp = c_s² δρ, induction ∂_t δ𝐁 = ∇ × (δ𝐯 × 𝐁₀), and momentum ρ₀ ∂_t δ𝐯 = −∇δp + (∇ × δ𝐁) × 𝐁₀ / μ₀ yields

ω δρ = ρ₀ (𝐤 · δ𝐯),   ω δ𝐁 = −𝐤 × (δ𝐯 × 𝐁₀) = B₀ [(𝐤 · δ𝐯) 𝐳̂ − k_z δ𝐯].

(Here we used the vector triple product 𝐚 × (𝐛 × 𝐜) = (𝐚 · 𝐜) 𝐛 − (𝐚 · 𝐛) 𝐜, with 𝐤 · 𝐁₀ = k_z B₀.)

Substituting δp = c_s² (ρ₀/ω)(𝐤 · δ𝐯) and δ𝐁 into the momentum equation ω ρ₀ δ𝐯 = 𝐤 δp − (1/μ₀) [𝐤 × δ𝐁] × 𝐁₀ eliminates δρ, δp, and δ𝐁 cleanly into a single 3 × 3 symmetric eigenvalue system for δ𝐯 = (δv_x, δv_y, δv_z):

- *y-component (perpendicular to both 𝐤 and 𝐁₀):* Because k_y = 0 and B_{0y} = 0, pressure and compression drop out completely, leaving

  (ω² − k² v_A² cos² θ) δv_y = 0,

  the pure incompressible shear Alfvén mode propagating at phase speed v_φ = v_A |cos θ|.

- *x–z coupled block:* Eliminating terms yields the 2 × 2 matrix equation

  [ω² − k² (c_s² sin² θ + v_A²)] δv_x − (k² c_s² sin θ cos θ) δv_z = 0,

  −(k² c_s² sin θ cos θ) δv_x + (ω² − k² c_s² cos² θ) δv_z = 0.

Setting the 2 × 2 determinant to zero expands directly to

ω⁴ − k² (c_s² + v_A²) ω² + k⁴ c_s² v_A² cos² θ = 0,

whose two roots v_{f,s}² = (ω/k)² yield {{num:eq:magnetosonic}} identically. Notice that for propagation perpendicular to the field (θ = π/2), the slow mode stalls (v_s = 0) while the fast mode combines gas and magnetic pressures in quadrature: v_f = √(c_s² + v_A²).
:::

::: figure mhd-friedrichs-applet
{{applet:ch39.mhd_waves}}
Interactive MHD Friedrichs phase-speed polar diagram. Sweep the acoustic-to-Alfvén ratio c_s / v_A (and plasma beta β_p = (2/γ)(c_s/v_A)²) and propagation angle θ relative to B₀ to inspect all three ideal MHD branches—fast magnetosonic v_f(θ) (blue), shear Alfvén v_A |cos θ| (green dashed), and slow magnetosonic v_s(θ) (pink)—verifying v_s ≤ v_A |cos θ| ≤ v_f across every direction.
:::

::: example ch39-ex2 Solar corona Alfvén speed, plasma beta, and frozen-in magnetic Reynolds number
In a typical active solar coronal loop, hydrogen proton density is n₀ = 10¹⁵ m⁻³ (mass density ρ₀ = n₀ m_p = 1.673 × 10⁻¹² kg/m³), temperature is T = 2 × 10⁶ K (two-species thermal pressure p₀ = 2 n₀ k_B T = 5.52 × 10⁻² Pa, sound speed c_s = √(γ p₀ / ρ₀) = 235 km/s for γ = 5/3), and magnetic field strength is B₀ = 5 × 10⁻³ T (50 gauss).

1. *Alfvén speed:* v_A = B₀ / √(μ₀ ρ₀) = 5 × 10⁻³ / √(1.257 × 10⁻⁶ × 1.673 × 10⁻¹²) = 3450 km/s—nearly fifteen times faster than the acoustic speed!
2. *Plasma beta (ratio of gas pressure to magnetic pressure):*
   β_p = p₀ / (B₀² / (2 μ₀)) = 2 μ₀ p₀ / B₀² = (2 × 1.257 × 10⁻⁶ × 5.52 × 10⁻²) / (2.5 × 10⁻⁵) = 5.55 × 10⁻³ ≪ 1.
   Magnetic pressure overwhelms gas pressure by nearly two hundredfold, forcing coronal plasma to trace the rigid magnetic archways seen in extreme-ultraviolet solar images.
3. *Magnetic Reynolds number:* Spitzer resistivity at 2 × 10⁶ K is η ≈ 2 × 10⁻⁷ Ω·m; across a loop of scale L = 10⁷ m moving at v = 10⁵ m/s, R_m = μ₀ v L / η ≈ 6 × 10¹². Magnetic diffusion takes τ_diff = μ₀ L² / η ≈ 20 000 years, whereas an Alfvén wave crosses the loop in L / v_A ≈ 3 s—justifying ideal frozen-in MHD except inside razor-thin current sheets where magnetic reconnection triggers solar flares.
:::

Because wave speed depends on local density and field strength, steep finite-amplitude MHD pulses break into shock discontinuities far richer than ordinary gas dynamics (Chapter 16)—including compound shocks where the transverse magnetic field flips sign across a contact layer, as captured by the classic Brio–Wu Riemann problem.

::: figure mhd-brio-wu
{{svg:ch39.mhd_brio_wu_shock}}
1D Brio–Wu magnetohydrodynamic shock tube solved by the conservative Rusanov finite-volume MHD solver (`MHD1D`), resolving the fast rarefaction, compound slow shock, contact discontinuity, and transverse magnetic field reversal Bᵧ(x).
:::

## Collective plasma behavior in context {#sec:plasma-close}

::: sim
Pure-Python plasma solvers `MHD1D` and `VlasovPoisson1D` live in `simulation/solvers/plasma.py`. Run `worlds/frontier/FRONTIER_PLASMA_MHD_ALFVEN.scene` to verify Alfvén wave energy conservation and resistive decay, `worlds/frontier/FRONTIER_PLASMA_MHD_BRIO_WU.scene` for the conservative Riemann shock tube, and `worlds/frontier/FRONTIER_VLASOV_LANDAU_DAMPING.scene` for kinetic Landau damping in 1D1V phase space.
:::

From Hale's sunspot doublets to Malmberg's plasma echoes and Alfvén's magnetic waves, ionized matter demonstrates a recurring theme of modern physics: microscopic laws remain simple and reversible, yet long-range coupling across millions of bodies breeds collective modes, effective damping, and sharp shocks invisible to any single-particle trajectory. When the same collective question moves from a tenuous gas to a dense, cold crystal—where 10²³ atoms sit in periodic order and electrons obey Pauli exclusion—emergent laws grow sharper still, forcing physics to confront how macroscopic phases change abruptly at critical points. Chapter 40 takes up that crystalline and statistical frontier.

## Problems

::: problem ch39-p1 estimate
Compute the Debye length λ_D, plasma frequency f_p = ω_p / (2π), and Debye sphere count N_D for the solar wind at 1 AU (n₀ = 5 × 10⁶ m⁻³, T = 10⁵ K) and for an inertial-confinement fusion pellet (n₀ = 10³⁰ m⁻³, T = 5 × 10⁷ K). In which regime is the weakly coupled Vlasov approximation better satisfied?
::: shows
For the solar wind, λ_D ≈ 9.8 m, f_p ≈ 20 kHz, and N_D ≈ 2 × 10¹⁰ ≫ 1 (deeply weakly coupled). For the ICF pellet, λ_D ≈ 4.9 × 10⁻¹⁰ m, f_p ≈ 9.0 PHz, and N_D ≈ 5 × 10² (still > 1, though Coulomb collisions become frequent).
:::

::: problem ch39-p2 derivation
Verify that the nonlinear Vlasov–Poisson system {{num:eq:vlasov}} conserves both total particle count ∫ f dx dv, total kinetic plus electrostatic energy ∫ ½ m_e v² f dx dv + ½ ε₀ ∫ E² dx, and every Casimir functional ∫ C(f) dx dv (such as fine-grained entropy −∫ f ln f dx dv) for periodic boundary conditions in x and decaying tails in v.
::: shows
Because the phase-space flow (v, −e E / m_e) is divergence-free (∂_x v + ∂_v (−e E / m_e) = 0), integrating ∂_t C(f) = −∇_{x,v} · (u C(f)) over the domain vanishes identically by the divergence theorem. Energy balance follows by multiplying {{num:eq:vlasov}} by ½ m_e v², integrating by parts in v, and eliminating J = −e ∫ v f dv via Ampère's law ε₀ ∂_t E = −J.
:::

::: problem ch39-p3 derivation
Linearize the ideal MHD equations {{num:eq:mhd}} (η = 0) with adiabatic closure p / ρ^γ = const about a uniform equilibrium (ρ₀, p₀, 𝐁₀ = B₀ 𝐱̂, 𝐯₀ = 0) for a plane wave propagating at angle θ to 𝐁₀ in the x–y plane, and verify that the eigenvalue problem splits into the pure transverse Alfvén mode ω² = k² v_A² cos² θ and the fast/slow magnetosonic quadratic yielding {{num:eq:magnetosonic}}.
::: shows
The z-component decouples directly into ω² = k² v_A² cos² θ. Eliminating δρ, δp, and δ𝐁 in the x–y plane gives a 2 × 2 symmetric matrix whose determinant (ω² − k² c_s²)(ω² − k² v_A²) − k⁴ c_s² v_A² sin² θ = 0 yields {{num:eq:magnetosonic}} via the quadratic formula.
:::

::: problem ch39-p4 computational
Run `VlasovPoisson1D` in `mode two_stream` and measure the exponential growth rate of `electric_energy()` during the linear phase before vortex trapping saturates the field amplitude.
::: shows
With `nx=24, nv=24, length=12.56637`, the two-stream mode grows exponentially across t ≈ 2–12 (slope of ln E_elec equals 2 γ) before rolling over into phase-space BGK holes.
:::

## Notes and references

- G. E. Hale, "On the Probable Existence of a Magnetic Field in Sun-Spots", *Astrophys. J.* 28, 315–343 (1908).
- L. Tonks and I. Langmuir, "Oscillations in Ionized Gases", *Phys. Rev.* 33, 195–210 (1929).
- H. Alfvén, "Existence of Electromagnetic-Hydrodynamic Waves", *Nature* 150, 405–406 (1942).
- L. D. Landau, "On the Vibrations of the Electronic Plasma", *J. Phys. (USSR)* 10, 25–34 (1946).
- J. H. Malmberg and C. B. Wharton, "Collisionless Damping of Electrostatic Plasma Waves", *Phys. Rev. Lett.* 13, 184–186 (1964).
- M. Brio and C. C. Wu, "An Upwind Differencing Scheme for the Equations of Ideal Magnetohydrodynamics", *J. Comput. Phys.* 75, 400–422 (1988).
