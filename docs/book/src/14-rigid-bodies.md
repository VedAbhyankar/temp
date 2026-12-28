# Rigid bodies

Set a toy top spinning on its point with its axis leaning 30 degrees from the vertical. Its weight acts at its centre of mass, which lies off to one side of the point, and a body held at one point with its weight off to the side falls over: the same top without its spin lies on its side about an eighth of a second after it is let go. The spinning top does not fall. Its axis dips by a few degrees, rises again, dips again, ten times a second, and while it nods it swings round the vertical, once in about two seconds, at the lean it started with ({{ref:fig:top-path}}). If it is started with the right sideways speed, the nodding vanishes and the axis goes round the vertical at a steady lean.

::: figure top-path
{{svg:ch14.rigid_top_path}}
A top of three lumps of 0.03 kg on a ring of radius 0.03 m, the ring's centre 0.04 m up the axis from the point, spinning at 150 rad/s with its axis leaning 30 degrees. Left: the lean of the axis against its direction round the vertical, for the top let go with its axis at rest (blue), which nods between 30° and 32.86° and creeps round the vertical in a row of cusps, and for the same top started at 3.03 rad/s round the vertical (pink), which keeps its lean. Right: the lean of the first top against the time; it nods once in 0.1035 s, between the two dashed values of Lagrange's solution, worked out at the end of {{ref:sec:euler-equations}}. Both curves are stepped from the law of the top's three lumps.
:::

The laws of the preceding chapters are laws for a point. Euler's equations of 1750 ({{ref:ch:12}}) hold for every particle of the top, and he wrote them in a memoir on the turning of a solid about an axis that moves. But the particles of a top are held at fixed distances from one another by forces nobody can list, and their equations cannot be solved one particle at a time. The top needs a law for the whole body that follows from the laws for its parts, and a way to say how a body is turned in space, which takes three numbers.

## Principal axes {#sec:principal-axes}

A {{define:rigid body}} is a set of particles whose distances from one another do not change. Its parts may be many, as the grains of a stone, or few, as the lumps of the top in {{ref:fig:top-path}}; what makes it rigid is that the forces between the parts hold every distance fixed, whatever the outside forces do.

The simplest motion of such a body, after moving all of it alike, is turning about an axis that stays fixed. Let the axis pass through the point O, which we take as the origin, along the direction of the vector 𝐧 of unit length, and let the body turn about it at the rate ω, in radians per second. A particle at the place 𝐫 moves on a circle about the axis, of radius equal to its distance from the axis, at the speed ω times that distance, in the direction at right angles to both the axis and 𝐫. A single product of two vectors gives this velocity. Let the *angular velocity* {{index:angular velocity}} be the vector 𝛚 = ω 𝐧, along the axis, of length the rate of turning, and oriented so that the body turns counterclockwise seen from its tip. Then the velocity of every particle is

𝐯 = 𝛚 × 𝐫.  {#eq:omega-cross-r}

The *cross product*{{index:cross product}} of two vectors 𝐚 and 𝐛 is the vector at right angles to both, of length |𝐚| |𝐛| sin α, α being the angle between them, pointing the way the thumb of the right hand points when its fingers curl from 𝐚 toward 𝐛. In components along axes at right angles,

𝐚 × 𝐛 = (a_y b_z − a_z b_y, a_z b_x − a_x b_z, a_x b_y − a_y b_x).  {#eq:cross}

It changes sign when the factors change places, a vector's product with itself is zero, and the product of three vectors obeys 𝐚 × (𝐛 × 𝐜) = 𝐛 (𝐚·𝐜) − 𝐜 (𝐚·𝐛), which multiplying out the components checks. In equation {{num:eq:omega-cross-r}}, |𝛚 × 𝐫| = ω |𝐫| sin α, and |𝐫| sin α is the particle's distance from the axis.

### The torque and the angular momentum of a body

A body of many particles moves under the outside forces on it and the forces of its parts on one another. Two sums over the particles describe its turning about O. The {{define:angular momentum}} of the body about O is

𝐋 = Σ mᵢ 𝐫ᵢ × 𝐯ᵢ,  {#eq:angular-momentum}

with mᵢ, 𝐫ᵢ and 𝐯ᵢ the mass, the place and the velocity of the i-th particle. The {{define:torque}} of the outside forces about O is

𝛕 = Σ 𝐫ᵢ × 𝐅ᵢ,  {#eq:torque}

with 𝐅ᵢ the outside force on the i-th particle. The torque of a single force is the force times its lever arm, the distance from O to the line along which the force acts; Archimedes' lever balances when the two torques about its fulcrum cancel.

The law that governs the turning comes from Euler's equation for each particle and the third law for each pair. Suppose that the force of each particle on another acts along the line that joins them, equal and opposite to the force of the other on it. The inner forces then come in pairs whose torques cancel, and the rate of change of 𝐋 is the torque of the outside forces alone.

::: proof The rate of change of the angular momentum is the outside torque
1. Differentiate each term of {{num:eq:angular-momentum}}: d(𝐫ᵢ × mᵢ𝐯ᵢ)/dt = 𝐯ᵢ × mᵢ𝐯ᵢ + 𝐫ᵢ × mᵢ d𝐯ᵢ/dt. The first product is zero, since a vector's cross product with itself vanishes.
2. By Euler's equation, mᵢ d𝐯ᵢ/dt = 𝐅ᵢ + Σ_j 𝐟ᵢⱼ, where 𝐟ᵢⱼ is the force of particle j on particle i.
3. So d𝐋/dt = Σᵢ 𝐫ᵢ × 𝐅ᵢ + Σᵢ Σⱼ 𝐫ᵢ × 𝐟ᵢⱼ.
4. Group the inner terms in pairs: 𝐫ᵢ × 𝐟ᵢⱼ + 𝐫ⱼ × 𝐟ⱼᵢ = (𝐫ᵢ − 𝐫ⱼ) × 𝐟ᵢⱼ, since 𝐟ⱼᵢ = −𝐟ᵢⱼ.
5. 𝐟ᵢⱼ lies along 𝐫ᵢ − 𝐫ⱼ, so each pair's product is zero, and d𝐋/dt = 𝛕.
:::

d𝐋/dt = 𝛕.  {#eq:torque-law}

With no outside torque, the angular momentum keeps its length and its direction in space. A body that spins in empty space, a planet or a stone thrown in the air, keeps its 𝐋 for this reason, however its parts move about.

### Free axes

Put equation {{num:eq:omega-cross-r}} into {{num:eq:angular-momentum}}. A body turning about a fixed axis through O has the angular momentum

𝐋 = Σ mᵢ 𝐫ᵢ × (𝛚 × 𝐫ᵢ) = Σ mᵢ (|𝐫ᵢ|² 𝛚 − (𝐫ᵢ·𝛚) 𝐫ᵢ),  {#eq:L-of-omega}

by the identity for three vectors. The second term points along the particles' places, and in general the terms of the particles do not cancel, so that 𝐋 is not parallel to 𝛚. Then 𝐋 is carried round with the body as it turns, and by equation {{num:eq:torque-law}} a changing 𝐋 needs a torque. The bearings that hold the axis supply it, and they feel the body's reaction as a shaking that turns with the body: a wheel whose mass is not balanced about its axle shakes the axle at every turn.

Some axes need no torque. Along them 𝐋 is parallel to 𝛚, stays fixed as the body turns, and the body could turn about them with the bearings taken away. Such an axis is called a free axis of rotation. Every body has three of them, at right angles to one another. The preface of Euler's *Theoria motus* doubts that anyone found this before Euler, "if I except Segner", Johann Andreas Segner, who proved it in a study of tops printed at Halle in 1755, the *Specimen theoriae turbinum*.[@euler1765theoria, preface; @segner1755specimen] {{chronology:segner1755}} Euler made them the frame of his theory of the rigid body ten years later, in the *Theoria motus corporum solidorum seu rigidorum*, where the moment of inertia, the quantity that decides them, is defined in the fifth chapter.[@euler1765theoria, chap. 5] {{chronology:euler1765}}

::: forms Theoria motus corporum solidorum seu rigidorum, chapter 5, Definition 7, §422 (Bruce's translation)
"The moment of inertia of a body with respect to some axis is the sum of all the products which arise, if the individual elements of the body are multiplied by the square of their distances from the axis."[@euler1765theoria, §422, trans. Bruce]
::: modern
I(𝐧) = Σ mᵢ dᵢ²,

with dᵢ the distance of the i-th particle from the axis through O along 𝐧. Euler's element of the body is our particle of mass mᵢ, and for a body whose matter is spread continuously the sum becomes an integral over its volume. Euler writes the moment of a body of mass M as M times the square of a length, Mkk, a length now called the radius of gyration.
:::

### The quadratic form of the moments

Equation {{num:eq:L-of-omega}} is linear in 𝛚: doubling 𝛚 doubles 𝐋, and the 𝐋 of a sum of two angular velocities is the sum of their 𝐋s. A linear map from vectors to vectors is given, in a basis, by a *matrix*{{index:matrix}}, a square array of numbers whose rows give the components of the image. In axes x, y, z through O, write 𝐫ᵢ = (xᵢ, yᵢ, zᵢ) and collect the terms of {{num:eq:L-of-omega}} by the components of 𝛚. The x component is

L_x = Σ mᵢ (yᵢ² + zᵢ²) ω_x − Σ mᵢ xᵢ yᵢ ω_y − Σ mᵢ xᵢ zᵢ ω_z,

and the others follow by turning the letters round. So 𝐋 = 𝐈 𝛚, with

𝐈 = [Σ m (y² + z²), −Σ m x y, −Σ m x z; −Σ m x y, Σ m (z² + x²), −Σ m y z; −Σ m x z, −Σ m y z, Σ m (x² + y²)],  {#eq:inertia-matrix}

the rows separated by semicolons and the index i left off the sums. 𝐈 is the {{define:inertia tensor}} of the body about O. Its entries on the diagonal are the moments of inertia about the three axes, Σ m (y² + z²) being the moment about the x axis, since y² + z² is the square of a particle's distance from it. The entries off the diagonal are the products of inertia. The matrix is symmetric: the entry in row a and column b equals the entry in row b and column a.

The moment about any axis through O follows from the matrix. Let 𝐧 be of unit length. The square of the i-th particle's distance from the axis along 𝐧 is |𝐫ᵢ|² − (𝐫ᵢ·𝐧)², so

I(𝐧) = Σ mᵢ (|𝐫ᵢ|² − (𝐫ᵢ·𝐧)²) = 𝐧 · 𝐈 𝐧,  {#eq:moment-quadratic}

the second equality being equation {{num:eq:L-of-omega}} with 𝛚 = 𝐧, dotted with 𝐧. A function of a vector of the form 𝐧 ↦ 𝐧·𝐀𝐧, with 𝐀 a symmetric matrix, is a {{define:quadratic form}}: written out in components it is a sum of squares and products of the components, each with a fixed coefficient,

𝐧·𝐈𝐧 = I_xx n_x² + I_yy n_y² + I_zz n_z² + 2 I_xy n_x n_y + 2 I_yz n_y n_z + 2 I_xz n_x n_z.

The kinetic energy of the turning body is a quadratic form in 𝛚 with the same matrix. From |𝛚 × 𝐫|² = |𝛚|² |𝐫|² − (𝛚·𝐫)²,

K = ½ Σ mᵢ |𝛚 × 𝐫ᵢ|² = ½ 𝛚 · 𝐈 𝛚.  {#eq:rotational-energy}

For a body that does not lie on a line the moment about any axis is positive, so 𝐧·𝐈𝐧 > 0 for every 𝐧 ≠ 0, and the set of vectors 𝐱 with 𝐱·𝐈𝐱 = 1 is a closed surface round O. Along the direction 𝐧 its distance from O is 1/√I(𝐧): it reaches far out along the axes of small moment and stays close in along the axes of large moment. In a plane through O the same equation is a closed curve, and {{ref:fig:ellipse}} draws one; the curve is an ellipse, and the surface an ellipsoid, as the theorem below shows.

A free axis is a direction 𝐧 along which 𝐈𝐧 is parallel to 𝐧, that is, 𝐈𝐧 = λ𝐧 for some number λ. A vector 𝐧 ≠ 0 with this property is an {{define:eigenvector}} of the matrix 𝐈, and λ is its eigenvalue; along a free axis the eigenvalue is the moment of inertia about it, since 𝐧·𝐈𝐧 = λ 𝐧·𝐧 = λ for 𝐧 of unit length. Segner's three axes are a theorem about symmetric matrices. If 𝐀 is a real symmetric 3 × 3 matrix, there are three vectors 𝐞₁, 𝐞₂, 𝐞₃ of unit length, each at right angles to the other two, with 𝐀𝐞ₖ = λₖ𝐞ₖ for real numbers λₖ. The proof looks for the direction in which the quadratic form 𝐧·𝐀𝐧 is greatest on the sphere of unit vectors. There 𝐀𝐧 has no part along the sphere, so it points along 𝐧, and the same search in the plane at right angles gives the other two.

::: proof Every symmetric matrix of three rows has three eigenvectors at right angles to one another
1. The sphere |𝐧| = 1 is closed and bounded, and q(𝐧) = 𝐧·𝐀𝐧 is continuous, so q takes a greatest value on the sphere, at some 𝐞₁.
2. Let 𝐮 be any vector of unit length at right angles to 𝐞₁. The unit vectors 𝐧(s) = cos s 𝐞₁ + sin s 𝐮 lie on the sphere and pass through 𝐞₁ at s = 0.
3. Using the symmetry 𝐮·𝐀𝐞₁ = 𝐞₁·𝐀𝐮, q(𝐧(s)) = cos² s q(𝐞₁) + 2 sin s cos s 𝐮·𝐀𝐞₁ + sin² s q(𝐮).
4. Its derivative at s = 0 is 2 𝐮·𝐀𝐞₁. A function that is greatest at s = 0 has derivative zero there, so 𝐮·𝐀𝐞₁ = 0 for every 𝐮 at right angles to 𝐞₁.
5. A vector with no component at right angles to 𝐞₁ points along 𝐞₁: 𝐀𝐞₁ = λ₁𝐞₁, with λ₁ = q(𝐞₁), the greatest value.
6. The plane P of vectors at right angles to 𝐞₁ is carried into itself by 𝐀: for 𝐮 in P, 𝐞₁·𝐀𝐮 = 𝐮·𝐀𝐞₁ = λ₁ 𝐮·𝐞₁ = 0.
7. Repeat steps 1 to 5 for q on the circle of unit vectors in P: its greatest value there is reached at a vector 𝐞₂ with 𝐀𝐞₂ = λ₂𝐞₂.
8. Let 𝐞₃ be the unit vector in P at right angles to 𝐞₂. For 𝐀𝐞₃ lies in P (step 6) and 𝐞₂·𝐀𝐞₃ = 𝐞₃·𝐀𝐞₂ = λ₂ 𝐞₃·𝐞₂ = 0, so 𝐀𝐞₃ points along 𝐞₃: 𝐀𝐞₃ = λ₃𝐞₃.
:::

In the basis 𝐞₁, 𝐞₂, 𝐞₃ the matrix has no entries off the diagonal. For a vector 𝐱 = x₁𝐞₁ + x₂𝐞₂ + x₃𝐞₃,

𝐱·𝐀𝐱 = λ₁ x₁² + λ₂ x₂² + λ₃ x₃²,

and when the λₖ are positive the surface 𝐱·𝐀𝐱 = 1 is the ellipsoid with semi-axes 1/√λₖ along the 𝐞ₖ. The proof gives more than its statement. The first eigenvalue is the greatest value of the form; the third, by the same argument run with the least value, is the least; and the second is the greatest value on the circle at right angles to the first.

For the inertia tensor these are Segner's axes. The three directions 𝐞ₖ are the body's {{define:principal axis|principal axes}} at O, and their eigenvalues I₁, I₂, I₃ the principal moments. Euler's definition picks them out the way the proof does, by the greatest and the least moment.

::: forms Theoria motus corporum solidorum seu rigidorum, chapter 5, Definition 8, §446, and Corollary 1, §447 (Bruce's translation)
"The principal axes of any body are these three axes passing through the centre of inertia of this body", about which the moments are "either a maximum or a minimum"; and "for any body not only three such principle axes are to be given, but these also are to be normal amongst themselves."[@euler1765theoria, §§446–447, trans. Bruce]
::: modern
The principal axes are the eigenvectors of 𝐈, the principal moments its eigenvalues. Euler's centre of inertia is the centre of mass. Euler found the axes by asking where the moment about a line through the centre is greatest or least, which is the route of the proof above; his Problem 27, §438, reaches a cubic equation for the position of such a line, which in modern terms is the condition det(𝐈 − λ1) = 0 that λ be an eigenvalue. He names the three moments Maa, Mbb and Mcc.[@euler1765theoria, §§438, 452] The axes need not pass through the centre of mass: the theorem holds for the matrix about any point. Euler takes them there because a free body turns about its centre of mass, as {{ref:sec:euler-equations}} shows.
:::

A body whose principal axes are known can be written down at once in their basis. The body of {{ref:fig:ellipse}} is four lumps of 0.5 kg in a plane: two at 0.1 m from O on one line, two at 0.141 421 m on the line at right angles. In the basis of those two lines and the normal to the plane, every product of inertia vanishes, since each lump has two of its three coordinates zero, and the moments are

I about the line of the near lumps = 2 × 0.5 kg × (0.141 421 m)² = 0.02 kg m²,

I about the line of the far lumps = 2 × 0.5 kg × (0.1 m)² = 0.01 kg m²,

I about the normal = 0.02 kg m² + 0.01 kg m² = 0.03 kg m².

The first is the moment of the far lumps alone, since the near lumps lie on its axis; the third adds the two, since every lump is at its full distance from the normal.

::: example tilted-body The principal axes of a body drawn in the wrong axes
Write the matrix of the four-lump body in axes x, y turned 30 degrees from its lines, and recover the principal axes and moments from the matrix alone.

The near lumps lie along the direction at 30° to x, at (±0.1 cos 30°, ±0.1 sin 30°) m; the far lumps along 120°, at (∓0.141 421 sin 30°, ±0.141 421 cos 30°) m. In the plane z = 0 the 2 × 2 block of the matrix {{num:eq:inertia-matrix}} has the entries

I_xx = Σ m y² = 2 × 0.5 × (0.01 × 0.25 + 0.02 × 0.75) kg m² = 0.0175 kg m²,

I_yy = Σ m x² = 2 × 0.5 × (0.01 × 0.75 + 0.02 × 0.25) kg m² = 0.0125 kg m²,

I_xy = −Σ m x y = −2 × 0.5 × (0.01 − 0.02) × 0.433 kg m² = 0.004 33 kg m²,

with 0.433 = sin 30° cos 30°. (Σ m y² is the moment about x within the plane, since z = 0 for every lump.) λ is an eigenvalue when 𝐈 − λ1 sends some vector other than zero to zero, which happens when its determinant vanishes:

(0.0175 − λ)(0.0125 − λ) − 0.004 33² = 0,

λ² − 0.03 λ + 0.000 2 = 0,

λ = 0.015 ± √(0.000 225 − 0.000 2) = 0.015 ± 0.005 kg m².

The eigenvector of λ = 0.02 kg m² satisfies (0.0175 − 0.02) n_x + 0.004 33 n_y = 0, so n_y/n_x = 0.0025/0.004 33 = 0.577 = tan 30°. It points along the line of the near lumps, as it must. The same algebra, done in letters, gives the angle θ of the first axis from x by tan 2θ = 2 I_xy/(I_xx − I_yy), here 0.008 66/0.005 = 1.732 = tan 60°.
:::

::: figure ellipse
{{svg:ch14.rigid_inertia_ellipse}}
The quadratic form of the moments of the four-lump body, drawn in axes turned 30 degrees from its lines. The blue curve is the set of points at the distance 1/√I(𝐧) from the centre along each direction 𝐧 of the plane; it is an ellipse whose axes, dashed, are the eigenvectors of the matrix, at 30° and 120°, with the moments 0.02 and 0.01 kg m². The black dots are the lumps, drawn at one fiftieth of their places in metres.
:::

A body with a symmetry has its principal axes where the symmetry puts them. A body that a turn of a third of a revolution about a line carries into itself, as the three lumps of the top on their ring, has that line as a principal axis and equal moments about every line at right angles to it: the top's moments about its point are I₃ = 3 × 0.03 kg × (0.03 m)² = 8.1 × 10⁻⁵ kg m² about its axis and I₁ = I₂ = 3 × 0.03 kg × (½ × (0.03 m)² + (0.04 m)²) = 1.845 × 10⁻⁴ kg m² about any line through the point at right angles to the axis.

## Euler's equations {#sec:euler-equations}

A body turning about a fixed axis is a special case. A top's axis moves, a thrown stone tumbles, and in general the axis about which a body turns at one instant is not the axis about which it turns at the next. To follow such motion the body's attitude must be described at every instant, and the description has to say how fast it is changing.

### The attitude as a matrix

Fix in the body three axes at right angles through O, of unit length, 𝐞₁, 𝐞₂, 𝐞₃, which for a rigid body we shall take along its principal axes. Fix in space the axes 𝐢, 𝐣, 𝐤. The attitude of the body is known when the three vectors 𝐞ₖ are known in space, and the nine components of the 𝐞ₖ in the basis 𝐢, 𝐣, 𝐤 can be set as the columns of a matrix,

R = [𝐞₁ 𝐞₂ 𝐞₃].

A particle fixed in the body at the coordinates (X₁, X₂, X₃) along the body's axes is at the place 𝐫 = X₁𝐞₁ + X₂𝐞₂ + X₃𝐞₃ = R𝐗 in space. The columns are of unit length and at right angles to one another, which is the condition RᵀR = 1, with Rᵀ the transpose of R (its rows written as columns) and 1 the matrix with ones on its diagonal and zeros elsewhere; such a matrix is *orthogonal*{{index:matrix!orthogonal}}. It keeps lengths and angles, since R𝐚·R𝐛 = 𝐚·RᵀR𝐛 = 𝐚·𝐛. Its determinant is +1 when 𝐞₁, 𝐞₂, 𝐞₃ form a right-handed set, as the axes of space do. A *rotation matrix*{{index:rotation!matrix}} is an orthogonal matrix of determinant +1.

The turning by the angle α about 𝐤 is the simplest. It takes 𝐢 to cos α 𝐢 + sin α 𝐣, takes 𝐣 to −sin α 𝐢 + cos α 𝐣 and leaves 𝐤 alone:

R_z(α) = [cos α, −sin α, 0; sin α, cos α, 0; 0, 0, 1],  R_x(α) = [1, 0, 0; 0, cos α, −sin α; 0, sin α, cos α],

the second being the turning about 𝐢. Any attitude is a product of three such turnings. Turn the body about 𝐤 by ψ, then about 𝐢 by θ, then about 𝐤 again by φ:

R = R_z(φ) R_x(θ) R_z(ψ).  {#eq:euler-angles}

The three numbers φ, θ, ψ are Euler's angles{{index:Euler's angles}}. Read in the body, they say: θ is the angle between the body's axis 𝐞₃ and 𝐤, φ the direction of the line about which 𝐞₃ has been tipped, measured round 𝐤, and ψ the turn of the body about its own axis 𝐞₃. Multiplying out, the third column, 𝐞₃ in space, is (sin φ sin θ, −cos φ sin θ, cos θ).

The description fails in one place. When θ = 0, the first and last turnings are about the same axis 𝐤, only φ + ψ is fixed by the attitude, and a small change of attitude may need a large change of φ and ψ. Any three numbers that describe attitudes fail somewhere; the failure is a property of describing the sphere of directions of 𝐞₃ by angles, as the poles fail for latitude and longitude, and a description that avoids it must use more than three numbers.

### The angular velocity in general

The body turns when R changes with time. Differentiate RᵀR = 1:

(dRᵀ/dt) R + Rᵀ (dR/dt) = 0.

The matrix S = (dR/dt) Rᵀ therefore satisfies Sᵀ = −S, since Sᵀ = R (dRᵀ/dt) and, multiplying the line above by R on the left and Rᵀ on the right, R (dRᵀ/dt) + (dR/dt) Rᵀ = 0. A matrix with Sᵀ = −S has zeros on its diagonal and three numbers off it, and its product with any vector is a cross product:

S = [0, −ω_z, ω_y; ω_z, 0, −ω_x; −ω_y, ω_x, 0],  S𝐚 = 𝛚 × 𝐚,  {#eq:skew}

as multiplying out the rows shows, with 𝛚 = (ω_x, ω_y, ω_z). A particle fixed in the body has 𝐫 = R𝐗 with 𝐗 constant, so

𝐯 = d𝐫/dt = (dR/dt) 𝐗 = (dR/dt) Rᵀ R𝐗 = S𝐫 = 𝛚 × 𝐫.

At every instant the body's particles move as if it turned about the axis along 𝛚 at the rate |𝛚|, the instantaneous axis, and equation {{num:eq:omega-cross-r}} holds for any motion of a rigid body about a fixed point, with an 𝛚 that changes. A vector fixed in the body changes at the rate 𝛚 × itself; the body's own axes satisfy d𝐞ₖ/dt = 𝛚 × 𝐞ₖ.

The components of 𝛚 follow from the rates of Euler's angles. Each angle turns the body about its own axis: φ about 𝐤, θ about the line of nodes R_z(φ)𝐢 = (cos φ, sin φ, 0), and ψ about 𝐞₃. Angular velocities about different axes at one instant add as vectors, since each gives a velocity 𝛚ₖ × 𝐫 and the velocities add, so

𝛚 = (dφ/dt) 𝐤 + (dθ/dt) (cos φ 𝐢 + sin φ 𝐣) + (dψ/dt) 𝐞₃.  {#eq:omega-angles}

Resolved along the body's axes, with the third column above,

ω₁ = φ̇ sin θ sin ψ + θ̇ cos ψ,  ω₂ = φ̇ sin θ cos ψ − θ̇ sin ψ,  ω₃ = φ̇ cos θ + ψ̇,  {#eq:omega-body}

the dot over a letter standing for its rate of change, φ̇ = dφ/dt. At θ = 0 the first two components no longer fix φ̇ and ψ̇ apart, the failure seen above in another form.

### The law in the body's axes

The law d𝐋/dt = 𝛕 holds in axes fixed in space. The body's matrix 𝐈 is simple only in the body's own principal axes, where it is diagonal and the same at every instant, while in axes fixed in space it changes as the body turns. The rate of change of a vector has to be carried from one set of axes to the other. For a vector 𝐀 = A₁𝐞₁ + A₂𝐞₂ + A₃𝐞₃ written in the body's axes, the product rule and the rate of each body axis give

d𝐀/dt = (dA₁/dt 𝐞₁ + dA₂/dt 𝐞₂ + dA₃/dt 𝐞₃) + 𝛚 × 𝐀.  {#eq:turning-axes}

::: proof The rate of a vector seen from turning axes
1. d𝐀/dt = Σ (dAₖ/dt) 𝐞ₖ + Σ Aₖ d𝐞ₖ/dt.
2. Each body axis moves with the body: d𝐞ₖ/dt = 𝛚 × 𝐞ₖ.
3. So Σ Aₖ d𝐞ₖ/dt = 𝛚 × Σ Aₖ𝐞ₖ = 𝛚 × 𝐀.
:::

The first part is the rate at which 𝐀 changes as seen by someone turning with the body, and the second is the change that the turning of the axes alone produces. In the principal axes, 𝐋 = I₁ω₁𝐞₁ + I₂ω₂𝐞₂ + I₃ω₃𝐞₃ with the Iₖ constant, so

d𝐋/dt = I₁ (dω₁/dt) 𝐞₁ + I₂ (dω₂/dt) 𝐞₂ + I₃ (dω₃/dt) 𝐞₃ + 𝛚 × 𝐋.

The first component of 𝛚 × 𝐋 is ω₂ L₃ − ω₃ L₂ = (I₃ − I₂) ω₂ ω₃, and the others follow by turning the indices round. With d𝐋/dt = 𝛕 and τₖ the components of the torque along the body's axes,

I₁ dω₁/dt = (I₂ − I₃) ω₂ ω₃ + τ₁,  I₂ dω₂/dt = (I₃ − I₁) ω₃ ω₁ + τ₂,  I₃ dω₃/dt = (I₁ − I₂) ω₁ ω₂ + τ₃.  {#eq:euler-equations}

These are Euler's equations{{index:Euler's equations (rigid body)}}. They hold about a point fixed in space, or about the centre of mass of a free body: for a free body the centre of mass moves as a point with the whole mass, by the sum of Euler's particle equations, and the angular momentum about the moving centre obeys d𝐋/dt = 𝛕 with the torque about the centre, by the same steps as above with each place measured from the centre.

Euler gave them in the memoir *Du mouvement de rotation des corps solides autour d'un axe variable*, printed in 1765 in the Berlin academy's volume for 1758, and in the *Theoria motus* of the same year.[@euler1765mouvement; @euler1765theoria, chap. 13] Arthur Cayley, who reproduced the memoir's results in 1868, describes Euler's letters there: the angular velocities about the principal axes are x, y, z, the moments Ma², Mb², Mc², and Euler writes A, B, C for the combinations (b² − c²)/a², (c² − a²)/b² and (a² − b²)/c².[@cayley1868reproduction]

::: forms Theoria motus, chapter 13, Problem 76, §737, and Problem 80, §761 (Bruce's translation); Cayley's account of the memoir of 1758
Chapter 13 treats the free motion of a body with three unequal principal axes on which no forces act. Problem 76 sets "the moments of inertia about the axis IA = Maa, the axis IB = Mbb, and about the axis IC = Mcc, which we assume are unequal to each other", I being the centre of inertia and IA, IB, IC the principal axes.[@euler1765theoria, §737, trans. Bruce] In Problem 80 the pole O of the axis of rotation stands at the arcs OA = α, OB = β, OC = γ from the principal poles A, B, C, the body turns about it with the angular speed γ′, and "on putting x = γ′ cos α, y = γ′ cos β and z = γ′ cos γ" the motion is governed by three equations of the first order, which the translation prints with dx, dy and dz beside yz dt, xz dt and xy dt and the factors (bb − cc)/aa, (cc − aa)/bb and (aa − bb)/cc.[@euler1765theoria, §761, trans. Bruce] Cayley, on the memoir: "instead of x, y, z I write p, q, r; instead of Ma², Mb², Mc² (where M is the mass) I write A, B, C".[@cayley1868reproduction]
::: modern
dx = ((bb − cc)/aa) y z dt,  dy = ((cc − aa)/bb) z x dt,  dz = ((aa − bb)/cc) x y dt

are equations {{num:eq:euler-equations}} with no torque. Term by term:

- γ′ is |𝛚|, and cos α, cos β, cos γ are the components of the unit vector along 𝛚 in the principal axes, so x = ω₁, y = ω₂, z = ω₃;
- Maa, Mbb, Mcc are I₁, I₂, I₃, and Euler's a, b, c are the body's radii of gyration about its principal axes;
- dividing I₁ dω₁/dt = (I₂ − I₃) ω₂ ω₃ by Maa gives the first equation, and the others follow by turning the letters round.

What Euler writes as a relation between differentials, with dt taken constant, is our rate dω₁/dt. Cayley's p, q, r for the angular velocities became the usual letters of the nineteenth century, and A, B, C for the principal moments the usual letters of astronomy, which {{ref:sec:moon}} uses.
:::

### A body with no torque on it

With 𝛕 = 0, equations {{num:eq:euler-equations}} have two integrals: twice the energy, 2K = I₁ω₁² + I₂ω₂² + I₃ω₃², and the square of the angular momentum, |𝐋|² = I₁²ω₁² + I₂²ω₂² + I₃²ω₃². Each follows on multiplying the k-th equation by ωₖ, or by Iₖωₖ, and adding.

::: proof The energy and the length of the angular momentum are kept
1. Multiply the k-th equation by ωₖ and add: I₁ω₁ dω₁/dt + I₂ω₂ dω₂/dt + I₃ω₃ dω₃/dt = ω₁ω₂ω₃ ((I₂ − I₃) + (I₃ − I₁) + (I₁ − I₂)) = 0. The left side is half the rate of 2K.
2. Multiply the k-th equation by Iₖωₖ and add: the right side is ω₁ω₂ω₃ (I₁(I₂ − I₃) + I₂(I₃ − I₁) + I₃(I₁ − I₂)) = 0, and the left side is half the rate of |𝐋|².
:::

A steady spin about a principal axis solves the equations: if two of the ωₖ are zero, every right-hand side vanishes and the third is constant. Whether such a spin survives a small disturbance is another question, and the three axes answer it differently. Let the body spin at the rate Ω about 𝐞₁, and let ω₂ and ω₃ be small. To first order in the small rates, the first equation leaves ω₁ = Ω, and the other two are

I₂ dω₂/dt = (I₃ − I₁) Ω ω₃,  I₃ dω₃/dt = (I₁ − I₂) Ω ω₂.

Differentiate the first and put in the second:

d²ω₂/dt² = −Ω² (I₃ − I₁)(I₂ − I₁)/(I₂ I₃) ω₂.  {#eq:linear-stability}

If I₁ is the least moment or the greatest, the two differences have one sign, the coefficient is negative, and ω₂ oscillates with the angular frequency

Ω √((I₂ − I₁)(I₃ − I₁)/(I₂ I₃)):  {#eq:wobble}

the axis of spin wobbles about 𝐋 and stays close to it. If I₁ lies between the other two, the coefficient is positive and the disturbance grows as e^{λt}, with

λ = Ω √((I₁ − I₂)(I₃ − I₁)/(I₂ I₃)),  {#eq:growth}

labelling the axes so that I₂ < I₁ < I₃. A spin about the middle axis does not last.

The four-lump body has I₁ = 0.01, I₂ = 0.02 and I₃ = 0.03 kg m², labelled now in increasing order. Spun at Ω = 2π rad/s, once a second:

- about the axis of least moment, the period of the wobble is 2π/(Ω √((0.02 − 0.01)(0.03 − 0.01)/(0.02 × 0.03))) = 1 s × √3 = 1.7321 s;
- about the axis of greatest moment, 2π/(Ω √((0.03 − 0.01)(0.03 − 0.02)/(0.01 × 0.02))) = 1.0000 s;
- about the middle axis, a disturbance grows at the rate λ = 2π √((0.02 − 0.01)(0.03 − 0.02)/(0.01 × 0.03)) rad/s = 2π/√3 rad/s = 3.628 rad/s, by a factor e in 0.276 s.

A tennis racket held by its handle has its least moment about the handle, its greatest about the line at right angles to the strings' plane, and its middle moment about the line across its face. Thrown up spinning about that line, it comes down having turned its face over.

The equations can be solved exactly, which says how the growth ends and when it repeats. The two integrals fix ω₁² and ω₃² as linear functions of ω₂², and the middle equation then becomes an equation for ω₂ alone, whose variables separate. Label the axes so that I₁ < I₂ < I₃, write L = |𝐋|, and suppose L² > 2K I₂. Then ω₂ changes sign at intervals of 2K(k)/ν, where

k² = (I₂ − I₁)(2K I₃ − L²)/((I₃ − I₂)(L² − 2K I₁)),  ν² = (I₃ − I₂)(L² − 2K I₁)/(I₁ I₂ I₃),

and $K(k) = ∫_{0}^{π/2} dα/√(1 − k² sin² α)$ is the complete elliptic integral of the first kind of {{ref:ch:8}}.

::: proof The flip, in elliptic functions
1. Solve the two integrals for ω₁² and ω₃²: I₁(I₃ − I₁) ω₁² = (2K I₃ − L²) − I₂(I₃ − I₂) ω₂², and I₃(I₃ − I₁) ω₃² = (L² − 2K I₁) − I₂(I₂ − I₁) ω₂².
2. Square the middle equation: I₂² (dω₂/dt)² = (I₃ − I₁)² ω₁² ω₃², and put in step 1. The result has the form (dω₂/dt)² = (a² − ω₂²)(b² − ω₂²) c², with a² = (2K I₃ − L²)/(I₂(I₃ − I₂)), b² = (L² − 2K I₁)/(I₂(I₂ − I₁)) and c² = (I₃ − I₂)(I₂ − I₁)/(I₁ I₃).
3. With |𝐋|² > 2K I₂, a < b. Put ω₂ = a sin α: then a² − ω₂² = a² cos² α and dω₂ = a cos α dα, so dt = dα/(c b √(1 − (a/b)² sin² α)).
4. As ω₂ runs from 0 to a and back to 0, α runs from 0 to π; the time is 2K(k)/(c b) with k = a/b. Then ω₂ runs to −a and back, the other half.
5. Multiplying out, k² = a²/b² and ν = c b are the expressions of the claim.
:::

The functions that invert this integral are Jacobi's sn, cn and dn: ω₂ is proportional to sn(νt), ω₁ to cn(νt), ω₃ to dn(νt). For |𝐋|² < 2K I₂ the indices 1 and 3 change places. A start near the middle axis, with ω₁ and ω₃ small, makes k close to 1. K(k) then grows without bound, as ln(4/√(1 − k²)), the slow lingering of the body near its first attitude and near its flipped one, and the flips are separated by long, quiet stretches. Spun about the middle axis at 2π rad/s with a hundredth of that about each of the other two axes, the four-lump body has k = 0.999 900 0, K(k) = 5.6453 and ν = 3.6281 rad/s, so that it turns over every

2K(k)/ν = 2 × 5.6453/3.6281 s = 3.1119 s.

::: figure three-spins
{{svg:ch14.rigid_three_spins}}
The four-lump body, moments 0.01, 0.02 and 0.03 kg m², spun once a second about each principal axis in turn, with a hundredth of that rate about each of the other two. The curves are the angle between the body's angular momentum and the axis it was spun about. Left: spun about the middle axis, the body turns over, the angle running from near 0° to near 180° and back; the pink ticks on the 90° line are spaced by the closed form's 3.1119 s from the run's first crossing. Right, on a scale sixty times finer: spun about the axis of least moment (green) or greatest moment (amber), the angle wobbles by a fraction of a degree with periods of 1.7321 s and 1.0000 s. Three runs.
:::

::: sim
The worlds `worlds/book/SPIN_LEAST_AXIS.scene`, `SPIN_MIDDLE_AXIS.scene` and `SPIN_GREATEST_AXIS.scene` write the body as four point masses whose places are functions of three coordinates, φ, θ and ψ: each lump's place is its distance from the centre times one column of R_z(φ) R_x(θ) R_z(ψ), the columns written out as lets of the program. No equation of a rigid body appears. The compiler forms the Lagrangian of {{ref:ch:18}} from the lumps' speeds, T = Σ ½ m |𝐯|², derives its equations by automatic differentiation, and steps them by the fourth-order Runge–Kutta rule at 0.005 s for 12 s (the program's line `integrator rk4`). Each world puts the spin axis along the chart's first axis and starts the body turned so that 𝐋 points along 𝐤; θ then stays between 60° and 120° even through the flip, away from θ = 0, where the angles fail. `python3 tools/book_figures/part2_rigid_runs.py` reads each run: 𝐋 as the sum of m 𝐫 × 𝐯 over the lumps, the energy as Σ ½ m |𝐯|², and 𝛚 from equation {{num:eq:omega-angles}}. The results, beside the closed forms:

| spin about | closed form | run |
|---|---|---|
| least axis: period of the wobble | linear 1.732 051 s; elliptic 4K/ν = 1.732 137 4 s | 1.732 137 3 to 1.732 137 5 s (six periods) |
| greatest axis: period of the wobble | linear 1 s; elliptic 1.000 000 000 2 s | 1.000 000 008 3 s (eleven periods) |
| middle axis: time between flips | 2K/ν = 3.111 935 5 s | 3.111 935 1, 3.111 935 6, 3.111 935 0 s |

In the middle-axis run the energy stays at 0.394 863 J to 2 × 10⁻¹⁰ J and |𝐋| at 0.125 679 kg m²/s to 10⁻¹⁰ kg m²/s, and 𝐋 keeps its direction to 4 × 10⁻¹⁰ kg m²/s; in the stable runs all three are kept to 10⁻¹² of themselves. The greatest-axis run's period exceeds the closed form by 8 × 10⁻⁹ s, the Runge–Kutta rule's own error at this step, which a run at half the step divides by sixteen.
:::

### The top

The top of the opening is a body with an axis of symmetry, I₁ = I₂, held at a point on that axis, with its weight acting at the centre of mass, a distance ℓ up the axis from the point. Take the point as O, 𝐤 straight up, and describe the top by Euler's angles: θ its lean, φ the direction of its lean round the vertical, ψ its turn about its own axis. The weight Mg acts at ℓ𝐞₃, and its torque about O is

𝛕 = ℓ𝐞₃ × (−M g 𝐤) = M g ℓ 𝐤 × 𝐞₃.

This torque is horizontal, at right angles to both the vertical and the top's axis. Three quantities are therefore kept.

1. The vertical component of 𝐋, since 𝛕·𝐤 = 0.
2. The spin ω₃ about the axis, from the third of equations {{num:eq:euler-equations}}: I₃ dω₃/dt = (I₁ − I₂) ω₁ω₂ + τ₃, where I₁ = I₂ and τ₃ = 𝛕·𝐞₃ = 0.
3. The energy, kinetic plus M g ℓ cos θ, since the point does no work and the weight has a potential.

In the angles, with equations {{num:eq:omega-body}} and I₁ now the moment about a line through O at right angles to the axis, these read

L_z = I₁ φ̇ sin² θ + I₃ ω₃ cos θ,  E = ½ I₁ (θ̇² + φ̇² sin² θ) + ½ I₃ ω₃² + M g ℓ cos θ.  {#eq:top-integrals}

::: proof The vertical component of 𝐋 in Euler's angles
1. 𝐋 = I₁ω₁𝐞₁ + I₁ω₂𝐞₂ + I₃ω₃𝐞₃, and 𝐤 = sin θ sin ψ 𝐞₁ + sin θ cos ψ 𝐞₂ + cos θ 𝐞₃ in the body's axes (the third row of R).
2. So L_z = I₁ sin θ (ω₁ sin ψ + ω₂ cos ψ) + I₃ω₃ cos θ.
3. From equations {{num:eq:omega-body}}, ω₁ sin ψ + ω₂ cos ψ = φ̇ sin θ, and L_z = I₁ φ̇ sin² θ + I₃ω₃ cos θ.
4. Likewise ω₁² + ω₂² = φ̇² sin² θ + θ̇², which gives the kinetic energy ½ I₁(ω₁² + ω₂²) + ½ I₃ω₃².
:::

Write u = cos θ, a = I₃ω₃/I₁, b = L_z/I₁, β = 2Mgℓ/I₁, and α = (2E − I₃ω₃²)/I₁. The first integral gives φ̇ = (b − a u)/(1 − u²), and putting it into the second, with u̇ = −sin θ θ̇,

u̇² = (α − β u)(1 − u²) − (b − a u)² = f(u).  {#eq:top-u}

The right side is a cubic in u. The lean can only take values where f(u) ≥ 0, and it turns back where f(u) = 0. For |u| ≤ 1 the cubic is negative at u = ±1 (there it equals −(b ∓ a)²) and positive for large u, so on the physical range it is positive between two roots, and the lean swings between them: the nodding.

A top that keeps its lean, the steady precession, has a double root at its lean. With θ̇ = 0 throughout, the first of equations {{num:eq:euler-equations}}, or the condition that f and f′ vanish together, gives

I₁ cos θ φ̇² − I₃ ω₃ φ̇ + M g ℓ = 0,  {#eq:steady-precession}

a quadratic with two roots for a fast enough spin. For the top of the opening, M g ℓ = 0.09 kg × 9.820 22 m/s² × 0.04 m = 0.035 353 N m, I₃ω₃ = 8.1 × 10⁻⁵ kg m² × 150 rad/s = 0.012 15 kg m²/s, I₁ cos 30° = 1.5978 × 10⁻⁴ kg m², and

φ̇ = (0.012 15 ∓ √(0.012 15² − 4 × 1.5978 × 10⁻⁴ × 0.035 353))/(2 × 1.5978 × 10⁻⁴) rad/s = 3.0305 or 73.01 rad/s.

The slow root is close to M g ℓ/(I₃ω₃) = 2.910 rad/s, the root when the term in φ̇² is dropped. This is the *gyroscopic* rate{{index:precession!gyroscopic}}: the angular momentum, nearly all of it along the axis and of length I₃ω₃, is turned by the horizontal torque at the rate |𝛕|/(|𝐋| sin θ), and the axis goes round with it. The weight does not tip the top over because a torque changes 𝐋 along itself, and 𝛕 is horizontal and sideways, so it carries the tip of 𝐋, and the axis with it, round the vertical. A top that does not spin has 𝐋 = 0, the torque builds 𝐋 along itself from nothing, and that 𝐋 is a turning that tips the top: with ω₃ = 0, equation {{num:eq:top-u}} gives θ̈ = (M g ℓ/I₁) sin θ = 191.6 s⁻² × sin θ, which takes it from 30° to the horizontal in 0.133 s.

A top let go with its axis at rest has θ̇ = φ̇ = 0 at the start, so b = a u₀ and α = β u₀, with u₀ = cos 30°. Then f(u) = (u₀ − u)(β(1 − u²) − a²(u₀ − u)), whose roots besides u₀ are

u = (a² ∓ √(a⁴ − 4β(a² u₀ − β)))/(2β).

The smaller root u₁ is where the nodding turns back. With a = 65.854 rad/s and β = 383.23 s⁻², u₁ = 0.840 011, θ = 32.8587°, and the larger root u₂ = 10.476 lies outside the range. Between the roots u̇² = β(u₀ − u)(u − u₁)(u₂ − u), and the substitution u = u₁ + (u₀ − u₁) sin² s turns the time of a half nod into an elliptic integral, as for the free body:

T_nod = 4K(k)/√(β(u₂ − u₁)),  k² = (u₀ − u₁)/(u₂ − u₁),  {#eq:nod-period}

which gives k = 0.051 958 and T_nod = 0.103 464 s. The axis's rate round the vertical, φ̇ = a(u₀ − u)/(1 − u²), is zero at the top of each nod and greatest at the bottom; the axis stops, dips forward and stops again, and traces the cusps of {{ref:fig:top-path}}. Its mean over a nod, worked by the same substitution, is 3.0266 rad/s, a little below the steady rate. For a fast top, a ≫ √β, T_nod tends to 2π/a = 2π I₁/(I₃ω₃) = 0.0954 s, and the depth of the nodding to 2 M g ℓ I₁ sin θ/(I₃ω₃)² in θ; the faster the spin, the quicker and the shallower the nodding, until the eye sees only the steady precession.

Lagrange integrated the motion of this top, a heavy body with an axis of symmetry turning about a fixed point on that axis, in his *Méchanique analitique*.[@lagrange1788] {{chronology:lagrange1788-mechanique}}

::: sim
`worlds/book/LAGRANGE_TOP_STEADY.scene` and `LAGRANGE_TOP_RELEASED.scene` write the top as three point masses, each at 0.04 m along the third column of R and 0.03 m along a direction in the plane of the first two columns, at 0°, 120° and 240°; the point stays at the origin, on the ground of an Earth of GM = 3.986 004 418 × 10¹⁴ m³/s² and radius 6 371 008.8 m whose centre is an anchor below it, and each lump has the potential −GM m/r. The world names no torque, no moment and no axis of symmetry: those are consequences of where the lumps are. The runs, by the fourth-order Runge–Kutta rule at 0.001 s for 2.5 s, against Lagrange's solution with g = 9.820 22 m/s², the pull at the centre of mass:

| | closed form | run |
|---|---|---|
| steady top: lean | 30° | 30° to 2.5 × 10⁻⁹ degrees |
| steady top: rate round the vertical | 3.030 468 93 rad/s | 3.030 468 93 rad/s |
| released top: deepest lean | 32.858 677° | 32.858 676° |
| released top: period of the nod | 0.103 464 46 s | 0.103 464 47 s (24 nods) |
| released top: mean rate round the vertical | 3.026 577 rad/s | 3.026 577 rad/s (24 nods) |

The spin ω₃ stays at 150 rad/s to 3 × 10⁻⁸ rad/s.
:::

## The Moon's locked face {#sec:moon}

The Moon turns once on its axis in the time it takes to go once round the Earth, the sidereal month of 27.3217 days, and keeps one face toward us.[@williams-moonfacts] The Paris Academy made the coincidence the subject of its prize of 1764, and the essay that won it was Lagrange's.[@lagrange1764libration] {{chronology:lagrange1764}}

::: forms Recherches sur la libration de la Lune (1764), the question and the summary
The Academy asked "si l'on peut expliquer par quelque raison physique pourquoi la Lune nous présente toujours à peu près la même face", whether some physical reason can explain why the Moon always presents nearly the same face to us. Lagrange's answer supposes, "avec M. Newton, que la Lune est un sphéroïde allongé vers la Terre", with Newton, that the Moon is a spheroid lengthened toward the Earth; its rotation then speeds up and slows down by turns, an oscillation of the kind called libration, and he finds that a whole oscillation takes about 3040 days.[@lagrange1764libration, 5–7, art. XXII]
::: modern
The Moon's moments about its principal axes differ, A < B < C, A about the axis pointing at the Earth and C about the axis at right angles to the orbit. The Earth's pull, which varies across the Moon, exerts a torque that holds the axis of least moment along the line to the Earth and swings it back when it strays. Lagrange reduced the motion by the principle of virtual velocities and d'Alembert's principle; the libration in longitude obeys the equation of a pendulum, his article XX, which is equation {{num:eq:libration}} below.
:::

The torque comes from the difference between the pull on the near side and on the far side, so it needs the pull to second order in the size of the body. A point mass M at the place 𝐑 from the centre of mass of a body, with R = |𝐑| much larger than the body, exerts on it the torque, about its centre,

𝛕 = (3 G M/R⁵) 𝐑 × 𝐈𝐑,  {#eq:tidal-torque}

to the second order in the ratio of the body's size to R. To find it, expand the potential energy of each particle in its offset from the centre, keep the first terms that depend on the body's attitude, and take the torque as the rate at which that energy changes with a turn.

::: proof The torque of a distant mass on a body of three moments
1. A particle at the offset ρ from the centre has the potential energy −G M m/|𝐑 − ρ|. To second order in |ρ|/R, 1/|𝐑 − ρ| = 1/R + (𝐑·ρ)/R³ + (3(𝐑·ρ)² − R²|ρ|²)/(2R⁵).
2. Sum over the particles. The term in 1/R gives −G M m_body/R. The term in 𝐑·ρ vanishes, since Σ m ρ = 0 at the centre of mass.
3. The last term gives −(G M/2R⁵) Σ m (3(𝐑·ρ)² − R²|ρ|²). By equation {{num:eq:moment-quadratic}} with 𝐧 = 𝐑/R, Σ m (𝐑·ρ)² = R² (Σ m |ρ|² − I(𝐧)), and Σ m |ρ|² = ½ (I₁ + I₂ + I₃). So the energy that depends on the attitude is U = (3 G M/2R⁵) 𝐑·𝐈𝐑, up to terms that do not.
4. Turn the body by a small angle δ about a unit vector 𝐬. The matrix changes so that 𝐑·𝐈𝐑 changes as if 𝐑 had turned by −δ about 𝐬 with 𝐈 held: δ(𝐑·𝐈𝐑) = −2 δ (𝐬 × 𝐑)·𝐈𝐑 = −2 δ 𝐬·(𝐑 × 𝐈𝐑).
5. The torque's component along 𝐬 is the work done per unit turn, −δU/δ = (3 G M/R⁵) 𝐬·(𝐑 × 𝐈𝐑).
:::

For the Moon on a circular orbit of radius R, with its axis of greatest moment C at right angles to the orbit, let φ be the angle from the line to the Earth to the Moon's axis of least moment A. In the principal axes the unit vector toward the Earth is (cos φ, −sin φ, 0), and 𝐑 × 𝐈𝐑 has the single component R² (B − A) sin φ cos φ along the axis of C, toward smaller φ. The line to the Earth turns at the steady rate of the orbit, so φ̈ is the Moon's angular acceleration relative to that line, and by the third of equations {{num:eq:euler-equations}} with ω₁ = ω₂ = 0,

C φ̈ = −(3 G M/R³)(B − A) sin φ cos φ,

φ̈ = −(3/2)(G M/R³) γ sin 2φ,  γ = (B − A)/C.  {#eq:libration}

This is the equation of a pendulum in the angle 2φ, Lagrange's comparison. For small φ it oscillates with the angular frequency and period

ω_L = √(3 γ G M/R³),  T_L = 2π/ω_L,  {#eq:libration-period}

and its stable state, φ = 0, is the long axis on the line to the Earth. GM here is the Earth's alone, since the torque is the Earth's. The month's own rate n satisfies n² = G(M + M_☾)/R³, the Moon's mass M_☾ included, so that written with the month, ω_L = n √(3γ M/(M + M_☾)).

Lunar laser ranging, the timing of laser pulses returned by the reflectors left on the Moon since 1969, measures the Moon's librations and from them γ = (227.7317 ± 0.0042) × 10⁻⁶.[@williams2014grail, 1553] {{experiment:llr-moon-gamma}} With G M = 3.986 004 355 × 10¹⁴ m³/s² for the Earth and R = 384 400 km,

G M/R³ = 3.986 004 355 × 10¹⁴/(3.844 × 10⁸)³ s⁻² = 7.0176 × 10⁻¹² s⁻²,

ω_L = √(3 × 227.7317 × 10⁻⁶ × 7.0175 × 10⁻¹²) s⁻¹ = 6.9241 × 10⁻⁸ s⁻¹,

T_L = 2π/ω_L = 9.0743 × 10⁷ s = 1050.27 d.

The uncertainty of γ carries over as T_L σ_γ/(2γ) = 0.010 d. The same laser data give the free libration directly. Rambaux and Williams found its period, in the librations of the DE421 ephemeris fitted to those data, to be 1056.13 days, without an uncertainty.[@rambaux2011librations] {{experiment:llr-free-libration}} The closed form is 5.86 days short, about 600 times the σ that γ gives it. That σ is the fit's own; two solutions of the laser data that assumed different moments for the Moon's fluid core differ in γ by 0.091 × 10⁻⁶,[@williams2014grail, 1572] and taken as γ's σ that shift still leaves the gap at 28σ. Either way the gap lies in the model, which leaves out the eccentricity of the orbit, 0.0549,[@williams-moonfacts] the Sun's pull on the orbit and on the Moon, and the Moon's fluid core.

Lagrange's 3040 days is nearly three times the measured period. By equation {{num:eq:libration-period}} the period goes as 1/√γ, so his figure corresponds to a difference of moments about (1056/3040)² ≈ 1/8 of the measured one. He had no measurement of γ: the lengthening of the Moon toward the Earth he took from Newton's theory of its figure. The free libration itself is a swing of 1.3 seconds of arc,[@rambaux2011librations] found only in the laser ranging that began in 1969.

::: figure libration
{{svg:ch14.rigid_libration}}
A model Moon of three unequal moments, γ = (B − A)/C = 227.7317 × 10⁻⁶, set with its long axis 1 degree off the line to the Earth and turning once a month. The curves give the angle of the long axis from uniform turning at the orbit's mean rate, over 1150 days: on a circular orbit of radius 384 400 km (blue) and on an ellipse of the same mean distance and eccentricity 0.0549 (green), from the runs; the pink dashed curve, cos(2πt/T_L) at the closed form's period of 1050.27 days, lies almost under the blue one.
:::

Stepped from the law, the model Moon on a circular orbit swings about uniform turning with a period of 1050.74 days and an amplitude of 1.0005°. The pendulum of equation {{num:eq:libration}} at this amplitude gives 1050.35 days; the remaining 0.39 days, four parts in ten thousand, have not been traced. On an ellipse of the Moon's eccentricity, 0.0549, with the same mean distance, the period is 1054.59 days, 3.85 days longer than on the circle, and a swing with the month's period and an amplitude of 15.3 seconds of arc rides on the free one ({{ref:fig:libration}}). The eccentricity accounts for two thirds of the 5.86 days by which the circular closed form falls short of the laser ranging's 1056.13 days. The Sun's pull and the Moon's fluid core, which the model leaves out, are left with the rest.

The torque of equation {{num:eq:libration}} holds a face that is already nearly locked; it cannot lock a face that turns. A pendulum swung hard enough goes over the top and keeps going round, and a Moon spinning faster than the libration can contain, by more than 2ω_L, keeps turning relative to the Earth with its energy unchanged. The lock needs a loss of energy. The Moon's came from the tides the Earth raised in it, which flexed the Moon at every turn and turned the motion into heat until the spin matched the orbit, after which the torque of a rigid body was enough to hold it.

::: sim
`worlds/book/MOON_LIBRATION.scene` and `MOON_LIBRATION_ELLIPSE.scene` write the Earth as a point of mass 5.972 168 × 10²⁴ kg and the Moon as twelve lumps of a twelfth of its 7.345 789 × 10²² kg, at the corners of a regular icosahedron stretched along the Moon's three axes so that its moments have the measured β = (C − A)/B = 631.0213 × 10⁻⁶, γ = 227.7317 × 10⁻⁶ and the mean 0.392 728 M R² with R = 1738 km.[@williams2014grail, 1553, 1556] Each lump's place is the Moon's centre, three coordinates, plus its offset turned by Euler's three angles, and each pair of the Earth and a lump has the potential −GM m/r; the world has nine coordinates and no rigid-body equation. Six lumps on the axes would have the same moments, but a set of points on the axes has a moment of the fourth degree that a sphere does not have, and at the Moon's distance it stiffens the Earth's hold on them by 15 per cent: a first trial with six lumps swung with a period near 980 days. The corners of the icosahedron average every polynomial of degree five or less as the sphere does, which leaves the moments of the second degree alone in the pull, to a part in 10⁵. The chart's third axis lies along the Moon's long axis, in the orbit, so θ stays at 90°. The runs, by the fourth-order Runge–Kutta rule at 3 hours for 1150 days, gave: on the circle, a period of 1050.743 days fitted to the swing, with a residual of 0.0004° about the fit, the orbit's radius kept to 70 m in 384 400 km and the energy to 1.5 parts in 10⁷; on the ellipse, 1054.590 days, with the distance between 363 296 and 405 504 km and the monthly swing 0.0042° in amplitude. Each run took two hours on the reference engine.
:::

## Poinsot's picture {#sec:poinsot}

Euler did not finish the free body. After the three equations of Problem 80 he wrote: "Verum hic fateri cogor ulterius me hanc resolutionem prosequi non posse; neque ergo hoc problema ad finem perducere licet", but here I am forced to confess that I cannot carry this solution further, and so the problem cannot be brought to its end.[@euler1765theoria, §761] The solution in elliptic functions came later, and it said little to the eye. Louis Poinsot{{index:Poinsot, Louis}} read a memoir to the Académie des sciences in May 1834 that replaced the calculation by a figure.[@poinsot1834theorie] {{chronology:poinsot1834}}

::: forms Théorie nouvelle de la rotation des corps (read 19 May 1834, printed 1851), the introduction and §§25–26
The solutions of the problem showed, he wrote, nothing to the eye: "on ne voit guère que des calculs, sans aucune image nette de la rotation du corps", one sees hardly anything but calculations, with no clear image of the body's rotation.[@poinsot1834theorie, introduction] His first image is a pair of cones. The instantaneous axes trace one cone in the body and another in space, both with their vertex at the centre, and "le mouvement du corps pourrait être produit par le cône mobile qui roulerait, sans glisser, sur le cône fixe", the motion of the body could be produced by the moving cone rolling, without slipping, on the fixed cone.[@poinsot1834theorie, §25] Later in the memoir he puts the same motion on the central ellipsoid of the body, which "reste en contact avec un même plan fixe dans l'espace absolu", stays in contact with one plane fixed in absolute space, and "ne fait donc que rouler, sans glisser, sur le plan fixe", so does nothing but roll, without slipping, on the fixed plane.[@poinsot1834theorie, pt. 2, §§20–21]
::: modern
The moving cone is swept by 𝛚 in the body, the fixed cone by 𝛚 in space. They touch along the instantaneous axis, whose points are at rest at that instant, so the one rolls on the other without slipping. Cut by the plane at right angles to 𝐋 at the distance 2K/|𝐋| from the centre, the fixed cone gives the herpolhode; cut by the central ellipsoid, the surface 𝐱·𝐈𝐱 = 2K fixed in the body, the moving cone gives the polhode. The rolling ellipsoid is the same statement for the tips of the two cones' generators, and it is proved below. Poinsot measured the angular momentum by the couple of the impulses that would set the body turning, his *couple d'impulsion*, whose axis is 𝐋.
:::

The construction rests on the two integrals and on the fixed direction of 𝐋.

1. 𝐋 is fixed in space, with no torque.
2. The energy is K = ½ 𝛚·𝐈𝛚 = ½ 𝛚·𝐋, so the component of 𝛚 along 𝐋 is 𝛚·𝐋/|𝐋| = 2K/|𝐋|, fixed. The tip of 𝛚, drawn from the centre, stays in the plane at right angles to 𝐋 at the distance 2K/|𝐋| from the centre: the {{define:invariable plane}}.
3. The tip of 𝛚 also lies on the ellipsoid 𝐱·𝐈𝐱 = 2K, which is fixed in the body and turns with it.
4. The normal to that ellipsoid at a point 𝐱 is along the gradient of 𝐱·𝐈𝐱, which is 2𝐈𝐱. At 𝐱 = 𝛚 it is along 𝐈𝛚 = 𝐋, the normal of the plane. The ellipsoid touches the plane at the tip of 𝛚.
5. The point of contact lies on the instantaneous axis, so the body's point there has the velocity 𝛚 × 𝛚 = 0. The ellipsoid rolls on the plane without slipping.

The path the point of contact traces on the ellipsoid is the {{define:polhode}}, and the path it traces on the plane the herpolhode. The polhode is easier to see by looking at 𝐋 from the body: there 𝐋 has a fixed length and a fixed energy,

L₁² + L₂² + L₃² = |𝐋|²,  L₁²/I₁ + L₂²/I₂ + L₃²/I₃ = 2K,  {#eq:poinsot-integrals}

so its tip runs along the curves where a sphere meets an ellipsoid ({{ref:fig:polhodes}}). The stability of {{ref:sec:euler-equations}} is visible on the sphere. Near the axes of least and greatest moment the curves are small loops: the energy is near its greatest value for the given |𝐋| about the first, and near its least about the third, and a small change of either keeps 𝐋 close to the axis. Through the middle axis pass two great circles, the curves of 2K = |𝐋|²/I₂, the separatrix; a curve that starts near the middle axis follows the separatrix to the opposite end of that axis before it comes back, and that journey is the flip.

::: figure polhodes
{{svg:ch14.rigid_polhodes}}
The sphere of the body's angular momentum seen from the body, |𝐋| = 1, moments 0.01, 0.02 and 0.03 kg m² about the axes 1, 2 and 3. The grey curves are its meetings with ellipsoids of fixed energy, closed loops about axis 1 and about axis 3, dotted where they pass behind the sphere; the black great circles are the separatrix. The coloured curves are the angular momentum of the three runs of {{ref:fig:three-spins}}, read from the lumps and resolved along the body's axes: tiny loops round axes 1 and 3, and, for the spin about axis 2, a curve that runs beside the separatrix from one end of axis 2 to the other.
:::

The herpolhode shows the motion from outside. In the run spun about the middle axis, 𝛚 stays close to 𝐋 while the body lingers near either of its attitudes, and swings far from it, by more than 3 rad/s in a spin of 6.28 rad/s, while the body turns over ({{ref:fig:herpolhode}}). Its component along 𝐋 stays at 2K/|𝐋| = 6.283 657 rad/s throughout.

::: figure herpolhode
{{svg:ch14.rigid_herpolhode}}
The herpolhode of the body spun about its middle axis: the tip of its angular velocity, seen along the fixed angular momentum, over the first 6.3 s of the run. The small loops at the centre are the stretches near the starting and the flipped attitude, the large ones the flips. The component of 𝛚 along 𝐋, read from the run at each step, stays within 6 × 10⁻⁹ rad/s of Poinsot's 2K/|𝐋|.
:::

The picture also says what happens to a body that is not quite rigid. A body that flexes as it turns loses energy to heat, while its angular momentum, with no torque from outside, stays fixed. For a given |𝐋| the energy |𝐋|²/(2Iₖ) of a steady spin is least about the axis of greatest moment, so a body losing energy at fixed |𝐋| ends turning about that axis, whatever axis it started near. The first American satellite, Explorer 1, a long cylinder with flexible antennas set spinning about its long axis, its axis of least moment, went over in 1958 into a turning end over end, and Bracewell and Garriott accounted for it the same year by the energy its antennas dissipated.[@bracewell1958rotation]

::: sim
In each of the three runs of {{ref:fig:three-spins}}, `part2_rigid_runs.py` checks Poinsot's two facts from the lumps alone: 𝐋 = Σ m 𝐫 × 𝐯 keeps its direction in space to 4 × 10⁻¹⁰ of its length, and 𝛚·𝐋/|𝐋|, with 𝛚 from equation {{num:eq:omega-angles}}, stays at 2K/|𝐋|: 6.283 656 536 rad/s at the start of the middle-axis run, between 6.283 656 530 and 6.283 656 536 rad/s over the run. The polhodes of {{ref:fig:polhodes}} are 𝐋 resolved along the lumps' three lines, the columns of R, at each step.
:::

## Problems

::: problem parallel-axis derivation
(★) Show that the moment of a body about an axis parallel to one through its centre of mass, at the distance d from it, is the moment about the axis through the centre plus M d². Use it to find the top's I₁ about its point from its moment about its centre of mass.
::: shows
Each offset from the new axis is the offset from the centre's axis plus a fixed vector of length d at right angles to the axis; the cross term vanishes because Σ m ρ = 0. The top's moment about a line through its centre of mass at right angles to the axis is 3 × 0.03 kg × ½ (0.03 m)² = 4.05 × 10⁻⁵ kg m², and 4.05 × 10⁻⁵ + 0.09 × 0.04² = 1.845 × 10⁻⁴ kg m².
:::

::: problem rod-at-angle conceptual
(★) A thin rod spins about an axis through its centre at 45° to its length. Find the direction of its angular momentum from equation {{num:eq:L-of-omega}}, and explain why the bearings of the axle feel a force that turns with the rod.
::: shows
Every particle lies along the rod, so the second term of {{num:eq:L-of-omega}} is along the rod and 𝐋 is at right angles to the rod, 45° from the axis; it turns with the rod, so d𝐋/dt ≠ 0 and the bearings supply the torque.
:::

::: problem euler-second derivation
(★★) Derive the second of Euler's equations {{num:eq:euler-equations}} from d𝐋/dt = 𝛕 and the rule for the rate of a vector in turning axes, and check the result against Euler's dy = ((cc − aa)/bb) z x dt.
::: shows
The second component of 𝛚 × 𝐋 is ω₃L₁ − ω₁L₃ = (I₁ − I₃)ω₃ω₁, so I₂ dω₂/dt = (I₃ − I₁)ω₃ω₁ + τ₂; with I₂ = Mbb, I₃ − I₁ = M(cc − aa), ω₁ = x, ω₃ = z.
:::

::: problem racket-estimate estimate
(★★) Model a tennis racket as a uniform thin ellipse of semi-axes 0.15 m and 0.12 m (the head) plus a thin rod 0.3 m long (the handle) along the long axis, of masses 0.2 kg and 0.1 kg. Estimate its three principal moments about the centre of mass, and the rate λ at which a spin of 2 turns a second about its middle axis is disturbed.
::: shows
A thin elliptic plate of mass m has moments m b²/4, m a²/4 and m (a² + b²)/4 about its axes; the rod m L²/12 about its centre; place both by the parallel-axis rule about the common centre of mass; then λ from equation {{num:eq:growth}}, of order Ω.
:::

::: problem top-fast computational
(★★) For the top of the chapter's opening, find the spin ω₃ at which the two roots of equation {{num:eq:steady-precession}} meet, below which no steady precession at 30° is possible. What happens to a top let go below that spin?
::: shows
The discriminant vanishes when I₃²ω₃² = 4 I₁ cos θ M g ℓ: ω₃ = √(4 × 1.5978 × 10⁻⁴ × 0.035 353)/8.1 × 10⁻⁵ = 18.6 rad/s. Below it the lean's roots u₁ fall far below u₀, and the top dips much deeper before it turns back, or reaches the ground.
:::

::: problem moon-gamma estimate
(★) Using equation {{num:eq:libration-period}}, find the γ that would make the circular model's period equal the measured 1056.13 days, and say by how many σ it differs from the measured γ.
::: shows
γ = (2π/T)²/(3 G M/R³) = 225.21 × 10⁻⁶, which differs from (227.7317 ± 0.0042) × 10⁻⁶ by 2.5 × 10⁻⁶, about 600σ, so the fault lies in the model.
:::

::: problem polhode-limit derivation
(★★★) Show that for a start near the middle axis, ω₁ = ω₃ = ε Ω with ε small, the time between flips grows as (1/λ) ln(1/ε) plus a constant, and find the constant for the four-lump body. Compare with the run's 3.1119 s for ε = 0.01.
::: shows
From k² = 1 − O(ε²), K(k) ≈ ln(4/√(1 − k²)); with ν close to λ, 2K/ν ≈ (2/λ)(ln(1/ε) + c); evaluate √(1 − k²) from the exact k² of the proof and check against 3.1119 s.
:::

## Further reading

- Leonhard Euler, *Theoria motus corporum solidorum seu rigidorum* (1765), chapters 5 and 13, in Ian Bruce's translation: the moment of inertia, the principal axes found by the greatest and least moment, and the free motion about three unequal axes.
- Joseph-Louis Lagrange, "Recherches sur la libration de la Lune" (1764), in *Œuvres de Lagrange*, volume 6: the prize essay, with the comparison to a pendulum.
- Louis Poinsot, *Théorie nouvelle de la rotation des corps* (1834; Bachelier, 1851): the rolling ellipsoid, told with almost no calculation.
- L. D. Landau and E. M. Lifshitz, *Mechanics*, third edition (Pergamon, 1976), §§32–37: the inertia tensor, Euler's equations, the asymmetrical top solved in Jacobi's functions, in twenty pages.
- J. G. Williams and others, "Lunar Interior Properties from the GRAIL Mission", *Journal of Geophysical Research: Planets* 119 (2014): the moments of the Moon as measured today.
