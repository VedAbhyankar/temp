# Continuum elasticity and seismic waves

A fluid at rest supports only isotropic pressure: shear stress vanishes in equilibrium because adjacent layers slide past one another without restoring force. A solid resists both compression and shear. When an earthquake ruptures a fault or a hammer strikes a steel beam, two distinct mechanical waves race outward through the interior at different speeds—a longitudinal compressional wave (P-wave) followed by a transverse shear wave (S-wave)—while surface waves travel more slowly along the free boundary. To derive all three waves from first principles, we start with the local geometry of deformation and Newton's second law applied to an infinitesimal material volume.

## Strain tensor, Cauchy stress, and Hooke's law {#sec:elastic-constitutive}

Label every material point of an undeformed solid by its reference coordinate 𝐱 = (x₁, x₂, x₃), and let 𝐮(𝐱, t) be its displacement vector at time t. Two neighboring points separated by d𝐱 before deformation are separated by d𝐱 + d𝐮 afterward, where d u_i = (∂ u_i / ∂ x_j) d x_j (summing over repeated indices). The squared distance changes by

|d𝐱 + d𝐮|² − |d𝐱|² = (∂ u_i / ∂ x_j + ∂ u_j / ∂ x_i + (∂ u_k / ∂ x_i)(∂ u_k / ∂ x_j)) d x_i d x_j.

In linear elasticity (|∇𝐮| ≪ 1), the quadratic term is discarded and the symmetric *infinitesimal strain tensor* is defined as

ε_{ij} = ½ (∂_j u_i + ∂_i u_j).  {#eq:strain}

Its trace ε_{kk} = ∂_k u_k = ∇ · 𝐮 measures the fractional volume change δV / V of a small cube; its off-diagonal components ε_{ij} (i ≠ j) measure half the change in the angle between edges initially parallel to axes i and j.

Across any oriented internal surface element with unit outward normal 𝐧, the material on the +𝐧 side exerts a traction force per unit area 𝐭(𝐧) on the −𝐧 side. Cauchy's tetrahedron theorem proves that 𝐭(𝐧) is a linear function of 𝐧, written t_i(𝐧) = σ_{ij} n_j, where σ_{ij} is the *Cauchy stress tensor*. Balance of angular momentum on an infinitesimal cube with no internal body couples requires the stress tensor to be symmetric, σ_{ij} = σ_{ji}.

For an isotropic linear elastic solid, the elastic strain energy density W(ε) must be a quadratic rotational invariant of the symmetric tensor ε_{ij}. Only two independent quadratic invariants exist: (tr ε)² = (ε_{kk})² and tr(ε²) = ε_{ij} ε_{ij}. Writing

W(ε) = ½ λ (ε_{kk})² + μ ε_{ij} ε_{ij},  {#eq:lame-energy}

where λ and μ are the *Lamé moduli* (μ is the shear modulus, and K = λ + ⅔ μ is the bulk modulus), differentiating σ_{ij} = ∂W / ∂ε_{ij} yields the isotropic Hooke constitutive law:

σ_{ij} = λ δ_{ij} (∇ · 𝐮) + 2 μ ε_{ij} = λ δ_{ij} (∇ · 𝐮) + μ (∂_j u_i + ∂_i u_j).  {#eq:hooke-isotropic}

Stability of the undeformed state requires W(ε) > 0 for every nonzero strain. Separating ε_{ij} into a pure volumetric piece ⅓ δ_{ij} ε_{kk} and a traceless pure shear piece e_{ij} = ε_{ij} − ⅓ δ_{ij} ε_{kk} gives W = ½ (λ + ⅔ μ)(ε_{kk})² + μ e_{ij} e_{ij}, proving the thermodynamic stability bounds μ > 0 and K = λ + ⅔ μ > 0.

## The Navier–Cauchy equation and P/S wave splitting {#sec:navier-cauchy}

Applying Newton's second law to an arbitrary fixed volume Ω with boundary ∂Ω and body force density 𝐟 gives

∫_Ω ρ ∂²u_i / ∂t² dV = ∫_{∂Ω} σ_{ij} n_j dS + ∫_Ω f_i dV = ∫_Ω (∂_j σ_{ij} + f_i) dV,

where the divergence theorem converts the surface traction integral into a volume divergence. Because Ω is arbitrary, the local momentum balance is

ρ ∂²u_i / ∂t² = ∂_j σ_{ij} + f_i.  {#eq:cauchy-momentum}

::: proof Helmholtz decomposition of Navier–Cauchy into P-waves and S-waves
Substitute Hooke's law {{num:eq:hooke-isotropic}} into {{num:eq:cauchy-momentum}} for a homogeneous solid (constant ρ, λ, μ) with 𝐟 = 0:

ρ ∂²u_i / ∂t² = λ ∂_i (∂_k u_k) + μ ∂_j (∂_j u_i + ∂_i u_j) = (λ + μ) ∂_i (∂_k u_k) + μ ∇² u_i.

In vector form, this is the *Navier–Cauchy equation*:

ρ ∂²𝐮 / ∂t² = (λ + μ) ∇(∇ · 𝐮) + μ ∇²𝐮 = (λ + 2μ) ∇(∇ · 𝐮) − μ ∇ × (∇ × 𝐮),  {#eq:navier-cauchy}

where we used the vector identity ∇²𝐮 = ∇(∇ · 𝐮) − ∇ × (∇ × 𝐮). Now apply the Helmholtz decomposition 𝐮 = ∇φ + ∇ × 𝐀 with ∇ · 𝐀 = 0:
1. Take the divergence of {{num:eq:navier-cauchy}}. Because ∇ · (∇ × 𝐕) = 0 identically and ∇ · 𝐮 = ∇²φ:
   ρ ∂²(∇²φ) / ∂t² = (λ + 2μ) ∇²(∇²φ)   ⇒   ∂²φ / ∂t² = c_P² ∇²φ,   c_P = √((λ + 2μ) / ρ).
2. Take the curl of {{num:eq:navier-cauchy}}. Because ∇ × (∇f) = 0 identically and ∇ × 𝐮 = −∇²𝐀:
   ρ ∂²(∇ × 𝐮) / ∂t² = μ ∇²(∇ × 𝐮)   ⇒   ∂²𝐀 / ∂t² = c_S² ∇²𝐀,   c_S = √(μ / ρ).

Because K = λ + ⅔ μ > 0 and μ > 0, the speed ratio obeys

c_P / c_S = √((λ + 2μ) / μ) = √((K / μ) + 4/3) > √(4/3) ≈ 1.1547,

guaranteeing that compressional P-waves always outrun transverse S-waves in every stable isotropic solid.
:::

::: figure seismic-ps-waves
{{svg:ch38.seismic_ps_separation}}
Midplane velocity profiles across a 2D granite slab (ρ = 2700 kg/m³, λ = 50 GPa, μ = 26 GPa) stepped by the first-order velocity–stress FDTD Navier–Cauchy solver, showing the faster longitudinal P-wave front (c_P = 6146 m/s) separating ahead of the transverse S-wave front (c_S = 3103 m/s).
:::

::: example Granite P- and S-wave speeds and Poisson's ratio
Take granite with ρ = 2700 kg/m³, λ = 5.0 × 10¹⁰ Pa, and μ = 2.6 × 10¹⁰ Pa. Then λ + 2μ = 1.02 × 10¹¹ Pa, yielding

c_P = √(1.02 × 10¹¹ / 2700) = 6146.4 m/s,   c_S = √(2.6 × 10¹⁰ / 2700) = 3103.2 m/s.

Poisson's ratio is ν = λ / (2(λ + μ)) = 5.0 / 15.2 = 0.329, and the arrival lag per 100 km of epicentral distance is Δt = 10⁵ (1/c_S − 1/c_P) = 15.96 s, allowing single-station epicentral ranging directly from seismograms.
:::

## Coupled vibro-acoustics at a solid–fluid interface {#sec:vibro-acoustics}

When a vibrating elastic solid meets a compressible acoustic medium (density ρ_a, sound speed c_a) along an interface Γ with unit normal 𝐧, two boundary conditions couple the systems both ways:
1. Kinematic continuity: the normal particle velocity of the fluid equals that of the solid surface, 𝐯_a · 𝐧 = ∂𝐮 / ∂t · 𝐧.
2. Dynamic equilibrium: the normal traction exerted by the fluid pressure balances the solid's normal stress, σ_{ij} n_j = −p n_i (with vanishing tangential shear stress in an inviscid fluid).

Neglecting the fluid's back-reaction pressure on the solid defines the one-way radiation limit, whose relative model error scales with the fluid-loading ratio ρ_a c_a / (ρ_s c_s). For steel in air this ratio is 10⁻⁵; for a thin plate in water it reaches order unity and two-way coupling is mandatory.

::: sim
The pure-Python staggered velocity–stress solver `ElasticSolid2D` lives in `simulation/solvers/elasticity.py`. Run `worlds/frontier/FRONTIER_ELASTIC_SEISMIC_PS.scene` to verify c_P, c_S, and elastic energy conservation, and `worlds/frontier/FRONTIER_VIBRO_ACOUSTIC_TWO_WAY.scene` for two-way solid-to-air vibro-acoustic coupling with a solid obstacle and calibrated virtual microphone WAV output.
:::

## Problems

1. *(Derivation)* Show from {{num:eq:hooke-isotropic}} that Young's modulus E and Poisson's ratio ν for uniaxial tension (σ₁₁ = σ, all other σ_{ij} = 0) satisfy E = μ(3λ + 2μ)/(λ + μ) and ν = λ/(2(λ + μ)).
2. *(Derivation)* Write the first-order velocity–stress form of {{num:eq:navier-cauchy}} in 2D and verify that its discrete energy E = ½ ∫ [ρ (v_x² + v_y²) + (σ_{xx} + σ_{yy})²/(4(λ+μ)) + (σ_{xx} − σ_{yy})²/(4μ) + σ_{xy}²/μ] dA is conserved in a periodic box.
3. *(Computational)* Run `worlds/frontier/FRONTIER_ELASTIC_SEISMIC_PS.scene` with `lame_mu` halved and confirm that c_S drops by √2 while c_P decreases by a smaller factor.
