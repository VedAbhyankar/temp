# Fluids

Pierce the sidewall of a tall tank filled with water and a smooth jet arcs outward toward the floor; pierce a lower hole and the stream issues faster and travels farther before striking ({{ref:fig:jets}}). In his *De motu gravium* (1644), Evangelista Torricelli{{index:Torricelli, Evangelista}} observed that an upturned jet rises almost to the free surface of the reservoir and inferred his efflux law: fluid emerges from an orifice at depth h with the exact speed √(2 g h) acquired by a heavy body falling freely from the surface to the hole.[@torricelli1644opera, 191; @gliozzi1976torricelli]

::: forms Torricelli, De motu gravium (1644), Book II
"Aquas violenter erumpentes in ipso eruptionis puncto eundem impetum habere, quem haberet grave aliquod, sive ipsius aquae gutta una, si ex suprema eiusdem aquae superficie usque ad orificium eruptionis naturaliter cecidisset."[@torricelli1644opera, 191]
::: modern
v = √(2 g h), independent of tank geometry or fluid density. Exiting horizontally from height y above the floor, the parabolic trajectory reaches horizontal distance v √(2 y/g) = 2 √(h y), maximized at the midpoint h = y.
:::

::: figure jets
{{svg:ch16.fluids_tank_jets}}
Torricelli jets from orifices at depths 0.10, 0.20, and 0.30 m in a 0.40 m tank standing on a 0.20 m table. The middle orifice (h = y = 0.20 m) maximizes the horizontal reach at 0.600 m; the symmetric upper and lower holes both reach 0.529 m.
:::

Even Torricelli's elementary orifice hides genuine two-dimensional fluid mechanics. In Book II, Proposition 36 of the second edition of the *Principia*, Newton measured a jet issuing from a circular aperture 5/8 inch in diameter and found that half an inch downstream the stream had narrowed to 21/40 inch—a *vena contracta* of area ratio (21/25)² = 0.7056.[@newton1729, Book II, Prop. 36] Because fluid converges radially inward toward the hole, streamlines become parallel—and internal pressure drops completely to ambient atmospheric pressure—only at this contracted throat.

When an unreplenished tank of cross-sectional area A drains through a contracted jet of area a = r A (r ≪ 1), volume conservation yields

A dh/dt = −a v.  {#eq:continuity-tank}

Substituting Torricelli's quasi-steady speed v = √(2 g h) separates variables immediately, giving quadratic drainage in the remaining time to empty:

h(t) = h₀ (1 − t/T)²,   T = (1/r) √(2 h₀/g).  {#eq:drain}

Two physical effects perturb equation {{num:eq:drain}}: the finite downward velocity r v of the free surface, which multiplies v² by 1/(1 − r²), and the startup inertia of the fluid column during the first few tens of milliseconds after opening the orifice ({{ref:fig:drain}}).

::: figure drain
{{svg:ch16.fluids_tank_drain}}
Drainage of a 0.30 m diameter cylinder from h₀ = 0.50 m through Newton's 5/8-inch orifice (vena contracta ratio 0.7056, r = 1.976 × 10⁻³). Left: depth h(t) from the unsteady streamline ODE (blue) versus quasi-steady quadratic drainage (pink rings, T = 161.6 s). Right: startup acceleration of the jet during the first 30 ms versus fixed-head hyperbolic-tangent startup v_T tanh(v_T (1 − r²) t/(2 L)).
:::

::: sim
`worlds/book/TORRICELLI_TANK.scene` evolves `level.t = -jet / tank * speed` and the unsteady Bernoulli streamline ODE `speed.t = (grav * level - (1 - (jet / tank)^2) * speed^2 / 2) / (neck + jet / tank * level)` via symbolic Jacobian + 5th-order Radau IIA (reduced by `tools/book_figures/part2_fluids_runs.py TORRICELLI_TANK`). At t = 150 s the level is 2.559 mm vs 2.585 mm quasi-steady (max discrepancy 0.046 mm across the drain); startup reaches 90% of Torricelli speed (3.132 m/s) in 15.9 ms and 99% in 28.7 ms.
:::

At rest, Blaise Pascal's *Traités de l'équilibre des liqueurs* (1663)[@pascal1663traitez] established that fluid pressure p is isotropic (a scalar force per unit area) and increases hydrostatically with depth:

p = p₀ + ρ g h.  {#eq:hydrostatic}

Torricelli's efflux identity ½ ρ v² = ρ g h converts hydrostatic pressure head directly into kinetic energy density. Turning that conversion into a general field theory of continuous media requires passing from finite-dimensional particle mechanics to infinite-dimensional partial differential equations on regions of ℝ³—the subject of this chapter.

## Hydrodynamica and Bernoulli's theorem {#sec:hydrodynamica}

In his *Hydrodynamica* (1738), Daniel Bernoulli{{index:Bernoulli, Daniel}} derived the coupling between pressure and velocity in steady frictionless pipe flow by applying Leibniz's conservation of vis viva ({{ref:ch:13}}) to parallel fluid slices.[@bernoulli1738hydrodynamica, sec. XII, §§5–7]

::: forms Hydrodynamica (1738), Section XII, §§5–7 (Bruce's translation)
Fitting a horizontal tube of area A_tube onto a wide reservoir maintained at head a and terminating it with a smaller orifice of area A_open = A_tube/n, Bernoulli showed that the lateral gauge pressure on the tube walls equals a water column of height (n² − 1) a/n², measured directly by the piezometer drop ng = a/n² inside a vertical glass standpipe welded into the tube wall.[@bernoulli1738hydrodynamica, sec. XII, §§5–7]
::: modern
Gauge pressure p − p₀ = ρ g a (1 − 1/n²) drops below the hydrostatic value ρ g a by exactly the dynamic velocity head ½ ρ w² = ρ g a/n² of the moving fluid inside the tube.
:::

Applying the work–energy theorem of {{ref:ch:13}} to an incompressible, inviscid, steady streamtube yields *Bernoulli's equation*{{index:Bernoulli's equation}}:

p + ½ ρ v² + ρ g z = constant along a streamline.  {#eq:bernoulli}

::: proof Work–energy derivation of Bernoulli's equation
Consider the fluid occupying a thin streamtube between cross-sections 1 and 2 (areas A₁, A₂; speeds v₁, v₂; pressures p₁, p₂; elevations z₁, z₂).

1. Over infinitesimal duration dt, incompressibility forces equal volumes dV = A₁ v₁ dt = A₂ v₂ dt to enter section 1 and exit section 2.
2. Because the flow is steady (∂/∂t = 0), the interior fluid between the displaced sections has unchanged kinetic and potential energy; the net kinetic energy change of the material parcel is ΔK = ½ ρ dV (v₂² − v₁²).
3. Sidewall pressures act perpendicular to velocity and perform zero work. End-cap pressures do net work (p₁ A₁)(v₁ dt) − (p₂ A₂)(v₂ dt) = (p₁ − p₂) dV, while gravity does work ρ g dV (z₁ − z₂).
4. Equating net work to ΔK and dividing by dV gives p₁ + ½ ρ v₁² + ρ g z₁ = p₂ + ½ ρ v₂² + ρ g z₂.
:::

Bernoulli tested equation {{num:eq:bernoulli}} experimentally in Section XII using a wooden reservoir (head a = 9 in 7 lines = 115 lines), a horizontal iron tube (diameter 7 lines, length 4 in 2 lines), a vertical glass piezometer standpipe, and three brass end-orifices of diameters 2⅕, 3⅖, and 5 lines (area ratios n = 10.12, 4.24, 1.96, {{ref:fig:apparatus}}).[@bernoulli1738hydrodynamica, sec. XII, exper. 1–3] Because piezometer drop scales as a/n² ∝ d_orifice⁴, a ±0.1 line bore uncertainty propagates to an 8–18 per cent uncertainty in ng (2.4 lines at the largest orifice), placing all three of Bernoulli's measurements ("a little more than 1 line," 6⅔ lines, and 28 lines) cleanly within uncertainty of theory (1.12, 6.40, and 29.9 lines, {{ref:fig:bernoulli}}).

::: figure apparatus
{{svg:ch16.fluids_bernoulli_apparatus}}
Scale reconstruction of Bernoulli's Section XII apparatus: reservoir head 9 inches 7 lines (115 lines), horizontal iron tube 4 inches 2 lines × 7 lines bore fitted with the 5-line end cover, and vertical piezometer showing the pressure-head drop ng = 29.9 lines during flow.
:::

::: figure bernoulli
{{svg:ch16.fluids_bernoulli_runs}}
Bernoulli's three orifice experiments. Left: transient spin-up of flow speed inside the iron tube upon opening each orifice. Right: piezometer drop ng comparing steady theory a/n² (rings), unsteady simulation at 0.2 s (dots), and Bernoulli's readings (amber).
:::

::: sim
`worlds/book/BERNOULLI_TUBE_1738.scene` integrates the coupled reservoir-drainage and tube-acceleration ODEs (`speed.t = (grav * level - ratio^2 * speed^2 / 2) / tube`, Radau IIA). At t = 0.2 s the simulated drops are 1.122, 6.399, and 29.89 lines (against a/n² = 1.122, 6.401, and 29.94 lines, differing solely by reservoir draw-down over 0.2 s), reaching 99% steady flow in 26, 61, and 132 ms.
:::

## Continuum kinematics, Cauchy stress, and Euler's equations {#sec:euler}

Extending fluid mechanics from one-dimensional pipes to arbitrary three-dimensional unsteady flows requires the mathematical architecture of continuum mechanics: diffeomorphisms of space, material derivatives, and the Cauchy stress tensor.

### Flow maps, Reynolds transport, and mass conservation

Let a fluid occupy a region Ω ⊂ ℝ³. Its motion is described by a smooth one-parameter family of orientation-preserving diffeomorphisms—the *Lagrangian flow map* φ_t : Ω → Ω carrying each fluid parcel initially at 𝐗 ∈ Ω to its position 𝐱 = φ_t(𝐗) at time t. The *Eulerian velocity field* at spatial point 𝐱 and time t is 𝐯(𝐱, t) = (∂φ_t/∂t)(φ_t⁻¹(𝐱)).

Following any scalar or vector field f(𝐱, t) along a moving fluid parcel 𝐱(t) = φ_t(𝐗), the multivariable chain rule defines the *material (convective) derivative*{{index:material derivative}}:

Df/Dt = ∂f/∂t + (𝐯 · ∇) f = ∂f/∂t + u ∂f/∂x + v ∂f/∂y + w ∂f/∂z,  {#eq:material}

splitting the rate of change seen by a comoving parcel into local unsteadiness ∂f/∂t plus convective transport (𝐯 · ∇) f across spatial gradients (recall {{ref:eq:partial}}).

Let J(𝐗, t) = det(Dφ_t(𝐗)) > 0 denote the Jacobian determinant measuring local volume dilation of an infinitesimal fluid element. Differentiating the determinant of a time-dependent matrix yields Jacobi's formula d(det A)/dt = (det A) tr(A⁻¹ dA/dt). Since d(Dφ_t)/dt = (∇𝐯) Dφ_t, we immediately obtain *Euler's expansion formula*:

∂J/∂t = J tr(∇𝐯) = J (∇ · 𝐯).

This single identity yields the *Reynolds transport theorem* for any comoving material volume V(t) = φ_t(V₀):

(d/dt) ∫_{V(t)} f(𝐱, t) dV = (d/dt) ∫_{V₀} f(φ_t(𝐗), t) J(𝐗, t) dV₀ = ∫_{V₀} [Df/Dt + f (∇ · 𝐯)] J dV₀ = ∫_{V(t)} [∂f/∂t + ∇ · (f 𝐯)] dV.

Setting f = ρ (mass density) and invoking conservation of mass (d/dt) ∫_{V(t)} ρ dV = 0 for every arbitrary material subdomain V(t) forces the pointwise *continuity equation*:

∂ρ/∂t + ∇ · (ρ 𝐯) = ∂ρ/∂t + ∂(ρ u)/∂x + ∂(ρ v)/∂y + ∂(ρ w)/∂z = 0.  {#eq:continuity}

A flow is volume-preserving (incompressible) if and only if J ≡ 1, equivalently ∇ · 𝐯 = 0, meaning φ_t belongs at every instant to the infinite-dimensional Lie group SDiff(Ω) of volume-preserving diffeomorphisms!

### Cauchy's stress theorem and symmetry of the stress tensor

Consider an arbitrary material parcel V(t) with smooth boundary ∂V(t) and outward unit normal 𝐧. Internal contact forces exerted by the exterior fluid across ∂V(t) act via a surface traction vector 𝐭(𝐱, t; 𝐧) (force per unit area). Augustin-Louis Cauchy proved in 1822 that linear and angular momentum balance impose two extraordinary structural theorems on 𝐭:

::: proof Cauchy's tetrahedron theorem and symmetry of the stress tensor
1. Existence of the Cauchy stress tensor 𝐓: Apply Newton's second law (d/dt) ∫_V ρ 𝐯 dV = ∫_V ρ 𝐠 dV + ∫_{∂V} 𝐭(𝐱, 𝐧) dS to an infinitesimal right tetrahedron of linear size ε having three faces orthogonal to the coordinate axes (areas A_i = n_i A, normals −𝐞_i) and one slanted face of area A and outward normal 𝐧. As ε → 0, volume integrals scale as O(ε³) while surface integrals scale as O(ε²). Dividing by A = O(ε²) and taking ε → 0 forces the surface tractions alone to balance:
   𝐭(𝐱, 𝐧) = Σ_{i=1}^3 n_i 𝐭(𝐱, 𝐞_i) = 𝐓(𝐱) 𝐧,
   proving that traction depends *linearly* on 𝐧 through a second-rank tensor 𝐓 with columns 𝐭(𝐱, 𝐞_i) (entries T_{ij} = force along i on the face normal to j).
2. Local momentum balance: By the divergence theorem, ∫_{∂V} 𝐓 𝐧 dS = ∫_V (∇ · 𝐓) dV (with (∇ · 𝐓)_i = ∂_j T_{ij}). Combining with Reynolds transport and continuity gives Cauchy's universal equation of continuum motion:
   ρ D𝐯/Dt = ∇ · 𝐓 + ρ 𝐠.
3. Symmetry 𝐓 = 𝐓ᵀ: Apply angular momentum balance (d/dt) ∫_V 𝐱 × ρ 𝐯 dV = ∫_V 𝐱 × ρ 𝐠 dV + ∫_{∂V} 𝐱 × (𝐓 𝐧) dS. Converting the boundary integral via the divergence theorem and subtracting 𝐱 × (Cauchy's momentum equation) leaves ∫_V ε_{ijk} T_{kj} dV = 0 for every arbitrary subdomain V, forcing ε_{ijk} T_{kj} = 0 pointwise, i.e., T_{jk} = T_{kj}.
:::

An *ideal (inviscid) fluid* supports zero shear traction on any surface element, so 𝐓 𝐧 must be strictly parallel to 𝐧 for every direction 𝐧. The sole symmetric tensor with every vector as an eigenvector is an isotropic scalar multiple of the identity: 𝐓 = −p 1 (where p is the thermodynamic/mechanical pressure, {{ref:fig:block}}). Substituting ∇ · (−p 1) = −∇p into Cauchy's equation yields Leonhard Euler's{{index:Euler, Leonhard}} celebrated 1755/1757 equations of motion for a perfect fluid:[@euler1757principes]

ρ D𝐯/Dt = −∇p + ρ 𝐠.  {#eq:euler}

::: figure block
{{svg:ch16.fluids_euler_block}}
Force balance on an infinitesimal fluid element dx dy dz under isotropic pressure 𝐓 = −p 1. The opposing face pressures p and p + (∂p/∂x) dx leave a net pressure-gradient force −(∂p/∂x) dx dy dz along x.
:::

::: forms Principes généraux du mouvement des fluides (1757), §§17, 21, 34 (Frisch–Burton translation)
Euler wrote continuity and the three scalar momentum equations for a general compressible continuum (density q, pressure head p, body force components P, Q, R): dq/dt + d(q u)/dx + d(q v)/dy + d(q w)/dz = 0 and P − (1/q)(dp/dx) = (du/dt) + u(du/dx) + v(du/dy) + w(du/dz) (and cyclic), remarking in §68 that "it is not the laws of Mechanics that we lack in order to pursue this research but only the Analysis."[@euler1757principes, §§17, 21, 34, 68; @frisch2008euler]
::: modern
Restoring dimensional SI density ρ, pressure p, and gravitational field 𝐠 recovers equations {{num:eq:continuity}} and {{num:eq:euler}} identically.
:::

### Vorticity, Kelvin's circulation theorem, and Arnold's geodesic theorem

Define the *vorticity field* 𝛚 = ∇ × 𝐯, measuring twice the local rigid-body angular velocity of fluid elements. Using the vector calculus identity (𝐯 · ∇) 𝐯 = ∇(½ |𝐯|²) − 𝐯 × (∇ × 𝐯) rewrites Euler's equation for an incompressible fluid (ρ constant, 𝐠 = −g ∇z) in the *Crocco–Lamb form*:

∂𝐯/∂t + ∇(½ |𝐯|² + p/ρ + g z) = 𝐯 × 𝛚.

Three fundamental theorems drop out at once:

1. *Bernoulli's theorems*: For steady flow (∂𝐯/∂t = 0), dotting with 𝐯 annihilates 𝐯 · (𝐯 × 𝛚) = 0, proving that H = ½ |𝐯|² + p/ρ + g z is constant along every streamline. If the flow is also irrotational (𝛚 = 0 everywhere), ∇H = 0 makes H a global constant throughout the entire fluid domain. More generally, for an *unsteady* irrotational flow 𝐯 = ∇φ, the equation integrates globally to Euler's unsteady Bernoulli equation ∂φ/∂t + ½ |∇φ|² + p/ρ + g z = C(t).
2. *Helmholtz vorticity transport*: Taking the curl of Euler's equation eliminates all gradients (∇ × ∇(·) ≡ 0) and yields (using ∇ · 𝐯 = ∇ · 𝛚 = 0)

   D𝛚/Dt = (𝛚 · ∇) 𝐯.

   In two dimensions (𝛚 perpendicular to the plane of motion), the vortex-stretching term (𝛚 · ∇) 𝐯 vanishes identically, so scalar vorticity ω is materially conserved along every fluid parcel (Dω/Dt = 0). In three dimensions, stretching a vortex tube along its axis intensifies |𝛚| while narrowing its cross-section—the core mechanism driving the turbulent energy cascade and the unresolved global regularity problem for 3D Euler and Navier–Stokes flows.
3. *Kelvin's circulation theorem*: For any closed material loop C(t) = φ_t(C₀) advected by a barotropic inviscid fluid (where pressure is a function of density alone, p = p(ρ), so (1/ρ) ∇p = ∇h(ρ) is an exact gradient), the circulation Γ(t) = ∮_{C(t)} 𝐯 · d𝐥 is strictly invariant in time:

   dΓ/dt = (d/dt) ∮_{C(t)} 𝐯 · d𝐥 = ∮_{C(t)} (D𝐯/Dt) · d𝐥 + ∮_{C(t)} 𝐯 · d𝐯 = ∮_{C(t)} ∇(½ |𝐯|² − h(ρ) − g z) · d𝐥 = 0.

   In particular, an inviscid barotropic flow started from rest (𝛚 = 0) remains irrotational for all time.

Finally, Vladimir Arnold revealed in 1966 an astonishing geometric unity linking this chapter directly to {{ref:ch:14}}. Just as free motion of a rigid body is geodesic flow on the finite-dimensional Lie group SO(3) under its left-invariant kinetic-energy metric ½ 𝛚 · 𝐈 𝛚, incompressible inviscid Euler flow in a domain Ω is *literally geodesic flow on the infinite-dimensional Lie group SDiff(Ω)* of volume-preserving diffeomorphisms endowed with the right-invariant L² kinetic-energy metric ½ ∫_Ω ρ |𝐯|² dV! The Euler equations {{num:eq:euler}} are the infinite-dimensional analogue of Euler's rigid-body equations, Kelvin's circulation invariants are the infinite-dimensional analogue of the Casimir |𝐋|², and the negative sectional curvature of SDiff(Ω) explains why long-range weather forecasting exhibits exponential sensitivity to initial conditions.

### Shallow-water flow over a sill

In a shallow open channel where fluid depth h(x, t) is much smaller than the horizontal wavelength of bed topography b(x), vertical acceleration is negligible, pressure remains hydrostatic p = p₀ + ρ g (h + b − z), and depth-averaging equations {{num:eq:continuity}} and {{num:eq:euler}} produces the hyperbolic *Saint-Venant shallow-water equations*:

∂h/∂t + ∂(u h)/∂x = 0,   ∂u/∂t + u ∂u/∂x = −g ∂(h + b)/∂x.  {#eq:shallow}

In steady flow, the volume flux q = u h is spatially uniform and the momentum equation integrates to the surface Bernoulli cubic

½ u² + g (h + b) = E   ⇒   q²/(2 h²) + g (h + b) = E.  {#eq:shallow-bernoulli}

Differentiating gives dh/db = −1/(1 − Fr²), where Fr = u/√(g h) is the *Froude number* (flow speed divided by shallow-water gravity-wave speed √(g h)). For subcritical flow (Fr < 1), rising over a bed sill accelerates the stream and *depresses* the free surface (dh/db < 0, {{ref:fig:sill}}); for supercritical flow (Fr > 1), the surface rises over the sill.

::: figure sill
{{svg:ch16.fluids_sill}}
Steady subcritical shallow-water flow (Fr = 0.303 upstream, q = 0.030 m²/s) over a smooth 0.02 m sill. Above: channel bed (black), computed free surface (blue), and exact Bernoulli cubic root (pink rings), showing a 3.3 mm surface dip over the crest. Below: relative conservation of flux u h and Bernoulli head E along the channel.
:::

::: sim
`worlds/book/SILL_IN_A_STREAM.scene` integrates equations {{num:eq:shallow}} on a 6 m, 600-cell channel via 2nd-order central differences + fourth-order hyperviscosity filter (10⁻⁹ m⁴/s) + RK4 at Δt = 0.004 s, raising the sill smoothly over 20 s to steady state at 200 s. Over the crest, u = 0.391 m/s and h = 0.076 73 m (exact cubic: 0.076 81 m); flux and Bernoulli head hold to 3 × 10⁻⁴ and 6 × 10⁻⁴ across the channel, shrinking by exactly 4× on 1200 cells (confirming second-order spatial convergence).
:::

## Potential flow and d'Alembert's paradox {#sec:paradox}

Armed with Euler's equations, eighteenth-century mathematicians attempted to compute the aerodynamic drag on a solid moving steadily through an inviscid fluid—and collided with one of the most illuminating paradoxes in mathematical physics.

For a steady, incompressible, irrotational planar flow 𝐯(x, y) = (u, v) with *partial derivatives*{{index:partial derivative}}

∂f/∂x = lim_{Δx→0} (f(x + Δx, y) − f(x, y))/Δx,  {#eq:partial}

incompressibility reads

∂u/∂x + ∂v/∂y = 0,  {#eq:incompressible}

which is satisfied identically by introducing a scalar *stream function*{{index:stream function}} ψ(x, y):

u = ∂ψ/∂y,   v = −∂ψ/∂x.  {#eq:stream-function}

Level curves ψ = const are tangent to 𝐯 everywhere (𝐯 · ∇ψ = 0), so impermeable solid boundaries are streamlines. Imposing zero vorticity ω = ∂v/∂x − ∂u/∂y = 0 turns equation {{num:eq:stream-function}} into *Laplace's equation*:

∂²ψ/∂x² + ∂²ψ/∂y² = 0.  {#eq:laplace}

Equivalently, introducing the complex coordinate z = x + i y, the complex potential w(z) = φ + i ψ is holomorphic outside the body! For a uniform stream U past a circular cylinder of radius a centred at the origin, adding a dipole yields w(z) = U (z + a²/z), whose imaginary part is

ψ(x, y) = U y (1 − a²/(x² + y²)).  {#eq:cylinder}

::: proof Harmonicity of the cylinder stream function
With r² = x² + y² and f = y/r², direct differentiation gives ∂_x f = −2 x y/r⁴, ∂_{xx} f = (6 x² y − 2 y³)/r⁶, ∂_y f = (x² − y²)/r⁴, and ∂_{yy} f = (−6 x² y + 2 y³)/r⁶, summing identically to zero on ℝ² \ {0}. Since ψ = U y − U a² f is linear in harmonic functions, ∇²ψ = 0 outside the cylinder and ψ = 0 on r = a.
:::

On the cylinder r = a (x = a cos θ, y = a sin θ), the tangential speed is |𝐯| = 2 U |sin θ|, giving the Bernoulli surface pressure

p(θ) = p_∞ + ½ ρ U² (1 − 4 sin² θ).  {#eq:cylinder-pressure}

Because p(π − θ) = p(θ) is fore–aft symmetric, the stagnation pressure pushing downstream on the nose is cancelled identically by an identical stagnation recovery pushing upstream on the tail:

F_x = −∫_0^{2π} p(θ) cos θ a dθ = 0.

Even without fore–aft symmetry, drag vanishes for *every* body shape! In 1752 and 1768, d'Alembert{{index:d'Alembert, Jean le Rond}} proved the symmetric cases and left the contradiction as a challenge to future geometers.[@alembert1752essai; @alembert1768opuscules; @grimberg2008genesis]

::: forms D'Alembert, Opuscules mathématiques, vol. 5 (1768), p. 138 (Grimberg–Pauls–Frisch translation)
"Thus I do not see, I admit, how one can satisfactorily explain by theory the resistance of fluids. On the contrary, it seems to me that the theory, developed in all possible rigor, gives, at least in several cases, a strictly vanishing resistance; a singular paradox which I leave to future Geometers to elucidate."[@alembert1768opuscules, 138; @grimberg2008genesis, sec. 7]
::: modern
Saint-Venant (1846) extended the proof to arbitrary asymmetric bodies and traced the paradox to the omission of fluid viscosity.[@grimberg2008genesis, sec. 8]
:::

::: proof Control-volume proof of d'Alembert's paradox and Kutta–Joukowski lift
Surround an arbitrary fixed two-dimensional obstacle by a large circle C_R of radius R in a steady, inviscid, irrotational uniform stream 𝐔 = U 𝐞̂_x.

1. Steady momentum balance on the fluid between the obstacle and C_R equates the force 𝐅 exerted *on* the obstacle to the net inward pressure and momentum flux across C_R:
   𝐅 = −∮_{C_R} [p 𝐧 + ρ 𝐯 (𝐯 · 𝐧)] dl.
2. Outside a bounded closed obstacle of zero net volume source, the harmonic velocity perturbation 𝐯′ = 𝐯 − 𝐔 admits a Laurent multipole expansion:
   𝐯′(r, θ) = (Γ/(2π r)) 𝐞̂_θ + O(1/r²),
   where Γ = ∮ 𝐯 · d𝐥 is the net circulation around the body and the O(1/r²) term is the dipole doublet.
3. Substituting p = p_∞ − ρ 𝐔 · 𝐯′ − ½ ρ |𝐯′|² and integrating on C_R (length 2π R): all constant terms integrate to zero; all O(1/r²) terms contribute O(1/R) → 0 as R → ∞; only the cross terms between 𝐔 and the O(1/r) circulation survive!
4. Evaluating the surviving O(1/r) integral explicitly gives F_x = 0 (strictly zero drag for *any* shape, symmetric or asymmetric, {{ref:fig:streamlines}}, {{ref:fig:pressure}}) and F_y = −ρ U Γ (the *Kutta–Joukowski lift theorem* for a circulating aerofoil).
:::

::: figure streamlines
{{svg:ch16.fluids_streamlines}}
Potential-flow streamlines ψ = const past a circular cylinder (left) and a fore–aft asymmetric egg-shaped body (right) in a uniform 1 m/s stream.
:::

::: figure pressure
{{svg:ch16.fluids_ring_pressure}}
Pressure coefficient C_p = (p − p_∞)/(½ ρ U²) on a circle of radius 1.5a surrounding each obstacle. Left: circular cylinder versus exact equation {{num:eq:cylinder}}. Right: asymmetric egg (downstream solid, mirrored upstream dashed); despite a 0.29 local fore–aft pressure asymmetry, the integrated net drag vanishes.
:::

::: sim
`worlds/book/DALEMBERT_CYLINDER.scene` and `DALEMBERT_EGG.scene` solve ∇²ψ = 0 in a 1.2 m duct via pseudo-time parabolic relaxation (`psi.t = relax * (psi.x.x + psi.y.y) - wall * psi * m` on 96 × 96 cells, 16 000 steps of 0.01 s). Control-square momentum-flux drag is < 10⁻¹⁵ of ½ ρ U² (2a) for the cylinder and 2.1 × 10⁻⁴ for the asymmetric egg (a finite duct-wall confinement residual invariant under 48 → 96 grid refinement).
:::

## Newtonian viscosity, Navier–Stokes, and Prandtl's boundary layer {#sec:viscosity}

Why did Euler's mathematically impeccable equations predict zero drag on an egg, a cylinder, or an airplane wing? The answer lies in a singular perturbation of the differential operator itself.

### Stokes's constitutive theorem and the Navier–Stokes equations

Decompose the velocity gradient tensor ∇𝐯 at any point into its symmetric and skew-symmetric parts:

∇𝐯 = 𝐃 + 𝐖,   D_{ij} = ½ (∂_j v_i + ∂_i v_j),   W_{ij} = ½ (∂_j v_i − ∂_i v_j).

The skew part 𝐖 represents pure local rigid-body rotation (associated with vorticity 𝛚), which produces zero relative stretching between fluid particles and therefore cannot generate internal friction. The symmetric *rate-of-strain tensor* 𝐃 measures pure stretching and shearing deformation.

In 1845 George Gabriel Stokes{{index:Stokes, George Gabriel}} (generalizing Claude-Louis Navier's 1822 molecular derivation[@navier1827memoire]) postulated an isotropic linear constitutive relation between the viscous excess stress 𝛕 = 𝐓 + p 1 and the rate of strain 𝐃.[@stokes1845theories] By representation theory for isotropic fourth-rank tensors, the most general linear map sending a symmetric 3 × 3 tensor 𝐃 to a symmetric tensor 𝛕 while commuting with every rotation R ∈ SO(3) depends on exactly two scalar viscosity coefficients:

𝐓 = −p 1 + 2 μ 𝐃 + λ (tr 𝐃) 1,

where μ ≥ 0 is the dynamic *viscosity*{{index:viscosity}} (in Pa s) and λ is the second viscosity. For an incompressible fluid (tr 𝐃 = ∇ · 𝐯 = 0), computing the divergence gives [∇ · (2 μ 𝐃)]_i = μ ∂_j (∂_j v_i + ∂_i v_j) = μ ∇² v_i + μ ∂_i (∇ · 𝐯) = μ ∇² v_i. Substituting into Cauchy's momentum equation yields the incompressible *Navier–Stokes equations*:

ρ D𝐯/Dt = −∇p + μ ∇²𝐯 + ρ 𝐠,   ∇ · 𝐯 = 0.  {#eq:navier-stokes}

Crucially, because μ ∇²𝐯 elevates the spatial differential order from first order (hyperbolic Euler) to second order (elliptic/parabolic), Navier–Stokes requires an additional boundary condition at every solid wall—the *no-slip condition* 𝐯 = 𝐯_{wall}—which Euler's inviscid fluid cannot satisfy!

Contracting equation {{num:eq:navier-stokes}} with 𝐯 and integrating by parts over a domain with stationary no-slip walls yields the exact viscous energy-dissipation identity:

(d/dt) ∫_Ω ½ ρ |𝐯|² dV = −2 μ ∫_Ω |𝐃|² dV ≤ 0.

Every velocity gradient drains mechanical energy irreversibly into heat at rate 2 μ |𝐃|² per unit volume.

### Hagen–Poiseuille flow and dynamical similarity

In a long circular capillary of radius R and length L driven by uniform axial pressure drop Δp/L, steady axisymmetric parallel flow 𝐯 = (0, 0, u(r)) annihilates the convective acceleration (𝐯 · ∇) 𝐯 ≡ 0 identically, reducing the nonlinear Navier–Stokes PDE to an exact linear ODE:

0 = Δp/L + μ (d²u/dr² + (1/r) du/dr).  {#eq:pipe}

::: proof Exact parabolic velocity profile and fourth-power law
1. Rewrite the cylindrical Laplacian as (1/r) d(r du/dr)/dr = −Δp/(μ L).
2. Integrating once gives r du/dr = −Δp r²/(2 μ L) + C; regularity on the axis r = 0 forces C = 0.
3. Integrating again with the no-slip boundary condition u(R) = 0 yields the parabolic profile u(r) = (Δp/(4 μ L))(R² − r²).
4. Integrating 2π r u(r) dr from 0 to R gives the exact volumetric flux {{num:eq:poiseuille}}.
:::

Q_V = π Δp R⁴/(8 μ L) = π Δp D⁴/(128 μ L).  {#eq:poiseuille}

This exact solution confirmed the remarkable empirical fourth-power law discovered independently by Gotthilf Hagen (1839)[@hagen1839bewegung] and the physician Jean Léonard Marie Poiseuille{{index:Poiseuille, Jean Léonard Marie}} (1840–1846) in precision glass-capillary trials down to D = 15 μm:[@poiseuille1846recherches; @sutera1993history]

Q = K P D⁴/L,  {#eq:poiseuille-law}

with Poiseuille's measured constant K = 2495.224 (in mg/s for P in mm Hg, D and L in mm) for distilled water at 10 °C. Converting μ = 1.3059 mPa s and ρ = 999.70 kg/m³ at 10 °C via equation {{num:eq:poiseuille}} predicts K = 2504.96—matching Poiseuille to 0.39 per cent (equivalent to a mere 0.15 °C temperature offset, since water viscosity drops 2.6 per cent per kelvin near 10 °C, {{ref:fig:poiseuille}}).

::: figure poiseuille
{{svg:ch16.fluids_poiseuille}}
Transient startup of water at 10 °C in Poiseuille's capillary A (D = 0.1411 mm, L = 100.5 mm, Δp = 775 mm Hg). Left: axial velocity profile across the diameter at 0.2, 0.5, 1, 2, 4, and 20 ms (lines) against the exact Bessel-function transient series (rings), relaxing to the Poiseuille parabola (peak 0.980 m/s) on the viscous diffusion timescale R² ρ/μ = 3.8 ms. Right: centreline speed versus time.
:::

::: sim
`worlds/book/POISEUILLE_TUBE_1846.scene` solves ρ ∂u/∂t = μ(∂²u/∂r² + r⁻¹ ∂u/∂r) + Δp/L across 41 odd-centred grid cells (avoiding the coordinate singularity at r = 0, RK4 at Δt = 4 μs). Centreline speed matches the 12-term Bessel series at 0.2 ms (0.205 vs 0.205 m/s) and 1.2 ms (0.803 vs 0.804 m/s), reaching the Poiseuille parabola at 20 ms to 3 × 10⁻¹⁵ m/s (flux 7.650 vs 7.659 mm³/s).
:::

::: example poiseuille-capillary-numbers
*Shear stress, Reynolds number, and fourth-power vascular sensitivity.* In Poiseuille's glass capillary A (diameter D = 0.1411 mm, radius R = 7.055 × 10⁻⁵ m, length L = 0.1005 m) driven by Δp = 775 mm Hg = 1.033 × 10⁵ Pa with water at 10 °C (μ = 1.3059 × 10⁻³ Pa s, ρ = 999.7 kg/m³):
1. Centreline velocity: u_max = Δp R²/(4 μ L) = (1.033 × 10⁵)(4.977 × 10⁻⁹)/(4 × 1.3059 × 10⁻³ × 0.1005) = 0.979 m/s, with mean speed ū = ½ u_max = 0.490 m/s.
2. Wall shear stress: evaluating −μ (du/dr) at the wall r = R gives τ_w = Δp R/(2 L) = 36.3 Pa—determined purely by mechanical force balance π R² Δp = 2π R L τ_w, independent of viscosity!
3. Pipe Reynolds number: Re = ρ ū D/μ = (999.7)(0.490)(1.411 × 10⁻⁴)/(1.3059 × 10⁻³) = 52.9 ≪ 2000, confirming laminar flow deep below Reynolds's transition.
4. Fourth-power sensitivity: because Δp ∝ Q_V R⁻⁴ at fixed volumetric flow Q_V, narrowing an arteriole or glass tube by just 10 % (R → 0.9 R) increases the required driving pressure by (0.9)⁻⁴ = 1.524—a 52 % jump in pressure drop and viscous dissipation power Q_V Δp.
:::

### Reynolds number, Stokes creep, and Prandtl's singular-perturbation resolution

Rescaling equation {{num:eq:navier-stokes}} by characteristic length L, velocity U, time L/U, and dynamic pressure ρ U² exposes a single dimensionless governing parameter—the *Reynolds number* Re = ρ U L/μ (introduced by Osborne Reynolds in his 1883 pipe-turbulence transition experiments, where laminar Poiseuille flow breaks down into eddies near Re ≈ 2000[@reynolds1883experimental]):

D𝐯*/Dt* = −∇*p* + (1/Re) ∇*²𝐯*.

The two asymptotic regimes of Re completely transform the drag problem:

- *Creeping Stokes flow (Re ≪ 1)*: Inertial advection (𝐯 · ∇) 𝐯 is negligible compared to viscous diffusion, reducing the PDE to the linear elliptic Stokes system ∇p = μ ∇²𝐯, ∇ · 𝐯 = 0. In 1851, Stokes solved this exactly around a translating sphere of radius a, obtaining the linear viscous drag law F_D = 6π μ a U.[@stokes1851effect]
- *Prandtl's boundary layer (Re ≫ 1, resolving d'Alembert's paradox)*: Why does setting 1/Re = 0 (Euler's equations) give zero drag, whereas letting 1/Re → 0⁺ in real water or air leaves an O(1) drag coefficient C_D ≈ 0.47 on a sphere? In 1904, Ludwig Prandtl recognized that 1/Re multiplies the *highest-order spatial derivative* ∇²𝐯—the hallmark of a *singular perturbation*. Away from solid surfaces, viscosity is genuinely negligible and the outer flow obeys Euler's equations. Directly adjacent to a solid wall, however, the no-slip condition forces the velocity to drop from U to 0 across a thin *boundary layer* of thickness δ. Balancing convective inertia U²/L against wall-normal viscous diffusion (μ/ρ) U/δ² fixes the boundary-layer thickness:

  δ / L ∼ Re^{−1/2}.

  Even as μ → 0⁺, vorticity of intensity O(U/δ) = O(Re^{1/2}) is continuously generated at the wall inside this shrinking layer! Behind a blunt body (such as a cylinder or sphere), the rising downstream pressure gradient decelerates the slow-moving fluid inside the boundary layer until it reverses and detaches (*boundary-layer separation*), shedding vorticity into a broad low-pressure turbulent wake. Because the separated wake destroys the rear stagnation pressure recovery of {{ref:fig:pressure}}, the integrated pressure drag remains O(ρ U² A) even in the inviscid limit Re → ∞—finally elucidating d'Alembert's 1768 paradox after 136 years.

::: example boundary-layer-airfoil
*Boundary-layer thickness and wall vorticity on a plate in air.* Consider dry air at 20 °C (kinematic viscosity ν = μ/ρ = 1.51 × 10⁻⁵ m²/s) flowing at U = 20 m/s along a flat plate of chord L = 1.0 m. The chord Reynolds number is Re_L = U L/ν = 1.32 × 10⁶. By Prandtl's scaling (and Blasius's exact similarity coefficient 5.0 for the 99 % velocity thickness), the laminar boundary layer at distance x = 0.25 m from the leading edge (Re_x = 3.31 × 10⁵, just below flat-plate transition near Re_x ≈ 5 × 10⁵) has thickness

δ ≈ 5.0 x / √Re_x = 5.0 (0.25 m) / √(3.31 × 10⁵) = 2.17 mm,

less than 1 % of the run length x. Yet the entire 20 m/s velocity drop occurs across those 2.17 mm, producing mean wall vorticity ω ∼ U/δ ≈ 9.2 × 10³ s⁻¹. Even though the kinematic viscosity ν is tiny, the product ν ω² inside the thin boundary layer remains finite and drives both skin-friction drag and wake separation once the pressure gradient turns adverse.
:::

## Hyperbolic advection, von Neumann stability, and modified equations {#sec:advection}

Solving Euler's and Navier–Stokes's PDEs numerically introduces a new layer of mathematical analysis: discrete finite-difference operators can amplify infinitesimal grid noise exponentially or inject artificial viscosity that swamps the true physical viscosity μ. Both phenomena appear in their purest form in one-dimensional linear *advection*{{index:advection}} at constant speed U > 0:

∂f/∂t + U ∂f/∂x = 0,  {#eq:advection}

whose exact solution translates initial data unchanged along characteristics x − U t = const: f(x, t) = f₀(x − U t).

### Von Neumann spectral analysis and the CFL condition

Discretize space with spacing h and time with step Δt, writing f_j^n ≈ f(j h, n Δt) and defining the dimensionless *Courant number*{{index:Courant number}} C = U Δt/h. The naive forward-time, centred-space (FTCS) scheme

f_j^{n+1} = f_j^n − (C/2)(f_{j+1}^n − f_{j−1}^n)  {#eq:centred}

is *unconditionally unstable* for every C > 0! Testing a single discrete Fourier mode f_j^n = G^n e^{i j θ} (with cell phase θ ∈ [−π, π]) gives the von Neumann amplification factor

G_{FTCS}(θ) = 1 − i C sin θ   ⇒   |G_{FTCS}(θ)|² = 1 + C² sin² θ > 1

for every non-constant mode, causing short grid waves to explode exponentially at any step size.

Respecting the hyperbolic direction of information flow (characteristics arrive from upstream x_j − U Δt for U > 0) produces the first-order *upwind scheme*{{index:upwind scheme}}:

f_j^{n+1} = f_j^n − C (f_j^n − f_{j−1}^n),   U > 0.  {#eq:upwind}

Its Fourier amplification factor G(θ) = 1 − C(1 − e^{−i θ}) satisfies

|G(θ)|² = 1 − 2 C (1 − C)(1 − cos θ),  {#eq:upwind-growth}

which stays bounded by |G(θ)| ≤ 1 for all θ ∈ [−π, π] if and only if 0 ≤ C ≤ 1. This is the celebrated *Courant–Friedrichs–Lewy (CFL) condition* (1928):[@courant1928partiellen, 61] the numerical domain of dependence of a finite-difference stencil must enclose the true analytical domain of dependence (the foot of the characteristic x_j − U Δt, {{ref:fig:courant}}).

::: figure courant
{{svg:ch16.fluids_courant}}
Left: space–time upwind stencil (blue) and characteristic foot (pink). Stability requires the foot to fall inside [x_{j−1}, x_j] (C ≤ 1); at C = 1.4 the foot lies outside the stencil. Right: von Neumann spectral radius |G(θ)| across cell wavenumbers θ for upwind at C = 0.5 (damped), C = 1.0 (exact shift), C = 1.05 (unstable), and FTCS at C = 0.5 (unconditionally unstable).
:::

### Exact random-walk variance and numerical diffusion

Stability under the upwind scheme carries a quantitative price. Writing equation {{num:eq:upwind}} as the convex combination

f_j^{n+1} = (1 − C) f_j^n + C f_{j−1}^n

exhibits each step as exact convolution with a Bernoulli random walk taking displacement 0 (probability 1 − C) or +h (probability C). The single-step mean is C h = U Δt and the single-step variance is C(1 − C) h². Because variances of independent steps add exactly, after N = t/Δt steps the pulse variance grows by N C(1 − C) h² = U h (1 − C) t = 2 D_num t, defining the *numerical diffusion*{{index:numerical diffusion}} coefficient

D_num = ½ U h (1 − C).  {#eq:numerical-diffusion}

Equivalently, rewriting equation {{num:eq:upwind}} identically as FTCS applied to an advection–diffusion PDE reveals its exact *modified equation*:

∂f/∂t + U ∂f/∂x = ½ U h (1 − C) ∂²f/∂x² + O(h²).

The upwind truncation error is *dissipative* (smearing sharp fronts by artificial diffusivity D_num), whereas coupling centred spatial differences to fourth-order Runge–Kutta (whose stability region encloses the imaginary interval [−2√2 i, +2√2 i]) avoids leading numerical diffusion at the cost of *numerical dispersion*—trailing phase-lag ripples behind sharp gradients ({{ref:fig:pulses}}). In realistic Navier–Stokes simulations at high Reynolds number, keeping numerical diffusivity D_num = ½ U h (1 − C) safely smaller than physical kinematic viscosity ν = μ/ρ demands cell Reynolds numbers U h/ν ≲ 1, demonstrating immediately why resolving high-Re turbulent boundary layers requires enormous computational grids.

::: figure pulses
{{svg:ch16.fluids_upwind_pulses}}
Gaussian dye pulse advected 1 m at U = 1 m/s on a 200-cell periodic domain: exact profile (dashed), first-order upwind at C = 0.25, 0.50, and 0.80 (progressively broadened by numerical diffusion D_num = ½ U h (1 − C)), and centred-space RK4 at C = 0.50 (pink, preserving peak amplitude while shedding dispersive trailing ripples).
:::

::: sim
`worlds/book/UPWIND_PULSE.scene` implements upwind advection directly as `dye.t = -flow * dye.x + flow * cell / 2 * dye.x.x` under `integrator forward_euler` (reduced by `tools/book_figures/part2_fluids_runs.py ADVECTION`):

| Courant C | peak after 1 s | std. dev. (run) | exact √(σ₀² + 2 D_num t) |
|---|---|---|---|
| 0.25 | 0.378 | 0.093 543 m | 0.093 541 m |
| 0.50 | 0.447 | 0.079 057 m | 0.079 057 m |
| 0.80 | 0.620 | 0.057 009 m | 0.057 009 m |
| exact | 1.000 | 0.035 355 m | — |
:::

::: sim
At C = 1.05, the frozen-coefficient von Neumann check (A10.38) refuses the build with E801: "{{eval:__import__('book_figures.part2_fluids', fromlist=['runs']).runs()['ADVECTION']['refused']['upwind_C1.05'].split(': ', 1)[1]}}" Likewise `CENTRED_PULSE.scene` is refused under forward Euler at C = 0.5 and C = 0.05, while running stably under RK4 at C = 0.5.
:::

### Curved obstacles, boundary-layer separation, and von Kármán vortex shedding {#sec:karman-vortex}

When a viscous incompressible stream of uniform speed U encounters a curved solid body—a circular cylinder of diameter D or a tilted airfoil of chord c at angle of attack α—the no-slip boundary condition (𝐯 = 0 on the solid surface) generates thin shear layers of concentrated vorticity ω = ∂v/∂x − ∂u/∂y along the upper and lower faces. At low Reynolds number (Re = U L / ν ≲ 40) viscous diffusion holds the wake steady and symmetric behind the body. Above the critical Reynolds number Re_c ≈ 47, the twin standing eddies lose stability through a supercritical Hopf bifurcation: vorticity rolls up and detaches alternately from the top and bottom trailing edges, forming a periodic staggered double row of counter-rotating eddies—a *von Kármán vortex street* (analyzed geometrically by Theodore von Kármán in 1911). Across nearly three decades of Reynolds number (Re ~ 10² to 10⁵), the shedding frequency f obeys the dimensionless Strouhal law

St = f L_⊥ / U ≈ 0.20,  {#eq:strouhal}

where L_⊥ is the cross-stream projected width of the obstacle (L_⊥ = D for a cylinder, or c sin α for a tilted foil). Computing such flows on a Cartesian staggered MAC grid without distorting the mesh uses an *immersed signed-distance boundary*: the obstacle surface is defined implicitly by φ(x, y) = 0 (negative inside solid), velocity faces inside φ ≤ 0 are clamped to zero, and Chorin's discrete pressure projection enforces ∇_h · 𝐯^{n+1} = 0 throughout the fluid exterior.

### Turbulence, the Kolmogorov cascade, and Smagorinsky–Lilly LES {#sec:smagorinsky-les}

As the Reynolds number Re = U L / ν climbs past 10³, smooth vortex streets shatter into three-dimensional unsteady turbulence spanning a vast hierarchy of eddy sizes. In 1941 Andrei Kolmogorov deduced by dimensional scaling that kinetic energy injected at large integral scale L cascades nonlinearly without viscous loss through an *inertial subrange* at constant dissipation rate ε (units m²/s³) down to the tiny Kolmogorov dissipation length η_K = (ν³ / ε)^{1/4} ∼ L Re^{−3/4}, producing the universal energy spectrum

E(k) = C_K ε^{2/3} k^{−5/3}   (L⁻¹ ≪ k ≪ η_K⁻¹).  {#eq:kolmogorov}

Resolving every eddy down to η_K in three dimensions (Direct Numerical Simulation, DNS) demands N ~ (L / η_K)³ ∼ Re^{9/4} grid cells—already exceeding 10¹³ cells for a commercial aircraft wing. *Large-Eddy Simulation (LES)* resolves the large energy-carrying eddies directly on a coarse grid of spacing Δ ≫ η_K by spatially filtering Navier–Stokes, which introduces an unclosed subgrid-scale (SGS) stress tensor τ_{ij}^{SGS} = ū_i ū_j − ⟨u_i u_j⟩_Δ draining energy from resolved modes into unresolved scales. In 1963 Joseph Smagorinsky—extended by Douglas Lilly (1967)—closed τ_{ij}^{SGS} via an eddy-viscosity model governed by the local resolved strain-rate tensor S_{ij} = ½ (∂ū_i/∂x_j + ∂ū_j/∂x_i) and its magnitude |S| = √(2 S_{ij} S_{ij}):

τ_{ij}^{SGS} − ⅓ δ_{ij} τ_{kk}^{SGS} = −2 ν_t S_{ij},   ν_eff = ν + ν_t = ν + (C_s Δ)² |S|,  {#eq:smagorinsky}

where the dimensionless Smagorinsky constant sits near C_s ≈ 0.16–0.18 for homogeneous isotropic turbulence. Notice how cleanly {{num:eq:smagorinsky}} respects physics: in smooth laminar flow or as the grid is refined (Δ → 0), ν_t = (C_s Δ)² |S| vanishes quadratically and exact Navier–Stokes returns; in high-Re shear layers where gradients steepen at the grid cutoff k_Δ = π / Δ, ν_t rises locally just enough to dissipate the energy flux ε arriving down the k^{−5/3} cascade without triggering numerical checkerboard blow-up ({{ref:fig:smagorinsky-les}}).

::: figure smagorinsky-les
{{svg:ch16.smagorinsky_les_cascade}}
Kolmogorov k^{−5/3} inertial energy cascade (dashed) comparing fully resolved DNS dissipation at the molecular Kolmogorov wavenumber k_η against Smagorinsky–Lilly LES effective viscosity ν_eff = ν + (C_s Δ)² |S| truncating the cascade cleanly at the grid filter scale k_Δ = π / Δ.
:::

::: sim
Curved signed-distance obstacles (`NacaAirfoilSDF`, `CircleSDF`, `STLMeshSDF` in `simulation/solvers/geometry.py`) and optional Smagorinsky–Lilly LES subgrid eddy viscosity couple directly to the 2D MAC Navier–Stokes projection solver (`simulation/solvers/fluid_projection.py`). `worlds/flagships/KARMAN_AIRFOIL_VORTEX_STREET.scene` evolves a 128 × 128 channel flow past a NACA 0016 airfoil tilted at 14° (Re ≈ 373), tracking total kinetic energy, enstrophy ½ ∫ ω² dA, and discrete divergence ‖∇_h · 𝐯‖_∞, alongside the lid-driven benchmark `worlds/flagships/NAVIER_STOKES_VORTEX_CAVITY.scene`.
:::

Fluids close Part II's extension of Newton's equation across point masses, rigid solids, contacts, and continuous streams. Notice the accumulating friction in the method itself: every new constraint—hinged rods, sliding contacts, incompressible walls—demands its own clutter of reaction forces and boundary bookkeeping before motion can even be written down. Part III steps back to ask whether mechanics hides a single scalar principle that drops constraint forces automatically and turns every conservation law into a symmetry.

## Problems

::: problem jet-reach derivation
(★) From a tank filled to height H on a flat floor, show that a horizontal Torricelli jet from depth h strikes the floor at range R(h) = 2 √(h(H − h)), maximized at h = H/2, with symmetric holes at h and H − h giving equal range.
::: shows
Exit speed √(2 g h) times fall time √(2(H − h)/g) equals 2 √(h(H − h)), symmetric under h ↔ H − h and maximized at h = H/2.
:::

::: problem drain-time computational
(★) Compute the emptying time {{num:eq:drain}} for the 0.30 m tank (h₀ = 0.50 m) draining through Newton's 5/8-inch orifice, first ignoring contraction and then including Newton's vena contracta area factor 0.7056.
::: shows
Uncontracted: r = 2.800 × 10⁻³, T = 114.0 s; contracted: r = 1.976 × 10⁻³, T = 161.6 s.
:::

::: problem venturi derivation
(★★) Water flows steadily through a horizontal Venturi tube tapering smoothly from 40 mm to 20 mm diameter. Piezometers at the wide and narrow throats differ in height by Δh = 0.10 m. Determine the upstream velocity v₁ and volumetric discharge Q_V.
::: shows
Continuity gives v₂ = 4 v₁; Bernoulli gives g Δh = ½(16 − 1) v₁² ⇒ v₁ = √(2 × 9.81 × 0.10/15) = 0.362 m/s and Q_V = π(0.020)²(0.362) = 4.55 × 10⁻⁴ m³/s.
:::

::: problem kelvin-baroclinic derivation
(★★) Extend the proof of Kelvin's circulation theorem to a compressible inviscid fluid whose pressure is *not* purely a function of density (for instance, an atmosphere heated non-uniformly so that surfaces of constant p and constant ρ intersect). Show that the rate of circulation generation around a material loop C(t) is given by Bjerknes's baroclinic theorem: dΓ/dt = −∮_{C(t)} (1/ρ) dp = ∬_{S(t)} (∇ρ × ∇p)/ρ² · d𝐒. Explain how this term drives coastal sea breezes.
::: shows
Substituting D𝐯/Dt = −(1/ρ)∇p + 𝐠 into dΓ/dt and applying Stokes's theorem gives −∬ ∇ × (ρ⁻¹ ∇p) · d𝐒 = ∬ (∇ρ × ∇p)/ρ² · d𝐒. Along a warmed coastline, horizontal density gradients across nearly horizontal isobars produce ∇ρ × ∇p ≠ 0, spinning up sea-breeze circulation from rest.
:::

::: problem stokes-sphere estimate
(★★) A glass microsphere (radius a = 50 μm, density ρ_s = 2500 kg/m³) settles through water at 20 °C (ρ = 1000 kg/m³, μ = 1.0 mPa s). Compute its Stokes terminal speed balancing buoyancy against 6π μ a U, and check the resulting Reynolds number Re = 2 a ρ U/μ.
::: shows
U = 2 a² (ρ_s − ρ) g/(9 μ) = 8.18 mm/s, giving Re = 0.82—borderline for creeping Stokes flow (Oseen inertial corrections enter at O(Re) ~ 10%).
:::

::: problem poiseuille-dissipation derivation
(★★) For steady Hagen–Poiseuille pipe flow u(r) = (Δp/(4 μ L))(R² − r²), compute the local rate-of-strain tensor 𝐃, integrate the total viscous dissipation rate Φ = 2 μ ∫_V |𝐃|² dV over a pipe segment of length L, and verify that it equals the exact mechanical pumping power Q_V Δp identically!
::: shows
The sole non-zero components are D_{rz} = D_{zr} = ½ du/dr = −Δp r/(4 μ L), so 2 μ |𝐃|² = μ (du/dr)² = (Δp)² r²/(4 μ L²). Integrating over 2π r dr L from 0 to R gives Φ = 2π L (Δp)²/(4 μ L²) · (R⁴/4) = π R⁴ (Δp)²/(8 μ L) = Q_V Δp.
:::

::: problem upwind-variance derivation
(★★★) Prove directly from equation {{num:eq:upwind}} on a periodic lattice that Σ f_j is conserved, the discrete centroid shifts by exactly C cells per step, and the discrete variance increases by exactly C(1 − C) cells² per step. Explain why this reproduces the modified-equation diffusion width D_num = ½ U h (1 − C) *exactly* to all orders in h even though the scheme has higher-order dispersive truncation terms.
::: shows
Writing f^{n+1} = f^n * p_B as discrete convolution with the two-point Bernoulli kernel p_B(0) = 1 − C, p_B(1) = C, cumulants add identically under convolution: the zeroth cumulant (mass) is invariant, the first cumulant (mean) advances by C, and the second cumulant (variance) advances by C(1 − C). Higher-order spatial derivatives in the modified equation alter only the third and higher cumulants (skewness and kurtosis), leaving the second moment exact!
:::

::: problem taylor-green-decay derivation
(★★) Consider the two-dimensional incompressible Taylor–Green vortex on a periodic square [0, 2π/k]²: u(x, y, t) = −U cos(k x) sin(k y) F(t), v(x, y, t) = +U sin(k x) cos(k y) F(t), with F(0) = 1. Verify ∇ · 𝐯 = 0 identically, compute the convective term (𝐯 · ∇) 𝐯 and the corresponding pressure field p(x, y, t) = −¼ ρ U² (cos(2 k x) + cos(2 k y)) F(t)² that balances it, and prove from the Navier–Stokes equation that F(t) = exp(−2 ν k² t) while total kinetic energy decays as E(t) = E(0) exp(−4 ν k² t).
::: shows
Direct differentiation gives ∂u/∂x + ∂v/∂y = 0 and u ∂u/∂x + v ∂u/∂y = −½ k U² sin(2 k x) F² = −(1/ρ) ∂p/∂x (and symmetrically for y), so convection and pressure cancel identically. What remains is ∂_t 𝐯 = ν ∇²𝐯 = −2 ν k² 𝐯, giving F(t) = exp(−2 ν k² t) and E(t) ∝ F(t)² = exp(−4 ν k² t).
:::

::: problem smagorinsky-cutoff estimate
(★★) In isotropic three-dimensional turbulence with Kolmogorov spectrum {{num:eq:kolmogorov}} (C_K ≈ 1.5), show by integrating S_rms² = 2 ∫_0^{k_c} k² E(k) dk up to the grid cutoff wavenumber k_c = π / Δ that the resolved mean-square strain rate scales as S_rms² = (3/2) C_K ε^{2/3} (π / Δ)^{4/3}. Equating the Smagorinsky subgrid dissipation ε = (C_s Δ)² S_rms³ to the cascade flux ε, derive Lilly's theoretical value C_s = (1 / π) (2 / (3 C_K))^{3/4} ≈ 0.17.
::: shows
Integrating 2 C_K ε^{2/3} ∫_0^{k_c} k^{1/3} dk gives (3/2) C_K ε^{2/3} (π / Δ)^{4/3}. Taking the 3/2 power yields S_rms³ = ((3/2) C_K)^{3/2} ε (π / Δ)². Substituting into ε = (C_s Δ)² S_rms³ cancels ε and Δ², leaving (C_s π)² ((3/2) C_K)^{3/2} = 1, hence C_s = (1 / π) (2 / (3 C_K))^{3/4} = 0.173.
:::

## Notes and references

- Evangelista Torricelli, *Opera geometrica* (1644), *De motu gravium*, Book II [@torricelli1644opera]; Isaac Newton, *Principia*, Book II, Prop. 36 [@newton1729].
- Blaise Pascal, *Traités de l'équilibre des liqueurs* (1663) [@pascal1663traitez]; Daniel Bernoulli, *Hydrodynamica* (1738), Section XII [@bernoulli1738hydrodynamica].
- Leonhard Euler, "Principes généraux du mouvement des fluides" (1757) [@euler1757principes; @frisch2008euler]; V. I. Arnold, *Sur la géométrie différentielle des groupes de Lie de dimension infinie et ses applications à l'hydrodynamique des fluides parfaits*, *Ann. Inst. Fourier* 16 (1966).
- Jean le Rond d'Alembert, *Essai* (1752) [@alembert1752essai] and *Opuscules mathématiques* (1768) [@alembert1768opuscules], reviewed by Grimberg, Pauls, and Frisch [@grimberg2008genesis].
- C.-L. Navier (1827) [@navier1827memoire], G. G. Stokes (1845, 1851) [@stokes1845theories; @stokes1851effect], G. Hagen (1839) [@hagen1839bewegung], J. L. M. Poiseuille (1846) [@poiseuille1846recherches; @sutera1993history], and O. Reynolds (1883) [@reynolds1883experimental].
- R. Courant, K. Friedrichs, and H. Lewy, "Über die partiellen Differenzengleichungen der mathematischen Physik," *Math. Ann.* 100 (1928) [@courant1928partiellen].
