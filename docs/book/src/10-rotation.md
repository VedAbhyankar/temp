# Rotation

In December 1992 the asteroid 4179 Toutatis passed close to the Earth, and radar echoes from it were recorded night after night. R. Scott Hudson{{index:Hudson, R. Scott}} and Steven Ostro{{index:Ostro, Steven J.}} inverted the echoes into a shape and a motion. The shape is an irregular body some 4.60 by 2.40 by 1.92 km. The motion is a tumble. Toutatis turns about its long axis once in 5.41 days, and that long axis swings round the fixed direction of the asteroid's angular momentum once in 7.35 days on average, so that the body never returns to the same attitude after any whole number of either period.[@hudson1995toutatis] {{experiment:toutatis1992}} Most asteroids, and the planets, turn steadily about one axis. Toutatis does something else, and it does it with no torque acting on it at all: in the space between the planets nothing pushes it round.

A tumble with nothing to cause it is the opening problem of this chapter. Its answer runs through four ideas the book has not yet needed: the turning effect of a force, which is the torque; the resistance of a body to being turned, which is its moment of inertia, and in three dimensions its inertia tensor; the quantity a free body keeps while it turns, its angular momentum; and the equations Euler{{index:Euler, Leonhard}} found in the 1750s for a body turning in space, which show that of the three axes about which a rigid body can spin steadily, the axis of middle inertia is unstable. The engine at this tier turns bodies in a plane, by one angle (A6.5), and the chapter says at each step where the plane suffices and where it fails. It closes on the most familiar consequence of a torque from far away, the Moon's face, which stays turned toward the Earth.

The argument is in logical order: torque, the moment of inertia, angular momentum, the stepping of a turn, the inertia tensor, free rotation, and the locked face. The history enters where it carries the argument: Archimedes's{{index:Archimedes}} lever, Segner's{{index:Segner, Johann Andreas}} and Euler's{{index:Euler, Leonhard}} principal axes, Poinsot's{{index:Poinsot, Louis}} picture of free rotation, a satellite that turned over in 1958, and the Moon's libration measured by laser.

## The torque of a force applied off the centre {#sec:torque}

A body with extent can be pushed at a point away from its centre of mass, and such a push does two things. It moves the centre of mass as any force does, at the acceleration F/m of {{ref:ch:4}}. And it turns the body. A door pushed at its handle swings; the same push at the hinge does nothing to its turning. The measure of the turning effect is the *torque*,{{define:torque}} the cross product of the point's offset r from the centre with the force:

τ = r × F.  {#eq:torque}

In a plane the cross product of r = (r_x, r_y) and F = (F_x, F_y) is one number,

r × F = r_x F_y − r_y F_x = |r| |F| sin φ,  {#eq:cross-plane}

with φ the angle from r to F, measured counterclockwise. It is the signed area of the parallelogram the two vectors span, positive when F would turn the body counterclockwise. The factor |r| sin φ is the *lever arm*, the distance from the centre to the line along which the force acts, so the torque is the force times its lever arm, and a force whose line passes through the centre has none. {{ref:fig:lever}} works one case.

::: figure lever
{{svg:ch10.torque_of_a_push}}
A force applied off the centre turns the body by its torque, the force times the distance from the centre to its line. A board is pushed at r = (0.6, 0.2) m from its centre of mass by F = (4, 8) N. The engine's cross product gives τ = 0.6 × 8 − 0.2 × 4 = 4 N m, counterclockwise; the same number is |F| = 8.944 N times the lever arm, 0.4472 m (green), the perpendicular from the centre to the force's line (dashed).
:::

The lever is the oldest statement of the law. Archimedes{{index:Archimedes}} proved, in the first book of *On the Equilibrium of Planes*, that two weights balance at distances from the fulcrum inversely proportional to the weights,[@archimedes-planes, bk. 1, props. 6–7] {{chronology:archimedes-lever}} which in the language of equation {{ref:eq:torque}} says that the two torques about the fulcrum are equal and opposite. A balance in equilibrium is a body on which the net torque is zero. The modern statement adds what Archimedes did not need: when the torques fail to balance, the body turns, and the rate at which its turning changes is set by the net torque.

A torque has the units of a force times a length, the newton metre, which is also the unit of energy: 1 N m = 1 J = 1 kg m²/s². The units algebra cannot tell the two apart. They differ in the product that makes them, a cross product for a torque and a dot product for a work, and the engine writes a torque in N m (A6.1). An angle, in radians, is a ratio of two lengths and carries no unit, so an angular velocity is measured in rad/s, written 1/s by the units algebra, and an angular acceleration in rad/s².

The cross product entered the engine here and nowhere earlier, as a logged re-opening of Tier 1's vectors: no earlier tier needed it. The engine works it with each of its two products' rounding counted, and refuses the cross product of two vectors of three axes, which is a vector, until a tier turns bodies in three dimensions.

## The moment of inertia {#sec:inertia}

A body resists a change of its turning as it resists a change of its motion, and the measure of the resistance depends on where its mass lies. Take a body as many small masses m_i, each at the distance ρ_i from an axis through the centre of mass, and turn it about that axis at the *angular velocity*{{define:angular velocity}} ω, the rate of change of its angle, dθ/dt. Each mass moves on a circle at the speed ρ_i ω, at right angles to its offset, and a torque that changes ω by dω changes each speed by ρ_i dω. Newton's second law for each mass, with the forces between the masses holding the shape, and the torques of those inner forces cancelling in pairs (a point {{ref:sec:momentum}} returns to), gives

τ = Σ m_i ρ_i² dω/dt = I α,  I = Σ m_i ρ_i²,  {#eq:inertia}

where α = dω/dt is the angular acceleration and I the *moment of inertia*{{define:moment of inertia}} about the axis (A6.2, A6.4). Equation {{ref:eq:inertia}} is the rotational twin of F = m a. Its mass is weighted by the square of the distance from the axis, so the same mass far out resists turning far more than near the centre.

For mass spread evenly over a shape the sum becomes an integral, and four shapes serve the engine. A thin rod of mass m and length L, its mass m/L per unit length, about its middle:

I_rod = ∫_{−L/2}^{L/2} (m/L) x² dx = m L²/12.  {#eq:rod}

A flat box of width w and height h is a stack of rods across, each about the axis at the distance y; adding the rods' own m L²/12 to the y² of each, as the parallel-axis theorem below allows, gives

I_box = m (w² + h²)/12,  {#eq:box}

and the rod is the box of height zero. A flat disc of radius R is a set of rings, the ring at radius ρ of mass 2πρ dρ m/(πR²):

I_disc = ∫_0^R (2m ρ/R²) ρ² dρ = ½ m R².  {#eq:disc}

A dumbbell, two lumps of m/2 at the ends of a massless rod of length L, has I = 2 (m/2)(L/2)² = m L²/4, the largest of the four for its length: all its mass lies as far out as it can.

About an axis parallel to one through the centre of mass, at the distance d from it, the moment of inertia is

I_d = I + m d²,  {#eq:parallel-axis}

the *parallel-axis theorem*. We can prove it in one line. Each mass's offset from the new axis is its offset ρ_i from the centre plus d, so Σ m_i |ρ_i + d|² = Σ m_i ρ_i² + 2 d · Σ m_i ρ_i + m d², and the middle sum is zero because the centre of mass is the place about which the mass-weighted offsets sum to zero. A rod about its end has I = m L²/12 + m (L/2)² = m L²/3.

::: example rod-release A rod released level from one end
A uniform rod 1.2 m long, held level by a pin at one end and let go, starts to fall by turning about the pin. The question is its angular acceleration at the instant of release, and how fast its free end then accelerates downward.

The strategy is to take torques about the pin, where the pin's own force has no lever arm. The rod's weight m g acts at its centre, L/2 from the pin, at right angles to the rod: τ = m g L/2. Its moment of inertia about the pin is m L²/3 by equation {{ref:eq:parallel-axis}}.

Then α = τ / I = (m g L/2)/(m L²/3) = 3g/(2L), and the mass cancels. With the Earth's pull at its surface, g = 9.820 m/s² as the engine's `set_planet("earth")` gives it, α = 3 × 9.820/(2 × 1.2) = 12.275 rad/s². The free end, L from the pin, accelerates downward at α L = 3g/2 = 14.73 m/s².

The result signifies that a point of a rigid body can fall faster than a body falling freely. The end of the rod is pulled down by the rod as well as by its own weight. A coin laid on the end of the rod is left behind at the instant of release. The engine's tests check the 3g/2L at release; holding the pin through the swing is a constraint, which waits for {{ref:ch:12}}.
:::

One torque on three bodies of one mass shows how much the shape matters. [One torque, three shapes](preset:ONE_TORQUE_THREE_SHAPES) applies 1 N m to a disc, a square and a rod of 6 kg each, and {{ref:fig:shapes}} draws their spins.

::: figure shapes
{{svg:ch10.one_torque_three_shapes}}
One torque turns three shapes of one mass at three rates, because their moments of inertia differ. Under 1 N m for 2 s the rod (I = 0.5 kg m²) reaches 4 rad/s, the disc of radius 0.5 m (0.75 kg m²) 2.667 rad/s and the square of side 1 m (1 kg m²) 2 rad/s. Each spin is the engine's closed form, ω = α t with α = τ/I; at 2 s each body has the same angular momentum, I ω = τ t = 2 kg m²/s.
:::

{{ref:fig:spin-applet}} lets the reader choose the shape, its mass and size, and the torque.

::: figure spin-applet
{{applet:ch10.spin_up}}
A torque spins a body up at the rate the shape allows, and the work the torque does is the body's rotational energy; choose a shape, its mass and size, a torque and a time, and play the run. The readout gives the moment of inertia, the angular acceleration, the spin and the angle after the time, each with its range, the angular momentum τ t, and ½ I ω² beside the work τ θ. Doubling the size of any shape quadruples I and quarters α.
:::

The applet's last line is the rotational form of the work-energy theorem of {{ref:ch:5}}. A torque that turns a body through dθ does the work τ dθ, the force at each point times the distance it moves along the circle, and integrated from rest under a constant torque it gives τ θ = τ (½ α t²) = ½ I (α t)² = ½ I ω², the *rotational kinetic energy*. A body that moves and turns has the kinetic energy ½ m v² + ½ I ω², the first term for its centre of mass and the second for its turning about it (A6.7).

## Angular momentum, kept by space the same in every direction {#sec:momentum}

A single mass m at the place r with the velocity v has the *angular momentum*{{define:angular momentum}} about the origin

ℓ = r × m v,  {#eq:angular-momentum}

and its rate of change is the torque of the force on it. We differentiate: dℓ/dt = v × m v + r × m a = r × F, since the cross product of a vector with itself is zero. For a body of many masses, the force on each is the outside force on it plus the forces of the others, and

dL/dt = Σ r_i × F_i^{out} + Σ_{i<j} (r_i − r_j) × F_{ij},  {#eq:torque-law}

where F_{ij} is the force of mass j on mass i and the third law gives F_{ji} = −F_{ij}. The second sum vanishes when each inner force acts along the line joining the pair, which is the strong form of the third law. Then the rate of change of the total angular momentum is the outside torque alone, and with no outside torque the angular momentum is kept.

The strong form is a statement about space. A force between two bodies that depends only on their separation, through a potential U(|r_i − r_j|), points along the line joining them, because the gradient of a function of the distance alone points along the line of the distance. That is the case exactly when the law of the force is unchanged by turning the pair to any direction: space is *isotropic*, the same in every direction. {{ref:ch:6}} found the conservation of momentum in space the same at every place; this is its rotational twin, and the second instance of Noether's{{index:Noether, Emmy}} theorem, which {{ref:ch:16}} states whole. {{ref:ch:3}} showed a space in which isotropy fails, the taxicab space of the Manhattan metric, and there the conservation fails with it.

::: example taxicab-torque A pair that turns itself in taxicab space
Two bodies attract by a force derived from a potential of their taxicab distance, U = f(|Δx| + |Δy|). The question is whether the pair's angular momentum is kept.

The strategy is to find the direction of the force and test equation {{ref:eq:torque-law}}. Put body j at the origin and body i at Δ = (1, 2) m. The gradient of f(|Δx| + |Δy|) with respect to i's place is f′ × (sign Δx, sign Δy) = f′ (1, 1), so the force on i is −f′ (1, 1), along the diagonal and off the line (1, 2) joining the pair.

The inner torque is (r_i − r_j) × F_{ij} = (1, 2) × (−f′, −f′) = −f′ (1 × 1 − 2 × 1) = f′, which is nonzero for any attracting f. The pair, with no outside torque, spins itself up. In a taxicab universe a skater who pulls in her arms changes her angular momentum, and there is no law of the conservation of angular momentum to explain a spinning planet.
:::

For a rigid body the angular momentum about a point P splits as the motion did. With r_i = x + ρ_i, x the centre of mass, the cross terms vanish because Σ m_i ρ_i = 0, and

L_P = (x − P) × m v + I ω,  {#eq:split}

an orbital part, the centre's angular momentum as a single mass, and a spin part, I ω in a plane (A6.7). In [A wheel keeps its spin](preset:SPINNING_WHEEL) a 2 kg disc of radius 0.5 m, I = 0.25 kg m², turns at 3 rad/s with no torque, and its angular momentum, 0.75 kg m²/s, is the same at every step; in 5 s it turns through 15 rad, with a range of 2 × 10⁻¹³ rad from rounding alone. A torque for a time changes the angular momentum by the torque times the time, the angular impulse: in [A motor spins a wheel](preset:MOTOR_SPINS_A_WHEEL) 5 N m for 2 s gives a wheel of 0.5 kg m² the angular momentum 10 kg m²/s and the spin 20 rad/s, and in [A braked flywheel](preset:BRAKED_FLYWHEEL) a 20 kg flywheel of radius 0.3 m, I = 0.9 kg m², turning at 50 rad/s, is stopped by 9 N m in I ω / τ = 45/9 = 5 s.

Equation {{ref:eq:split}} answers Tier 5's question about the asteroid of two lumps passing a planet. A fixed planet pulls each lump toward its centre, so every force on the body has zero torque about that centre, and the body's angular momentum about it, orbit and spin together, is kept: the spin the planet gives the body comes out of its orbit. The engine runs a dumbbell of 2 × 10⁹ kg, two lumps 100 m apart, at 45° to the line to a planet 10 000 km away; after 600 s its spin is surely below zero, turned toward the line, and its angular momentum about the planet agrees with its start.

## Turning in steps, and the calculator that checks them {#sec:stepping}

Under a constant torque the turning has a closed form, and it is Galileo's{{index:Galilei, Galileo}} law of {{ref:ch:2}} with new letters:

ω(t) = ω₀ + α t,  θ(t) = θ₀ + ω₀ t + ½ α t².  {#eq:spin-closed}

The engine's calculator for turning, `Spin`, evaluates equation {{ref:eq:spin-closed}} with its ranges, begun again at every change of torque and every edit by hand (A6.11). Each step turns the body as Tier 0 moved it (A6.4): forward Euler by θ ← θ + ω dt, then ω ← ω + α dt, leaving out ½ α dt² of angle in each step, which it declares; velocity Verlet by θ ← θ + ω dt + ½ α dt², exact under a constant torque. After every step the simulated angle and spin must agree with the calculator's, or the step fails. In the motor's run, stepped by forward Euler every 1 ms, the angle after 2 s is 19.99 ± 0.01 rad beside the calculator's 20 rad, the lag ½ α t dt = ½ × 10 × 2 × 0.001 = 0.01 rad of equation {{ref:eq:2/euler-lag}} carried over to angles; under velocity Verlet it is 20 rad with a range from rounding alone. The braked flywheel, stepped by Euler{{index:Euler, Leonhard}} at 1 ms, gives 123.773 ± 0.023 rad at 4.5 s against the exact 50 × 4.5 − 5 × 4.5² = 123.75 rad: the range holds the true angle at its edge, as Euler's declared ranges do under a constant acceleration.

A body that moves and turns moves its centre under the net force and turns about the centre under the net torque about it, and the two motions run independently whenever the torque does not depend on the place. [A spinning baton thrown up](preset:SPINNING_BATON) shows it: a baton thrown at (2, 9.8) m/s in a uniform field, spinning twice a second, has its centre back at its starting height after 2 s on the parabola of {{ref:ch:3}}, and has turned through 8π = 25.132 rad at a steady rate. A uniform field pulls each part of a body in proportion to its mass, so its pull acts as if at the centre of mass and gives no torque about it. A pull that varies across the body does give a torque, and {{ref:sec:moon}} follows it.

## The inertia tensor {#sec:tensor}

In three dimensions the angular velocity is a vector ω, along the axis of turning with the length of the rate, and the velocity of a mass at the offset ρ from the centre is ω × ρ. The angular momentum about the centre is then

L = Σ m_i ρ_i × (ω × ρ_i) = Σ m_i (|ρ_i|² ω − (ρ_i · ω) ρ_i),  {#eq:L-triple}

by the identity a × (b × c) = b (a · c) − c (a · b). Equation {{ref:eq:L-triple}} is linear in ω, so it is a matrix times ω, L = I ω, with the components

I_{ab} = Σ m_i (|ρ_i|² δ_{ab} − ρ_{i,a} ρ_{i,b}),  {#eq:tensor}

where a and b run over the three axes and δ_{ab} is 1 when a = b and 0 otherwise. The matrix I is the *inertia tensor*{{define:inertia tensor}} of the body about its centre of mass. Its diagonal entries are the moments of inertia about the three axes, I_{zz} = Σ m (x² + y²) among them; the entries off the diagonal, −Σ m x y and its kin, are the products of inertia. The rotational kinetic energy is ½ Σ m |ω × ρ|² = ½ ω · I ω.

The tensor is symmetric, I_{ab} = I_{ba}, and a symmetric real matrix has three real eigenvalues with three mutually perpendicular eigenvectors. Along an eigenvector the angular momentum is parallel to the angular velocity: L = I_k ω. These three directions are the body's *principal axes*,{{define:principal axis}} and the eigenvalues I₁ ≤ I₂ ≤ I₃ are its principal moments. In the frame of the principal axes the tensor is diagonal, L = (I₁ ω₁, I₂ ω₂, I₃ ω₃), and the energy is ½ (I₁ ω₁² + I₂ ω₂² + I₃ ω₃²). Johann Andreas Segner{{index:Segner, Johann Andreas}} showed in 1755 that every body has at least three axes about which it can turn freely, and Euler{{index:Euler, Leonhard}}, who saw that they pass through the centre of mass, made them the frame of his theory of the rigid body in the *Theoria motus corporum solidorum seu rigidorum* of 1765.[@segner1755specimen; @euler1765theoria, tract. on rigid bodies, chap. 5] {{chronology:segner1755}}{{chronology:euler1765}}

Off a principal axis, L and ω point in different directions. A thin rod spun about an axis through its centre at 45° to its length has its angular momentum at right angles to the rod, by equation {{ref:eq:L-triple}}, since every ρ_i lies along the rod; the angular momentum is tilted 45° from the axis of spin, and turning with the rod it sweeps round that axis. Keeping such an axis fixed needs a torque from the bearings that turns L round with the body, which is why an unbalanced wheel shakes its axle.

The engine's planar body is a case of equation {{ref:eq:tensor}}. A flat body in the plane z = 0, turning about the z axis, has every ρ_{i,z} = 0, so I_{xz} = I_{yz} = 0 and the angular momentum (0, 0, I_{zz} ω) lies along the axis of turning: the z axis is a principal axis, and one number, I = I_{zz}, governs the turning. The engine's bodies are such bodies (A6.5). The four shapes of {{ref:sec:inertia}} are their I_{zz}; a disc's I_{zz} = ½ m R² is the sum of its two moments about diameters, ¼ m R² each, which is the perpendicular-axis theorem for a flat body, I_{zz} = I_{xx} + I_{yy}. The planar model is exact for a flat body turning in its plane. It cannot describe Toutatis, whose axis of turning wanders through the body, and the next section shows why.

## Euler's equations and the intermediate axis {#sec:euler}

Newton's law for turning, dL/dt = τ, holds in an inertial frame. The tensor is simplest in the body's own frame, which turns. The rate of change of any vector A seen from the inertial frame is its rate seen from a frame turning at ω, plus ω × A, the change that comes from the frame's turning alone. For the angular momentum in the principal frame, with no torque:

dL/dt|_{body} + ω × L = 0.  {#eq:euler-vector}

Written in components with L_k = I_k ω_k, this is

I₁ dω₁/dt = (I₂ − I₃) ω₂ ω₃,  I₂ dω₂/dt = (I₃ − I₁) ω₃ ω₁,  I₃ dω₃/dt = (I₁ − I₂) ω₁ ω₂,  {#eq:euler-equations}

Euler's{{index:Euler, Leonhard}} equations for a free rigid body, published in the Berlin *Mémoires* in 1765.[@euler1765mouvement] A spin about any one principal axis, with the other two rates zero, makes every right-hand side zero, and the spin goes on unchanged. Whether it lasts when disturbed is the question of stability.

We can answer it by a small disturbance. Let the body spin at Ω about axis 1, and let ω₂ and ω₃ be small. Keeping terms of first order in the small rates, the first equation leaves ω₁ = Ω, and the other two become

I₂ dω₂/dt = (I₃ − I₁) Ω ω₃,  I₃ dω₃/dt = (I₁ − I₂) Ω ω₂.  {#eq:euler-linear}

Differentiating the first and putting in the second gives

d²ω₂/dt² = Ω² (I₃ − I₁)(I₁ − I₂) / (I₂ I₃) ω₂.  {#eq:euler-stability}

When axis 1 has the least moment, I₁ − I₂ < 0 and I₃ − I₁ > 0, so the coefficient is negative and ω₂ oscillates: the disturbance stays small, and the spin is stable. The same holds for axis 3, the greatest moment, with the roles exchanged. For a spin about axis 2, the intermediate one, the coefficient becomes Ω² (I₁ − I₂)(I₂ − I₃)/(I₁ I₃), a product of a negative and a negative over a positive, and the disturbance grows as e^{λt} with

λ = Ω √((I₂ − I₁)(I₃ − I₂) / (I₁ I₃)).  {#eq:euler-growth}

For moments in the ratio 1 : 2 : 3, λ = Ω/√3: a disturbance a thousandth of the spin grows a thousandfold within about 12 radians of turning, two turns. A tennis racket thrown up spinning about the axis that lies in the plane of its strings and across the handle, its intermediate axis, comes down having flipped its face.

Two conserved quantities give the whole picture, as Louis Poinsot{{index:Poinsot, Louis}} showed in 1834.[@poinsot1834theorie] {{chronology:poinsot1834}} With no torque the angular momentum is fixed in space, so its length is fixed, and the energy is kept:

L₁² + L₂² + L₃² = |L|²,  L₁²/I₁ + L₂²/I₂ + L₃²/I₃ = 2E.  {#eq:poinsot}

Seen from the body, the tip of L moves on a sphere and on an ellipsoid at once, so it runs along the curves where the two meet, the *polhodes*. {{ref:fig:poinsot}} draws them. About the axes of least and greatest moment the curves are small closed loops: a slightly disturbed spin stays near its axis. Through the intermediate axis runs a pair of great circles, the separatrix, and a spin started near that axis is carried far along it before it returns: the flip.

::: figure poinsot
{{svg:ch10.poinsot_curves}}
Seen from the body, the angular momentum of a free rigid body runs along the curves where its sphere of fixed length meets its ellipsoid of fixed energy, and the curves circle the axes of least and greatest moment and pass through the intermediate one. The moments are 1, 2 and 3 kg m², |L| is 1; the blue loops have energies between L²/(2I₂) and L²/(2I₁), the green ones between L²/(2I₃) and L²/(2I₂), and the pink great circles, the separatrix, have exactly L²/(2I₂). A construction from equation {{ref:eq:poinsot}}; the engine turns bodies in a plane, and this figure draws no run of it.
:::

Toutatis lies on one of the blue loops. Its spin about its long axis, the axis of least moment, is far from steady, but its angular momentum circles that axis as seen from the body and stays near it, and the two periods Hudson{{index:Hudson, R. Scott}} and Ostro{{index:Ostro, Steven J.}} measured, 5.41 and 7.35 days, are the period of the angle about the long axis and the period of the long axis about L.[@hudson1995toutatis] A body in such a state is said to be in *non-principal-axis rotation*, and a body of rock left alone keeps it for a long time, because only the slow flexing of its material, as it turns, dissipates the energy that would carry it to a steady spin.

The energy decides the end of such a state. For a given angular momentum, the energy of a steady spin about axis k is L²/(2I_k), least about the axis of greatest moment. A body that loses energy while its angular momentum is kept must therefore finish turning about its axis of greatest moment. The first American satellite showed it. Explorer 1, launched on 31 January 1958, a long cylinder with four flexible wire antennas, was set spinning about its long axis, the axis of least moment. Soon after launch its signals showed that it had gone over into a tumble, end over end. Ronald Bracewell{{index:Bracewell, Ronald N.}} and Owen Garriott{{index:Garriott, Owen K.}} explained the change that year: the flexing antennas dissipated energy, and the body moved to the spin of least energy at its angular momentum, about its greatest axis.[@bracewell1958rotation] {{experiment:explorer1958}}{{chronology:explorer1958}}

The engine at Tier 6 has none of this. Its bodies turn in a plane about a principal axis, and the intermediate axis does not arise (A6.5). The planar engine is enough for the questions of this part of the book, the turning of flat bodies under torques and at contacts. A scene that needs a body turning in space, a top or a tumbling asteroid, will re-open the tier: the orientation then needs three numbers, or a unit quaternion, in place of one angle, and Euler's{{index:Euler, Leonhard}} equations in place of equation {{ref:eq:spin-closed}}.

## The Moon's locked face {#sec:moon}

The Moon turns once on its axis in the time it takes to go once round the Earth, a sidereal month of 27.3217 days, and so keeps the same face toward the Earth.[@williams-moonfacts] The coincidence is too exact to be chance. The Paris Academy set the question of the Moon's libration for its prize of 1764, and Lagrange{{index:Lagrange, Joseph-Louis}} won it with the first account of the locked face from the laws of motion: the Earth's pull, varying across the Moon, gives a torque that holds the Moon's long axis toward the Earth.[@lagrange1764libration] {{chronology:lagrange1764}} The engine can follow that torque on its simplest body.

We take a dumbbell of two lumps of m/2 at the ends of a rod of length L = 2s, its centre on a circular orbit of radius r about a planet of mass M, and φ the angle between the dumbbell and the line from the planet. Put the planet at the origin and the centre at R = (r, 0); the lumps sit at d = ±s (cos φ, sin φ) from the centre. Each lump is pulled with the force −G M (m/2)(R + d)/|R + d|³, and its torque about the centre is d × that force. Since d × d = 0, only d × R = −d_y r survives, so

τ = −(G M m/2) Σ_± (d × R)/|R + d|³.  {#eq:tidal-sum}

To first order in s/r, |R + d|⁻³ = r⁻³ (1 − 3 R · d / r²) = r⁻³ (1 ∓ 3 s cos φ / r). The lump at +d has d × R = −s r sin φ and the lump at −d has +s r sin φ, so the sum is −s r sin φ (1 − 3s cos φ/r) + s r sin φ (1 + 3s cos φ/r) = 6 s² sin φ cos φ, and

τ = −3 (G M / r³) m s² sin φ cos φ = −(3/2) (G M / r³) I sin 2φ,  {#eq:tidal-torque}

with I = m s² = m L²/4. The torque is zero when the dumbbell points at the planet, and turns it back toward that line when it strays: the long axis is held. On a circular orbit the line to the planet turns at the steady rate n, with n² = G M / r³ by Kepler's{{index:Kepler, Johannes}} third law in the form of {{ref:ch:7}}, so φ, the angle from that turning line, obeys

d²φ/dt² = −(3/2) n² sin 2φ.  {#eq:libration}

This is a pendulum in the angle 2φ. For small swings sin 2φ ≈ 2φ and the dumbbell oscillates about the line at the rate √3 n, the period of the orbit divided by √3. The oscillation is a *libration*.{{define:libration}}

The engine runs it. A dumbbell 10 km long on a circular orbit of 10 000 km about a planet of 6 × 10²⁴ kg, turning at the orbit's rate and tilted 10° from the line to the planet, is stepped by the engine's `Tumbling`, velocity Verlet in place and angle together with its error estimated from a run at half the step (A6.8). {{ref:fig:libration}} draws the run.

::: figure libration
{{svg:ch10.libration}}
A dumbbell in orbit keeps its long axis near the line to the planet and swings about it at √3 times the rate of the orbit. Left: the angle φ between the long axis and the line to the planet, from the engine's Tumbling run every 120 s with its range (blue), beside 10° cos(√3 n t), the small-swing law of equation {{ref:eq:libration}} (pink, dashed). The orbit takes 9929 s and the small swing 5732 s; the run returns to its greatest tilt at 5774 s, the pendulum's longer period at an amplitude of 20° in 2φ, 5776 s. The range is 1.19° at 15 000 s. Right: the orbit seen from above, the dumbbell drawn far larger than its size at every seventh step.
:::

The dumbbell is 10 km long, and the choice has a numerical reason. Each lump's own torque about the centre is s F sin φ, with F its pull; the tidal torque, equation {{ref:eq:tidal-torque}}, is smaller by the factor 6 s cos φ / r, which is 3 × 10⁻³ for the 10 km body and 3 × 10⁻⁵ for Tier 5's asteroid 100 m long. The engine adds the two lumps' torques with their ranges, and each range, a few parts in 10⁵ of the torque from the ranges the pull carries, is as large as the whole tidal torque of the 100 m body. Its run is correct and its ranges, honest, are as wide as the effect. The 10 km body makes the effect a hundred times larger than its ranges.

For the Moon, a body of three unequal moments A < B < C, the same calculation, done for a mass spread through a volume, gives equation {{ref:eq:libration}} with the factor γ = (B − A)/C: d²φ/dt² = −(3/2) n² γ sin 2φ. A dumbbell, whose moment about its own long axis is zero, has γ = 1. The Moon is nearly round, and lunar laser ranging, the timing of laser pulses returned by the reflectors left on its surface since 1969, measures its libration and from it γ = (227.7317 ± 0.0042) × 10⁻⁶.[@williams2014grail, 1553] {{experiment:llr-moon-gamma}} The small-swing period of the free libration of a rigid Moon on a circular orbit is then the month divided by √(3γ):

T_{free} = 27.3217 d / √(3 × 227.7317 × 10⁻⁶) = 1045.29 ± 0.01 d.  {#eq:moon-free}

The free libration has been measured in the same laser data: Rambaux{{index:Rambaux, N.}} and Williams{{index:Williams, James G.}} found its period to be 1056.13 days in the librations of the DE421 ephemeris, which is fitted to those data.[@rambaux2011librations; @williams2008llr, 112] {{experiment:llr-free-libration}} The simple model lies 10.8 days short, more than a thousand σ by the uncertainty γ gives it. That uncertainty is the fit's own and leaves out the moment assumed for the Moon's fluid core, which moved γ by 0.09 × 10⁻⁶ between two parallel solutions of the laser data;[@williams2014grail, 1572] taken as γ's σ, it still puts the gap near 50σ. Either way it is a disagreement by the book's 5σ threshold (statistical, with the σ of γ alone; the paper gives no uncertainty for the measured period, which would widen the margin), and the fault lies in the model. The model leaves out what the derivation set aside: the Moon's orbit is an ellipse of eccentricity 0.055,[@williams-moonfacts] which changes the mean torque by terms of order e² = 0.003, and the Sun's pull disturbs the orbit itself. The model captures the physics of the locked face and misses the measured period by one per cent, and the gap is the size of the effects it leaves out.

Two further facts complete the picture. The Moon's moments are close to those of a uniform ball: the mean moment of inertia of the solid Moon is I/(M R²) = 0.392728 ± 0.000012, against 0.4 for a uniform ball, which says that the Moon's density rises only a little toward its centre.[@williams2014grail, 1556] {{experiment:grail-moment}} And the torque of equation {{ref:eq:tidal-torque}} holds a face that is already nearly locked; it cannot bring a fast spinner to rest. A rigid dumbbell spun faster than the swing of equation {{ref:eq:libration}} can contain keeps spinning, its energy kept, as a pendulum swung over the top keeps going round. The lock needs a loss of energy, and the Moon's came from the tides the Earth raised in it, which flexed it at every turn and turned the motion into heat until its spin matched its orbit, as Explorer 1's antennas did for its spin. A rigid body in the engine flexes nowhere and dissipates nothing, so it can librate but never lock.

## What rotation establishes {#sec:rotation-conclusion}

A force applied off the centre turns a body by its torque, the force times its lever arm, and the body resists the turning by its moment of inertia, its mass weighted by the square of the distance from the axis. Torque over the moment of inertia is the angular acceleration, and the turning under a constant torque is Galileo's{{index:Galilei, Galileo}} law again, which the engine steps, declares and checks as it did the fall. A body with no torque on it keeps its angular momentum, because space is the same in every direction; in taxicab space a pair spins itself up. In three dimensions the moment of inertia is a tensor with three principal axes, and Euler's{{index:Euler, Leonhard}} equations show that a free body spins steadily about the axes of least and greatest moment and tumbles away from the axis between them, which is the state Toutatis is in and the state energy loss carries a body out of. A pull that varies across a body turns it toward the line to the puller and holds it there: the dumbbell swings about that line at √3 times its orbital rate, and the Moon, a rigid body of nearly equal moments, at a rate the laser measurements confirm to one per cent.

Every body of this chapter is rigid: its parts keep their distances, and a torque applied anywhere turns the whole at once. When two such bodies meet, the push at the point where they touch must be found, and it acts on the whole of each body at the instant of contact. {{ref:ch:11}} finds where two shapes touch and what impulse at that point sends them apart, and names what the rigid body costs: a push that crosses a body in no time at all.

## Problems

::: problem lever-arm conceptual
A wrench is pushed at its end with a force of 50 N, once at right angles to the handle and once at 30° to it. Explain why the second push turns the bolt with half the torque, using both forms of equation {{ref:eq:cross-plane}}.
::: shows
The torque |r| |F| sin φ, with sin 90° = 1 and sin 30° = ½; and the same as the force times the lever arm, the distance from the bolt to the force's line, which halves.
:::

::: problem ice-skater conceptual
A skater turning with no torque pulls in her arms. Explain, from equation {{ref:eq:split}} and the energy ½ I ω², why her spin rises and where the extra rotational energy comes from.
::: shows
I ω kept while I falls, so ω rises in proportion; ½ I ω² = L²/(2I) rises, the difference being the work her muscles do pulling her arms inward against their tendency to move outward.
:::

::: problem planar-principal conceptual
Explain why the engine's single angle describes a flat body turning in its own plane exactly, and why it cannot describe a flat body turning about an axis that lies in its plane at 45° to its edges.
::: shows
For a flat body in z = 0, I_{xz} = I_{yz} = 0 makes z a principal axis, so L stays along the axis of turning; about an axis in the plane at 45°, the product of inertia is nonzero in general (for a rectangle that is no square), L leaves the axis, and the axis moves through the body.
:::

::: problem box-inertia derivation
Derive I = m (w² + h²)/12 for a flat box by integrating over its area, and use it with the parallel-axis theorem to find the moment of a 1 m square of 6 kg about one corner.
::: shows
∫∫ (x² + y²) (m/wh) dx dy over the box, giving m w²/12 + m h²/12; then I + m d² with d² = ½ m², 1 + 6 × 0.5 = 4 kg m².
:::

::: problem euler-derive derivation
Derive the second of Euler's equations {{ref:eq:euler-equations}} from equation {{ref:eq:euler-vector}}, and show from all three that the energy ½ Σ I_k ω_k² and the length of L are kept.
::: shows
The y component of ω × L, ω₃ I₁ ω₁ − ω₁ I₃ ω₃; and the time derivatives Σ I_k ω_k dω_k/dt and Σ I_k² ω_k dω_k/dt, each a sum of three terms that cancel in pairs.
:::

::: problem tidal-derive derivation
Repeat the derivation of equation {{ref:eq:tidal-torque}} keeping the next order in s/r, and show that the correction to the torque is of relative size (s/r)².
::: shows
The expansion of |R + d|⁻³ to second order; the second-order terms of the two lumps add with the same sign in the factor multiplying d × R, which changes sign between the lumps, so their contribution to the sum cancels, and the first correction to the sum is of order s⁴/r⁵, relative (s/r)².
:::

::: problem toutatis-ellipsoid estimate
A uniform ellipsoid of semi-axes a, b, c has principal moments m (b² + c²)/5, m (c² + a²)/5 and m (a² + b²)/5. Treat Toutatis as such an ellipsoid of 4.60 by 2.40 by 1.92 km and find its moments in proportion to the greatest. Which axis is the intermediate one, and what is the growth rate λ of equation {{ref:eq:euler-growth}} for a spin of one turn in 5.41 days about it?
::: shows
Semi-axes 2.30, 1.20, 0.96 km; moments in the ratio 0.351 : 0.923 : 1, the long axis least; the intermediate axis is the middle one of the body's width; λ = Ω √((0.923 − 0.351)(1 − 0.923)/(0.351 × 1)) = 0.354 Ω, with Ω = 2π/5.41 d.
:::

::: problem moon-gamma estimate
From equation {{ref:eq:moon-free}}, find the γ that would make the simple model's free libration period equal the measured 1056.13 days, and say by how many σ it differs from the measured γ.
::: shows
γ = 1/(3 (1056.13/27.3217)²) = 223.1 × 10⁻⁶, which differs from (227.7317 ± 0.0042) × 10⁻⁶ by about 1.1 × 10³σ, so that the difference lies in the simple model.
:::

::: problem braked-euler computational
Load [A braked flywheel](preset:BRAKED_FLYWHEEL) and run it under forward Euler at dt = 1 ms and at 0.5 ms. Read the angle at 4.5 s each time, and check the range against ½ |α| t dt.
::: shows
123.773 ± 0.023 rad at 1 ms and about 123.761 ± 0.011 rad at 0.5 ms, each holding 123.75 rad at its edge, the radius ½ × 10 × 4.5 × dt.
:::

::: problem libration-run computational
With the engine's `Tumbling`, run the dumbbell of {{ref:fig:libration}} from tilts of 10°, 30° and 60°, and measure the period of its swing. Compare each with the pendulum's period at the amplitude 2φ₀, and find the tilt beyond which the dumbbell no longer swings back but turns over.
::: shows
Periods that lengthen with the tilt as a pendulum's do at the amplitude 2φ₀: about 5776 s at 10°; and the observation that a dumbbell turning at the orbit's rate never passes 90°, the top of the pendulum in 2φ, so that it turns over only when given a spin of its own beyond the separatrix of equation {{ref:eq:libration}}.
:::

## Further reading

- Archimedes, *On the Equilibrium of Planes*, Book I, Propositions 6 and 7, in *The Works of Archimedes*, edited by T. L. Heath (Cambridge University Press, 1897): the law of the lever.
- L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed. (Pergamon, 1976), §§32–37: the inertia tensor, the equations of motion of a rigid body, Euler's equations and the asymmetrical top, in twenty pages.
- Herbert Goldstein, Charles Poole and John Safko, *Classical Mechanics*, 3rd ed. (Addison-Wesley, 2002), chapter 5: the same with Poinsot's construction drawn.
- R. N. Bracewell and O. K. Garriott, "Rotation of Artificial Earth Satellites", *Nature* 182 (1958), 760–762: the major-axis rule and Explorer 1.
- R. S. Hudson and S. J. Ostro, "Shape and Non-Principal Axis Spin State of Asteroid 4179 Toutatis", *Science* 270 (1995), 84–86.
- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin, Lectures 19, 20 and 21: the moment of inertia, the parallel-axis theorem, angular momentum and torques, with flywheels and neutron stars.
- The engine's own account: Tier 6's notes, `docs/tier_notes/tier6.md`.
