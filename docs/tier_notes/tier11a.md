# Tier 11a: charges, static fields and the Lorentz force

Two pith balls of 1 g hang from one point on threads 0.5 m long. Give each 50 nC and they spread to 7.54988° from the vertical, 0.131389 m apart. Tier 10 cannot say why: it has no charge, and its balls hang straight down. Its second failure is sharper. Two protons leave one place at the same moment with opposite velocities. Every Lagrangian of Tier 10, L = T − U(q), gives both the force −∇U at that place, so both paths bend the same way. In a magnetic field they bend opposite ways ([Tier 10's trigger: opposite curves](preset:OPPOSITE_CURVES)). A force that depends on the velocity has no potential U(q) of the places alone.

This tier adds charge, the field a charge makes, the field a current makes, and the force both fields exert on a moving charge. Every field is the field of the sources where they are now, the instantaneous field of Tier 5's gravitation carried to electromagnetism (A11.8).

## Charge and Coulomb's law

### Two kinds of charge, and a total that is kept

Rubbed amber and rubbed glass attract each other, and two pieces of either repel. So there are two kinds of charge, called positive and negative, and like charges repel. In every process known the total is kept: a charge lost here appears there. A body's charge is a property like its mass, a number of coulombs of either sign (A11.1). Millikan's drops carried whole multiples of one charge, e; the engine lets a charge be any number of coulombs and leaves the quantization to the presets that measure it ([Millikan's drop held still](preset:MILLIKANS_DROP)).

The coulomb is an ampere second, and the ampere is a base dimension beside the metre, the second, the kilogram and the kelvin (A0.41). The derived units follow: a volt is a joule per coulomb, kg m²/(s³ A); a tesla is a newton per coulomb per metre per second, kg/(s² A). The sandbox prints them by name, V and T.

### Why the inverse square

Draw the field of a charge as lines leaving it, their number fixed by the charge. Through a sphere of radius r they spread over 4π r², so their density, the field's strength, falls as 1/r². In symbols, the flux of E through any closed surface S is the charge inside over ε₀,

    ∮_S E · dA = Q_inside / ε₀,

which is Gauss's law, and at each place div E = ρ/ε₀. For a point charge, symmetry makes E radial and equal over the sphere, so E · 4π r² = q/ε₀ and E = q/(4π ε₀ r²). The force on a second charge is Coulomb's law,

    F₁₂ = k q₁ q₂ (x₁ − x₂)/|x₁ − x₂|³,   k = 1/(4π ε₀),

equal and opposite on the two charges and along the line between them (A11.3).

The constants are written once (A11.2). The speed of light c = 299 792 458 m/s and the elementary charge e = 1.602176634 × 10⁻¹⁹ C are exact since 2019. The magnetic constant μ₀ = 1.25663706212(19) × 10⁻⁶ N/A² is measured (CODATA 2018) and carries its range. The engine derives k = (μ₀/4π) c² = 8.9875517923 × 10⁹ N m²/C² and ε₀ = 1/(μ₀ c²) = 8.8541878128 × 10⁻¹² F/m, so that ε₀ μ₀ c² = 1 holds within the ranges.

[Like charges push apart](preset:LIKE_AND_UNLIKE) sets two bodies of 1 kg and +1 μC each 1 m apart. Each feels k q²/r² = 8.98755 mN, and the sandbox reads (8.98755 ± 4.1 × 10⁻¹²) mN on each, opposite. Released, they part. Their Coulomb energy k q²/r = 8.98755 mJ turns kinetic: at 10 s they are 1.728492 m apart, each moving at 6.1546 cm/s, and the kinetic 3.7879 mJ and the Coulomb 5.1997 mJ sum to 8.98755 mJ. Far apart, each would move at √(k q²/m) = 9.4803 cm/s.

### Coulomb's balance, 1785

Coulomb hung a light needle from a fine silver wire, a small pith ball at one end, and brought a second ball to touch it. Both charged, the balls repelled, and he turned the wire's top by a micrometer to push them closer. A twisted wire's torque is proportional to its twist, so the twist measures the force. His three trials with like charges (D11a.1, `simulation/datasets/electrostatics.py`):

| Trial | Separation | Torsion measured | Inverse square, angles as distances | Inverse square, chord and arm |
|---|---|---|---|---|
| 1 | 36° | 36° | 36° (the scale) | 36° (the scale) |
| 2 | 18° | 144° | 144.00° | 145.89° |
| 3 | 8½° | 575½° | 645.76° | 656.34° |

Coulomb read the separation angle as the distance. The balance's geometry gives the chord between the balls, 2 ℓ sin(θ/2), and a torque arm of ℓ cos(θ/2), so under the inverse square the torsion grows as cos(θ/2)/sin²(θ/2). Trial 2 agrees with the law to 1.3%; trial 3 falls 12.3% short of the chord-and-arm prediction. Coulomb compared 575½° with 576°, the torsion the law gives at 9°, and set the shortfall down to charge leaking away during the trial.

The memoir prints no uncertainty. Half a unit of the last digit, ±0.5° on 575½°, would put trial 3 more than a hundred standard deviations from the law: a verdict on the printed digits, which say nothing of the balance's scatter. The dataset holds each trial twice: as printed, a statement with no verdict, and with a σ estimated from the trials' scatter about the chord-and-arm law, its scale fitted to all three (two degrees of freedom left). The logarithmic residuals scatter by 7.24%, so trial 3 carries σ = 41.7° and lies 1.15σ below the fitted law. That σ measures how well three trials share one scale; it cannot test the law, and no verdict is drawn from it (DATA.md, rule 3). A charge kept at 93.64% through trial 3, √(575.5/656.34), brings it into line.

### The null test: a shell with nothing inside

The law's sharpest test is a null one. Inside a uniformly charged shell the field is exactly zero when, and only when, the force falls as 1/r². Take a force 1/r^(2+δ). A point charge's potential is then k q r^(−(1+δ))/(1 + δ). Integrating over a shell of radius R and charge Q, ring by ring, the potential at a distance r < R from the centre is

    φ(r) = k Q [(R + r)^(1−δ) − (R − r)^(1−δ)] / (2 R r (1 + δ)(1 − δ)).

At δ = 0 the bracket is 2r and φ = k Q/R everywhere inside: no field. For a small δ, expand (R ± r)^(1−δ) = (R ± r)(1 − δ ln(R ± r)) to first order. With x = r/R and g(x) = (1 + x) ln(1 + x) − (1 − x) ln(1 − x),

    φ(r) ≈ (k Q/R) (1 − δ g(x)/(2x)) + (terms constant in r),

so the field is E_r = −dφ/dr = (k Q/R²) δ f′(x), f(x) = g(x)/(2x). Since g′(x) = 2 + ln(1 − x²),

    f′(x) = (x g′(x) − g(x)) / (2x²).

At x = ½: g = 1.5 ln 1.5 − 0.5 ln 0.5 = 0.954771, g′ = 2 + ln 0.75 = 1.712318, and f′(½) = (0.856159 − 0.954771)/0.5 = −0.197225. The field at R/2 points inward for δ > 0, of size **0.197225 δ k Q/R²**. Each bound on δ bounds the field:

| Experiment | Bound on \|δ\| | Field at R/2, in k Q/R² |
|---|---|---|
| Cavendish, 1773 | 1/50 | 3.956 × 10⁻³ (exact; the first-order 3.944 × 10⁻³) |
| Maxwell and MacAlister, 1877 | 1/21600 | 9.131 × 10⁻⁶ |
| Plimpton and Lawton, 1936 | 2 × 10⁻⁹ | 3.94 × 10⁻¹⁰ |
| Williams, Faller and Hill, 1971 | δ = (2.7 ± 3.1) × 10⁻¹⁶ | agrees with δ = 0 at 0.87σ |

The plan for this tier gave 5.0 × 10⁻¹⁰ at Plimpton and Lawton's bound; the derivation above gives 0.197225 × 2 × 10⁻⁹ = 3.94 × 10⁻¹⁰, and the closed form, differentiated numerically at δ = 2 × 10⁻⁹, gives 3.943 × 10⁻¹⁰. The plan's figure is corrected here.

[No field inside a charged shell](preset:CAVENDISHS_SHELL) puts a test charge of +1 nC at R/2 inside a shell of +1 μC and radius 0.1 m. It reads a force of (0, 0) N and stays at rest for 1 s. Its evidence rows set δ = 0 beside the three bounds, each "allowed". [A universe where the force falls as 1/r^2.02](preset:COULOMB_EXPONENT_BENT) bends the exponent to Cavendish's bound (A11.18). The scene's bent law is k q (r₀/r)^δ/r², r₀ = 1 m, so the field at R/2 is 3.956 × 10⁻³ × k Q/R² × (r₀/R)^δ = 3.956 × 10⁻³ × 8.98755 × 10⁵ V/m × 1.04713 = 3722.9 V/m. The sandbox reads a push of 3.72295 μN inward, and the probe has moved to 4.81544 cm at 1 s. The evidence rows read "allowed" by Cavendish's bound, at the bound, and "excluded" by Maxwell's (432 times past it) and by Plimpton and Lawton's (10⁷ times). Cavendish's apparatus would have found charge on his inner sphere in such a universe.

δ = 0 has a deeper reading. A photon of mass m_γ would make the potential e^(−r/λ)/r, λ = ħ/(m_γ c), and the solar wind's magnetic field out to Pluto bounds m_γ below 10⁻¹⁸ eV, λ above 1.3 AU (D11a.6, a claim of the Particle Data Group's listing, its source to read). No scene the engine holds sees a departure.

### Gravitation's twin

| | Gravitation (Tier 5) | Electrostatics (Tier 11a) |
|---|---|---|
| Source | mass m, always positive | charge q, either sign |
| Force | −G m₁ m₂ r̂/r² | +k q₁ q₂ r̂/r² |
| Like sources | attract | repel |
| Field | g = −G M r̂/r², in N/kg | E = k Q r̂/r², in N/C |
| Potential | φ = −G M/r, in J/kg | φ = k Q/r, in V |
| Between two protons | G m_p² = 1.867 × 10⁻⁶⁴ N m² | k e² = 2.307 × 10⁻²⁸ N m² |

The two laws share one geometry: a conserved source whose lines spread over a sphere's area. Between two protons the electric force is k e²/(G m_p²) = 1.2356 × 10³⁶ times the gravitational. `coulomb_force` is a near-duplicate of `gravitational_force`, by the spec's rule against a generic inverse-square class before a third such force exists.

Tier 5's environment holds fields with members. The electric interaction is such a field, read per coulomb where gravitation is read per kilogram. Tier 5's `Environment.field_at` summed every field into one vector in m/s², which beside a field in V/m would add a newton per kilogram to a newton per coulomb. Each field now names what it reads, and the environment sums each kind apart (A5.12, a logged re-opening of Tier 5).

[A universe where like charges attract](preset:LIKE_CHARGES_ATTRACT) turns the sign (A11.18). The two +1 μC bodies fall together, and at 6 s are 0.629278 m apart, each moving inward at 7.2765 cm/s: √(k q² (1/r − 1/r₀)/m). They would meet at 8.284 s. In such a universe charge clumps without limit, as mass does in ours; in ours unlike charges pair off and atoms are neutral.

## The field and its potential

E at a place is the force a small test charge at rest there would feel, per coulomb, in V/m. A static E has no curl: its circulation round any loop is the work round the loop, which a static arrangement of charges cannot supply. So E is the negative gradient of a potential, E = −∇φ, φ in volts, and Tier 5's dual numbers give the gradient exactly within its range (A11.5). Fields superpose: the field of two charges is the sum of their fields (A11.4). Maxwell's equations in vacuum are linear, and the domain of superposition ends near the field m_e² c³/(e ħ) = 1.32 × 10¹⁸ V/m, where quantum electrodynamics makes the vacuum respond.

[Lines that leave + and end on −](preset:DIPOLE_FIELD_LINES) sets +1 nC and −1 nC 0.2 m apart. On the axis between them E points from + to −: at the midpoint 2 k q/(0.1 m)² = 1797.51 V/m. The field layers sample E, φ, B and A on a grid (A11.16): a grid of at most 16 cells a side keeps each sample's range, a finer one keeps the middles alone, for drawing, and each sample says which. Field lines are traced from the + charge by fixed steps along E, the midpoint rule, and equipotentials by marching squares across φ: drawing, with no physics claimed of them. Every line that leaves the + charge ends on the − charge or runs off the region drawn, and the equipotentials cross the lines at right angles.

### No trap for a charge

In empty space φ obeys Laplace's equation, ∇²φ = −div E = 0. A function whose Laplacian is zero equals the average of its values on any sphere round a point, so it has no minimum in empty space: a charge among fixed charges sits at a saddle at best (Earnshaw, 1842). At the centre of a square of four like charges, the square's symmetry makes the two curvatures in its plane equal, so φ_xx = φ_yy = −φ_zz/2: the potential curves up equally along every direction in the plane and down across it, twice as steeply.

The plan for this tier placed the saddle in the plane, a probe returning along a side and leaving along a diagonal. The symmetry forbids it: at second order the curvature in the plane is the same in every direction. [No stable trap of charges](preset:EARNSHAWS_SADDLE) is a scene in space. Four fixed corners of +1 μC at (±0.1, ±0.1, 0) m hold two probes of 1 g and +1 nC. The probe moved 1 mm along x reads a force of 6.35413 μN back toward the centre; the probe moved 1 mm along z reads 12.7094 μN away from the plane, twice as hard, as Laplace's equation requires. At 0.6 s the first has swung back to 0.0583 mm, the calculator's 1 mm × cos(2.5207 × 0.6) = 0.0584 mm, and the second has left to 4.304 mm, 1 mm × cosh(3.5650 × 0.6). Matter is stable for reasons this tier lacks: charges in motion, and quantum mechanics.

## Currents and the magnetic field

### A current turns a needle

In 1820 Ørsted saw a compass needle beside a wire swing across the wire's line when a current ran (D11a.7). Biot and Savart found the push on a pole falling as 1/d from a long wire (D11a.8), and Ampère found currents pushing currents (D11a.9). Their summary is the field of a current element I dl,

    dB = (μ₀/4π) I dl × r̂/r²,

at right angles to the element and to the line to the place, falling as the inverse square. Summed along a long straight wire it gives μ₀ I/(2π d) round the wire: Biot and Savart's 1/d from an inverse square law through the geometry of the line. The engine holds a straight segment in closed form, a circular loop by the complete elliptic integrals K and E, computed by the arithmetic-geometric mean with proven ranges (A11.10), a magnet as a point dipole (A11.11) and a slowly moving charge (A11.9). In a flat scene a source lies in the plane and B is the number B_z across it; a source whose field would leave the plane is refused (A11.7).

[Ørsted's needle under a wire](preset:OERSTEDS_NEEDLE) puts a wire of 1.619 A, 200 m long, 0.01905 m (three quarters of an inch) above a needle in a horizontal field of 17 μT, chosen and not the field of Copenhagen in 1820 (D11a.14, unread). The needle lies along the sum of the Earth's field and the wire's, tan δ = B_w/B_h = 0.99985, δ = 44.996°, where Ørsted reports about 45° (D11a.7, no uncertainty printed, so no verdict). At twice and four times the distance the sandbox reads 26.56° and 14.03°: tan δ falls as 1/d. [Biot and Savart's 1/d](preset:WIRE_FIELD_FALLS_AS_ONE_OVER_R) walks seven probes from 1 cm to 0.64 m away from a wire of 200 m and 10 A: B d reads 2.00000 × 10⁻⁶ T m at every one within 2.0 × 10⁻⁵, the wire's finite length (d/100 m)²/2, and for a wire of 1 m the same probes read 0.9998 down to 0.6156 of it, the ends coming into view.

A force on a wire is the force on its moving charges. [Ampère: parallel currents attract](preset:PARALLEL_CURRENTS_ATTRACT) lets a proton move at 1000 m/s with a wire's current of 1000 A at 0.1 m: q v B = 3.20435 × 10⁻¹⁹ N toward the wire, and the same force away from it for a proton against the current. A stream of n protons a metre is a current I₂ = n q v, and the force on a metre of it is I₂ B: μ₀ I₁ I₂/(2π d) for long wires, 2.00000000109 × 10⁻⁷ N/m at 1 A and 1 m with CODATA 2018's μ₀, and for two segments of 1 m 1 m apart 82.8427 nN. Ampère's own measurements were nulls, and the register holds the finding without a figure (D11a.9).

### Lines that close

Every source of B is a current, and the field lines of a current element are circles round its line: they close. So the flux of B through any closed surface is zero, div B = 0 (A11.9). Then B is the curl of a vector potential A, and div B = div curl A = 0 wherever A is twice continuously differentiable, by the equality of mixed partial derivatives Tier 5 used for curl grad φ = 0, computed here by nested dual numbers.

[A universe with a magnetic pole](preset:MONOPOLE_CONE) adds a source of B as a charge is of E: B = (μ₀/4π) g r̂/r², g = 1000 A m, 1 T at 1 cm (A11.18). The force on a proton is at right angles to r̂, so d²(r²)/dt² = 2v² and r² = r₀² + v² t² for a start with v across r̂. The proton runs on a cone with its apex at the pole: after 1000 steps, 104.397 ns, it is 1.4456 cm from the pole, the calculator's √(1 + 1.04397²) cm = 1.4456 cm, its speed 10⁵ ± 1.6 m/s. No vector potential gives this B everywhere, and the sandbox refuses to draw A. No pole has been found.

## A force that does no work

A charge moving at v in fields E and B feels the Lorentz force (A11.6),

    F = q (E + v × B).

The magnetic part is at right angles to v, so its power vanishes for every v:

    P = q (v × B) · v = 0,

since a triple product with a repeated vector is zero. A magnetic field turns a charge and keeps its speed. The charges panel reads each charge's magnetic power, and the reading agrees with zero. Tier 5's promise of energy, kept where every force is the negative gradient of an energy (A5.13), extends to a force at right angles to the velocity (A11.17): the Laws table names it.

[A proton turned by one tesla](preset:CYCLOTRON_ORBIT) runs a proton at 10⁶ m/s across 1 T. The constant turning force q v B is a circle's, m v²/r = q v B: r = m v/(q B) = 1.04397 cm, Ω = q B/m = 9.57883 × 10⁷ rad/s, and the period 2π m/(q B) = 65.5945 ns, the same at every speed. That is why Lawrence's cyclotron could kick a proton across one gap at a fixed frequency.

[A magnetic force with a part along v](preset:MAGNETIC_FORCE_DOES_WORK) gives the force 1% of its size along v (A11.18). The speed then grows as dv/dt = 0.01 Ω v, by e^(0.01 Ω t): after two turns the proton moves at 1.13404 × 10⁶ m/s, the calculator's e^0.125799 = 1.13405 times its start, and its energy has grown from 8.36311 × 10⁻¹⁶ J to 1.07554 × 10⁻¹⁵ J. The Laws table reads energy not promised and names the cause.

[A twisted field turns a proton and keeps its speed](preset:MAGNETIC_FORCE_DOES_NO_WORK) puts a proton among the circles of a wire of 2000 A and a uniform 10 mT across them, so that B turns from place to place: at the start B = (0.01, 0.004, 0) T, and q v × B with v = (0, 2, 3) × 10⁴ m/s is (−1.92261, 4.80653, −3.20435) × 10⁻¹⁷ N, whose power is 2 × 10⁴ × 300 − 3 × 10⁴ × 200 = 0 in q times m T/s. After 1000 steps, 50 μs, the path has turned through every direction, and the speed's nominal value, 36055.5128 m/s, holds to 10⁻¹⁵ of its start; its proven range has grown to 1.7%, and the Laws table still reads energy kept.

### The force from a Lagrangian

Why a force should depend on the velocity at all is relativity's answer: what one observer calls a magnetic force another, moving, calls electric (Tier 13b). Within Tier 11a the answer is Lagrange's. The Lorentz force has a potential after all, one that depends on the velocity:

    U = q φ − q v · A,   L = ½ m v · v − q φ + q v · A.

The Euler–Lagrange equation d/dt(∂L/∂v) = ∂L/∂x gives, component by component, with ∂L/∂v = m v + q A and dA/dt = (v · ∇)A for a static A,

    m a + q (v · ∇)A = −q ∇φ + q ∇(v · A),

and since ∇(v · A) − (v · ∇)A = v × (∇ × A),

    m a = q (−∇φ + v × curl A) = q (E + v × B).

Tier 10 holds U(q, t) of the places alone (A10.15). `engine/tier11a_charge/lagrangian.py` puts q v · A into the kinetic function Tier 10 takes by hand and q φ into U; Tier 10's Euler–Lagrange equations, every derivative by nested dual numbers, then return the Lorentz force. For a proton at (0.01, 0.02) m moving at (10⁶, 3 × 10⁵) m/s in E = 1000 V/m along x and B = 1 T with A = ½ B × r, the accelerations agree with q(E + v × B)/m within their ranges: (2.88323 × 10¹³, −9.57883 × 10¹³) m/s² (`tests/test_tier11a_lagrangian.py`). The momentum conjugate to x is p = m v + q A: the quantity a symmetry keeps. Tier 10's trigger failed for want of A.

## Four motions in fields

**The drift in crossed fields is blind to the charge and the mass.** In E across B a frame moving at u = E × B/B² sees the electric field E + u × B = 0 and a pure B, in which every charge circles. So every charge drifts with the frame (Galileo's change of frame, valid while u ≪ c). [E across B: a drift blind to charge and mass](preset:DRIFT_IN_CROSSED_FIELDS) releases an electron from rest in 1000 V/m across 0.01 T. It runs cycloids 2 m E/(|q| B²) = 0.1137 mm high, 3.5724 ns apart, and after three it is at 1.07194 mm, at rest within its range at the cusp: u t = 10⁵ m/s × 10.7174 ns = 1.07174 mm, the 0.2 μm beyond it Boris's phase lag at Ω dt = 0.05.

**The radius is the mass.** [Neon's two isotopes, sorted by a magnet](preset:MASS_SPECTROMETER) sends ions of 20 u and 22 u at 10⁵ m/s into 0.1 T. They run circles of 20.729 cm and 22.802 cm, and neon 22 lands at 45.6031 cm after half a turn, a diameter from the start.

**A balance of two forces measures a speed.** [Thomson's balance of E and B](preset:THOMSONS_TUBE) sets plates of 10⁴ V/m and coils of 1 mT across an electron at 10⁷ m/s. The forces read 1.60218 × 10⁻¹⁵ N each way, and the electron goes straight for 5 cm: v = E/B. With the speed known, the deflection by E alone gives e/m. Thomson found m/e the same for every gas and every cathode metal, about a thousandth of the hydrogen ion's (D11a.10); his tables are to be read in the source, and CODATA's e/m_e = 1.75882001076 × 10¹¹ C/kg stands in their place. The charges panel flags this electron: β = 0.0334 is past the scene's Newtonian limit of 0.01, and the bound 1 − 1/γ = 5.56 × 10⁻⁴ is printed beside it (A11.14).

**A balance of the weight weighs a charge.** [Millikan's drop held still](preset:MILLIKANS_DROP) holds a drop of 3.7699 × 10⁻¹⁵ kg carrying 3 e in the Earth's pull, g = 9.82022 m/s² below the origin, by plates of m g/(3 e) = 7.70226 × 10⁴ V/m. The electric force reads 3.70213 × 10⁻¹⁴ N, and the drop stays at the origin, its velocity (0 ± 5.3 × 10⁻⁹) m/s. Millikan's e of 1913, (4.774 ± 0.009) × 10⁻¹⁰ esu, converted at 1 C = 2 997 924 580 esu, is (1.592435 ± 0.003002) × 10⁻¹⁹ C: 0.61% below the SI's exact e, **3.245σ**, "in tension" (D11a.11). His drops fell at Stokes's terminal speed, and the viscosity of air he took was too low; the X-ray measurements of the 1930s raised e. The viscosity he used (D11a.15) is to be read in the source.

**A field that grows holds a charge.** [A magnetic bottle: one proton held, one let out](preset:MAGNETIC_BOTTLE) puts two coils of radius 0.5 m and 150 kA, 2 × 1.7154 a apart, on one axis: B₀ = 0.0481568 T at the middle and 0.192626 T in a coil's plane; the axis's greatest field, 0.192636 T, lies 3 mm inside that plane, a mirror ratio of 4.00018. A charge whose gyroradius is small beside the length over which B changes keeps μ = m v⊥²/(2B) (Jackson ch. 12), and the speed is kept, so it turns back where B = B₀/sin²α₀ (closed_form.mirror_turning_field) and escapes only inside the loss cone, asin √(B₀/B_max) = 29.9993°. The proton launched at 45° turns at z = 0.4497 m (the axis value for 2 B₀ is 0.44992 m), its μ within 2.4 × 10⁻⁴ of 8.6875 × 10⁻¹⁷ J/T through 19 μs, and is back at the middle moving the other way. The one launched at 25° passes the coil's plane near 11.5 μs, 1.369 m from the middle at 19 μs. The run needed one logged re-opening of this tier: the loop's field at a place carrying a step's range (10⁻⁷ m) was refused by the AGM, and K and E are now bounded by their values at the two ends of m's range (A11.10).

**Three motions in one run.** [A proton in a dipole's field: gyration, bounce and drift](preset:AURORA) puts a dipole of 2.2 × 10⁵ A m² at the origin (B₀ = 0.022 T on its equator at 1 m, pointing along −z) and a proton of 5 × 10⁴ m/s at 40° to the line through (1, 0, 0), a gyroradius of 1.5251 cm. To first order in that radius over the scale of B the proton circles its line in 2.9816 μs, bounces to the latitude where B = B₀/sin² 40° = 2.4203 B₀, 26.249°, z = 0.35576 m, in 73.68 μs a bounce, and drifts round the dipole. The run, 2567 steps and 77 μs, crosses the equator at 37.845 μs and 75.664 μs, a bounce 2.69% longer than the guiding centre's 73.683 μs, turns at z = ±0.3760 m, 0.0202 m beyond the calculator's mirror, and drifts 3.1° east each half bounce, 1.4 km/s against 2.82 km/s at the equator. The gap is the gyroradius. The theory wants the guiding centre's pitch angle, and the preset sets the proton's, at the outermost point of its circle, moving with the curvature drift v_c = 3 (ρ/L) v∥²/v⊥ = 2088.5 m/s. In the frame of that drift the gyration speed is v⊥ − v_c, so the guiding centre's pitch angle is 36.94°, whose bounce is 75.491 μs: to first order a gap of 1.597 ρ/L = 2.44%, and the rest, 0.23%, of second order. Halving the step moves the crossing by 0.006 μs, as dt²; a field 16 times stronger, ρ/L = 0.095%, brings the gap to 0.153%. The explainer derives the term and runs each check. Its numbers are chosen, scaled down: the Earth's moment and distance are not in the register.

## The step that turns a velocity

A force that depends on the velocity breaks the leapfrog of Tier 5: velocity Verlet needs the force at the new place before the new velocity is known. Boris's step (1970) splits the electric kick from the magnetic turn (A11.12):

    v⁻ = v_(n−½) + (q E/m)(dt/2)
    t = (q B/m)(dt/2),   s = 2t/(1 + t²)
    v′ = v⁻ + v⁻ × t,   v⁺ = v⁻ + v′ × s
    v_(n+½) = v⁺ + (q E/m)(dt/2),   x_(n+1) = x_n + v_(n+½) dt.

The turn from v⁻ to v⁺ keeps the speed exactly in exact arithmetic and turns by 2 atan(Ω dt/2) in place of Ω dt. In a uniform B with no E the orbit is a regular polygon, known in closed form (`lorentz.boris_orbit`): its vertices lie on a circle √(1 + (Ω dt/2)²) times the true one, and it falls behind by Ω dt − 2 atan(Ω dt/2) a step.

| Ω dt | Radius too large by | Phase lag a step | Phase lag a turn |
|---|---|---|---|
| 0.1 | 1.2492 × 10⁻³ | 8.3209 × 10⁻⁵ rad | 5.228 × 10⁻³ rad |
| 0.01 | 1.2500 × 10⁻⁵ | 8.3332 × 10⁻⁸ rad | 5.2359 × 10⁻⁵ rad |

In the cyclotron, at Ω dt = 0.01, the proton returns after 629 steps to (70.69, −0.24) μm moving at (999977 ± 0.36, −6771 ± 52) m/s. Boris has turned it 629 × 2 atan(0.005) = 6.289947 rad; the exact circle's Ω t = 6.290009 rad (Ω dt = 0.0100000145) would leave v_y at −6823.7 m/s, 5.24 × 10⁻⁵ rad and 52 m/s away. The scene's own estimate, a shadow run at half the step (A5.6), puts ±52 m/s on v_y: it finds the closed form's lag. Relativity makes the true period longer by γ, and Newton's mechanics leaves out 2π(1 − 1/γ) = 3.4955 × 10⁻⁵ rad a turn at β = 0.00333564: at this step, Boris's lag is 1.5 times what the Newtonian model itself leaves out (A11.14).

In the scene a charged body is stepped by Boris apart from Tier 5's World, as Tier 9's springs hold theirs (A11.15). Its other forces, its weight, the planet's pull at its new place and its named forces, join the electric kick. A charge on a spring, or in gravitation between bodies, is refused.

## Two moving charges and Newton's third law

A charge moving slowly at v makes the field B = (μ₀/4π) q v × r̂/r² at a place r̂ r away. Take q₂ = 1 μC at the origin moving along y at 10⁶ m/s, and q₁ = 1 μC at (−1, 0) m moving along x at 10⁶ m/s, toward q₂ (Feynman, *Lectures* Vol. II, ch. 26). q₁'s field at q₂ is zero, since v₁ points along the line between them, so q₂ feels no magnetic force. q₂'s field at q₁ points across the plane, and q₁ feels k q₁ q₂ β₁ β₂/d² = 8.98755 × 10⁻³ N × 1.11265 × 10⁻⁵ = 1.00000 × 10⁻⁷ N along −y. The two forces are neither equal, nor opposite, nor along the line, and the pair's momentum changes with no outside force (A11.13). [Two moving charges and Newton's third law](preset:THIRD_LAW_FAILS) reads them from the sandbox: (0, −1 × 10⁻⁷ ± 4.5 × 10⁻¹⁷, 0) N on q₁ and none on q₂ at the start, bodies of 10⁶ kg so that no force changes the motion, and 1.2 × 10⁻⁷ N and 1.3 × 10⁻⁸ N a tenth of a microsecond later, neither along the line between them. The scene makes them as no pair: with `set_magnetism_between_charges(True)` it withholds momentum and angular momentum and names the cause (A11.17, A2.18, a logged re-opening of Tier 2). Tier 11c finds the missing momentum in the field.

## In the sandbox

A scene of two or three axes with a body that has a mass offers the Charges page among the Readings. It lists each charged body with its charge, its electric and magnetic forces (the magnetic power reads 0 W within its range, A11.6), its speed over c with the Newtonian flag (A11.14) and every law bent (A11.18). Its controls are Scene calls: a body's charge (`set_charge`, blank takes it away), Coulomb's push between charges (`set_electrostatics`) the magnetism between moving charges (`set_magnetism_between_charges`), and a source added by kind with its numbers typed in a row in SI units (`simulation/inputs.py`, `add_source`, which makes the Scene's own `add_point_charge`, `add_shell`, `add_uniform_electric_field`, `add_uniform_magnetic_field`, `add_wire`, `add_loop` or `add_magnet` call) or taken away (`remove_source`). The page is offered in any scene of two or three axes that has a body with a mass, so that the first charge can be set from it. Three layers can be drawn over the plane or the solid, from the Show menu's "Charges and currents": the lines of E, leaving the + charges, a shell or a uniform field (crimson, an arrowhead along E); the equipotentials, nine evenly spaced values of φ between its 5th and 95th percentile over the box, in the plane through the box's middle in space; and the lines of B, closing round wires and through loops and magnets and leaving poles (blue), or across a flat scene the sense of B as dots (toward the viewer) and crosses (away), by the axes of A1.10. A charged body dragged in the view moves the lines at once: every field is that of its sources where they are now (A11.8). The lines are traced from the scene's own fields by fixed steps, from nominal samples, and a layer that cannot finish in 3 s says which lines it left out (A11.16); the numbers a person reads are the page's, with their ranges. `simulation/charge_drawing.py` traces them and `viz/charge_overlay.py` paints what it returns, so the viz package computes no field.

The Energy page needed one logged re-opening of Tier 9's reading (A9.18). The system's energy took kinetic energy alone where no field acted and no spring was held, so a scene of charges alone dropped the pair energy, (1/2) Σᵢ qᵢ φⱼ summed over i ≠ j, which is k q₁ q₂/r for each pair taken once, with q φ of each fixed source beside it and no self energy. [Like charges push apart](preset:LIKE_AND_UNLIKE) and [Earnshaw's saddle](preset:EARNSHAWS_SADDLE) read their energy as broken. The check now counts the charges among what holds energy, beside the fields and the springs (`simulation/readings.py`, `_system_energies`): two 1 μC charges 1 m apart start at 8.98755 mJ, and both presets read their energy kept (A11.3, A11.17; `tests/test_tier11a_current_presets.py`). A scene with no charge reads as before.

## What the model leaves out

Fields that change in time and the currents they drive are Tier 11b's. Fields that take time to arrive, the retarded field and radiation, are Tier 11c's: until then every field is that of the sources where they are now (A11.8), and its error against the retarded field is bounded there. Matter that polarizes and conducts is Tier 11d's; a magnet here is a given dipole. Speeds near c are Tier 13b's: every charge's β is read and flagged past 0.01 (A11.14).

## Reference

### Assumptions

| Id | Title |
|---|---|
| **A11.1** | Charge is a property of a body |
| **A11.2** | The constants of electromagnetism are written once |
| **A11.3** | Coulomb's law |
| **A11.4** | Fields superpose |
| **A11.5** | A static E is the negative gradient of a potential |
| **A11.6** | The Lorentz force |
| **A11.7** | In a flat scene B lies across the plane |
| **A11.8** | Fields are those of the sources where they are now |
| **A11.9** | B from currents by Biot-Savart |
| **A11.10** | Functions with proven ranges |
| **A11.11** | A magnet is a point dipole |
| **A11.12** | Charges are stepped by Boris |
| **A11.13** | Magnetic forces between moving charges are no equal and opposite pair |
| **A11.14** | Charges are slow |
| **A11.15** | Charges and sources are named and changed at any moment |
| **A11.16** | The field layers are readings, and field lines are drawing |
| **A11.17** | The laws the charges promise |
| **A11.18** | A what if is flagged in every reading |

Each is stated in full in `engine/tier11a_charge/assumptions.py` and `simulation/assumptions.py` (TIER11A_ASSUMPTIONS), with the code that enforces it, citing its id on the line of the check, and the tests that check it.

### Measured results and their verdicts

| Measurement | Theory | Verdict |
|---|---|---|
| Millikan's e, (1.592435 ± 0.003002) × 10⁻¹⁹ C | the SI's exact e | in tension, 3.245σ |
| Cavendish's \|δ\| < 1/50 | δ = 0 | allowed |
| Maxwell and MacAlister's \|δ\| < 1/21600 | δ = 0; δ = 1/50 | allowed; excluded, 432 times the bound |
| Plimpton and Lawton's \|δ\| < 2 × 10⁻⁹ | δ = 0; δ = 1/50 | allowed; excluded, 10⁷ times the bound |
| Coulomb's three trials | the inverse square through the balance | no verdict: σ estimated from the trials' own scatter, 7.24% |

### Left out

Thomson's tables of 1897, Geiger and Marsden's Table II, the geomagnetic field at Copenhagen in 1820 and the viscosity of air in Millikan's chamber are unread and stay out of the datasets (`docs/sources/TO_READ.md`). The presets the plan names and this tier has not built: PITH_BALLS (a charge on a joint is refused, A11.15), CYCLOTRON_ACCELERATES (the Scene has no field that changes in time before Tier 11b), RUTHERFORD_GOLD_FOIL (an α particle of 5 MeV crosses 0.1 nm in 6.4 × 10⁻¹⁸ s and turns within 45 fm: at a fixed step that is about 4 × 10⁵ steps a particle) and COULOMBS_TORSION_BALANCE (the torsion fibre is Tier 9's, and a charge held by a spring is refused, A11.15). OERSTEDS_NEEDLE is built with three marked places for a needle and not a pivoted magnet: the Scene holds no magnet that turns, so the needle's angle is read from B at its place (the torque on a dipole is in `engine/tier11a_charge/dipole.py`). A source (a wire, a loop, a magnet, a shell) cannot yet be dragged in the sandbox: a charged body can, and the lines follow it.

### Departures from the plan

1. The Scene steps charges by Boris apart from Tier 5's World (`simulation/charges.py`), so Tier 5's environment is not handed velocities; its re-opening is the separation of field kinds (A5.12).
2. Earnshaw's saddle falls across the plane of the square; in the plane the curvature is the same in every direction (above).
3. The field at R/2 at Plimpton and Lawton's bound is 3.94 × 10⁻¹⁰ k Q/R²; the plan's 5.0 × 10⁻¹⁰ is corrected (above).

### The triggers to leave

`tests/test_tier11a_triggers.py` holds two strict expected failures: a magnet pushed into a ring drives no current in it (Tier 11b's trigger), and a charged gas has no temperature (Tier 12's).

### Concept to code

| Concept | Code |
|---|---|
| Coulomb's law, the electric interaction | `engine/tier11a_charge/coulomb.py` |
| The shell, point charges, uniform E | `engine/tier11a_charge/electrostatics.py` |
| Wires, loops, dipoles, slow charges; A | `engine/tier11a_charge/magnetic.py`, `elliptic.py` |
| The Lorentz force and Boris | `engine/tier11a_charge/lorentz.py`, `charged_world.py` |
| The force from a Lagrangian | `engine/tier11a_charge/lagrangian.py` |
| Closed forms: cyclotron, drift, mirror, Rutherford | `engine/tier11a_charge/closed_form.py` |
| Charges in the Scene | `simulation/charges.py`, `Scene.set_charge` and its kin |
| Field layers, lines, equipotentials | `simulation/charge_readings.py` |
| The datasets | `simulation/datasets/electrostatics.py`, `electron.py` |

### Literature

- MIT 8.02, Electricity and Magnetism, Walter Lewin, Spring 2002: Lecture 1 (electric charge, Coulomb's law), Lecture 3 (electric flux, Gauss's law), Lecture 4 (the electrostatic potential, equipotentials), Lecture 5 (electrostatic shielding), Lecture 11 (the magnetic field, the Lorentz force), Lecture 13 (moving charges in magnetic fields: cyclotrons, mass spectrometers), Lecture 14 (the Biot–Savart law).
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II: ch. 4 and 5 (electrostatics, Gauss's law, no stable equilibrium), ch. 13 and 14 (magnetostatics), ch. 15 (the vector potential), ch. 26 (the forces between moving charges), ch. 29 (charges in electric and magnetic fields).
- D. J. Griffiths, *Introduction to Electrodynamics*, 4th ed. (2017), ch. 2, 3 and 5; J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), ch. 1, 5 (§5.5, the loop by elliptic integrals) and 12 (the Lagrangian of a charge).
- J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
- C.-A. Coulomb (1785); J. C. Maxwell (ed.), *The Electrical Researches of the Honourable Henry Cavendish* (1879); I. Falconer, arXiv:1608.01520; S. J. Plimpton and W. E. Lawton, *Phys. Rev.* 50, 1066 (1936); E. R. Williams, J. E. Faller and H. A. Hill, *Phys. Rev. Lett.* 26, 721 (1971); R. A. Millikan, *Phys. Rev.* 2, 109 (1913); S. Earnshaw, *Trans. Camb. Phil. Soc.* 7, 97 (1842).

### Re-openings

1. **The instantaneous field's error, bounded by 11c (2026-10-07).** A11.8 computed every field from its sources' present places and velocities, and said only that Tier 11c would bound the error. Tier 11c proves a bound for each kind of source in uniform motion (A11.48), first for a point charge. The exact field, Heaviside's, points from where the charge is now, as Coulomb's does, and its size is (1 − β²)/(1 − β² sin² ψ)^(3/2) times Coulomb's, ψ the angle from the line of motion: 1 − β² ahead and behind, γ = 1/√(1 − β²) across. Both departures, β² and γ − 1, are at most β²/(1 − β²): with s = √(1 − β²), γ − 1 = (1 − s)/s and β²/(1 − β²) = (1 − s)(1 + s)/s², larger since (1 + s)/s ≥ 1. The exact B is v × E/c², parallel to the slow charge's, so the slow charge's B errs by the same factor. `magnetic.present_field_bound(v)` gives β²/(1 − β²), and each `SlowCharge` carries it as `bound`; the check on A11.8's line refuses a source not surely slower than light, for which no present field exists to bound. Bohr's electron, at α c with α = 7.2973525643(11) × 10⁻³ (CODATA 2022), has a bound of 5.3254 × 10⁻⁵; at A11.14's flag, β = 0.01, it is 1.0001 × 10⁻⁴; at c/2 it is 1/3, and the slow charge's B at four places lies within a third of Heaviside's (`tests/test_tier11a_magnetic.py`). An accelerating source adds a share of relative size a r/c², which the bound leaves out and which is estimated: on Bohr's orbit it is α² as well.

   The point charge's bound does not carry over to a magnet, and the first statement of this re-opening said "a source" where it had proven the bound for a point charge alone. A magnet at c/10 moving along its moment shows why. In its own frame its field is the static dipole's, B₀, with no E. Maxwell's equations hold in every inertial frame, so the moving magnet carries that field by Lorentz's transformation, as a moving charge carries Coulomb's field to Heaviside's: at r from where the magnet is now, B(r) = L B₀(D r), where D stretches r's part along v by γ (the magnet's own frame sees the distance along the motion γ times longer) and L stretches B's part across v by γ. Ahead of the magnet, on its axis, D r = γ r and B is along the axis, so B = B₀(γ r) = γ⁻³ B₀(r): the present field errs by 1 − γ⁻³, 0.014962 at β = 0.1, above the charge's β²/(1 − β²) = 0.010101.

   The magnet's own bound comes from splitting the error in two: B(r) − B₀(r) = L [B₀(D r) − B₀(r)] + (L − 1) B₀(r). The second part is at most (γ − 1)|B₀(r)|. For the first, the segment from r to D r runs along v for (γ − 1) z, z being r's part along v, and comes no nearer the magnet than |r|. The derivative of the dipole's field along a unit direction e is (μ₀/4π)(3|m|/x⁴) T e, with T = m n + n m + (m · n)(1 − 5 n n) for a unit moment m and the unit n toward the place. T has the eigenvalue m · n across both m and n, and in their plane the eigenvalues (−b ± √(5b² + 4))/2 with b = m · n, none larger than 2 in size. So |B₀(D r) − B₀(r)| ≤ 6 (γ − 1) (μ₀/4π)|m|/r³, and L multiplies it by at most γ. The dipole's field has a floor: |3 (m · n) n − m|² = |m|² + 3 (m · n)² ≥ |m|², so |B₀(r)| ≥ (μ₀/4π)|m|/r³. Together, the error is at most (γ − 1)(1 + 6γ) of |B₀(r)| at every place and for every direction of the moment: 3.5 β² at small β, 0.035417 at β = 0.1. `magnetic.present_dipole_bound(v)` gives it, γ − 1 worked as β²/(s (1 + s)) with s = √(1 − β²) so that a slow magnet's bound keeps its digits. At 24 places and 7 directions of the moment the largest error is 0.0150, so the bound is 2.4 times the worst case found; the worst case found is the axis's 1 − γ⁻³.

   A loop of current has no such floor beside its wire, and its derivative there grows without limit, so the same argument gives no relative bound off its axis. On the axis, for a loop moving along it, B is along the axis and B(z) = B₀(γ z) = (μ₀ I a²/2)(a² + γ² z²)^(−3/2), whose ratio to B₀(z) lies between γ⁻³ and 1: the error is at most 1 − γ⁻³, proven (`magnetic.ring_axis_bound`). Off the axis it is estimated: for a 5 cm ring at c/10, four places 1 cm and more from the wire give at most 1.10 β². The exact fields come from Tier 11c's `retarded.boosted_floats`, which carries Coulomb's field at 0.9 c to Liénard and Wiechert's within a part in 10¹² (`tests/test_tier11c_retarded.py`); the bounds are checked in `tests/test_tier11a_magnetic.py`. Ref: O. Heaviside, *Phil. Mag.* 27, 324 (1889); Feynman, *Lectures* Vol. II, §26-2 and §26-3; Jackson, *Classical Electrodynamics*, 3rd ed., §11.10.
