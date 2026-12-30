# The expanding universe and the stars

Gravity governed the opening chapters on planets and falling stones; it governs the largest and densest structures in nature as well—the expanding cosmos, burning stars, degenerate white dwarfs, and colliding black holes. Across more than twenty orders of magnitude in density, general relativity, thermodynamics, and the quantum Fermi statistics of Chapter 35 lock together to fix the expansion history and age of the universe, the internal pressure profile of stars, the maximum mass of a dead white dwarf, the shadow diameter of a supermassive black hole, and the gravitational-wave chirp of merging compact binaries.

## The Friedmann–Lemaître equations and the Hubble tension {#sec:friedmann}

::: figure friedmann-scale-factors
{{svg:ch37.friedmann_scale_factors}}
Numerical RK4 Friedmann expansion histories a(H₀ t) comparing flat Planck ΛCDM against Einstein–de Sitter matter-dominated and radiation-dominated universes.
:::

On scales above ~100 Mpc, galaxy surveys and the 2.725 K cosmic microwave background reveal a universe that is spatially homogeneous (the same at every place) and isotropic (the same in every direction). The most general spacetime metric with those symmetries is the Friedmann–Lemaître–Robertson–Walker (FLRW) line element,

ds² = −c² dt² + a(t)² [dr² / (1 − k r²) + r² (dθ² + sin² θ dφ²)],  {#eq:flrw}

where t is cosmic proper time measured by observers at rest with respect to the cosmic fluid, r is a dimensionless comoving radial coordinate, k ∈ {−1, 0, +1} labels open, flat, or closed spatial curvature (absorbing any scale factor into a), and a(t) is the cosmic *scale factor* converting comoving separations into physical distances R(t) = a(t) r.

Substituting {{num:eq:flrw}} into Einstein's field equations G_{μν} + Λ g_{μν} = (8 π G / c⁴) T_{μν} for a perfect fluid of mass-energy density ρ(t) (energy density ε = ρ c²) and isotropic pressure p(t) yields the two Friedmann–Lemaître equations governing a(t) and the Hubble expansion rate H(t) = ȧ / a:

H² = (ȧ / a)² = (8 π G / 3) ρ − k c² / a² + Λ c² / 3,  {#eq:friedmann1}

ä / a = −(4 π G / 3) (ρ + 3 p / c²) + Λ c² / 3.  {#eq:friedmann2}

Before solving these equations, let us see how the first Friedmann equation and the cosmic energy-conservation law emerge transparently from two elementary, exact arguments: Newtonian spherical-shell mechanics (Milne and McCrea 1934) and the first law of thermodynamics.

::: proof Newtonian spherical-shell derivation of the first Friedmann equation
Carve out a spherical region of comoving radius r₀ inside a uniform, isotropically expanding pressureless cosmic dust of density ρ(t). Its physical radius at time t is R(t) = a(t) r₀, and the total mass enclosed inside the sphere is

M = (4 / 3) π R(t)³ ρ(t) = (4 / 3) π r₀³ a(t)³ ρ(t),

which remains constant as the sphere expands with the fluid (since ρ ∝ a⁻³ for conserved non-relativistic dust). By Newton's shell theorem (Chapter 10)—whose exact relativistic counterpart is Birkhoff's theorem—all spherically symmetric matter outside radius R(t) exerts zero net gravitational force on a test galaxy of mass m sitting on the boundary of the sphere, while all interior mass attracts it as if concentrated at the centre.

Write the kinetic energy K and gravitational potential energy U of the test particle of mass m at radius R(t) = a(t) r₀ with speed Ṙ = ȧ r₀:

K = ½ m Ṙ² = ½ m r₀² ȧ²,

U = −G M m / R = −G [(4 / 3) π R³ ρ] m / R = −(4 / 3) π G m R² ρ = −(4 / 3) π G m r₀² a² ρ.

Conservation of total mechanical energy E = K + U = const gives

½ m r₀² ȧ² − (4 / 3) π G m r₀² a² ρ = E.

Divide every term by ½ m r₀² a² to isolate (ȧ / a)²:

(ȧ / a)² − (8 π G / 3) ρ = 2 E / (m r₀² a²).

Notice that the left-hand side is completely independent of the arbitrary sphere radius r₀! Homogeneity therefore forces E / (m r₀²) to be a universal constant across the entire universe. Defining the curvature constant k via −k c² = 2 E / (m r₀²) yields

(ȧ / a)² = (8 π G / 3) ρ − k c² / a².

The Newtonian energy sign maps one-to-one onto spatial geometry: E < 0 (bound, recollapsing) corresponds to closed positive curvature k > 0; E = 0 (escape-speed threshold) corresponds to spatially flat geometry k = 0; E > 0 (unbound, expanding forever) corresponds to open negative curvature k < 0. What the Newtonian shell misses—and general relativity supplies in {{num:eq:friedmann1}}–{{num:eq:friedmann2}}—is that relativistic pressure p also acts as a source of gravity (adding +3 p / c² to the deceleration {{num:eq:friedmann2}}) and that a cosmological constant Λ contributes a repulsive vacuum term +Λ c² / 3.
:::

Now derive the cosmic fluid equation directly from thermodynamics—and verify its exact consistency with the full relativistic Friedmann pair.

::: proof The thermodynamic fluid equation and covariant conservation
Consider a comoving volume V(t) = V₀ a(t)³ expanding with the cosmos, containing total energy U(t) = ρ(t) c² V(t) = V₀ ρ c² a³. Because the universe is homogeneous and isotropic, every comoving cell has the same temperature as its neighbours, so zero net heat crosses any comoving boundary (dQ = 0, adiabatic expansion). The first law of thermodynamics dU + p dV = 0 therefore reads

d(ρ c² a³) + p d(a³) = 0.

Take the time derivative of both terms using the product rule on ρ a³ and the chain rule on d(a³)/dt = 3 a² ȧ:

c² (a³ ρ̇ + 3 a² ȧ ρ) + p (3 a² ȧ) = 0.

Divide every term by c² a³ to isolate ρ̇:

ρ̇ + 3 (ȧ / a) (ρ + p / c²) = 0.  {#eq:fluid}

Check that {{num:eq:fluid}} is built directly into the relativistic Friedmann equations {{num:eq:friedmann1}} and {{num:eq:friedmann2}}: multiply {{num:eq:friedmann1}} by a² to get ȧ² = (8 π G / 3) ρ a² − k c² + (Λ c² / 3) a², differentiate with respect to t:

2 ȧ ä = (8 π G / 3) (ρ̇ a² + 2 ρ a ȧ) + (2 Λ c² / 3) a ȧ.

Divide through by 2 a ȧ to obtain

ä / a = (4 π G / 3) [ρ̇ (a / ȧ) + 2 ρ] + Λ c² / 3.

Equating this expression for ä / a to {{num:eq:friedmann2}} cancels Λ c² / 3 identically and leaves ρ̇ (a / ȧ) + 2 ρ = −ρ − 3 p / c², which rearranges immediately to {{num:eq:fluid}}! Thus any two of the three equations {{num:eq:friedmann1}}, {{num:eq:friedmann2}}, and {{num:eq:fluid}} imply the third.
:::

The fluid equation {{num:eq:fluid}} unlocks exact analytical solutions for every major era of cosmic history. Parameterize each homogeneous cosmic component by a constant barotropic equation-of-state ratio w = p / (ρ c²). Substituting p / c² = w ρ into {{num:eq:fluid}} separates the variables ρ and a immediately:

dρ / dt + 3 (1 + w) (1 / a) (da / dt) ρ = 0   ⇒   dρ / ρ = −3 (1 + w) da / a.

Integrating from reference scale a₀ = 1 (today) with density ρ₀ gives

ln(ρ / ρ₀) = −3 (1 + w) ln a   ⇒   ρ(a) = ρ₀ a^{−3(1 + w)}.  {#eq:rho-w}

Now substitute {{num:eq:rho-w}} into a spatially flat (k = 0), single-component Friedmann equation {{num:eq:friedmann1}} (with Λ absorbed into a w = −1 fluid):

(ȧ / a)² = (8 π G / 3) ρ₀ a^{−3(1 + w)} = H₀² a^{−3(1 + w)},   H₀² = (8 π G / 3) ρ₀.

Taking the positive square root (expanding universe, ȧ > 0) and separating variables gives

a^{(1 + 3 w) / 2} da = H₀ dt.

Integrate explicitly across the three fundamental cosmological regimes:

1. Radiation-dominated era (photons and relativistic neutrinos, w = ⅓):
   Equation {{num:eq:rho-w}} gives ρ_r(a) = ρ_{r,0} a⁻⁴. Physically, the photon number density dilutes with expanding volume as a⁻³, while cosmic expansion stretches every photon's wavelength λ ∝ a, lowering its energy h c / λ by an extra factor a⁻¹. Setting w = ⅓ in the separated Friedmann ODE yields (1 + 3 w)/2 = 1:
   a da = H₀ dt   ⇒   ½ a² = H₀ t   ⇒   a(t) = (2 H₀ t)^{1/2} ∝ t^{1/2},
   with Hubble rate H(t) = ȧ / a = 1 / (2 t) and deceleration ä / a = −1 / (4 t²) < 0.

2. Matter-dominated era (non-relativistic dark matter and baryons, p ≪ ρ c², w = 0):
   Equation {{num:eq:rho-w}} gives ρ_m(a) = ρ_{m,0} a⁻³ (pure volume dilution of rest mass). Setting w = 0 gives (1 + 3 w)/2 = ½:
   a^{1/2} da = H₀ dt   ⇒   ⅔ a^{3/2} = H₀ t   ⇒   a(t) = (3 H₀ t / 2)^{2/3} ∝ t^{2/3},
   with Hubble rate H(t) = 2 / (3 t) and cosmic age t₀ = 2 / (3 H₀) (the Einstein–de Sitter universe).

3. Cosmological constant / vacuum energy (p_Λ = −ρ_Λ c², w = −1):
   In {{num:eq:rho-w}}, 1 + w = 0 forces ρ_Λ(a) = ρ_{Λ,0} = Λ c² / (8 π G) = const: as space expands, vacuum energy density stays constant instead of diluting. The Friedmann equation reduces to
   ȧ / a = H_Λ = √(Λ c² / 3) = const   ⇒   da / a = H_Λ dt   ⇒   a(t) = a_* exp(H_Λ t).
   Differentiating twice gives ä / a = +H_Λ² = +Λ c² / 3 > 0: negative pressure p_Λ = −ρ_Λ c² makes ρ + 3 p / c² = −2 ρ_Λ < 0 in {{num:eq:friedmann2}}, driving exponential cosmic acceleration (de Sitter expansion).

In our real multi-component universe, define the critical density ρ_c = 3 H₀² / (8 π G) required for spatial flatness today and the dimensionless density fractions Ω_i = ρ_{i,0} / ρ_c (radiation Ω_r ≈ 9.2 × 10⁻⁵, matter Ω_m, dark energy Ω_Λ, and curvature Ω_k = −k c² / H₀² = 1 − Ω_r − Ω_m − Ω_Λ). Equation {{num:eq:friedmann1}} becomes

H(a)² / H₀² = Ω_r a⁻⁴ + Ω_m a⁻³ + Ω_k a⁻² + Ω_Λ.

Rearranging dt = da / (a H(a)) integrates the exact age of a spatially flat (Ω_k = 0) universe from the Big Bang (a = 0) to today (a = 1):

t₀ = (1 / H₀) ∫_0^1 da / √(Ω_r a⁻² + Ω_m a⁻¹ + Ω_Λ a²).

With the Planck 2018 cosmic microwave background parameters (H₀ = 67.4 ± 0.5 km s⁻¹ Mpc⁻¹ = 2.184 × 10⁻¹⁸ s⁻¹, Ω_m = 0.315 ± 0.007, Ω_Λ = 0.685, critical density ρ_c = 8.53 × 10⁻²⁷ kg/m³ ≈ 5.1 protons per cubic metre), this integral evaluates to t₀ = 13.79 Gyr—safely older than the oldest globular clusters (13.5 ± 0.5 Gyr), whereas a flat matter-only universe with the same H₀ would give only 2 / (3 H₀) = 9.67 Gyr! Yet a deep observational discrepancy remains unresolved: late-universe Cepheid and Type Ia supernova distance-ladder measurements from the SH0ES team (Riess et al. 2022) find H₀ = 73.04 ± 1.04 km s⁻¹ Mpc⁻¹—a 4.9 σ *Hubble tension* separating early-universe CMB inference from local cosmic expansion.

## Hydrostatic stars, Lane–Emden polytropes, and Chandrasekhar's limit {#sec:stars}

Zoom from the expanding universe down to a single self-gravitating star of mass M and radius R. A stable star neither explodes nor collapses because at every interior radius r, outward thermal or quantum degeneracy pressure balances inward self-gravity.

Isolate a thin concentric spherical shell between radii r and r + dr, having surface area A = 4 π r², volume dV = 4 π r² dr, and mass dm = 4 π r² ρ(r) dr. Three radial forces act on this shell:
- the fluid interior pushes outward on its inner face with force +P(r) A;
- the overlying fluid pushes inward on its outer face with force −P(r + dr) A = −[P(r) + (dP/dr) dr] A;
- by Newton's shell theorem, the total mass m(r) = ∫_0^r 4 π r'² ρ(r') dr' enclosed within radius r pulls the shell inward with gravitational force −G m(r) dm / r² = −[G m(r) ρ(r) / r²] A dr, while all outer shells exert zero net force.

Summing these three forces and setting the net force to zero for static equilibrium cancels P(r) A and the common factor A dr:

−(dP/dr) A dr − [G m(r) ρ(r) / r²] A dr = 0.

Together with the mass-continuity relation, this gives the fundamental pair of *hydrostatic stellar structure equations*:

dP/dr = −G m(r) ρ(r) / r²,   dm/dr = 4 π r² ρ(r).  {#eq:hydrostatic-star}

When the stellar equation of state obeys a *polytropic* power law relating pressure directly to density,

P(r) = K ρ(r)^{1 + 1/n},

where K is a constant and n is the polytropic index, the two coupled first-order equations {{num:eq:hydrostatic-star}} reduce to a single dimensionless second-order ODE—the Lane–Emden equation. Let us carry out every step of that reduction explicitly.

First, solve the force-balance equation for the enclosed mass:

m(r) = −(r² / (G ρ)) (dP/dr).

Differentiate both sides with respect to r and equate to dm/dr = 4 π r² ρ:

−(1 / G) d/dr [(r² / ρ) (dP/dr)] = 4 π r² ρ   ⇒   (1 / r²) d/dr [(r² / ρ) (dP/dr)] = −4 π G ρ.

Now differentiate the polytropic relation P = K ρ^{1 + 1/n} with respect to r:

dP/dr = K (1 + 1 / n) ρ^{1/n} (dρ/dr).

Divide by ρ and recognize that (1 / n) ρ^{1/n − 1} dρ/dr = d(ρ^{1/n})/dr:

(1 / ρ) (dP/dr) = K [(n + 1) / n] ρ^{1/n − 1} (dρ/dr) = (n + 1) K d(ρ^{1/n})/dr.

Substitute this cleanly into the second-order structure equation:

[(n + 1) K / r²] d/dr [r² d(ρ^{1/n})/dr] = −4 π G ρ.

Introduce a dimensionless density variable θ(ξ) normalized to unity at the stellar centre (ρ(0) = ρ_c) and a dimensionless radial coordinate ξ scaled by a characteristic length α:

ρ(r) = ρ_c θ(ξ)^n   (so ρ^{1/n} = ρ_c^{1/n} θ),   r = α ξ   (so d/dr = (1 / α) d/dξ).

Substitute into the ODE, pulling all constants outside the derivatives:

[(n + 1) K ρ_c^{1/n} / α²] (1 / ξ²) d/dξ (ξ² dθ/dξ) = −4 π G ρ_c θ^n.

Divide both sides by 4 π G ρ_c and choose the length scale α to make the prefactor exactly unity:

α² = (n + 1) K ρ_c^{1/n − 1} / (4 π G).  {#eq:lane-emden-alpha}

Every physical parameter drops out, leaving the universal *Lane–Emden equation*:

(1 / ξ²) d/dξ (ξ² dθ/dξ) + θ^n = 0,   θ(0) = 1,   θ'(0) = 0.  {#eq:lane-emden}

Here θ(0) = 1 sets ρ(0) = ρ_c, while θ'(0) = 0 enforces finite pressure gradient at the centre (since m(r) ~ (4 / 3) π ρ_c r³ implies dP/dr ∝ r → 0 as r → 0). The stellar surface lies at the first zero ξ₁ where θ(ξ₁) = 0 (density and pressure drop to zero), giving physical radius R = α ξ₁ and total stellar mass

M = ∫_0^R 4 π r² ρ dr = 4 π α³ ρ_c ∫_0^{ξ₁} ξ² θ^n dξ = 4 π α³ ρ_c ∫_0^{ξ₁} [−d/dξ (ξ² θ')] dξ = 4 π α³ ρ_c (−ξ₁² θ'(ξ₁)) = 4 π α³ ρ_c ω_n,

where ω_n = −ξ₁² θ'(ξ₁) > 0 is a pure number fixed solely by n. Dividing central density ρ_c by mean density ρ̄ = M / ((4 / 3) π R³) = 3 ρ_c ω_n / ξ₁³ yields the central concentration ratio ρ_c / ρ̄ = ξ₁³ / (3 ω_n).

Only three values of n (n = 0, 1, 5) admit closed-form analytic solutions. Let us solve n = 0 and n = 1 explicitly step by step.

- Case n = 0 (incompressible uniform-density sphere, ρ = ρ_c = const):
  Setting θ⁰ = 1 in {{num:eq:lane-emden}} gives
  d/dξ (ξ² dθ/dξ) = −ξ².
  Integrate once with respect to ξ:
  ξ² dθ/dξ = −ξ³ / 3 + C₁.
  Because θ'(0) is finite, evaluating at ξ = 0 forces C₁ = 0. Divide by ξ² to get dθ/dξ = −ξ / 3, and integrate a second time using θ(0) = 1:
  θ(ξ) = 1 − ξ² / 6.
  The first zero occurs at 1 − ξ₁² / 6 = 0, giving ξ₁ = √6, θ'(ξ₁) = −√6 / 3, ω₀ = −(6)(−√6 / 3) = 2 √6, and ρ_c / ρ̄ = (6 √6) / (6 √6) = 1, confirming constant density throughout.

- Case n = 1 (P = K ρ², modelling planetary interiors and rough neutron-star crusts):
  Setting n = 1 turns {{num:eq:lane-emden}} linear: (1 / ξ²) d/dξ (ξ² θ') + θ = 0. Make the substitution u(ξ) = ξ θ(ξ), so θ = u / ξ. Compute the derivatives step by step:
  θ' = (u' ξ − u) / ξ²   ⇒   ξ² θ' = ξ u' − u,
  d/dξ (ξ² θ') = u' + ξ u'' − u' = ξ u''.
  Substitute back into the n = 1 Lane–Emden equation:
  (1 / ξ²) (ξ u'') + u / ξ = 0   ⇒   u'' + u = 0!
  The general solution of the simple harmonic oscillator is u(ξ) = A sin ξ + B cos ξ, so
  θ(ξ) = A (sin ξ / ξ) + B (cos ξ / ξ).
  Finiteness at ξ = 0 forces B = 0, and θ(0) = lim_{ξ→0} A (sin ξ / ξ) = A = 1 fixes A = 1, yielding the exact closed form
  θ(ξ) = sin ξ / ξ.
  The first positive zero is ξ₁ = π. Differentiating gives θ'(ξ) = (ξ cos ξ − sin ξ) / ξ², so at ξ₁ = π we have θ'(π) = −1 / π, ω₁ = −π² (−1 / π) = π, and central-to-mean density ratio ρ_c / ρ̄ = π³ / (3 π) = π² / 3 ≈ 3.290. Notice from {{num:eq:lane-emden-alpha}} that for n = 1, α² = K / (2 π G) is independent of ρ_c: every n = 1 polytropic star has the exact same radius R = π √(K / (2 π G)), regardless of its mass!

- Case n = 3 (Eddington's radiative standard model and ultra-relativistic white dwarfs, P = K ρ^{4/3}):
  Numerical integration of {{num:eq:lane-emden}} from ξ = 0 reaches θ(ξ₁) = 0 at ξ₁ = 6.896 849 with ω₃ = −ξ₁² θ'(ξ₁) = 2.018 236 and central concentration ρ_c / ρ̄ = ξ₁³ / (3 ω₃) = 54.1825.

This n = 3 case reveals one of the deepest intersections of quantum mechanics, special relativity, and gravitation in all of physics: Subrahmanyan Chandrasekhar's (1930) upper mass limit for white dwarfs. First derive the fundamental scaling of the Chandrasekhar mass from pure energy balance, and then extract the exact numerical prefactor from the n = 3 Lane–Emden solution.

::: proof Chandrasekhar's mass scaling and exact n = 3 relativistic limit
Part 1: Energy-balance scaling. Consider a cold white dwarf of mass M, radius R, total baryon count N_B ≈ M / m_p, and electron count N_e = N_B / μ_e (where μ_e = A / Z ≈ 2 is the number of nucleons per electron for carbon–oxygen or helium). Inside volume ~R³, the average spacing between adjacent electrons is d ~ R / N_e^{1/3}. By the Heisenberg uncertainty principle (or equivalently the Fermi momentum derived in {{ref:ch:35}}), confining electrons to cells of size d forces a typical momentum

p_F ~ ħ / d ~ ħ N_e^{1/3} / R.

When the star is compressed to high density so that p_F ≫ m_e c, the electrons become ultra-relativistic with kinetic energy ε_e ≈ c p_F ~ ħ c N_e^{1/3} / R per electron. Multiplying by N_e gives the total electron degeneracy kinetic energy:

E_deg ~ N_e ε_e ~ ħ c N_e^{4/3} / R = ħ c (N_B / μ_e)^{4/3} / R.

Meanwhile, the star's negative gravitational self-energy scales as

E_grav ~ −G M² / R ~ −G m_p² N_B² / R.

Add the two energies to form the total stellar energy as a function of radius R:

E_total(R) ~ [ħ c μ_e^{−4/3} N_B^{4/3} − G m_p² N_B²] / R.

Compare this with the non-relativistic regime (where E_deg ∝ 1 / R² always beats −1 / R at small R and stabilizes the star at a finite equilibrium radius R ∝ M^{−1/3}). In the ultra-relativistic regime, *both* E_deg and E_grav scale identically as 1 / R! Whenever the bracket is negative, shrinking R → 0 lowers the total energy without bound—degeneracy pressure can never halt gravitational collapse. Setting the bracket to zero locates the critical baryon count N_{B,max}:

ħ c μ_e^{−4/3} N_{B,max}^{4/3} ~ G m_p² N_{B,max}²   ⇒   N_{B,max}^{2/3} ~ (ħ c / (G m_p²)) μ_e^{−4/3}.

Raising both sides to the 3/2 power and multiplying by m_p gives the Chandrasekhar mass scaling built purely from ħ, c, G, and m_p:

M_Ch = m_p N_{B,max} ~ (ħ c / G)^{3/2} / (m_p² μ_e²).  {#eq:chandra-scale}

Since the Planck mass is m_P = √(ħ c / G) = 2.176 × 10⁻⁸ kg, the ratio (ħ c / G)^(3/2) / m_p² = m_P³ / m_p² = 1.853 M_⊙: stellar masses are fixed directly by the cube of the Planck mass divided by the square of the proton mass!

Part 2: Exact n = 3 polytropic coefficient. For ultra-relativistic degenerate electrons (ε(p) = c p), repeat the Fermi-sphere integral of Chapter 35:

U / V = 2 · [1 / (2 π ħ)³] ∫_0^{p_F} (c p) · 4 π p² dp = [c / (π² ħ³)] (p_F⁴ / 4) = c p_F⁴ / (4 π² ħ³).

For an ultra-relativistic gas, P = ⅓ (U / V) = c p_F⁴ / (12 π² ħ³). Substituting p_F = ħ (3 π² n_e)^{1/3} with n_e = ρ / (μ_e m_u) yields an exact n = 3 polytrope P = K₃ ρ^{4/3} with

K₃ = (ħ c / 4) (3 π²)^{1/3} (μ_e m_u)^{−4/3}.

Now substitute α = [4 K₃ ρ_c^{−2/3} / (4 π G)]^{1/2} = (K₃ / (π G))^{1/2} ρ_c^{−1/3} from {{num:eq:lane-emden-alpha}} into the Lane–Emden mass formula M = 4 π α³ ρ_c ω₃. Watch the central density ρ_c cancel out completely:

M_Ch = 4 π [(K₃ / (π G))^{3/2} ρ_c⁻¹] ρ_c ω₃ = 4 π ω₃ (K₃ / (π G))^{3/2}.

Substitute K₃ explicitly and simplify the numerical powers of π and 2:

(K₃ / (π G))^{3/2} = [(ħ c / (4 π G)) (3 π²)^{1/3} (μ_e m_u)^{−4/3}]^{3/2} = [√(3) / (8 √π)] (ħ c / G)^{3/2} (μ_e m_u)^{−2}.

Multiplying by 4 π ω₃ cancels 4 / 8 = ½ and π / √π = √π, yielding the exact Chandrasekhar ceiling:

M_Ch = [ω₃ √(3 π) / 2] (ħ c / G)^{3/2} (μ_e m_u)^{−2}.  {#eq:chandra-exact}

With ω₃ = 2.018 236 and μ_e = 2 (carbon–oxygen white dwarf), ω₃ √(3 π) / 2 = 3.0979, giving M_Ch = 1.456 M_⊙ (reduced slightly to ~1.40–1.44 M_⊙ by electrostatic lattice corrections and inverse beta decay).
:::

No electron-degenerate star heavier than M_Ch can support itself against self-gravity.

::: figure lane-emden-polytropes-fig
{{svg:ch37.lane_emden_polytropes}}
Numerical RK4 solutions of the Lane–Emden equation {{num:eq:lane-emden}} across polytropic indices n = 0 (uniform incompressible sphere, ξ₁ = √6), n = 1 (sin ξ / ξ, ξ₁ = π), n = 1.5 (non-relativistic degenerate white dwarf, ξ₁ = 3.654), and n = 3 (ultra-relativistic Chandrasekhar limit, ξ₁ = 6.897, ω₃ = 2.0182). Higher n produces steeper central concentration ρ_c / ρ̄ = ξ₁³ / (3 ω_n).
:::

Inside a neutron star, where the compactness parameter 2 G M / (R c²) reaches 0.3 to 0.5 and internal pressure P becomes comparable to rest energy density ρ c², Newtonian hydrostatic equilibrium {{num:eq:hydrostatic-star}} breaks down. Solving Einstein's field equations for a static, spherically symmetric interior metric ds² = −e^{2 Φ(r)} c² dt² + (1 − 2 G m(r)/(r c²))⁻¹ dr² + r² dΩ² yields the *Tolman–Oppenheimer–Volkoff (TOV) equation* (1939):

dP/dr = −[G m(r) ρ(r) / r²] · [1 + P / (ρ c²)] · [1 + 4π r³ P / (m c²)] · [1 − 2 G m / (r c²)]⁻¹.  {#eq:tov}

Look at all three relativistic correction factors multiplying Newton's −G m ρ / r²: every single one exceeds unity and points strictly *inward*! Pressure itself carries inertia (1 + P/(ρ c²)), pressure acts as an active source of gravity (1 + 4π r³ P/(m c²)), and spatial curvature amplifies the radial gradient (1 − 2 G m/(r c²))⁻¹. Consequently, raising central pressure to fight collapse eventually *increases* gravitational attraction faster than it resists compression—imposing an inescapable relativistic maximum mass M_TOV ≈ 2.1–2.3 M_⊙ above which even nuclear repulsion fails and collapse to a black hole becomes inevitable.

When an accreting white dwarf approaches M_Ch, runaway carbon ignition detonates it as a Type Ia supernova—the standardized candle underlying cosmic distance-ladder measurements—or core collapse crushes electrons into protons via p + e⁻ → n + ν_e to form a neutron star supported by neutron degeneracy and repulsive nuclear forces, or beyond the Tolman–Oppenheimer–Volkoff ceiling (~2.2 M_⊙), a black hole. Hubble Space Telescope astrometry of the nearest white dwarf, Sirius B, measures M = 1.018 ± 0.011 M_⊙ (Bond et al. 2017), resting comfortably below M_Ch.

## Black hole shadows, multi-messenger mergers, and 3 + 1 spacetime evolution {#sec:compact}

Beyond the neutron-star limit, matter disappears inside an event horizon and only curved vacuum spacetime remains. In the Schwarzschild geometry of Chapters 27 and 28, null geodesics (photons) with energy E and angular momentum L obey the radial orbit equation

(dr/dλ)² + V_eff(r) = 1 / b²,   V_eff(r) = (1 − 2 G M / (r c²)) / r²,

where b = c L / E is the photon's asymptotic impact parameter. Setting dV_eff/dr = −2 / r³ + 6 G M / (c² r⁴) = 0 locates the unstable circular *photon sphere* at

r_ph = 3 G M / c²,

where the barrier peaks at V_eff(r_ph) = (1 − ⅔) / (9 G² M² / c⁴) = 1 / (27 G² M² / c⁴). Every light ray approaching with impact parameter smaller than the critical threshold

b_c = 1 / √V_eff(r_ph) = 3 √3 G M / c²

plunges irreversibly into the black hole, casting a dark circular shadow of angular diameter θ_shadow = 2 b_c / D = 6 √3 G M / (c² D) against surrounding luminous accretion plasma.

::: example ch37-ex1 Angular shadow diameter of M87* and Sagittarius A*
For the supermassive black hole M87* at distance D = 16.8 Mpc = 5.184 × 10²³ m with mass M = 6.5 × 10⁹ M_⊙ = 1.2925 × 10⁴⁰ kg:

1. Gravitational radius:
   r_g = G M / c² = (6.6743 × 10⁻¹¹)(1.2925 × 10⁴⁰) / (2.997 92 × 10⁸)² m = 9.599 × 10¹² m (about 64 au).
2. Shadow angular diameter:
   θ_shadow = 6 √3 r_g / D = (10.3923)(9.599 × 10¹² m) / (5.184 × 10²³ m) = 1.924 × 10⁻¹⁰ rad.
3. Converting radians to microarcseconds (1 rad = 2.062 65 × 10¹¹ μas):
   θ_shadow = 39.7 μas,
   agreeing within 0.77 σ with the 42 ± 3 μas bright emission ring resolved by the global Event Horizon Telescope array in 2019. Scaling down by three orders of magnitude in both mass and distance to our Galactic Centre black hole Sgr A* (M ≈ 4.1 × 10⁶ M_⊙, D ≈ 8.2 kpc) predicts θ_shadow ≈ 51 μas, matching the EHT's (2022) measured 51.8 ± 2.3 μas ring.
:::

When two neutron stars or black holes orbit one another at separation a, their time-varying mass quadrupole moment radiates gravitational waves (Chapter 29) at twice the orbital frequency, f = 2 (ω / (2 π)) = ω / π, draining orbital energy at the Peters–Mathews luminosity

P_GW = (32 / 5) (G⁴ / c⁵) (m₁ m₂)² (m₁ + m₂) / a⁵.

Equating the rate of orbital energy loss dE_orb/dt = −P_GW yields the frequency evolution directly. Differentiate the Newtonian circular orbital energy E_orb = −G m₁ m₂ / (2 a) with respect to t:

dE_orb/dt = +[G m₁ m₂ / (2 a²)] (da/dt) = −P_GW   ⇒   da/dt = −(64 / 5) (G³ / c⁵) m₁ m₂ (m₁ + m₂) / a³.

Relate separation a to wave frequency f via Kepler's third law (π f)² = ω² = G (m₁ + m₂) / a³, so a = [G (m₁ + m₂) / (π f)²]^{1/3} and logarithmic differentiation gives df / f = −(3 / 2) da / a. Substituting da / a eliminates a in favour of f and groups the component masses into a single observable combination, the *chirp mass* 𝓜 = (m₁ m₂)^{3/5} / (m₁ + m₂)^{1/5}:

df/dt = (96 / 5) π^{8/3} (G 𝓜 / c³)^{5/3} f^{11/3},   𝓜 = (m₁ m₂)^{3/5} / (m₁ + m₂)^{1/5}.  {#eq:chirp}

For the binary neutron-star inspiral GW170817 (𝓜 = 1.188 M_⊙), integrating {{num:eq:chirp}} forward from f = 30 Hz over 30 s climbs smoothly to 40.040 Hz before accelerating violently into merger. Gamma-ray burst GRB 170817A reached Earth just 1.74 ± 0.05 s after gravitational coalescence across a distance of ~40 Mpc (~1.3 × 10⁸ light-years), constraining the speed of gravitational waves |c_GW − c| / c to parts in 10¹⁵.

In the final milliseconds of coalescence, orbital speeds reach half the speed of light and post-Newtonian expansions break down completely. There Einstein's full non-linear field equations are evolved numerically on three-dimensional spatial slices via the 3 + 1 Baumgarte–Shapiro–Shibata–Nakamura (BSSN) conformal decomposition, tracking moving-puncture black holes, apparent horizons, and conservative Valencia relativistic hydrodynamics while verifying at every step that the Hamiltonian and momentum constraint norms remain bounded near zero.

## Cosmic eras, nucleosynthesis, and acoustic structure growth {#sec:precision-cosmo}

Stepping back from individual stars and mergers, six parameters now describe the entire observable history of the cosmos to per-cent accuracy. With non-interacting radiation (w_r = ⅓, ρ_r ∝ a⁻⁴), pressureless matter (w_m = 0, ρ_m ∝ a⁻³), and vacuum energy (w_Λ = −1, ρ_Λ = const), the Friedmann equation takes the redshift form (1 + z = 1/a)

H(z)² / H₀² = Ω_{r,0} (1 + z)⁴ + Ω_{m,0} (1 + z)³ + Ω_{k,0} (1 + z)² + Ω_{Λ,0},  {#eq:hubble-z}

whose acceleration equation ä / a = −(4π G / 3) ∑_i (1 + 3 w_i) ρ_i shows that deceleration flips to cosmic acceleration whenever 2 Ω_{Λ,0} > Ω_{m,0} (1 + z)³, at z_acc = (2 Ω_{Λ,0} / Ω_{m,0})^{1/3} − 1 ≈ 0.63.

::: figure cosmic-budget-fig
{{svg:ch45.cosmic_energy_budget}}
Fractional cosmic energy densities Ω_r(z), Ω_m(z), and Ω_Λ(z) across five decades of redshift from the radiation era (z = 10⁵), through matter–radiation equality (z_eq ≈ 3400) and recombination (z_* ≈ 1090), to dark-energy dominance today (z = 0).
:::

At cosmic temperatures above 1 MeV / k_B (t < 1 s), weak interactions maintain n_n / n_p = exp(−1.293 MeV / (k_B T)). Freeze-out near T_f ≈ 0.75 MeV followed by free neutron β-decay (τ_n ≈ 878 s) leaves n_n / n_p ≈ 1/7 when deuterium survives photo-dissociation near t ≈ 200 s. Binding virtually every surviving neutron into ⁴He fixes the primordial helium mass fraction at Y_p = 2 (n_n / n_p) / (1 + n_n / n_p) ≈ 0.25, matching metal-poor H II regions (0.245 ± 0.003). At t ≈ 380 000 yr (z_* ≈ 1090), electrons and protons combine into neutral hydrogen, freeing the cosmic microwave background whose frozen sound horizon

r_s(z_*) = ∫_{z_*}^{∞} [c_s(z) / H(z)] dz ≈ 144.4 Mpc,   c_s = c / √(3 (1 + 3 ρ_b / (4 ρ_γ))),  {#eq:sound-horizon}

subtends θ_* = r_s / D_M(z_*) ≈ 0.597° and places the first CMB acoustic peak at multipole ℓ₁ ≈ π / θ_* ≈ 302.

::: proof Linear sub-horizon growth equation for cold dark matter perturbations
Perturbing the Newtonian fluid equations in comoving coordinates 𝐱 = 𝐫 / a for density contrast δ = (ρ − ρ̄) / ρ̄, peculiar velocity 𝐮, and potential Φ (∂_t δ + a⁻¹ ∇ · 𝐮 = 0, ∂_t 𝐮 + H 𝐮 = −a⁻¹ ∇Φ, ∇²Φ = 4π G a² ρ̄_m δ) yields

∂_t² δ + 2 H ∂_t δ − 4π G ρ̄_m δ = 0.  {#eq:growth-ode}

The Hubble-friction term 2 H ∂_t δ slows collapse from exponential to power-law growth. In a matter-dominated Einstein–de Sitter era (a ∝ t^{2/3}, H = 2/(3 t), 4π G ρ̄_m = 2/(3 t²)), substituting δ ∝ t^p yields p(p − 1) + (4/3) p − 2/3 = (p − 2/3)(p + 1) = 0, so the growing mode tracks the scale factor linearly: δ_+(t) ∝ a(t). Once dark energy dominates, the driving term drops away and cosmic structure growth freezes.
:::

::: sim
Verified `.scene` programs and pure-Python solvers supporting this chapter include `worlds/equations/LANE_EMDEN_N3.scene`, `worlds/equations/EHT_SHADOW_SCALING.scene`, `worlds/equations/GW170817_CHIRP.scene`, `worlds/equations/SAHA_HALF_IONISED.scene`, `worlds/equations/PEEBLES_RECOMBINATION.scene`, and the pure-Python 3 + 1 BSSN numerical relativity suite (`simulation/numrel/`, bridged through `simulation/solvers/spacetime_evolved.py`). Primary-source datasets live in `PLANCK_2018`, `SUN`, `SIRIUS_B`, `EHT_BLACK_HOLES`, `GW150914`, and `GW170817`.
:::

From a blackbody furnace to the 2.725 K sky, and from a single hydrogen spectrum to the first three minutes of nuclear fusion, Part IX has followed the fundamental laws wherever they act alone or in clean pairs. Yet real matter—in solar flares, superconductors, laboratory qubits, and colliding black holes—rarely stays isolated or weakly coupled. Part X turns to four great arenas where collective behavior, environments, and strong-field horizons reshape those laws completely, beginning with the ionized plasmas that make up nearly all visible matter in the universe.

## Problems

::: problem ch37-p1 estimate
Integrate {{num:eq:friedmann1}} analytically for a flat matter-only Einstein–de Sitter universe (Ω_m = 1, Ω_Λ = 0) and show that t₀ = 2 / (3 H₀) ≈ 9.67 Gyr for H₀ = 67.4 km s⁻¹ Mpc⁻¹, contradicting the 13.5 ± 0.5 Gyr age of the oldest globular clusters. Then show that adding a cosmological constant Ω_Λ = 0.685, Ω_m = 0.315 stretches t₀ to 13.79 Gyr.
:::

::: problem ch37-p2 derivation
Verify the exact closed-form solutions of the Lane–Emden equation {{num:eq:lane-emden}} for n = 0 (θ = 1 − ξ² / 6, ξ₁ = √6) and n = 1 (θ = sin ξ / ξ, ξ₁ = π), compute the central-to-mean density ratio ρ_c / ρ̄ in each case, and verify that θ(ξ) = (1 + ξ² / 3)^{−1/2} solves the n = 5 Lane–Emden equation with finite total mass despite infinite stellar radius.
:::

::: problem ch37-p3 derivation
Integrate the chirp equation {{num:eq:chirp}} analytically by separation of variables from frequency f to coalescence (f → ∞) to prove that the remaining time to merger is τ(f) = (5 / 256) (π f)^{−8/3} (G 𝓜 / c³)^{−5/3}, and compute the total inspiral duration from 30 Hz to merger for GW170817 (𝓜 = 1.188 M_⊙) versus GW150914 (𝓜_det ≈ 30.6 M_⊙).
:::

## Notes and references

- A. Friedmann, *Zeitschrift für Physik* 10, 377–386 (1922); G. Lemaître, *Ann. Soc. Sci. Bruxelles* A 47, 49–59 (1927).
- N. Aghanim et al. (Planck Collaboration), *A&A* 641, A6 (2020); A. G. Riess et al. (SH0ES), *ApJL* 934, L7 (2022).
- S. Chandrasekhar, *An Introduction to the Study of Stellar Structure* (Chicago, 1939); H. E. Bond et al., *ApJ* 840, 70 (2017).
- Event Horizon Telescope Collaboration, *ApJL* 875, L1 (2019) and *ApJL* 930, L12 (2022).
- B. P. Abbott et al. (LIGO/Virgo), *Phys. Rev. Lett.* 119, 161101 (2017) and *ApJL* 848, L13 (2017).
