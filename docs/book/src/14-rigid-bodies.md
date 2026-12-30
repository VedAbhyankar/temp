# Rigid bodies

Set a symmetrical top spinning rapidly on its peg with its symmetry axis tilted 30° from the vertical. Its centre of mass sits off to one side of the pivot, so gravity exerts a persistent overturning torque; released without spin, the top drops to the horizontal in roughly an eighth of a second. With rapid spin, it refuses to fall. Instead its axis sweeps steadily around the vertical while nodding rapidly between 30° and 32.86° in a tight sequence of cusps ({{ref:fig:top-path}}). Given a matched initial horizontal velocity, the nodding disappears altogether and the axis traces a smooth cone at constant inclination.

::: figure top-path
{{svg:ch14.rigid_top_path}}
A symmetric top composed of three 0.03 kg masses on a ring of radius 0.03 m situated 0.04 m up the symmetry axis from the pivot, spinning at ω₃ = 150 rad/s from an initial lean of θ₀ = 30°. Left: inclination θ versus azimuth φ for release from rest (blue, nutating between 30° and 32.86° along cusps) and for matched steady precession φ̇ = 3.03 rad/s (pink). Right: inclination θ(t) over time, oscillating with Lagrange's exact nutation period T_nod = 0.1035 s between the dashed turning angles.
:::

Newton's and Euler's laws of {{ref:ch:12}} govern individual point particles, whereas a solid top consists of millions of particles locked at fixed mutual distances by unknown internal forces. To understand why a spinning top defies gravity, why a tennis racket flipped about its intermediate axis tumbles end over end, and why the Moon keeps one hemisphere locked toward the Earth, we must lift mechanics from Euclidean space ℝ³ onto the curved three-dimensional configuration manifold of rotations—the Lie group SO(3).

## The rotation group, angular velocity, and the inertia tensor {#sec:principal-axes}

A {{define:rigid body}} is a system of particles whose pairwise Euclidean distances |𝐫_i(t) − 𝐫_j(t)| remain invariant for all time. When one point O of the body is held fixed at the origin (or when motion is referred to the centre of mass), every configuration of the body is uniquely specified by an orientation-preserving isometry R(t) mapping a reference basis fixed in the body to an inertial spatial basis (𝐢, 𝐣, 𝐤):

𝐫_i(t) = R(t) 𝐗_i,

where 𝐗_i ∈ ℝ³ is the constant body coordinate of particle i. Preservation of inner products (R 𝐚 · R 𝐛 = 𝐚 · 𝐛) and right-handedness require

Rᵀ R = 1,   det R = +1.

The set of all such 3 × 3 real matrices forms a compact, connected, three-dimensional Lie group—the *special orthogonal group* SO(3). Its columns 𝐞₁(t), 𝐞₂(t), 𝐞₃(t) are the spatial images of the body's orthonormal axes.

### The Lie algebra 𝔰𝔬(3) and instantaneous angular velocity

Differentiating R(t)ᵀ R(t) = 1 along a smooth motion R(t) ∈ SO(3) gives

(dRᵀ/dt) R + Rᵀ (dR/dt) = 0.

Equivalently, multiplying on the left by R and on the right by Rᵀ shows that both the right-invariant matrix S = (dR/dt) Rᵀ and the left-invariant matrix S_body = Rᵀ (dR/dt) are skew-symmetric: Sᵀ = −S and S_bodyᵀ = −S_body. The space of real 3 × 3 skew-symmetric matrices is the tangent space to SO(3) at the identity—its Lie algebra 𝔰𝔬(3).

Every matrix S ∈ 𝔰𝔬(3) depends on three numbers and acts on vectors as a cross product:

S = [0, −ω_z, ω_y; ω_z, 0, −ω_x; −ω_y, ω_x, 0],   S 𝐚 = 𝛚 × 𝐚,  {#eq:skew}

where 𝛚 = (ω_x, ω_y, ω_z) ∈ ℝ³ is the spatial *angular velocity*{{index:angular velocity}} vector and the *cross product*{{index:cross product}} of two vectors in an oriented orthonormal basis is

𝐚 × 𝐛 = (a_y b_z − a_z b_y, a_z b_x − a_x b_z, a_x b_y − a_y b_x).  {#eq:cross}

The cross product is bilinear, antisymmetric, satisfies the triple-product identity 𝐚 × (𝐛 × 𝐜) = 𝐛 (𝐚·𝐜) − 𝐜 (𝐚·𝐛), and obeys the Jacobi identity 𝐚 × (𝐛 × 𝐜) + 𝐛 × (𝐜 × 𝐚) + 𝐜 × (𝐚 × 𝐛) = 0. Under the "hat" map 𝛚 ↦ S = 𝛚̂ defined by equation {{num:eq:skew}}, matrix commutation reproduces the vector cross product identically:

[𝐚̂, 𝐛̂] = 𝐚̂ 𝐛̂ − 𝐛̂ 𝐚̂ = (𝐚 × 𝐛)̂,

establishing a Lie-algebra isomorphism (ℝ³, ×) ≅ (𝔰𝔬(3), [·, ·]).

Substituting dR/dt = S R into 𝐯_i = d𝐫_i/dt = (dR/dt) 𝐗_i = S R 𝐗_i = S 𝐫_i proves Euler's kinematic velocity theorem at every instant:

𝐯 = 𝛚 × 𝐫.  {#eq:omega-cross-r}

Every rigid motion about a fixed point is instantaneously a pure rotation about the axis 𝛚 at angular speed |𝛚|. Moreover, each body-fixed axis 𝐞_k = R 𝐞_k(0) evolves according to d𝐞_k/dt = 𝛚 × 𝐞_k. Writing the body angular velocity 𝛀 as the vector corresponding to S_body = Rᵀ (dR/dt) = Rᵀ S R shows that spatial and body angular velocities are related by the adjoint action of R:

𝛚 = R 𝛀,

so the components (Ω₁, Ω₂, Ω₃) of 𝛀 are simply the components (ω₁, ω₂, ω₃) of 𝛚 resolved along the instantaneous body axes 𝐞₁, 𝐞₂, 𝐞₃.

### Angular momentum, torque, and the inertia tensor

For a system of particles with masses m_i, positions 𝐫_i, velocities 𝐯_i, and external forces 𝐅_i about a fixed origin O (or about the centre of mass of a free system), define the {{define:angular momentum}} and total external {{define:torque}} by

𝐋 = Σ m_i 𝐫_i × 𝐯_i,  {#eq:angular-momentum}

𝛕 = Σ 𝐫_i × 𝐅_i.  {#eq:torque}

Whenever internal interaction forces 𝐟_{ij} obey the strong form of Newton's third law—equal, opposite, and directed along the separation vector 𝐫_i − 𝐫_j—all internal torques cancel pairwise, giving Euler's rotational law of motion:

d𝐋/dt = 𝛕.  {#eq:torque-law}

::: proof Cancellation of internal torques
1. Differentiate equation {{num:eq:angular-momentum}}: d𝐋/dt = Σ m_i (𝐯_i × 𝐯_i + 𝐫_i × d𝐯_i/dt) = Σ 𝐫_i × (𝐅_i + Σ_j 𝐟_{ij}), since 𝐯_i × 𝐯_i = 0.
2. Pairing (i, j) with (j, i) using 𝐟_{ji} = −𝐟_{ij} yields Σ_{i<j} (𝐫_i − 𝐫_j) × 𝐟_{ij}.
3. Because 𝐟_{ij} is collinear with 𝐫_i − 𝐫_j, every term vanishes identically, leaving d𝐋/dt = Σ 𝐫_i × 𝐅_i = 𝛕.
:::

Substituting the rigid velocity field {{num:eq:omega-cross-r}} into equation {{num:eq:angular-momentum}} and applying the triple-product identity produces a linear map from angular velocity to angular momentum:

𝐋 = Σ m_i 𝐫_i × (𝛚 × 𝐫_i) = Σ m_i (|𝐫_i|² 𝛚 − (𝐫_i · 𝛚) 𝐫_i) = 𝐈 𝛚.  {#eq:L-of-omega}

In any orthonormal basis (x, y, z) through O, the operator 𝐈 is represented by the symmetric 3 × 3 *matrix*{{index:matrix}}—the {{define:inertia tensor}} about O:

𝐈 = [Σ m (y² + z²), −Σ m x y, −Σ m x z; −Σ m x y, Σ m (z² + x²), −Σ m y z; −Σ m x z, −Σ m y z, Σ m (x² + y²)].  {#eq:inertia-matrix}

The diagonal entries are moments of inertia about the coordinate axes and the off-diagonal entries are products of inertia. For any unit axis 𝐧, the squared perpendicular distance of particle i from the line along 𝐧 is |𝐫_i|² − (𝐫_i · 𝐧)², so the scalar moment of inertia about 𝐧 is the {{define:quadratic form}}

I(𝐧) = Σ m_i (|𝐫_i|² − (𝐫_i · 𝐧)²) = 𝐧 · 𝐈 𝐧.  {#eq:moment-quadratic}

Likewise, the rotational kinetic energy is half the same quadratic form evaluated on 𝛚:

K = ½ Σ m_i |𝛚 × 𝐫_i|² = ½ 𝛚 · 𝐈 𝛚 = ½ 𝛚 · 𝐋.  {#eq:rotational-energy}

Geometrically, 𝐈_body (the constant inertia matrix in body coordinates) defines a left-invariant Riemannian metric on SO(3), and free rigid-body motion is geodesic flow on SO(3) with respect to this metric.

::: forms Theoria motus corporum solidorum seu rigidorum (1765), chapter 5, §§422, 446–447 (Bruce's translation)
Euler defined the moment of inertia as "the sum of all the products which arise, if the individual elements of the body are multiplied by the square of their distances from the axis," writing it as M k² (defining the radius of gyration k). Following Johann Andreas Segner's *Specimen theoriae turbinum* (1755),{{chronology:segner1755}} Euler proved that every solid possesses three mutually perpendicular *principal axes* through its centre of inertia about which the moment attains stationary values.[@euler1765theoria, §§422, 446–447, trans. Bruce; @segner1755specimen]{{chronology:euler1765}}
::: modern
In general 𝐋 = 𝐈 𝛚 is not parallel to 𝛚, so rotating a rigid body about a generic fixed axis requires dynamic bearing torques to sweep 𝐋 around. Along a free (principal) axis, 𝐈 𝐧 = λ 𝐧, so 𝐋 ∥ 𝛚 and rotation persists without external torque. Euler's variational extremum condition (Problem 27, §438) produces the characteristic cubic det(𝐈 − λ 1) = 0 for the eigenvalues of the symmetric operator 𝐈.
:::

### The spectral theorem and the triangle inequalities

Because 𝐈 is real and symmetric (𝐈ᵀ = 𝐈), every rigid body possesses an orthonormal eigenbasis of {{define:principal axis|principal axes}} 𝐞₁, 𝐞₂, 𝐞₃ where 𝐈 𝐞_k = I_k 𝐞_k. A non-zero vector satisfying 𝐈 𝐞 = λ 𝐞 is an {{define:eigenvector}} with eigenvalue λ.

::: proof Spectral theorem for real symmetric 3 × 3 operators
Let 𝐀 be real symmetric on ℝ³ and define the continuous quadratic form q(𝐧) = 𝐧 · 𝐀 𝐧 on the compact unit sphere S² = {𝐧 ∈ ℝ³ : |𝐧| = 1}.

1. By the extreme value theorem, q attains its global maximum on S² at some unit vector 𝐞₁.
2. For any unit vector 𝐮 ⊥ 𝐞₁, the great-circle curve 𝐧(s) = cos s 𝐞₁ + sin s 𝐮 lies on S² with 𝐧(0) = 𝐞₁. Using symmetry 𝐮 · 𝐀 𝐞₁ = 𝐞₁ · 𝐀 𝐮,
   q(𝐧(s)) = cos² s q(𝐞₁) + 2 sin s cos s (𝐮 · 𝐀 𝐞₁) + sin² s q(𝐮).
3. Stationarity at s = 0 requires q′(0) = 2 (𝐮 · 𝐀 𝐞₁) = 0 for all 𝐮 ⊥ 𝐞₁. Hence 𝐀 𝐞₁ has zero component orthogonal to 𝐞₁, forcing 𝐀 𝐞₁ = λ₁ 𝐞₁ with λ₁ = q(𝐞₁).
4. Symmetry implies the orthogonal plane P = 𝐞₁^⊥ is 𝐀-invariant: for 𝐮 ∈ P, 𝐞₁ · 𝐀 𝐮 = 𝐮 · 𝐀 𝐞₁ = λ₁ (𝐮 · 𝐞₁) = 0.
5. Repeating steps 1–3 on the compact unit circle S¹ = P ∩ S² yields a unit eigenvector 𝐞₂ ∈ P with 𝐀 𝐞₂ = λ₂ 𝐞₂.
6. The remaining unit vector 𝐞₃ = 𝐞₁ × 𝐞₂ ∈ P is orthogonal to both 𝐞₁ and 𝐞₂; invariance of P and symmetry give 𝐞₁ · 𝐀 𝐞₃ = 𝐞₂ · 𝐀 𝐞₃ = 0, so 𝐀 𝐞₃ = λ₃ 𝐞₃.
:::

In the principal basis, 𝐈 = diag(I₁, I₂, I₃) and the surface 𝐱 · 𝐈 𝐱 = 1 is Poinsot's inertia ellipsoid with semi-axes 1/√I_k. Not every positive triple (I₁, I₂, I₃) can belong to a physical mass distribution with m_i ≥ 0. Writing S_x = Σ m_i x_i² ≥ 0, S_y = Σ m_i y_i² ≥ 0, and S_z = Σ m_i z_i² ≥ 0 in principal coordinates gives I₁ = S_y + S_z, I₂ = S_z + S_x, and I₃ = S_x + S_y, whence the principal moments satisfy the *rigid-body triangle inequalities*:

I₁ + I₂ − I₃ = 2 S_z ≥ 0,   I₂ + I₃ − I₁ = 2 S_x ≥ 0,   I₃ + I₁ − I₂ = 2 S_y ≥ 0.

Equality I₁ + I₂ = I₃ holds if and only if S_z = 0, i.e., every mass lies in the plane z = 0 (the perpendicular-axis theorem for planar laminae).

::: example tilted-body Diagonalizing the inertia tensor of a planar four-mass rotor
Four point masses of 0.5 kg lie in the plane z = 0: two at distance 0.10 m along an axis at 30° from x, and two at distance √0.02 = 0.141 421 m along the perpendicular axis at 120°. Recover the principal axes and moments from the matrix in the unaligned (x, y) frame.

Evaluating the sums of equation {{num:eq:inertia-matrix}} in the z = 0 plane gives

I_xx = Σ m y² = 0.0175 kg m²,   I_yy = Σ m x² = 0.0125 kg m²,   I_xy = −Σ m x y = 0.004 330 kg m².

Setting det(𝐈_{2×2} − λ 1) = 0 produces the characteristic quadratic

λ² − 0.0300 λ + 0.000 200 = 0   ⇒   λ = 0.015 ± 0.005 kg m²,

yielding I₁ = 0.01 kg m², I₂ = 0.02 kg m², and by the perpendicular-axis identity I₃ = I₁ + I₂ = 0.03 kg m². For λ = 0.02 kg m², (I_xx − λ) n_x + I_xy n_y = 0 gives n_y/n_x = 0.0025/0.004 330 = tan 30°, recovering the exact orientation of the symmetry axes ({{ref:fig:ellipse}}).
:::

::: figure ellipse
{{svg:ch14.rigid_inertia_ellipse}}
Cross-section 𝐱 · 𝐈 𝐱 = 1 of the inertia ellipsoid for the four-mass rotor in axes rotated 30° from its principal lines. The radial distance along direction 𝐧 is 1/√I(𝐧); the principal axes (dashed) at 30° and 120° correspond to moments 0.02 and 0.01 kg m².
:::

## Euler's equations and attitude coordinates {#sec:euler-equations}

### Euler angles, topological obstruction, and the double cover SU(2) → SO(3)

Parametrizing R ∈ SO(3) requires three local coordinates. Writing elementary rotations about the spatial z and x axes as

R_z(α) = [cos α, −sin α, 0; sin α, cos α, 0; 0, 0, 1],   R_x(α) = [1, 0, 0; 0, cos α, −sin α; 0, sin α, cos α],

any attitude can be factored into *Euler's angles*{{index:Euler's angles}} (φ, θ, ψ) via the ZXZ decomposition

R = R_z(φ) R_x(θ) R_z(ψ).  {#eq:euler-angles}

Here θ ∈ [0, π] is the inclination of the body axis 𝐞₃ from spatial 𝐤, φ is the azimuth of the line of nodes 𝐧_{node} = R_z(φ) 𝐢 = (cos φ, sin φ, 0), and ψ is the intrinsic spin angle around 𝐞₃. Because angular velocities combine additively as vectors in 𝔰𝔬(3),

𝛚 = φ̇ 𝐤 + θ̇ (cos φ 𝐢 + sin φ 𝐣) + ψ̇ 𝐞₃.  {#eq:omega-angles}

Projecting equation {{num:eq:omega-angles}} onto the body basis (𝐞₁, 𝐞₂, 𝐞₃) using Rᵀ yields Euler's kinematic equations:

ω₁ = φ̇ sin θ sin ψ + θ̇ cos ψ,   ω₂ = φ̇ sin θ cos ψ − θ̇ sin ψ,   ω₃ = φ̇ cos θ + ψ̇.  {#eq:omega-body}

At θ = 0 or θ = π, the axes 𝐤 and 𝐞₃ coincide and equations {{num:eq:omega-body}} lose rank: only φ̇ ± ψ̇ is determined, creating the coordinate singularity known as gimbal lock. No choice of three global coordinates on SO(3) can avoid singularities, because SO(3) is topologically homeomorphic to real projective space ℝP³—the solid 3-ball of radius π with antipodal boundary points identified (rotation by π about 𝐧 equals rotation by π about −𝐧). Since SO(3) is compact and not contractible (π₁(SO(3)) ≅ ℤ/2ℤ), no single smooth bijection maps an open subset of ℝ³ onto all of SO(3).

To parametrize rotations globally without singularities, one lifts SO(3) to its simply connected universal double cover, the unit 3-sphere S³ ⊂ ℝ⁴ ≅ ℍ of unit quaternions q = (q₀, 𝐪) with q₀² + |𝐪|² = 1 (equivalently SU(2)). Writing a rotation by angle α around unit axis 𝐧 as q = (cos(α/2), sin(α/2) 𝐧) yields the *Euler–Rodrigues formula*

R(𝐧, α) = exp(α 𝐧̂) = 1 + sin α 𝐧̂ + (1 − cos α) 𝐧̂²,

with q and −q projecting to the identical matrix R ∈ SO(3). Every smooth motion R(t) lifts uniquely to a smooth curve q(t) ∈ S³ satisfying 2 q̇ = q ⊗ (0, 𝛀), completely free of gimbal singularities.

### Euler's dynamical equations on 𝔰𝔬(3)*

To express d𝐋/dt = 𝛕 in the principal body frame—where 𝐈 is constant and diagonal—we relate spatial and body time derivatives of any vector 𝐀 = Σ A_k 𝐞_k via d𝐞_k/dt = 𝛚 × 𝐞_k:

d𝐀/dt = (dA₁/dt 𝐞₁ + dA₂/dt 𝐞₂ + dA₃/dt 𝐞₃) + 𝛚 × 𝐀.  {#eq:turning-axes}

::: proof Transport theorem in a rotating orthonormal basis
Expanding 𝐀(t) = Σ_{k=1}^3 A_k(t) 𝐞_k(t) and applying the Leibniz rule gives d𝐀/dt = Σ (dA_k/dt) 𝐞_k + Σ A_k (d𝐞_k/dt). Substituting d𝐞_k/dt = 𝛚 × 𝐞_k and factoring 𝛚 × outside the sum produces equation {{num:eq:turning-axes}}.
:::

Applying equation {{num:eq:turning-axes}} to 𝐋 = I₁ ω₁ 𝐞₁ + I₂ ω₂ 𝐞₂ + I₃ ω₃ 𝐞₃ in the principal basis yields *Euler's equations*{{index:Euler's equations (rigid body)}}:

I₁ dω₁/dt = (I₂ − I₃) ω₂ ω₃ + τ₁,   I₂ dω₂/dt = (I₃ − I₁) ω₃ ω₁ + τ₂,   I₃ dω₃/dt = (I₁ − I₂) ω₁ ω₂ + τ₃.  {#eq:euler-equations}

Equivalently, in angular momentum components (L₁, L₂, L₃) on the dual Lie algebra 𝔰𝔬(3)*,

d𝐋_{body}/dt = 𝐋_{body} × (𝐈⁻¹ 𝐋_{body}) + 𝛕_{body}.

Euler published this closed first-order system in 1765 both in his Berlin memoir *Du mouvement de rotation des corps solides autour d'un axe variable* (presented 1758) and in Chapter 13 of the *Theoria motus*.[@euler1765mouvement; @euler1765theoria, chap. 13; @cayley1868reproduction]

::: forms Theoria motus (1765), chapter 13, §§737, 761 (Bruce's translation); Cayley (1868)
Writing the principal moments as M a², M b², M c² and the body angular velocity components as x, y, z, Euler obtains the torque-free differential system dx = ((b² − c²)/a²) y z dt, dy = ((c² − a²)/b²) z x dt, dz = ((a² − b²)/c²) x y dt.[@euler1765theoria, §§737, 761, trans. Bruce] Arthur Cayley's 1868 exposition introduced the nineteenth-century notation (p, q, r) for (ω₁, ω₂, ω₃) and (A, B, C) for (I₁, I₂, I₃).[@cayley1868reproduction]
::: modern
Dividing the k-th equation of {{num:eq:euler-equations}} (with 𝛕 = 0) by I_k = M r_k² reproduces Euler's differential ratios term for term.
:::

### Torque-free motion: nonlinear Arnold stability and the intermediate-axis flip

With 𝛕 = 0, Euler's equations preserve two independent quadratic invariants: twice the rotational kinetic energy 2K = L₁²/I₁ + L₂²/I₂ + L₃²/I₃ and the Casimir invariant (squared angular momentum magnitude) L² = |𝐋|² = L₁² + L₂² + L₃².

::: proof Conservation of energy and Casimir invariant
1. Contract equations {{num:eq:euler-equations}} with 𝛚: Σ I_k ω_k dω_k/dt = ω₁ ω₂ ω₃ ((I₂ − I₃) + (I₃ − I₁) + (I₁ − I₂)) = 0, so dK/dt = 0.
2. Contract with 𝐋 = (I₁ ω₁, I₂ ω₂, I₃ ω₃): Σ I_k² ω_k dω_k/dt = ω₁ ω₂ ω₃ (I₁(I₂ − I₃) + I₂(I₃ − I₁) + I₃(I₁ − I₂)) = 0, so d|𝐋|²/dt = 0.
:::

Order the three distinct principal moments strictly as I₁ < I₂ < I₃. Steady rotation about any principal axis is an equilibrium of the torque-free flow on 𝔰𝔬(3)*.

::: proof Linear stability of the three principal axes and the Dzhanibekov growth rate
Perturb steady rotation about the k-th principal axis by setting ω_k(t) = Ω + δ_k(t) and letting the two transverse components be small of order ε ≪ Ω.
1. *Minor axis (I₁):* Write ω₁ = Ω + δ₁ and ω₂, ω₃ = O(ε). The first Euler equation gives I₁ δ̇₁ = (I₂ − I₃) ω₂ ω₃ = O(ε²), so ω₁ = Ω stays constant to first order. Substituting ω₁ = Ω into the remaining two equations gives the coupled linear system

   I₂ ω̇₂ = (I₃ − I₁) Ω ω₃,   I₃ ω̇₃ = (I₁ − I₂) Ω ω₂.

   Differentiate the first equation in time and substitute ω̇₃ from the second:

   d²ω₂/dt² = [(I₃ − I₁)(I₁ − I₂) / (I₂ I₃)] Ω² ω₂ = −Ω² [(I₂ − I₁)(I₃ − I₁) / (I₂ I₃)] ω₂.  {#eq:linear-stability}

   Because I₁ < I₂ < I₃, both factors (I₂ − I₁) > 0 and (I₃ − I₁) > 0 are positive, making the right-hand side strictly restoring and producing harmonic wobble at angular frequency

   ω_wobble = Ω √((I₂ − I₁)(I₃ − I₁) / (I₂ I₃)).  {#eq:wobble}

   An identical calculation around the major axis I₃ yields two negative factors (I₃ − I₁) > 0 and (I₃ − I₂) > 0 with a leading minus sign, again giving bounded harmonic wobble.
2. *Intermediate axis (I₂):* Now set ω₂ = Ω + δ₂ with ω₁, ω₃ = O(ε). Keeping first-order terms in {{num:eq:euler-equations}} gives

   I₁ ω̇₁ = (I₂ − I₃) Ω ω₃,   I₃ ω̇₃ = (I₁ − I₂) Ω ω₁.

   Eliminating ω₃ produces

   d²ω₁/dt² = [(I₂ − I₃)(I₁ − I₂) / (I₁ I₃)] Ω² ω₁ = +Ω² [(I₂ − I₁)(I₃ − I₂) / (I₁ I₃)] ω₁.

   Because both (I₂ − I₁) > 0 and (I₃ − I₂) > 0 are positive, the sign flips to *plus*: the eigenvalues are real and opposite, ±λ, driving exponential departure e^{+λ t} at the exact Dzhanibekov growth rate

   λ = Ω √((I₂ − I₁)(I₃ − I₂) / (I₁ I₃)) > 0.  {#eq:growth}
:::

::: figure dzhanibekov-flip
{{svg:ch14.dzhanibekov_flip}}
Direct RK4 integration of Euler's torque-free equations {{num:eq:euler-equations}} for I₁ = 1, I₂ = 2, I₃ = 3 launched near the intermediate axis at (ω₁, ω₂, ω₃) = (0.02, 1.0, 0.0). After lingering near +𝐞₂ while the perturbation grows exponentially at λ = 1/√3 = 0.577, the intermediate spin ω₂(t) (blue) reverses cleanly to −1 along the exact heteroclinic separatrix −tanh(λ(t − t*)) (grey dashed) before flipping back periodically.
:::

Linearization alone never proves nonlinear stability of a Hamiltonian equilibrium (higher-order resonances can destroy neutrally stable linear centres). Here, however, the *Arnold energy–Casimir method* establishes strict nonlinear Lyapunov stability of the minor and major axes in three lines.

::: proof Nonlinear Lyapunov stability of the least and greatest principal axes
On the sphere |𝐋| = L₀, define the conserved energy–Casimir functional

V₁(𝐋) = 2K − L²/I₁ = L₂² (1/I₂ − 1/I₁) + L₃² (1/I₃ − 1/I₁),

and similarly V₃(𝐋) = 2K − L²/I₃ = L₁² (1/I₁ − 1/I₃) + L₂² (1/I₂ − 1/I₃).

1. Because I₁ < I₂ < I₃, both coefficients in −V₁(𝐋) = L₂² (1/I₁ − 1/I₂) + L₃² (1/I₁ − 1/I₃) are strictly positive, making −V₁ a positive-definite quadratic form in (L₂, L₃) that vanishes only along the axis 𝐞₁.
2. Likewise, V₃(𝐋) is a strictly positive-definite quadratic form in (L₁, L₂) that vanishes only along 𝐞₃.
3. Because both 2K and L² are exact constants of the nonlinear Euler equations, −V₁ and V₃ are exact conserved Lyapunov functions trapping every trajectory started sufficiently close to ±𝐞₁ or ±𝐞₃ inside arbitrarily small elliptical neighborhoods for all time t ∈ ℝ.
4. For the intermediate axis 𝐞₂, the corresponding invariant V₂(𝐋) = 2K − L²/I₂ = L₁² (1/I₁ − 1/I₂) − L₃² (1/I₂ − 1/I₃) is *indefinite*: its zero level set splits into two planes L₁ √(1/I₁ − 1/I₂) = ± L₃ √(1/I₂ − 1/I₃) intersecting the sphere |𝐋| = L₀ in two heteroclinic great circles connecting +L₀ 𝐞₂ to −L₀ 𝐞₂.
:::

Because equations {{num:eq:euler-equations}} possess two independent integrals in three dimensions, they integrate completely in closed form via Jacobi elliptic functions. For I₁ < I₂ < I₃ and L² > 2K I₂, solving the two quadratic invariants for ω₁² and ω₃² as linear functions of ω₂² reduces the middle equation to separable quadrature, giving a flip half-period 2K(k)/ν with modulus and frequency

k² = (I₂ − I₁)(2K I₃ − L²)/((I₃ − I₂)(L² − 2K I₁)),   ν² = (I₃ − I₂)(L² − 2K I₁)/(I₁ I₂ I₃),

where K(k) = ∫_0^{π/2} dα/√(1 − k² sin² α) is the complete elliptic integral of the first kind ({{ref:ch:8}}).

::: proof Exact elliptic quadrature and heteroclinic separatrix
1. Eliminating ω₃² and ω₁² between 2K = Σ I_j ω_j² and L² = Σ I_j² ω_j² yields
   I₁(I₃ − I₁) ω₁² = (2K I₃ − L²) − I₂(I₃ − I₂) ω₂²,   I₃(I₃ − I₁) ω₃² = (L² − 2K I₁) − I₂(I₂ − I₁) ω₂².
2. Squaring I₂ dω₂/dt = (I₃ − I₁) ω₃ ω₁ produces (dω₂/dt)² = c² (a² − ω₂²)(b² − ω₂²), with a² = (2K I₃ − L²)/(I₂(I₃ − I₂)), b² = (L² − 2K I₁)/(I₂(I₂ − I₁)), and c² = (I₃ − I₂)(I₂ − I₁)/(I₁ I₃).
3. For L² > 2K I₂, a < b; substituting ω₂ = a sin α integrates to ν t = ∫_0^α dφ/√(1 − k² sin² φ) with k = a/b and ν = c b, so ω₂(t) = a sn(ν t, k), ω₁(t) ∝ cn(ν t, k), and ω₃(t) ∝ dn(ν t, k).
4. On the separatrix L² = 2K I₂, k = 1 and the elliptic functions degenerate to elementary hyperbolic functions: ω₂(t) = Ω tanh(λ t) while ω₁(t), ω₃(t) ∝ sech(λ t), describing an asymptotic single flip from −𝐞₂ to +𝐞₂ over infinite time.
5. For an initial perturbation ε ≪ 1 off the intermediate axis, 1 − k² = O(ε²), and the logarithmic divergence K(k) = ln(4/√(1 − k²)) + O((1 − k²) ln(1 − k²)) produces periodic reversals separated by long quiescent plateaus of duration (2/λ) ln(C/ε).
:::

For the four-mass rotor (I₁ = 0.01, I₂ = 0.02, I₃ = 0.03 kg m²) spun at Ω = 2π rad/s, small perturbations around the least and greatest axes wobble with linearized periods √3 s = 1.7321 s and 1.0000 s respectively; spun about the intermediate axis with a 1 per cent perturbation about each other axis, k = 0.999 900 0, K(k) = 5.6453, and ν = 3.6281 rad/s, producing repeated complete 180° flips—the tennis-racket or Dzhanibekov effect—every 2K(k)/ν = 3.1119 s ({{ref:fig:three-spins}}).

::: figure three-spins
{{svg:ch14.rigid_three_spins}}
Angle between spatial angular momentum 𝐋 and the initial spin axis for the four-mass rotor (I₁ = 0.01, I₂ = 0.02, I₃ = 0.03 kg m²) spun at 2π rad/s with 1% transverse perturbations. Left: intermediate-axis spin undergoes periodic 180° flips spaced by the exact elliptic half-period 2K(k)/ν = 3.1119 s (pink ticks). Right (sixtyfold vertical magnification): least-axis (green) and greatest-axis (amber) spins remain bounded near 0° with periods 1.7321 s and 1.0000 s.
:::

::: sim
`worlds/book/SPIN_LEAST_AXIS.scene`, `SPIN_MIDDLE_AXIS.scene`, and `SPIN_GREATEST_AXIS.scene` evolve the four point masses purely from their Cartesian kinetic energy T = Σ ½ m |𝐯|² expressed through Euler angles (rotated so 𝐋 ∥ 𝐤 keeps θ ∈ [60°, 120°], clear of coordinate singularities), with no rigid-body equations supplied. Stepped by RK4 at Δt = 0.005 s for 12 s and reduced by `tools/book_figures/part2_rigid_runs.py`:

| spin axis | analytical period | numerical run |
|---|---|---|
| least (I₁) | linear 1.732 051 s; elliptic 4K/ν = 1.732 137 4 s | 1.732 137 3 – 1.732 137 5 s |
| greatest (I₃) | linear 1.000 000 s; elliptic 1.000 000 000 2 s | 1.000 000 008 3 s |
| middle (I₂) | elliptic flip 2K/ν = 3.111 935 5 s | 3.111 935 1, 3.111 935 6, 3.111 935 0 s |

In the middle-axis flip, energy stays within 2 × 10⁻¹⁰ J of 0.394 863 J and 𝐋 keeps magnitude and spatial direction to 4 × 10⁻¹⁰ kg m²/s.
:::

### Lagrange's symmetric top and the sleeping-top threshold

Consider now an axially symmetric heavy top (I₁ = I₂) pivoted at a fixed point O on its symmetry axis, with centre of mass at distance ℓ along 𝐞₃. The gravitational torque

𝛕 = ℓ 𝐞₃ × (−M g 𝐤) = M g ℓ 𝐤 × 𝐞₃

is orthogonal to both spatial 𝐤 and body 𝐞₃. Three exact first integrals therefore reduce the six-dimensional phase space T*SO(3) to quadrature (Lagrange's integration in the *Méchanique analitique*, 1788[@lagrange1788]{{chronology:lagrange1788-mechanique}}):

1. vertical angular momentum L_z = 𝐋 · 𝐤 = I₁ φ̇ sin² θ + I₃ ω₃ cos θ (since 𝛕 · 𝐤 = 0);
2. axial spin ω₃ = φ̇ cos θ + ψ̇ (since I₁ = I₂ and 𝛕 · 𝐞₃ = 0 in the third Euler equation);
3. mechanical energy E = ½ I₁ (θ̇² + φ̇² sin² θ) + ½ I₃ ω₃² + M g ℓ cos θ.

L_z = I₁ φ̇ sin² θ + I₃ ω₃ cos θ,   E = ½ I₁ (θ̇² + φ̇² sin² θ) + ½ I₃ ω₃² + M g ℓ cos θ.  {#eq:top-integrals}

::: proof Reduction of the symmetric top to a cubic effective potential
1. Resolving 𝐤 = sin θ sin ψ 𝐞₁ + sin θ cos ψ 𝐞₂ + cos θ 𝐞₃ into the body frame gives L_z = I₁ sin θ (ω₁ sin ψ + ω₂ cos ψ) + I₃ ω₃ cos θ.
2. Substituting equations {{num:eq:omega-body}} yields ω₁ sin ψ + ω₂ cos ψ = φ̇ sin θ and ω₁² + ω₂² = θ̇² + φ̇² sin² θ, establishing equations {{num:eq:top-integrals}}.
3. Setting u = cos θ ∈ [−1, 1], a = I₃ ω₃/I₁, b = L_z/I₁, β = 2 M g ℓ/I₁, and α = (2E − I₃ ω₃²)/I₁, the first integral gives φ̇ = (b − a u)/(1 − u²), and substituting into the energy integral with u̇ = −sin θ θ̇ yields the cubic differential equation {{num:eq:top-u}}.
:::

u̇² = (α − β u)(1 − u²) − (b − a u)² = f(u).  {#eq:top-u}

Since f(±1) = −(b ∓ a)² ≤ 0 while f(u) → +∞ as u → +∞, whenever motion exists on (−1, 1) the cubic f(u) has two physical turning roots −1 < u₁ ≤ u₂ < 1 and a third unphysical root u₃ > 1. The inclination θ(t) oscillates periodically (nutates) between arccos u₂ and arccos u₁.

Steady precession at constant inclination θ = θ₀ corresponds to a double root f(u₀) = f′(u₀) = 0, yielding the quadratic dispersion relation

I₁ cos θ φ̇² − I₃ ω₃ φ̇ + M g ℓ = 0.  {#eq:steady-precession}

Real precession roots exist if and only if the discriminant is non-negative:

I₃² ω₃² ≥ 4 I₁ M g ℓ cos θ.

For the top of {{ref:fig:top-path}} (M g ℓ = 0.035 353 N m, I₁ = 1.845 × 10⁻⁴ kg m², I₃ = 8.1 × 10⁻⁵ kg m², ω₃ = 150 rad/s, θ = 30°), equation {{num:eq:steady-precession}} yields the slow gyroscopic root φ̇_− = 3.0305 rad/s (close to the fast-spin approximation M g ℓ/(I₃ ω₃) = 2.910 rad/s) and the fast nutational root φ̇_+ = 73.01 rad/s.

Taking the upright limit θ → 0 (u → 1) reveals one of the sharpest results in classical mechanics: a vertical *sleeping top* (u ≡ 1, where b = a and α = β) loses stability below a sharp critical spin! Expanding equation {{num:eq:top-u}} with b = a and α = β gives

f(u) = (1 − u)² [β (1 + u) − a²].

For u < 1 to be accessible from arbitrarily small perturbations off the vertical, f(u) must become positive near u = 1, which happens if and only if 2β > a². Conversely, whenever

I₃² ω₃² > 4 I₁ M g ℓ,

the bracket β(1 + u) − a² is strictly negative for all u ∈ [−1, 1], forcing u = 1 to be a strict isolated minimum of the reduced effective potential and guaranteeing nonlinear Lyapunov stability of the upright spinning top—gyroscopic stabilization of an inverted pendulum!

When a top is released from rest at lean u₀ = cos θ₀ (θ̇ = φ̇ = 0), we have b = a u₀ and α = β u₀, so f(u) factors cleanly as

f(u) = (u₀ − u)[β (1 − u²) − a² (u₀ − u)] = β (u₀ − u)(u − u₁)(u₂ − u),

with turning roots u₁ < u₀ < 1 < u₂. Substituting u = u₁ + (u₀ − u₁) sin² s reduces the full nutation period to the complete elliptic integral

T_nod = 4 K(k)/√(β (u₂ − u₁)),   k² = (u₀ − u₁)/(u₂ − u₁).  {#eq:nod-period}

For the top of {{ref:fig:top-path}}, a = 65.854 rad/s and β = 383.23 s⁻² give u₁ = 0.840 011 (θ_max = 32.8587°), u₂ = 10.476, k = 0.051 958, T_nod = 0.103 464 s, and a mean precession rate of 3.0266 rad/s; since φ̇ = a(u₀ − u)/(1 − u²) vanishes at every peak u = u₀, the axis traces the cusps of {{ref:fig:top-path}}. In the fast-spin limit a ≫ √β, T_nod → 2π I₁/(I₃ ω₃) while the nutation amplitude shrinks as 2 M g ℓ I₁ sin θ/(I₃ ω₃)², fading below visibility until only smooth gyroscopic precession remains.

::: sim
`worlds/book/LAGRANGE_TOP_STEADY.scene` and `LAGRANGE_TOP_RELEASED.scene` model the top purely as three 0.03 kg point masses fixed on the rotated ring above an Earth anchor (−G M m/r, RK4 at Δt = 0.001 s for 2.5 s). Reduced against Lagrange's closed forms (g = 9.820 22 m/s²):

| observable | Lagrange analytical | 3-mass simulation |
|---|---|---|
| steady top inclination θ | 30.000 000 0° | 30° to 2.5 × 10⁻⁹ deg |
| steady precession rate φ̇ | 3.030 468 93 rad/s | 3.030 468 93 rad/s |
| released top deepest lean | 32.858 677° | 32.858 676° |
| nutation period T_nod | 0.103 464 46 s | 0.103 464 47 s (24 nods) |
| mean precession ⟨φ̇⟩ | 3.026 577 rad/s | 3.026 577 rad/s (24 nods) |

Axial spin ω₃ remains constant at 150 rad/s within 3 × 10⁻⁸ rad/s.
:::

## Gravitational quadrupole torque and the Moon's locked face {#sec:moon}

The Moon rotates once per sidereal month (27.3217 days), presenting virtually the same hemisphere toward the Earth.[@williams-moonfacts] In 1764, the Paris Académie des sciences offered its prize for a physical explanation of this spin–orbit resonance, won by Lagrange's memoir *Recherches sur la libration de la Lune*.[@lagrange1764libration]{{chronology:lagrange1764}}

::: forms Recherches sur la libration de la Lune (1764), introduction and articles XX–XXII
Asked whether a physical mechanism explains why the Moon always turns nearly the same face toward Earth, Lagrange modeled the Moon as a slightly triaxial spheroid elongated along the Earth–Moon line and reduced its longitudinal rotation via d'Alembert's principle to the nonlinear pendulum equation (article XX), predicting a free libration period near 3040 days from Newton's hydrostatic figure estimate.[@lagrange1764libration, 5–7, arts. XX–XXII]
::: modern
A spherically symmetric body feels zero gravitational torque from an external point mass. A triaxial rigid body with distinct principal moments A < B < C experiences a second-order *gravity-gradient (quadrupole) torque* that restores the axis of least inertia A (the longest physical axis) toward the tide-raising primary.
:::

Let an external point mass M sit at displacement 𝐑 (with R = |𝐑| much larger than the body's radius) from the centre of mass of a rigid body with inertia tensor 𝐈. Expanding the gravitational potential of each mass element to quadrupole order O((ρ/R)²) produces the exact gravitational torque

𝛕 = (3 G M / R⁵) 𝐑 × (𝐈 𝐑).  {#eq:tidal-torque}

::: proof Quadrupole expansion of the gravitational torque
1. For a mass element m_i at offset 𝛒_i from the centre of mass, expanding |𝐑 − 𝛒_i|⁻¹ = R⁻¹ (1 − 2 𝐑·𝛒_i/R² + |𝛒_i|²/R²)^{−1/2} to second order in |𝛒_i|/R gives
   U_i = −G M m_i [1/R + (𝐑·𝛒_i)/R³ + (3(𝐑·𝛒_i)² − R² |𝛒_i|²)/(2 R⁵)].
2. Summing over i: the monopole term −G M M_{body}/R is orientation-independent, and the dipole term vanishes identically because Σ m_i 𝛒_i = 0 at the centre of mass.
3. By equation {{num:eq:moment-quadratic}} with 𝐧 = 𝐑/R, Σ m_i (𝐑·𝛒_i)² = R² (Σ m_i |𝛒_i|² − 𝐧·𝐈 𝐧). Since Σ m_i |𝛒_i|² = ½ tr(𝐈) is rotation-invariant, the orientation-dependent quadrupole potential energy is
   U_{quad} = (3 G M / (2 R⁵)) 𝐑 · (𝐈 𝐑) + const.
4. Under an infinitesimal body rotation δθ about unit axis 𝐬, the relative vector 𝐑 rotates in the body frame by −δθ (𝐬 × 𝐑), changing U_{quad} by
   δU_{quad} = −(3 G M / R⁵) δθ (𝐬 × 𝐑) · (𝐈 𝐑) = −(3 G M / R⁵) δθ 𝐬 · (𝐑 × 𝐈 𝐑).
5. Identifying the generalized torque component τ_s = −δU_{quad}/δθ yields equation {{num:eq:tidal-torque}}.
:::

Place the Moon in a circular orbit of radius R with its maximum-inertia axis C normal to the orbital plane, and let φ measure the angle between the Earth–Moon radius vector and the Moon's axis of least inertia A. In the lunar principal frame 𝐑/R = (cos φ, −sin φ, 0), giving τ₃ = −(3 G M/R³)(B − A) sin φ cos φ. Since the orbital radius turns at uniform angular speed n, Euler's third equation reduces directly to the nonlinear pendulum equation in 2φ:

φ̈ = −(3/2) (G M / R³) γ sin 2φ,   γ = (B − A)/C.  {#eq:libration}

Small longitudinal oscillations about the stable equilibrium φ = 0 have angular frequency and period

ω_L = √(3 γ G M / R³),   T_L = 2π/ω_L.  {#eq:libration-period}

Writing n² = G(M + M_☾)/R³ gives ω_L = n √(3 γ M/(M + M_☾)).

Modern lunar laser ranging (LLR) combined with GRAIL gravity-field mapping measures the lunar figure parameter to five significant figures: γ = (227.7317 ± 0.0042) × 10⁻⁶.[@williams2014grail, 1553]{{experiment:llr-moon-gamma}} With G M = 3.986 004 355 × 10¹⁴ m³/s² and R = 384 400 km, equation {{num:eq:libration-period}} gives

T_L = 1050.27 ± 0.010 days,

whereas the observed free libration period fitted to LLR data in the DE421 ephemeris is 1056.13 days (amplitude 1.3 arcseconds).[@rambaux2011librations]{{experiment:llr-free-libration}} The 5.86-day discrepancy exceeds the formal parameter uncertainty by roughly 600σ (and even the 0.091 × 10⁻⁶ systematic spread across fluid-core interior models by 28σ[@williams2014grail, 1572]). That discrepancy is not an error in equation {{num:eq:tidal-torque}}; it exposes three physical omissions of the circular rigid two-body model: lunar orbital eccentricity (e = 0.0549,[@williams-moonfacts] which softens the orbit-averaged restoring torque and accounts for two thirds of the 5.86-day gap, {{ref:fig:libration}}), solar gravitational perturbations, and core–mantle decoupling inside the Moon's fluid core. Lagrange's 1764 estimate of 3040 days was nearly three times longer because Newton's hydrostatic figure underestimated the frozen fossil triaxiality γ by roughly a factor of eight.

Finally, notice the role of dissipation in spin–orbit capture. Because equation {{num:eq:libration}} is strictly Hamiltonian, a Moon entering resonance faster than the separatrix threshold |φ̇| > 2 ω_L circulates indefinitely without ever locking. Tidal flexing inside the early Moon dissipated rotational energy until the trajectory crossed the pendulum separatrix, leaving the conservative quadrupole torque of equation {{num:eq:tidal-torque}} to lock the long axis permanently toward Earth.

::: figure libration
{{svg:ch14.rigid_libration}}
Longitudinal libration of a triaxial model Moon (γ = 227.7317 × 10⁻⁶) released 1° off the Earth–Moon line over 1150 days: circular orbit at R = 384 400 km (blue, T = 1050.74 d), eccentric orbit with e = 0.0549 (green, T = 1054.59 d, showing the superposed 15.3″ monthly forced libration), and the linear circular prediction T_L = 1050.27 d (pink dashed).
:::

::: sim
`worlds/book/MOON_LIBRATION.scene` and `MOON_LIBRATION_ELLIPSE.scene` represent the Moon as twelve equal masses positioned at the vertices of a stretched regular icosahedron matching GRAIL moments β = 631.0213 × 10⁻⁶, γ = 227.7317 × 10⁻⁶, and I_mean = 0.392 728 M R² (R = 1738 km[@williams2014grail, 1553, 1556]), avoiding the spurious hexadecapole (ℓ = 4) stiffness of a 6-point octahedral model because the icosahedron integrates all spherical harmonics of degree ≤ 5 isotropically. Stepped with RK4 at Δt = 3 h for 1150 days, the circular orbit gives T = 1050.743 d (amplitude 1.0005°, energy held to 1.5 × 10⁻⁷) and the e = 0.0549 ellipse gives T = 1054.590 d (+3.85 d of the 5.86 d gap from DE421's 1056.13 d) with a 0.0042° monthly forced swing.
:::

## Poinsot's geometry and the energy-sink instability {#sec:poinsot}

At the end of Problem 80 in the *Theoria motus*, Euler confessed that he could carry the general torque-free integration no further.[@euler1765theoria, §761] Even after Jacobi's elliptic solution arrived, the algebra concealed the spatial motion until Louis Poinsot{{index:Poinsot, Louis}} presented his purely geometric construction to the Académie des sciences in May 1834.[@poinsot1834theorie]{{chronology:poinsot1834}}

::: forms Théorie nouvelle de la rotation des corps (read 19 May 1834; published 1851), introduction and part 2, §§20–21
Lamenting that prior analytical solutions offered "no clear image of the rotation of the body," Poinsot proved that torque-free motion is identically realized by the inertia ellipsoid, rigidly attached to the body, rolling without slipping upon a fixed plane in absolute space ("ne fait donc que rouler, sans glisser, sur le plan fixe").[@poinsot1834theorie, intro., pt. 2, §§20–21]
::: modern
The fixed tangent plane is perpendicular to the conserved spatial angular momentum 𝐋 at distance 2K/|𝐋| from the centre of mass; the point of contact is always the tip of the instantaneous angular velocity vector 𝛚.
:::

Poinsot's theorem follows in five elementary steps from the conservation of 𝐋 and K:

1. With 𝛕 = 0, the spatial angular momentum vector 𝐋 is strictly fixed in magnitude and direction.
2. From equation {{num:eq:rotational-energy}}, 𝛚 · 𝐋 = 2K, so the projection of 𝛚 onto the fixed direction 𝐋/|𝐋| has the constant value 2K/|𝐋|. The tip of 𝛚 therefore moves within a fixed plane perpendicular to 𝐋 at distance 2K/|𝐋| from O—the {{define:invariable plane}}.
3. Simultaneously, 𝛚 satisfies 𝛚 · 𝐈 𝛚 = 2K, so its tip lies on the body-fixed inertia ellipsoid E_K = {𝐱 : 𝐱 · 𝐈 𝐱 = 2K}.
4. The gradient of f(𝐱) = 𝐱 · 𝐈 𝐱 at 𝐱 = 𝛚 is ∇f(𝛚) = 2 𝐈 𝛚 = 2 𝐋, which is everywhere normal to the invariable plane. Hence E_K is strictly tangent to the invariable plane at the tip of 𝛚.
5. Because the point of contact 𝐫 = 𝛚 lies on the instantaneous rotation axis, its spatial velocity is 𝛚 × 𝛚 = 0: the inertia ellipsoid rolls on the invariable plane without slipping.

The curve traced by the contact point on the ellipsoid is the {{define:polhode}}, and the curve traced on the fixed invariable plane is the *herpolhode* ({{ref:fig:herpolhode}}). Viewed in the body frame on the angular momentum sphere, the polhode is simply the intersection of the Casimir sphere and the energy ellipsoid:

L₁² + L₂² + L₃² = |𝐋|²,   L₁²/I₁ + L₂²/I₂ + L₃²/I₃ = 2K.  {#eq:poinsot-integrals}

As {{ref:fig:polhodes}} displays directly, the entire stability classification of {{ref:sec:euler-equations}} is visible at a glance: closed elliptic caps surround the stable poles ±𝐞₁ and ±𝐞₃, separated by the two intersecting great circles of the intermediate-axis separatrix 2K = |𝐋|²/I₂.

::: figure polhodes
{{svg:ch14.rigid_polhodes}}
Poinsot polhodes on the unit angular momentum sphere in the body frame for I₁ = 0.01, I₂ = 0.02, I₃ = 0.03 kg m². Grey curves are level sets of 2K = L₁²/I₁ + L₂²/I₂ + L₃²/I₃; the black great circles form the separatrix 2K = |𝐋|²/I₂ through ±𝐞₂. Coloured trajectories are the three spins of {{ref:fig:three-spins}}: tight closed loops around the stable minor and major poles, and a heteroclinic loop skimming the separatrix between +𝐞₂ and −𝐞₂.
:::

::: figure herpolhode
{{svg:ch14.rigid_herpolhode}}
Herpolhode of the intermediate-axis flip projected onto the invariable plane perpendicular to 𝐋 over 6.3 s. Tight inner loops correspond to quiescent dwells near ±𝐞₂; wide outer excursions trace the rapid 180° flips while the projection 𝛚 · 𝐋/|𝐋| remains locked to 2K/|𝐋|.
:::

### The energy-sink instability (quasi-rigid bodies)

Poinsot's sphere {{ref:fig:polhodes}} reveals a dramatic subtlety when internal rigidity is relaxed slightly. For any quasi-rigid spacecraft or asteroid flexing internally in torque-free space, internal friction dissipates kinetic energy (dK/dt < 0) while leaving total angular momentum |𝐋| strictly invariant. Across the momentum sphere of radius |𝐋|, kinetic energy ranges from its maximum K_max = |𝐋|²/(2 I₁) at the minor-inertia axis down to its global minimum K_min = |𝐋|²/(2 I₃) at the major-inertia axis. Consequently, *any* non-zero internal dissipation drives 𝐋 monotonically down the energy contours of {{ref:fig:polhodes}}—destabilizing minor-axis spin and forcing the body into a flat tumble about its axis of greatest moment of inertia I₃!

In January 1958, the first United States satellite, Explorer 1—a slender cylinder spun about its long axis of minimum inertia—transitioned unexpectedly within a single orbit into an end-over-end flat spin. Ronald Bracewell and Owen Garriott immediately diagnosed the cause from Poinsot's geometry: flexing of its four whip antennas dissipated rotational energy at conserved |𝐋|, turning the minor-axis Lyapunov centre into an unstable repellor and attracting the spin onto the minimum-energy major axis.[@bracewell1958rotation]

::: sim
Across the three runs of {{ref:fig:three-spins}}, `part2_rigid_runs.py` verifies Poinsot's invariable-plane height directly from the four point masses: 𝛚 · 𝐋/|𝐋| remains between 6.283 656 530 and 6.283 656 536 rad/s (within 6 × 10⁻⁹ rad/s of 2K/|𝐋| = 6.283 656 536 rad/s), while 𝐋 holds its spatial direction to 4 × 10⁻¹⁰.
:::

Poinsot's rolling ellipsoid completes the dynamics of a single rigid body spinning freely or under torque in empty space. Notice the unifying principle beneath every step we took: holding pairwise distances |𝐫_i − 𝐫_j| fixed is a *bilateral constraint* whose unknown internal forces do zero virtual work under any rigid virtual displacement (∑ (𝐅_i − 𝐩̇_i) · δ𝐫_i = 0, d'Alembert's principle), eliminating internal reactions automatically and foreshadowing the full variational formulation of Chapter 17. Explorer 1 proved that even minuscule internal dissipation destroys ideal rigidity, shifting kinetic energy downward while angular momentum stays locked. Next, Chapter 15 drops the assumption that bodies glide past one another untouched: real solids meet, press, slide, jam, and rebound through abrupt *unilateral* constraints where d'Alembert's equality becomes a Signorini variational inequality.

## Problems

::: problem parallel-axis derivation
(★) Prove Steiner's parallel-axis theorem: if 𝐈_CM is the inertia tensor about the centre of mass of a body of total mass M, then its inertia tensor about an origin displaced by vector 𝐝 from the centre of mass is 𝐈_O = 𝐈_CM + M (|𝐝|² 1 − 𝐝 𝐝ᵀ). Verify the top's I₁ = 1.845 × 10⁻⁴ kg m² about its peg from its centre-of-mass moment.
::: shows
Writing 𝐫_i = 𝛒_i + 𝐝 with Σ m_i 𝛒_i = 0 eliminates all cross terms in Σ m_i (|𝐫_i|² 1 − 𝐫_i 𝐫_iᵀ), leaving 𝐈_CM + M(|𝐝|² 1 − 𝐝 𝐝ᵀ). For the three 0.03 kg lumps at radius 0.03 m, I_{1,CM} = 3 × 0.03 × ½(0.03)² = 4.05 × 10⁻⁵ kg m²; adding M ℓ² = 0.09 × 0.04² = 1.44 × 10⁻⁴ kg m² yields 1.845 × 10⁻⁴ kg m².
:::

::: problem rod-at-angle conceptual
(★) A uniform slender rod of mass M and length L rotates at constant angular speed ω about a fixed axis passing through its centre at angle α = 45° to the rod. Compute the spatial angular momentum vector 𝐋(t) from equation {{num:eq:L-of-omega}}, determine the dynamic torque 𝛕(t) = d𝐋/dt that the axle bearings must exert, and find the rate of work performed by the bearings.
::: shows
With rod unit vector 𝐮(t), 𝐋 = (M L²/12) 𝐮 × (𝛚 × 𝐮) = (M L²/12)(𝛚 − (𝛚·𝐮)𝐮) is perpendicular to the rod and rotates with it at rate 𝛚. Thus 𝛕 = 𝛚 × 𝐋 has magnitude (M L²/24) ω² sin 2α = M L² ω²/24, rotating perpendicular to the plane of 𝛚 and 𝐮. Since 𝛕 ⊥ 𝛚, the bearing power 𝛕 · 𝛚 vanishes identically.
:::

::: problem euler-second derivation
(★★) Verify that the Lie-algebra isomorphism 𝐚 ↦ 𝐚̂ satisfies [𝐚̂, 𝐛̂] = (𝐚 × 𝐛)̂, and prove Euler–Rodrigues's formula exp(α 𝐧̂) = 1 + sin α 𝐧̂ + (1 − cos α) 𝐧̂² by computing powers 𝐧̂^k for a unit vector 𝐧 and summing the matrix exponential series.
::: shows
Evaluating (𝐚̂ 𝐛̂ − 𝐛̂ 𝐚̂) 𝐜 = 𝐚 × (𝐛 × 𝐜) − 𝐛 × (𝐚 × 𝐜) = (𝐚 × 𝐛) × 𝐜 by the Jacobi identity establishes the isomorphism. For unit 𝐧, 𝐧̂² 𝐜 = 𝐧(𝐧·𝐜) − 𝐜 gives 𝐧̂³ = −𝐧̂; separating odd and even powers in Σ (α 𝐧̂)^k/k! directly yields 1 + sin α 𝐧̂ + (1 − cos α) 𝐧̂².
:::

::: problem racket-estimate estimate
(★★) Model a tennis racket as a uniform thin elliptic plate (semi-axes 0.15 m and 0.12 m, mass 0.20 kg) joined along its major axis to a thin handle rod (length 0.30 m, mass 0.10 kg). Compute the centre of mass and all three principal moments I₁ < I₂ < I₃, verify that the triangle inequality holds with equality (planar lamina), and compute the intermediate-axis instability rate λ at spin Ω = 4π rad/s.
::: shows
An elliptic lamina has centre-of-mass moments m b²/4, m a²/4, and m(a² + b²)/4; the rod has m L²/12 about its midpoint. Shifting both via Steiner's parallel-axis theorem to the combined centre of mass gives I₁ < I₂ < I₃ = I₁ + I₂, and equation {{num:eq:growth}} gives λ = Ω √((I₂ − I₁)(I₃ − I₂)/(I₁ I₃)) = Ω √((I₂ − I₁)/I₃) ~ O(Ω).
:::

::: problem top-fast computational
(★★) For the symmetric top of {{ref:fig:top-path}}, compute (a) the minimum spin ω₃ allowing steady precession at θ = 30°, and (b) the critical sleeping-top spin ω_c = √(4 I₁ M g ℓ)/I₃ required for nonlinear stability of the vertical state θ = 0. Why does a real spinning top held upright eventually begin to nutate and fall as pivot friction slows ω₃?
::: shows
At θ = 30°, ω_{min} = √(4 I₁ M g ℓ cos 30°)/I₃ = 18.6 rad/s; upright at θ = 0°, ω_c = √(4 I₁ M g ℓ)/I₃ = 20.0 rad/s. As friction reduces ω₃ below ω_c, the effective potential minimum at u = 1 undergoes a supercritical pitchfork bifurcation into a maximum, and the top departs the vertical.
:::

::: problem moon-gamma estimate
(★) Using equation {{num:eq:libration-period}}, determine the value of γ = (B − A)/C that would make the circular rigid-body model match the DE421 free libration period 1056.13 days, and express its difference from the GRAIL/LLR measurement γ = (227.7317 ± 0.0042) × 10⁻⁶ in standard uncertainties σ.
::: shows
γ = (2π/T)²/(3 G M/R³) = 225.21 × 10⁻⁶, differing from the measured value by 2.52 × 10⁻⁶ ≈ 600σ—demonstrating that the discrepancy arises from omitted physics (eccentricity, Sun, fluid core) rather than measurement scatter in γ.
:::

::: problem polhode-limit derivation
★★★ Starting from the exact elliptic modulus k² of the torque-free rigid body with initial condition (ω₁, ω₂, ω₃) = (ε Ω, Ω, ε Ω) (ε ≪ 1), prove that 1 − k² = c₀ ε² + O(ε⁴) and derive the leading asymptotic formula for the intermediate-axis flip interval T_{flip} = (2/λ) ln(1/ε) + const. Evaluate the constant for the four-mass rotor (I₁ = 0.01, I₂ = 0.02, I₃ = 0.03 kg m²) and compare with the exact value 3.1119 s at ε = 0.01.
::: shows
For I = (I₁, I₂, I₃) and 𝛚 = (ε, 1, ε) Ω, 2K = (I₂ + (I₁ + I₃) ε²) Ω² and L² = (I₂² + (I₁² + I₃²) ε²) Ω². Substituting into k² = (I₂ − I₁)(2K I₃ − L²)/[(I₃ − I₂)(L² − 2K I₁)] yields 1 − k² = [(I₃ − I₁) I₂ (I₁ + I₃) − …]; explicitly for I = (1, 2, 3) × 10⁻², 2K I₃ − L² = (2 + 2 ε²) × 10⁻⁴ Ω² and L² − 2K I₁ = (2 + 6 ε²) × 10⁻⁴ Ω², giving k² = (1 + ε²)/(1 + 3 ε²) = 1 − 2 ε² + O(ε⁴). Thus √(1 − k²) = √2 ε + O(ε³), K(k) ≈ ln(4/(√2 ε)) = ln(2√2/ε), and T_{flip} = 2K(k)/ν ≈ (2/λ) ln(2√2/ε). At λ = 2π/√3 = 3.6276 rad/s and ε = 0.01, this yields (2/3.6276) ln(282.84) = 3.1122 s, matching the exact elliptic integral 3.1119 s to one part in 10⁴.
:::

## Notes and references

- Leonhard Euler, *Theoria motus corporum solidorum seu rigidorum* (1765), chapters 5 and 13 [@euler1765theoria], and *Du mouvement de rotation des corps solides autour d'un axe variable* (1765) [@euler1765mouvement]; Johann Andreas Segner, *Specimen theoriae turbinum* (1755) [@segner1755specimen].
- Joseph-Louis Lagrange, "Recherches sur la libration de la Lune" (1764) [@lagrange1764libration], and *Méchanique analitique* (1788) [@lagrange1788].
- Louis Poinsot, *Théorie nouvelle de la rotation des corps* (read 1834; Bachelier, 1851) [@poinsot1834theorie].
- R. N. Bracewell and O. K. Garriott, "Rotation of Artificial Earth Satellites," *Nature* 182 (1958) [@bracewell1958rotation].
- J. G. Williams et al., "Lunar Interior Properties from the GRAIL Mission," *JGR: Planets* 119 (2014) [@williams2014grail], and N. Rambaux and J. G. Williams, *Celestial Mechanics and Dynamical Astronomy* 109 (2011) [@rambaux2011librations].
- V. I. Arnold, *Mathematical Methods of Classical Mechanics*, 2nd ed. (Springer, 1989), Chapter 6 and Appendix 2 (geodesics on SO(3) and energy–Casimir stability); L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed. (Pergamon, 1976), §§32–37.
