# Newton's laws

A stone released from a sling flies off along the tangent, just as Huygens's ball did when its thread was cut ({{ref:ch:8}}). A puck struck across a frozen pond glides far across the ice, slowing gradually, and the smoother the surface the farther it travels. Neither body is ever truly isolated: gravity curves the stone's flight, and friction and air resistance retard the puck. No observer has ever watched a body free of all external influences, yet the first axiom of mechanics is a statement about precisely such a body. To make that statement meaningful, the theory must specify simultaneously what it means for no influence to act and against which reference frames uniform rectilinear motion is measured.

Isaac Newton placed his laws at the opening of the *Philosophiae naturalis principia mathematica*, published in London in 1687 and revised in 1713 and 1726. The work opens with eight definitions, a scholium on time, space, and motion, and three axioms—the laws of motion—followed by six corollaries. The three books that follow unfold their consequences: Book I analyzes motion under central forces in empty space, Book II treats motion through resisting media, and Book III constructs the system of the world. The Latin passages below follow the third edition of 1726, accompanied by close English renderings.[@newton1726principia, Defs. and Axioms]

## Definitions, axioms, and logical structure {#sec:axioms}

Newton begins by naming the intrinsic measure of matter and its state of motion.

::: forms Principia, Definition I
"Quantitas materiae est mensura eiusdem orta ex illius densitate et magnitudine conjunctim." The quantity of matter is a measure of the same arising jointly from the density and the magnitude. "Innotescit ea per corporis cuiusque pondus: Nam ponderi proportionalem esse reperi per experimenta pendulorum accuratissime instituta, uti posthac docebitur." It becomes known through the weight of each body, for I have found it proportional to the weight by experiments with pendulums made most accurately, as will be shown later.[@newton1726principia, Def. I]
::: modern
The quantity of matter is the inertial {{define:mass}} m, measured in kilograms. Defining m = ρ V from density ρ and volume V is circular until density has an independent definition, since ρ = m/V. Newton's second sentence supplies the operational bridge: mass is compared through weight W on a balance. That weight is strictly proportional to inertial mass across chemically distinct substances is an empirical law, tested quantitatively in {{ref:sec:pendulums}}.
:::

::: forms Principia, Definition II
"Quantitas motus est mensura eiusdem orta ex velocitate et quantitate materiae conjunctim." The quantity of motion is a measure of the same arising from the velocity and the quantity of matter jointly.[@newton1726principia, Def. II]
::: modern
The quantity of motion is the linear {{define:momentum}}, 𝐩 = m 𝐯, in kg m/s: the product of inertial mass and the velocity vector.
:::

Descartes had taken the quantity of motion to be the scalar product of bulk and speed, unsigned, which failed the impact experiments of {{ref:ch:7}}. Wallis and Huygens attached opposite signs to contrary directions along a line, and their signed sum survived every elastic and inelastic collision. Newton's Definition II and the corollaries that follow extend that signed conservation to three dimensions: changes of motion occur along the straight line of the impressed force, contrary motions subtract, and non-collinear impulses compose by the parallelogram law (Corollary I). In the vector algebra of {{ref:ch:6}}, momentum is the vector 𝐩 = m 𝐯 ∈ ℝ³. A 2 kg mass moving east at 3 m/s and a 3 kg mass moving west at 2 m/s carry momenta +6 kg m/s and −6 kg m/s east; their vector sum vanishes, whereas Descartes's scalar sum is 12 kg m/s.

Definitions III and IV separate a body's persistence of motion from external dynamical action.

::: forms Principia, Definitions III and IV
"Materiae vis insita est potentia resistendi, qua corpus unumquodque, quantum in se est, perseverat in statu suo vel quiescendi vel movendi uniformiter in directum." The innate force of matter is a power of resisting, by which each body, as much as in it lies, perseveres in its state either of rest or of moving uniformly straight forward. It may be called, "nomine significantissimo", by a most significant name, the force of inertia, "vis Inertiae".

"Vis impressa est actio in corpus exercita, ad mutandum eius statum vel quiescendi vel movendi uniformiter in directum. Consistit haec vis in actione sola, neque post actionem permanet in corpore." The impressed force is an action exercised on a body to change its state of rest or of uniform motion straight forward. This force consists in the action alone, and does not remain in the body after the action.[@newton1726principia, Defs. III–IV]
::: modern
Newton's "force of inertia" is not an impressed force; it is the passive property of persisting in uniform velocity, called {{define:inertia}} and quantified by inertial mass m. The impressed action is the {{define:force}} 𝐅, in newtons (1 N = 1 kg m/s²). The final sentence of Definition IV breaks cleanly with Buridan's impetus ({{ref:ch:7}}): nothing internal is imparted to a projectile to sustain its flight; uniform velocity persists without cause, and forces account solely for deviations from it.
:::

With these four definitions in place, Newton states the three axioms of motion.

::: forms Principia, the laws of motion
Lex I. "Corpus omne perseverare in statu suo quiescendi vel movendi uniformiter in directum, nisi quatenus a viribus impressis cogitur statum illum mutare." Every body perseveres in its state of rest or of moving uniformly straight forward, except in so far as it is compelled to change that state by impressed forces.

Lex II. "Mutationem motus proportionalem esse vi motrici impressae, & fieri secundum lineam rectam qua vis illa imprimitur." The change of motion is proportional to the motive force impressed, and is made along the right line in which that force is impressed.

Lex III. "Actioni contrariam semper & aequalem esse reactionem: sive corporum duorum actiones in se mutuo semper esse aequales & in partes contrarias dirigi." To an action there is always a contrary and equal reaction: or the actions of two bodies on each other are always equal and directed to contrary parts.[@newton1726principia, Axioms]
::: modern
I. There exist reference frames—the inertial frames—in which every free particle moves with constant velocity, d𝐯/dt = 0.

II. In an inertial frame, the rate of change of a particle's momentum equals the net impressed force: d𝐩/dt = 𝐅 (for constant mass, m d𝐯/dt = 𝐅). Integrated over a finite interval t under a steady force 𝐅, or delivered as an instantaneous impulse 𝐉 = ∫ 𝐅 dt,

𝐅 t = m 𝐯 − m 𝐯₀ = Δ𝐩,   Δ𝐩 = 𝐉.  {#eq:impulse}

III. Whenever particle i exerts a force 𝐅_{ji} on particle j, particle j simultaneously exerts the force 𝐅_{ij} = −𝐅_{ji} on particle i. In the strong form of the third law, this pairwise force also acts along the line joining the two particles: (𝐫_i − 𝐫_j) × 𝐅_{ij} = 0.
:::

A persistent misconception treats Law I as the trivial special case 𝐅 = 0 of Law II. Logically, the two play distinct structural roles. Law II makes sense only once a privileged class of spacetime coordinate charts has been singled out in which acceleration is well defined without spurious forces. Law I is the empirical existence claim for that equivalence class: free particles—bodies separated sufficiently far from all other matter—trace straight affine lines parametrized uniformly by time in a non-empty family of frames. Only within those frames does Law II connect departures from rectilinear motion to physical interactions.

Nor is Law II a mere tautological definition of force, as Ernst Mach and Henri Poincaré scrutinized in the nineteenth century.[@mach1893, chap. II] Its empirical content lies in two companion claims: first, that physical forces are specified independently as functions of configuration and relative velocity (gravitation, elastic tension, contact friction, electromagnetic fields) rather than inferred post hoc from acceleration; second, that forces obey linear superposition. Newton states superposition as Corollary I: two forces acting simultaneously on a body produce the vector sum of the momentum changes each would produce alone.[@newton1726principia, Axioms, Cor. I] For a 1 kg mass pulled simultaneously by 3 N east and 4 N north for 2 s, the momentum increments 6 kg m/s east and 8 kg m/s north compose to 10 kg m/s along the diagonal, equivalent to a single 5 N force.

Finally, Law III breaks the circularity in Definition I and gives an operational definition of mass ratios without invoking weight, a point articulated sharply by Mach.[@mach1893, chap. II, §5] Let two isolated bodies A and B interact purely with one another—by a compressed spring, a collision, or mutual attraction—and measure their mutually induced accelerations 𝐚_A and 𝐚_B in an inertial frame. By Laws II and III, m_A 𝐚_A + m_B 𝐚_B = 0, so the accelerations are antiparallel and the mass ratio is uniquely determined by kinematics alone:

m_B / m_A = |𝐚_A| / |𝐚_B| = |Δ𝐯_A| / |Δ𝐯_B|.

Choosing a single reference body as the unit kilogram then fixes the inertial mass of every other body, and the transitivity of this ratio across triples (m_C/m_A = (m_C/m_B)(m_B/m_A)) is an experimental theorem confirmed by mechanics.

## First and last ratios {#sec:ratios}

Equation {{num:eq:impulse}} applies directly to an impulsive blow or to a constant force such as uniform terrestrial weight, where (𝐯 − 𝐯₀)/t = 𝐅/m recovers Galileo's constant acceleration ({{ref:ch:5}}): a 1 kg mass near the Earth's surface gains 9.82 m/s each second under its weight of 9.82 N. Planetary motion, however, involves forces whose magnitude and direction vary continuously along the orbit. To apply Law II to continuously varying forces without invoking unrigorous indivisibles, Newton opens Book I with eleven lemmas on the method of first and last ratios—a geometric formulation of limits that anticipates nineteenth-century analysis.

::: forms Principia, Book I, Lemma I
Quantities, and the ratios of quantities, "quae ad aequalitatem tempore quovis finito constanter tendunt", which in any finite time tend constantly to equality, and before the end of that time approach nearer to each other than by any given difference, "fiunt ultimo aequales", become ultimately equal.[@newton1726principia, Bk. I, Lemma I]
::: modern
If two functions A(t) and B(t) satisfy |A(t) − B(t)| → 0 as t → t_*, their difference has limit zero; if moreover A(t) is bounded away from zero, their ratio A(t)/B(t) converges to 1.
:::

Newton proves Lemma I in two sentences by exhaustion.

::: proof Lemma I
1. Suppose the quantities do not become equal in the limit, and let D > 0 be their ultimate difference.
2. Then they can never approach closer to one another than D.
3. This contradicts the hypothesis that before the end of the interval they approach closer than any assigned positive difference, in particular closer than D.
:::

Lemma II applies this limit principle to quadrature by upper and lower Darboux sums of monotone curves.

::: forms Principia, Book I, Lemma II
In a figure AacE bounded by the straight lines Aa and AE and the curve acE, let any number of parallelograms be inscribed on equal parts of the base AE, and as many be described about the curve. If the breadth of the parts is diminished and their number increased without end, the last ratios which the inscribed figure, the circumscribed figure and the curvilinear figure have to one another are ratios of equality.[@newton1726principia, Bk. I, Lemma II]
::: modern
For a monotone function f on [0, L], the lower and upper Riemann sums on uniform partitions of mesh Δx = L/n differ by |f(0) − f(L)| Δx → 0 as n → ∞, so both converge to the definite integral ∫₀^L f(x) dx.
:::

For a decreasing curve from a to E, the excess of the circumscribed rectangle over the inscribed rectangle on the k-th subinterval is a strip of width Δx = AE/n and height f(x_{k−1}) − f(x_k). Sliding all n strips horizontally onto the first subinterval stacks them without overlap into a single telescoping rectangle of width AE/n and total height Aa = Σ_{k=1}^n [f(x_{k−1}) − f(x_k)]. Because its area (AE · Aa)/n vanishes as n → ∞, Lemma I forces the inscribed sum, the circumscribed sum, and the curvilinear area trapped between them to converge to a common limit.

::: figure lemma2
{{svg:ch09.lemma2}}
Lemma II for the curve y(x) = 1 − x² on [0, 1]. Left: four inscribed rectangles (blue, shaded) and four circumscribed rectangles (pink outlines); the difference strips stack onto the first subinterval as a single rectangle of width 1/4 and height 1. Right: the excess 1/n of the circumscribed sum over the inscribed sum decreases inversely with the partition count n.
:::

For y = 1 − x² on [0, 1], the inscribed sum is L_n = (1/n) Σ_{k=1}^n (1 − (k/n)²) = ⅔ − 1/(2n) − 1/(6n²) and the circumscribed sum is U_n = (1/n) Σ_{k=0}^{n−1} (1 − (k/n)²) = ⅔ + 1/(2n) − 1/(6n²), giving an exact excess U_n − L_n = 1/n:

| Parts n | Inscribed L_n | Circumscribed U_n | Excess U_n − L_n | Ratio L_n / U_n |
|---|---|---|---|---|
| 4 | 0.531 25 | 0.781 25 | 0.25 | 0.680 |
| 16 | 0.634 77 | 0.697 27 | 0.0625 | 0.910 |
| 64 | 0.658 81 | 0.674 44 | 0.015 625 | 0.977 |

Both sums sandwich Archimedes's exact parabolic area 2/3, with an error bounded uniformly by 1/n.

Lemma VII extends last ratios to the local metric geometry of smooth curves, replacing curved arcs by chords and tangents with controlled quadratic error.

::: forms Principia, Book I, Lemma VII
"dico quod ultima ratio arcus, chordae, & tangentis ad invicem est ratio aequalitatis." If the points A and B of a curve come together, I say that the last ratio of the arc, the chord and the tangent to one another is the ratio of equality.[@newton1726principia, Bk. I, Lemma VII]
::: modern
Along any smooth curve parametrized by arclength, as the arc length s = AB → 0, both chord/arc → 1 and tangent/arc → 1, with deviations scaling as O(s²).
:::

On a unit circle, an arc AB of central angle θ ∈ (0, π/2) has length θ, chord length 2 sin(θ/2), and tangent segment AD = tan θ cut off by the produced radius OB ({{ref:fig:lemma7}}).

::: proof Asymptotic convergence of chord and tangent in Lemma VII
For 0 < θ < π/2, comparing the inscribed triangle, circular sector, and circumscribed right triangle establishes the elementary chain sin θ < θ < tan θ.

1. Chord-to-arc ratio. Applying sin u = u − u³/6 + R(u) with 0 < R(u) < u⁵/120 for u = θ/2 gives

   chord / arc = 2 sin(θ/2) / θ = 1 − θ²/24 + O(θ⁴).

   More simply, from cos(θ/2) < sin(θ/2)/(θ/2) < 1 and 1 − cos(θ/2) = 2 sin²(θ/4) < θ²/8, we obtain the exact two-sided bound 1 − θ²/8 < chord/arc < 1 without calculus.

2. Tangent-to-arc ratio. Since tan θ = sin θ / cos θ and cos θ = 1 − θ²/2 + O(θ⁴),

   tangent / arc = tan θ / θ = (1 − θ²/6 + O(θ⁴)) / (1 − θ²/2 + O(θ⁴)) = 1 + θ²/3 + O(θ⁴).

3. Both errors vanish quadratically as θ → 0: halving θ divides the chord shortfall θ²/24 and the tangent excess θ²/3 by four, and the tangent excess is asymptotically eight times the chord shortfall.
:::

Evaluating these ratios explicitly confirms the quadratic scaling and the 8-to-1 asymptotic ratio:

| Arc AB | Arc θ (rad) | Chord ÷ arc | Tangent ÷ arc |
|---|---|---|---|
| 40° | 0.698 132 | 0.979 816 | 1.201 922 |
| 20° | 0.349 066 | 0.994 931 | 1.042 698 |
| 10° | 0.174 533 | 0.998 731 | 1.010 279 |
| 5° | 0.087 266 | 0.999 683 | 1.002 546 |
| 2.5° | 0.043 633 | 0.999 921 | 1.000 635 |

At θ = 2.5° = 0.043 633 rad, the asymptotic formulas predict 1 − θ²/24 = 0.999 921 and 1 + θ²/3 = 1.000 635, matching the exact entries to all six decimal places.

::: figure lemma7
{{svg:ch09.lemma7}}
Lemma VII on a unit circle. Left: an arc AB of 40°, its chord (blue), and the tangent AD at A (pink) cut off by the produced radius OB. Right: chord/arc and tangent/arc as θ shrinks toward zero, approaching unity with O(θ²) error.
:::

Lemma X connects this local geometry to dynamics.

::: forms Principia, Book I, Lemma X
The spaces which a body describes under any finite force, whether that force is fixed and unchanging or is continually increased or decreased, "sunt ipso motus initio in duplicata ratione temporum", are at the very beginning of the motion in the duplicate ratio of the times.[@newton1726principia, Bk. I, Lemma X]
::: modern
A particle starting from rest under any continuous force 𝐅(t) with 𝐅(0) ≠ 0 satisfies lim_{t→0} Δ𝐫(t) / t² = ½ 𝐅(0)/m.
:::

Galileo's law of squares, {{ref:eq:5/squares}}, holds globally only for constant force; Lemma X asserts that every smooth force reduces locally to Galileo's law at second order in t. Huygens's tangential recession from a wheel ({{ref:ch:8}}) already exhibited this limit: after travelling s = v t along the tangent, the radial separation EC = s²/(2r + EC) satisfies EC / (v² t²/(2r)) = 2r/(2r + EC) → 1 as t → 0. For 12° arcs the successive recessions scale as 1 : 3.9 : 8.3 : 14.0 against 1 : 4 : 9 : 16; for 2° arcs they tighten to 1 : 4.0 : 9.0 : 15.9.

In the closing scholium to Section I, Newton confronts the central philosophical objection to vanishing ratios: before two quantities vanish their ratio is not ultimate, and after they vanish they have no ratio at all. Newton replies that the last ratio is the ratio "non antequam evanescunt, non postea, sed quacum evanescunt"—neither before they vanish nor after, but with which they vanish—just as the impact velocity of a body arriving at a wall is neither its velocity beforehand nor afterward, but the limit approached arbitrarily closely without being passed.[@newton1726principia, Bk. I, Sect. I, Schol.] Though Leibniz had printed his differential calculus in 1684 and Newton had invented fluxions in the 1660s, the *Principia* argues almost entirely through these geometric limits; {{ref:ch:11}} develops the analytic ε–δ theory that later made Newton's scholium completely rigorous.

## Inertial and gravitational mass: Newton's pendulums {#sec:pendulums}

Nothing inside the axioms of motion requires a body's weight to be proportional to its inertial mass. Weight is a gravitational force exerted by the Earth, whereas inertial mass quantifies resistance to acceleration under any force whatsoever. Magnetic forces act strongly on iron and negligibly on wood; aerodynamic drag depends on cross-sectional geometry rather than mass. Distinguish the two concepts explicitly: let m be the inertial mass appearing in Law II, and let W = m_g g₀ be the weight at a location where the gravitational field strength is g₀, with m_g the {{define:gravitational mass}}. The weak equivalence principle—Newton's empirical claim in Definition I—states that the ratio m_g/m is universal across all compositions of matter.

Free-fall comparisons of Galileo's type ({{ref:ch:5}}) last only a second or two and are confounded by unequal air resistance and release jitter. In Book III, Proposition VI, Newton devised a resonant differential instrument that cancels drag and integrates tiny frequency discrepancies over hundreds of cycles: paired equal-length pendulums with identical outer shells.

::: forms Principia, Book III, Proposition VI
All bodies gravitate toward every planet, and their weights toward any one planet, at equal distances from its centre, are proportional to the quantities of matter in them. Newton writes that heavy bodies fall to the Earth from equal heights in equal times, the small resistance of the air set aside, and that the equality of the times is found most accurately with pendulums. "I have tested the matter with gold, silver, lead, glass, common salt, wood, water, and with wheat. I have prepared two equal small round wooden boxes." One he filled with wood, and "I suspended a weight of gold at the other centre of oscillation", equal to the weight of the wood. Hanging "from equal eleven feet strings", the two were pendulums alike in weight, in shape and in the resistance of the air, and placed side by side "they were going and coming together for a long time". A difference of matter "less than a thousandth part of the whole matter" could have been found in these experiments.[@newton1726principia, Bk. III, Prop. VI]
::: modern
By matching the total weight W = m_g g₀, the external box geometry, and the centre of oscillation, Newton ensured identical gravitational mass m_g, identical aerodynamic drag, and identical buoyant displacement of air. Any composition-dependent difference in m_g/m therefore appears directly as a difference in oscillation period. Newton placed an upper bound |η| < 10⁻³ across gold, silver, lead, glass, salt, wood, water, and wheat.
:::

Define the dimensionless Eötvös parameter comparing two substances A and B by

η(A, B) = 2 ( (m_g/m)_A − (m_g/m)_B ) / ( (m_g/m)_A + (m_g/m)_B ),

or, taking wood as reference with m_g/m = 1, set (m_g/m)_{gold} = 1 + η. Placing the dense gold slug at the centre of oscillation of the wooden box—Huygens's equivalent simple-pendulum length ℓ = I/(m l_{cm}) from the *Horologium* ({{ref:ch:8}})—guarantees that both compound pendulums have the same effective length ℓ despite the stark density contrast between gold (19.3 g/cm³) and wood (≈ 0.6 g/cm³).

The equation of motion for a pendulum of inertial mass m, gravitational mass m_g, and effective length ℓ is

m ℓ d²θ/dt² = −m_g g₀ sin θ  ⇒  d²θ/dt² + (m_g/m)(g₀/ℓ) sin θ = 0.

Including the exact finite-amplitude anharmonic correction from the complete elliptic integral of {{ref:ch:8}}, the full period P of oscillation from release angle θ₀ is

P(η, θ₀) = 2π √(ℓ / ((1 + η) g₀)) · (1 + θ₀²/16 + 11 θ₀⁴/3072 + O(θ₀⁶)).

::: proof Period shift and beat accumulation for an equivalence violation
Set P₀ = 2π √(ℓ/g₀) for the reference bob (η = 0) at small amplitude. For the anomalous bob with m_g/m = 1 + η,

1. Period expansion. Using the algebraic identity (1 − ½ η)² (1 + η) = 1 − ¾ η² + ¼ η³, we obtain

   1/√(1 + η) = 1 − ½ η + ⅜ η² + O(η³).

   More tightly, for 0 < η < 1, writing r = 1/√(1 + η) − (1 − ½ η) gives r > 0 and r = (1 − (1 − ½ η)²(1 + η)) / (√(1 + η)[1 + (1 − ½ η)√(1 + η)]) < ¾ η² / 2 = ⅜ η². For η = 10⁻³, the quadratic remainder is 3.75 × 10⁻⁷, less than four parts in 10⁴ of the leading term ½ η = 5 × 10⁻⁴.

2. Single-cycle lead. Over one full period P₀, the anomalous bob finishes early by

   ΔP = P₀ (1 − 1/√(1 + η)) = ½ η P₀ (1 − ¾ η + O(η²)).

3. Phase inversion count. After N full oscillations, the cumulative time lead is N ΔP ≈ ½ N η P₀. The two pendulums drift completely out of phase (half a period apart, one moving right as the other moves left) when N ΔP = ½ P₀, yielding

   N = (P₀/2) / (η P₀/2) = 1/η.  {#eq:half-period}
:::

With Newton's suspension length ℓ = 11 English feet = 3.3528 m and g₀ = 9.820 22 m/s², the small-swing period is P₀ = 2π √(3.3528 / 9.820 22) = 3.6713 s. At the threshold η = 10⁻³, the anomalous bob leads by ΔP = 3.6713 s × 4.996 × 10⁻⁴ = 1.834 ms per cycle (1.836 ms from the linear term ½ η P₀). Half a period of drift requires N = 1000 cycles, or 61.2 minutes; within 100 cycles (6.1 minutes), the lead reaches 0.183 s—one-twentieth of a period, easily visible to the eye as the two bobs cross the vertical side by side.

A complete uncertainty budget reveals what actually limits Newton's precision of 10⁻³ and why his apparatus design was so astute:

1. Air buoyancy and aerodynamic drag. An object of volume V in air of density ρ_{air} ≈ 1.2 kg/m³ experiences an upward buoyant force ρ_{air} V g₀, shifting its effective gravitational-to-inertial ratio by −ρ_{air}/ρ_{body}. For naked spheres of wood (ρ ≈ 600 kg/m³) and gold (ρ ≈ 19 300 kg/m³), buoyancy alone creates a spurious discrepancy δ(m_g/m) ≈ 2 × 10⁻³—twice Newton's claimed bound! Enclosing both samples inside identical round wooden boxes equalized V and external surface area simultaneously, cancelling both buoyancy and quadratic drag identically.
2. String length and centre-of-oscillation placement. Since P ∝ √ℓ, a relative length mismatch δℓ/ℓ mimics an equivalence violation η_{sys} = −δℓ/ℓ. Achieving |η| < 10⁻³ on an 11-foot string requires matching the two centres of oscillation to δℓ < 3.4 mm—demanding careful positioning of the gold slug inside the wooden box to keep I/(m l_{cm}) matched.
3. Differential amplitude anharmonicity. Because P(θ₀) ≈ P₀ (1 + θ₀²/16), releasing the two boxes from slightly different angles θ_A and θ_B introduces a period difference δP/P ≈ (θ_A² − θ_B²)/16. At θ_A = 0.06 rad and δθ = 0.005 rad, this systematic is only 4 × 10⁻⁵, well below 10⁻³; at wide swings of 0.3 rad, the same mismatch would reach 2 × 10⁻⁴.
4. Damping horizon. Testing |η| ∼ 10⁻⁶ by free pendulums would require N ∼ 10⁶ cycles (42 days) for phase inversion, long after air resistance and pivot dissipation extinguish the swing.

::: figure pendulums
{{svg:ch09.pendulums}}
Cumulative phase lead of the gold bob ahead of the wooden bob, in milliseconds, at each passage through the vertical over sixteen full oscillations (60 s) of Newton's 11-foot pendulums. When inertial and gravitational mass are strictly proportional (rings), the two bobs remain synchronized to within the 1.6 μs offset caused by the convergence of plumb lines 1 m apart on a spherical Earth. Under an anomalous ratio η = 10⁻³ (dots), the gold bob advances linearly by 1.835 ms per period along the theoretical slope ½ η P.
:::

::: sim
`worlds/book/NEWTON_PENDULUMS_BOOK_III.scene` suspends three bobs on threads of 3.3528 m from pivots 4 m above the ground, released together 0.2 m from the vertical. Each bob carries separate inertial mass m in its kinetic energy and gravitational mass m_g in the spherical-Earth potential −G M m_g/r. The wooden and normal gold bobs have m = m_g = 1 kg; the anomalous gold bob has m_g = 1 kg and m = 0.999 000 999 kg (η = 10⁻³). All three boxes experience identical quadratic air resistance via the Rayleigh dissipation function R = ⅓ c |𝐯|³ with c = 0.00236 kg/m. Stepping the coupled Lagrangian equations with fourth-order Runge–Kutta at h = 10 ms for 60 s (`tools/book_figures/part1_newton_runs.py`) yields:

- identical periods 3.672 127 s (agreeing to 2 × 10⁻⁹ s) for wood and normal gold across sixteen cycles, with a steady 1.6 μs crossing offset from the 1 m pivot separation on a spherical Earth (angle 1 m / 6371 km = 1.6 × 10⁻⁷ rad);
- a period 1.7 × 10⁻⁵ s shorter than Huygens's release-amplitude value 2π√(ℓ/g₀)(1 + θ₀²/16) = 3.672 144 s due to gradual damping from 0.0596 rad to 0.0585 rad;
- period 3.670 292 s for the anomalous gold bob, advancing 1.8347 ms per cycle against P(1 − 1/√(1 + η)) = 1.8347 ms and reaching half-period inversion in 1001 cycles (61.2 min), confirming equation {{num:eq:half-period}}. Total mechanical energy (−1.877 × 10⁸ J) drops by 7 mJ from air drag.
:::

Surpassing Newton's 10⁻³ bound required replacing dynamical oscillation timing with a static null measurement that integrates any differential torque continuously. Using a torsion balance driven by the horizontal component of the Earth's centrifugal acceleration against gravitational attraction, Eötvös, Pekár, and Fekete (1922) constrained |η| to a few parts in 10⁹ across platinum and eight other substances.[@eotvos1922, 65–66] In orbit, the MICROSCOPE satellite compared coaxial test cylinders of titanium alloy and platinum in continuous drag-free fall around the Earth, achieving the final bound η = (−1.5 ± 2.7) × 10⁻¹⁵ (statistical and systematic uncertainties combined in quadrature).[@touboul2022] Within Newtonian mechanics, the identity m_g = m remains an unexplained empirical coincidence; in Part VI, Einstein elevates it into the geometric foundation of general relativity.

## Inertial frames, the Galilean group, and rotating axes {#sec:frames}

Law I asserts the existence of inertial frames, and the scholium to Newton's definitions grounds them in an unobservable absolute space and equably flowing absolute time. Corollary V, however, immediately proves that no mechanical experiment can pick out a unique frame of absolute rest within the inertial family.

::: forms Principia, Corollary V
"Corporum dato spatio inclusorum iidem sunt motus inter se, sive spatium illud quiescat, sive moveatur idem uniformiter in directum sine motu circulari." The motions of bodies included in a given space are the same among themselves, whether that space is at rest or moves uniformly straight forward without circular motion. Newton cites a ship at sea: every mechanical process below decks unfolds identically whether the vessel lies at rest or sails uniformly in a straight line.[@newton1726principia, Axioms, Cor. V]
::: modern
If Newton's laws hold in one reference frame, they hold identically in every frame translating at constant velocity 𝐕 relative to it, with 𝐫′ = 𝐫 − 𝐕 t and 𝐯′ = 𝐯 − 𝐕. All such frames form the equivalence class of {{define:inertial frame|inertial frames}}.
:::

### The ten-parameter Galilean group Gal(3)

To capture every symmetry preserving Newtonian mechanics in full generality, consider Galilean spacetime ℝ × ℝ³ with coordinates (t, 𝐫). An inertial frame is related to any other inertial frame by a spatial rotation R ∈ SO(3), a uniform relative boost velocity 𝐕 ∈ ℝ³, a spatial origin shift 𝐚 ∈ ℝ³, and a clock-origin shift s ∈ ℝ:

g = (R, 𝐕, 𝐚, s) : (t, 𝐫) ↦ (t′, 𝐫′) = (t + s,  R 𝐫 + 𝐕 t + 𝐚).  {#eq:galilean-group}

Counting independent real parameters gives 3 (rotation angles for SO(3)) + 3 (boost components 𝐕) + 3 (spatial translations 𝐚) + 1 (time translation s) = 10 parameters. Together these transformations form the *Galilean group* Gal(3), a ten-dimensional Lie group whose structure governs classical spacetime.

::: proof Group law of Gal(3) and invariance of Newtonian N-body dynamics
1. Composition and group axioms. Let g₁ = (R₁, 𝐕₁, 𝐚₁, s₁) and g₂ = (R₂, 𝐕₂, 𝐚₂, s₂). Applying g₁ after g₂ to (t, 𝐫) gives

   t″ = (t + s₂) + s₁ = t + (s₁ + s₂),

   𝐫″ = R₁ (R₂ 𝐫 + 𝐕₂ t + 𝐚₂) + 𝐕₁ (t + s₂) + 𝐚₁ = (R₁ R₂) 𝐫 + (R₁ 𝐕₂ + 𝐕₁) t + (R₁ 𝐚₂ + 𝐕₁ s₂ + 𝐚₁).

   Thus the group product is

   (R₁, 𝐕₁, 𝐚₁, s₁) · (R₂, 𝐕₂, 𝐚₂, s₂) = (R₁ R₂,  R₁ 𝐕₂ + 𝐕₁,  R₁ 𝐚₂ + 𝐕₁ s₂ + 𝐚₁,  s₁ + s₂).

   The identity element is e = (I, 0, 0, 0), associativity holds directly from composition of affine maps, and every element has the explicit inverse

   (R, 𝐕, 𝐚, s)⁻¹ = (Rᵀ,  −Rᵀ 𝐕,  −Rᵀ(𝐚 − 𝐕 s),  −s).

   Notice that boosts and time translations fail to commute: shifting time by s before boosting by 𝐕 adds the extra spatial offset 𝐕 s, giving Gal(3) its nontrivial semidirect product structure.

2. Kinematic invariance. Because dt′/dt = 1, differentiating 𝐫′_i(t′) = R 𝐫_i(t) + 𝐕 t + 𝐚 twice with respect to t′ yields

   𝐯′_i = R 𝐯_i + 𝐕,   𝐚′_i = R 𝐚_i.

   For any pair of particles i, j, the relative displacement and relative velocity transform purely by rotation:

   𝐫′_i − 𝐫′_j = R (𝐫_i − 𝐫_j),   𝐯′_i − 𝐯′_j = R (𝐯_i − 𝐯_j),   |𝐫′_i − 𝐫′_j| = |𝐫_i − 𝐫_j|.

3. Dynamical invariance. Suppose an isolated N-body system interacts through pairwise forces that depend only on relative positions and relative velocities and transform covariantly under rotations—in particular any central law 𝐅_{ij} = f_{ij}(|𝐫_i − 𝐫_j|, |𝐯_i − 𝐯_j|, (𝐫_i − 𝐫_j)·(𝐯_i − 𝐯_j)) (𝐫_i − 𝐫_j). Then 𝐅′_{ij} = R 𝐅_{ij}. Multiplying Newton's second law m_i 𝐚_i = Σ_{j≠i} 𝐅_{ij} on the left by R yields

   m_i 𝐚′_i = Σ_{j≠i} 𝐅′_{ij},

   identical in form in the primed frame.
:::

Galilean relativity explains Galileo's ship cabin ({{ref:sec:6/ship}}) and Huygens's colliding boats ({{ref:sec:7/boat}}) in one stroke: uniform translation alters absolute velocities by 𝐕, leaving all relative positions, relative velocities, and accelerations untouched. Newton's Corollary VI extends the symmetry one step further to uniform parallel acceleration: if every particle in a subsystem experiences the same spatially uniform acceleration field 𝐠(t), transforming to the freely falling frame 𝐫′ = 𝐫 − ∫₀^t ∫₀^τ 𝐠(u) du dτ cancels 𝐠(t) identically from every equation of motion, leaving all internal dynamics unchanged.[@newton1726principia, Axioms, Cor. VI]

### Rotation and Newton's bucket and globes

Corollary V explicitly excludes circular motion ("sine motu circulari"), because rotations with time-dependent orientation R(t) ∈ SO(3) lie outside Gal(3). Unlike uniform velocity, rotation leaves an unmistakable physical signature inside an isolated laboratory. Newton illustrated this with two classic arguments in the scholium to the definitions: a spinning vessel of water and two globes joined by a taut cord in empty space.

::: forms Principia, Scholium to the Definitions, the vessel of water
"Si pendeat situla a filo praelongo, agaturque perpetuo in orbem, donec filum a contorsione admodum rigescat," if a vessel hangs from a long thread and is turned round many times until the thread is strongly twisted, then filled with water and held at rest with the water, and then set going by a sudden force so that it turns the contrary way while the thread untwists: at first the surface of the water is plane, as it was before the vessel moved. Then the vessel, by little and little communicating its motion to the water, makes it begin to revolve sensibly, to recede by little and little from the middle, and to climb the sides of the vessel, "figuram concavam induens, (ut ipse expertus sum)", taking on a concave figure, as I have myself found by experiment.[@newton1726principia, Defs., Schol.]
::: modern
Initially, the bucket rotates relative to the water while the water stands still in an inertial frame, and the surface stays flat. Later, viscosity spins the water up until it rotates rigidly with the bucket—zero relative motion between water and vessel—and the surface becomes deeply concave. The concavity tracks rotation relative to the inertial frames, not relative to the surrounding bucket walls.
:::

::: forms Principia, Scholium to the Definitions, the two globes
"Ut si globi duo ad datam ab invicem distantiam filo intercedente connexi, revolverentur circa commune gravitatis centrum; innotesceret ex tensione fili conatus globorum recedendi ab axe motus, & inde quantitas motus circularis computari posset."[@newton1687principia, Defs., Schol.] In Motte's English: if two globes, kept at a given distance one from the other by means of a cord that connects them, were revolved about their common centre of gravity, we might from the tension of the cord discover the endeavour of the globes to recede from the axis of their motion, and from thence compute the quantity of their circular motion. Equal forces pressed at once on the alternate faces of the globes would raise or lower the tension, and show which faces follow in the turning and which precede. "And thus we might find both the quantity and the determination of this circular motion, ev'n in an immense vacuum, where there was nothing external or sensible with which the globes could be compar'd."[@newton1729, Defs., Schol.]
::: modern
Each globe of mass m orbiting a circle of radius r at angular speed ω requires centripetal force m ω² r ({{ref:ch:8}}), supplied solely by the cord tension T = m ω² r. Measuring T determines ω = √(T/(m r)) relative to the inertial class without looking at any external body, while probing whether tangential impulses increase or decrease T fixes the sense of rotation.
:::

Newton took the bucket and the globes as proof of absolute space; Leibniz, Berkeley, and later Mach argued that the inertial compass is instead set by the large-scale distribution of matter in the universe.[@mach1893, chap. II, §6] Independently of that cosmological debate, the operational meaning is sharp: the laws of motion themselves define which frames are non-rotating, and any mechanical gauge such as a spring-cord measures angular velocity relative to that inertial class.

Model Newton's cord as a stiff linear spring of unstretched length L and stiffness k. Under steady rotation at angular speed ω, stretching the cord by δ places each globe at orbital radius r = (L + δ)/2, so Hooke's restoring force balances centripetal acceleration when k δ = m ω² (L + δ)/2. Solving for δ yields

δ = m ω² L / (2k − m ω²),  {#eq:cord-stretch}

valid provided ω < √(2k/m) (above that critical speed, centrifugal growth outpaces Hooke's linear restoring force and no bounded equilibrium exists). For two 1 kg globes on a 1 m cord with k = 10 000 N/m, turning at ω = 1 rad/s produces δ = 1/19 999 m = 5.000 25 × 10⁻⁵ m and tension T = 0.500 025 N; doubling the angular speed to ω = 2 rad/s gives δ = 4/19 996 m = 2.000 40 × 10⁻⁴ m and T = 2.000 40 N—slightly above four times the slower pull because the additional stretch enlarges the orbital radius by 1.5 parts in 10⁴.

::: sim
`worlds/book/TWO_GLOBES.scene` places two uncoupled pairs of 1 kg globes 3 m apart in empty space, each cord given by the potential ½ k (d − L)² with k = 10 000 N/m and L = 1 m, spinning at ω = 1 rad/s and ω = 2 rad/s from the equilibrium stretches of equation {{num:eq:cord-stretch}}. Stepping the eight-coordinate Lagrangian with the implicit midpoint rule at h = 1 ms for 6.3 s (`tools/book_figures/part1_newton_runs.py`) keeps the slower stretch in [5.000 250 0, 5.000 252 5] × 10⁻⁵ m and the faster stretch in [2.000 400 1, 2.000 400 4] × 10⁻⁴ m, with total energy 1.250 637 7 J conserved to 4 × 10⁻¹⁴ J.
:::

### Exact kinematics and fictitious forces in a rotating frame

To write Newton's laws directly in an arbitrarily accelerating and rotating frame S′, let {𝐞₁, 𝐞₂, 𝐞₃} be a fixed right-handed orthonormal basis of an inertial frame S with origin O, and let S′ have origin O′ at inertial position 𝐑₀(t) and right-handed orthonormal basis {𝐞′₁(t), 𝐞′₂(t), 𝐞′₃(t)} related by a smooth curve of rotation matrices R(t) ∈ SO(3):

𝐞′_a(t) = R(t) 𝐞_a,   a = 1, 2, 3.

Because R(t)ᵀ R(t) = I for all t, differentiating gives (dRᵀ/dt) R + Rᵀ (dR/dt) = 0. Therefore the matrix Ω(t) = R(t)ᵀ dR(t)/dt is skew-symmetric: Ωᵀ = −Ω. Every 3 × 3 skew-symmetric matrix acts on ℝ³ as a cross product with a unique axial vector—the instantaneous angular velocity vector 𝛀(t) (with body components Ω_a = ½ ε_{abc} Ω_{cb} so that Ω 𝐮 = 𝛀 × 𝐮 for every 𝐮 ∈ ℝ³). Equivalently, in the inertial frame the spatial angular velocity 𝛀_{sp} = R 𝛀 satisfies d𝐞′_a/dt = 𝛀 × 𝐞′_a (writing 𝛀 for the geometric vector represented in whichever basis is in view).

::: proof Rotating-frame transport theorem and fictitious forces
Let 𝐀(t) = Σ_{a=1}^3 A_a(t) 𝐞′_a(t) be any differentiable vector function of time. Denote by (d𝐀/dt)_{rot} = Σ_a (dA_a/dt) 𝐞′_a(t) its time derivative as measured by an observer fixed in S′ (treating the rotating basis vectors as constant).

1. Transport operator. Differentiating 𝐀(t) in the inertial frame S via the product rule yields

   (d𝐀/dt)_{in} = Σ_a (dA_a/dt) 𝐞′_a + Σ_a A_a (d𝐞′_a/dt) = (d𝐀/dt)_{rot} + Σ_a A_a (𝛀 × 𝐞′_a) = (d𝐀/dt)_{rot} + 𝛀 × 𝐀.  {#eq:rot-operator}

   Thus the inertial time-derivative operator acts on all vector fields as the operator identity (d/dt)_{in} = (d/dt)_{rot} + 𝛀 ×. Notice in particular that for 𝐀 = 𝛀, 𝛀 × 𝛀 = 0, so (d𝛀/dt)_{in} = (d𝛀/dt)_{rot} = 𝛀̇ unambiguously.

2. Velocity transformation. Write the particle's inertial position as 𝐫_{in}(t) = 𝐑₀(t) + 𝐫(t), where 𝐫(t) is its position relative to O′. Applying {{num:eq:rot-operator}} to 𝐫 gives

   𝐯_{in} = 𝐕₀ + 𝐯_{rot} + 𝛀 × 𝐫,

   where 𝐕₀ = (d𝐑₀/dt)_{in} and 𝐯_{rot} = (d𝐫/dt)_{rot}.

3. Acceleration transformation. Applying {{num:eq:rot-operator}} a second time to 𝐯_{in} − 𝐕₀ = 𝐯_{rot} + 𝛀 × 𝐫 yields

   𝐚_{in} = 𝐀₀ + (d/dt)_{rot}(𝐯_{rot} + 𝛀 × 𝐫) + 𝛀 × (𝐯_{rot} + 𝛀 × 𝐫),

   expanding out to

   𝐚_{in} = 𝐀₀ + 𝐚_{rot} + 2 𝛀 × 𝐯_{rot} + 𝛀̇ × 𝐫 + 𝛀 × (𝛀 × 𝐫),  {#eq:rot-accel}

   where 𝐀₀ = (d²𝐑₀/dt²)_{in} and 𝐚_{rot} = (d²𝐫/dt²)_{rot}.

4. Equation of motion in S′. Substituting {{num:eq:rot-accel}} into Newton's second law m 𝐚_{in} = 𝐅 and isolating m 𝐚_{rot} yields

   m 𝐚_{rot} = 𝐅 − m 𝐀₀ − 2 m 𝛀 × 𝐯_{rot} − m 𝛀 × (𝛀 × 𝐫) − m 𝛀̇ × 𝐫.  {#eq:fictitious-all}
:::

Every term appended to the physical force 𝐅 on the right-hand side of equation {{num:eq:fictitious-all}} is proportional to the inertial mass m and originates purely from the non-inertial geometry of the frame rather than from any physical partner body; such terms are called {{define:fictitious force|fictitious forces}} (or inertial forces). There are four distinct contributions:

1. Translational inertial force −m 𝐀₀, uniform across space whenever the frame's origin accelerates linearly.
2. {{define:Coriolis force}} −2 m 𝛀 × 𝐯_{rot} = 2 m 𝐯_{rot} × 𝛀, first derived systematically by Gaspard-Gustave de Coriolis in his study of rotating machines,[@coriolis1829calcul] acting perpendicular to both the rotation axis and the particle's frame velocity 𝐯_{rot}; it vanishes for bodies at rest in S′ and does zero mechanical work in S′ since 𝐯_{rot} · (𝛀 × 𝐯_{rot}) = 0.
3. {{define:centrifugal force}} −m 𝛀 × (𝛀 × 𝐫) = m Ω² 𝐫_⊥, directed radially outward perpendicular to the axis of rotation, where 𝐫_⊥ = 𝐫 − (𝐫 · 𝛀̂) 𝛀̂ is the perpendicular distance vector from the axis; for constant 𝛀 it derives from the centrifugal potential U_{cf}(𝐫) = −½ m |𝛀 × 𝐫|².
4. Euler force −m 𝛀̇ × 𝐫, acting azimuthally whenever the frame's angular velocity changes in magnitude or direction.

Equation {{num:eq:fictitious-all}} immediately turns Newton's qualitative bucket experiment into an exact quantitative prediction.

::: proof Paraboloid free surface of Newton's rotating bucket
Consider water rotating rigidly at constant angular velocity 𝛀 = ω 𝐞̂_z inside a vertical cylinder in uniform gravity −g 𝐞̂_z. Because the fluid is at rest in the co-rotating frame S′ (𝐯_{rot} = 0, 𝐚_{rot} = 0, 𝛀̇ = 0), equation {{num:eq:fictitious-all}} reduces to the effective body-force field per unit mass

𝐠_{eff}(r, z) = −g 𝐞̂_z + ω² r 𝐞̂_r = −∇Φ_{eff},   Φ_{eff}(r, z) = g z − ½ ω² r²,

where r is the cylindrical distance from the rotation axis. A static inviscid fluid cannot sustain shear stress at its free surface, so the free surface must lie everywhere orthogonal to 𝐠_{eff}—that is, on an equipotential Φ_{eff}(r, z) = constant. Setting the surface height at the axis to z(0) = z₀ gives

z(r) = z₀ + ω² r² / (2 g),

an exact paraboloid of revolution whose focal length is g/(2 ω²), independent of the fluid's density.
:::

Now examine a smooth horizontal turntable turning at steady rate 𝛀 = ω 𝐞̂_z (𝐀₀ = 0, 𝛀̇ = 0), carrying a force-free puck (𝐅 = 0). If the puck is released from rest *on the table* at distance r₀ from the axis, in the inertial frame it has initial velocity ω r₀ perpendicular to the radius and travels along a straight tangent line s = ω r₀ t. Its radial distance from the axis therefore grows as

r(t) = √(r₀² + ω² r₀² t²) = r₀ √(1 + ω² t²).  {#eq:puck-radius}

For short times, r − r₀ = s²/(r + r₀) = ½ ω² r₀ t² + O(t⁴): the initial radial acceleration is ω² r₀, precisely the centrifugal term −𝛀 × (𝛀 × 𝐫) of {{num:eq:fictitious-all}}. As the puck acquires outward radial speed v_r = ṙ > 0, the Coriolis term −2 m 𝛀 × 𝐯_{rot} deflects it backward (opposite to the table's rotation), causing it to spiral outward and lag behind the initial radius. Conversely, a second puck held at rest *among the stars* at distance r₀ appears in S′ to orbit backward on a circle of radius r₀ at speed v_{rot} = ω r₀; its centripetal acceleration ω² r₀ toward the axis is supplied by the excess of inward Coriolis force 2 m ω² r₀ over outward centrifugal force m ω² r₀.

::: example turntable-forces Fictitious forces on a record turntable
A turntable rotates at 33⅓ revolutions per minute, ω = 2π (100/3)/60 = 3.4907 rad/s.

1. For a puck at rest in the inertial frame at r₀ = 0.1 m, the rotating observer sees uniform backward circular motion at speed v_{rot} = ω r₀ = 0.3491 m/s, requiring inward acceleration v_{rot}²/r₀ = 1.2185 m/s². In equation {{num:eq:fictitious-all}}, the outward centrifugal acceleration is ω² r₀ = 1.2185 m/s², while the inward Coriolis acceleration is 2 ω v_{rot} = 2.4369 m/s². Their net sum, 2.4369 − 1.2185 = 1.2185 m/s² inward, reproduces the circular orbit identically.
2. For a puck released from rest on the table at r₀ = 0.1 m, equation {{num:eq:puck-radius}} predicts its distance after t = 1 s to be r(1 s) = 0.1 m × √(1 + 3.4907²) = 0.3631 m, while its azimuthal lag behind the starting radius on the table is θ_{lag} = ω t − arctan(ω t) = 3.4907 − 1.2918 = 2.1989 rad = 126.0°.
:::

::: example eastward-deflection Eastward Coriolis deflection of a freely falling body
Drop a particle from rest in the Earth's rotating frame at northern latitude λ and height h ≪ R_E above the ground. Align the rotating basis at the drop site with 𝐞′_x east, 𝐞′_y north, and 𝐞′_z vertically upward along the local plumb line (which already absorbs the static centrifugal term into the effective local gravity 𝐠_{eff} = −g 𝐞′_z). Then 𝛀 = (0, ω cos λ, ω sin λ), and neglecting terms of order ω² h, equation {{num:eq:fictitious-all}} becomes

𝐚_{rot} = −g 𝐞′_z − 2 𝛀 × 𝐯_{rot}.

Solve perturbatively in the small dimensionless parameter ω t ≪ 1:
1. Zeroth order (ω = 0): 𝐯^{(0)}(t) = (0, 0, −g t), 𝐫^{(0)}(t) = (0, 0, h − ½ g t²).
2. First order in ω: substituting 𝐯^{(0)} into the Coriolis acceleration gives

   −2 𝛀 × 𝐯^{(0)} = −2 (0, ω cos λ, ω sin λ) × (0, 0, −g t) = (2 ω g t cos λ, 0, 0),

   directed purely eastward. Integrating twice from rest yields the famous eastward drift

   x(t) = ⅓ ω g cos λ · t³ = ⅓ ω cos λ √(8 h³ / g).

At the equator (λ = 0, ω = 7.2921 × 10⁻⁵ rad/s, g = 9.80 m/s²) for a drop of h = 100 m (t = √(2h/g) = 4.518 s), the particle lands x = ⅓ (7.2921 × 10⁻⁵)(9.80)(4.518)³ = 2.20 cm east of the plumb line—a direct mechanical consequence of the Earth's rotation, observed by Guglielmini, Benzenberg, and Reich in mineshafts and towers. (At second order in ω, the eastward velocity ẋ = ω g t² cos λ feeds back into −2 𝛀 × 𝐯^{(1)} to produce a tiny southward deflection y = −⅙ ω² g sin(2λ) t⁴, of order 10⁻⁵ m for a 100 m drop.)
:::

::: figure turntable
{{svg:ch09.turntable}}
Motion of two force-free pucks over 1 s on a frictionless turntable rotating at ω = 3.4907 rad/s, drawn in the rotating frame (left) and the inertial frame (right); filled dots mark t = 0 and open rings mark t = 1 s. The pink puck, released from rest on the table at r₀ = 0.1 m, spirals outward while lagging 126° behind its initial radius in the table frame, whereas in the inertial frame it glides uniformly along the tangent line. The blue puck, released at rest in the inertial frame, remains fixed there and traces the backward circle of radius 0.1 m on the table.
:::

::: sim
`worlds/book/TURNTABLE_FREE_PUCKS.scene` evolves the two pucks directly in the rotating frame via `frame turning` at ω = 3.490 6585 rad/s, so the Lagrangian kinetic energy ½ m |𝐯_{rot} + 𝛀 × 𝐫|² automatically generates both centrifugal and Coriolis forces without explicit force terms. Stepped by fourth-order Runge–Kutta at h = 0.5 ms for 1 s and transformed back to inertial coordinates by `tools/book_figures/part1_newton_runs.py`, the first puck remains collinear with its inertial tangent to 2 × 10⁻¹⁴ m and reaches r = 0.363 107 377 557 m (matching equation {{num:eq:puck-radius}} to twelve digits) with a 126° lag on the table, while the second remains stationary in the inertial frame to 1 × 10⁻¹⁴ m; the Jacobi-frame energy stays constant to 4 × 10⁻¹⁴ J.

Similarly, `worlds/book/TWO_GLOBES_TURNING.scene` models the slower pair of `TWO_GLOBES` in a frame co-rotating at 1 rad/s with the globes at rest 1.000 05 m apart. Stepped by the implicit midpoint rule at h = 10 ms for 6.3 s, neither globe drifts by more than 6 × 10⁻¹⁶ m and the stretch stays at 5.000 250 0 × 10⁻⁵ m to 2 × 10⁻¹⁵ m, confirming exact balance between spring tension and the centrifugal force. Modeling Newton's rotating water bucket itself requires continuum fluid dynamics and is deferred to Chapter 16.
:::

## The third law and multi-particle conservation theorems {#sec:third-law}

Newton motivates the third law first by contact stresses—pressing a stone with a finger, or a horse drawing a stone by a rope—and then gives a decisive reductio ad absurdum for mutual attractions in the scholium to the laws.[@newton1726principia, Axioms, Law III and Schol.] Place an obstacle between two mutually attracting bodies A and B. If A pulled B more strongly than B pulled A, the rigid composite of A, B, and the obstacle would experience a net unbalanced internal force and accelerate indefinitely in empty space, violating Law I. Newton verified the equality experimentally by floating a lodestone and a piece of iron in separate vessels on still water: they draw together until they touch, press equally against each other, and rest in equilibrium.

The deep mathematical power of Law III emerges when we pass from two bodies to an arbitrary N-particle system with masses m₁, …, m_N at inertial positions 𝐫₁, …, 𝐫_N. Decompose the total force acting on particle i into external forces 𝐅_i^{ext} (from agents outside the system) and pairwise internal forces 𝐅_{ij} exerted on particle i by particle j (with 𝐅_{ii} = 0):

m_i d²𝐫_i/dt² = d𝐩_i/dt = 𝐅_i^{ext} + Σ_{j≠i} 𝐅_{ij}.

Define the total mass M = Σ_{i=1}^N m_i, the *centre of mass* 𝐑 = (1/M) Σ_{i=1}^N m_i 𝐫_i, the total linear momentum 𝐏 = Σ_{i=1}^N 𝐩_i = M 𝐑̇, and the total angular momentum about the inertial origin O, 𝐋 = Σ_{i=1}^N 𝐫_i × 𝐩_i.

::: proof Centre-of-mass momentum and angular momentum theorems from Newton III
1. Total linear momentum (weak Newton III). Summing the equations of motion over i = 1, …, N yields

   M d²𝐑/dt² = d𝐏/dt = Σ_{i=1}^N 𝐅_i^{ext} + Σ_{i=1}^N Σ_{j≠i} 𝐅_{ij}.

   Pair each ordered term (i, j) with its reverse (j, i):

   Σ_{i=1}^N Σ_{j≠i} 𝐅_{ij} = ½ Σ_{i≠j} (𝐅_{ij} + 𝐅_{ji}).

   By the weak third law 𝐅_{ij} + 𝐅_{ji} = 0, the entire internal double sum vanishes identically, giving the centre-of-mass theorem:

   M d²𝐑/dt² = d𝐏/dt = 𝐅^{ext},   𝐅^{ext} = Σ_{i=1}^N 𝐅_i^{ext}.  {#eq:com-momentum}

   In particular, for an isolated system (𝐅^{ext} = 0), 𝐏 is strictly conserved and the centre of mass moves uniformly along a straight line regardless of the complexity of internal collisions or forces.

2. Total angular momentum (strong Newton III). Differentiating 𝐋 = Σ_i 𝐫_i × 𝐩_i and noting that 𝐫̇_i × 𝐩_i = 𝐯_i × (m_i 𝐯_i) = 0 gives

   d𝐋/dt = Σ_{i=1}^N 𝐫_i × 𝐅_i^{ext} + Σ_{i=1}^N Σ_{j≠i} 𝐫_i × 𝐅_{ij}.

   Symmetrizing the internal double sum over unordered pairs {i, j} and using weak Newton III (𝐅_{ji} = −𝐅_{ij}) yields

   Σ_{i≠j} 𝐫_i × 𝐅_{ij} = ½ Σ_{i≠j} (𝐫_i × 𝐅_{ij} + 𝐫_j × 𝐅_{ji}) = ½ Σ_{i≠j} (𝐫_i − 𝐫_j) × 𝐅_{ij}.

   Weak Newton III alone does NOT annihilate this sum: two equal and opposite forces offset laterally form an internal torque couple that would spin up an isolated system from rest! Under the strong third law—central pairwise forces satisfying (𝐫_i − 𝐫_j) × 𝐅_{ij} = 0—every internal pair vanishes identically, establishing the angular momentum theorem:

   d𝐋/dt = 𝛕^{ext},   𝛕^{ext} = Σ_{i=1}^N 𝐫_i × 𝐅_i^{ext}.  {#eq:com-angular}

3. Koenig's decomposition. Write each position and velocity relative to the centre of mass as 𝐫_i = 𝐑 + 𝐫′_i and 𝐯_i = 𝐑̇ + 𝐯′_i, so Σ_i m_i 𝐫′_i = 0 and Σ_i m_i 𝐯′_i = 0. Expanding 𝐋 = Σ_i (𝐑 + 𝐫′_i) × m_i (𝐑̇ + 𝐯′_i) kills both cross terms (𝐑 × Σ_i m_i 𝐯′_i = 0 and (Σ_i m_i 𝐫′_i) × 𝐑̇ = 0), splitting total angular momentum cleanly into orbital motion of the centre of mass plus internal angular momentum about the centre of mass:

   𝐋 = 𝐑 × 𝐏 + Σ_{i=1}^N 𝐫′_i × 𝐩′_i = 𝐋_{orb} + 𝐋_{int}.

   Even when the centre of mass accelerates under external forces, differentiating 𝐋_{int} = Σ_i 𝐫′_i × m_i 𝐯′_i shows that the inertial force −m_i 𝐑̈ drops out via (Σ_i m_i 𝐫′_i) × 𝐑̈ = 0, so d𝐋_{int}/dt = Σ_i 𝐫′_i × 𝐅_i^{ext} holds about the moving centre of mass without fictitious torque terms.
:::

The necessity of strong Newton III is not merely formal. Two moving point charges interacting via the magnetic Biot–Savart force exert forces that violate even weak Newton III instantaneously; mechanical momentum and angular momentum are restored in electromagnetism only when the momentum and angular momentum carried by the electromagnetic field itself are included in the conservation budget (Part V). Within instantaneous central-force mechanics, however, equations {{num:eq:com-momentum}} and {{num:eq:com-angular}} unify Wallis's impact rules, Huygens's "wonderful law" of the centre of gravity ({{ref:ch:7}}), and rigid-body dynamics into two exact identities.

### Newton's pendulum-collision experiments and inelastic dissipation

To verify Law III quantitatively across materials of differing elasticity, Newton performed a series of 10-foot ballistic-pendulum collision measurements, reported in the scholium to the laws.

::: forms Principia, Scholium to the laws, the collisions of pendulums
Two bodies A and B hang on equal threads from the points C and D so that they meet at the bottom. It is a proposition known to geometers that the velocity of a pendulum at its lowest point is as the chord of the arc it has fallen through. A body let go from R comes back after one going and returning not to R but to V, short of it by RV, the retardation from the resistance of the air. Take ST, a fourth part of RV, set in the middle of RV: a body let go from S reaches the lowest point with very nearly the velocity it would have if it had fallen in a vacuum from T. Measure in the same way, by the chords and with the same correction, the places to which the bodies rise after the blow. Trying the thing with pendulums of ten feet, with unequal as well as equal bodies, and making them meet after a descent through large spaces, as of 8, 12 or 16 feet, Newton always found, within an error of less than 3 inches, that the changes of motion were equal and toward contrary parts. If A with 9 parts of motion strikes B at rest, and keeps 2, B goes off with 7. If A with 12 parts meets B with 6, and A goes back with 2, B goes back with 8, each changed by 14 parts. If A with 14 parts overtakes B with 5, and goes on with 5, B goes on with 14, 9 parts having passed from A to B. Bodies that are not perfectly hard separate with a smaller relative velocity than they met with; balls of wool, wound tight, parted with a relative velocity to the one they met with as about 5 to 9, balls of steel with almost the same, balls of cork with a little less, and balls of glass as about 15 to 16.[@newton1726principia, Axioms, Schol.]
::: modern
For two bodies of masses m_A and m_B colliding collinearly with initial velocities u_A, u_B and final velocities v_A, v_B, momentum conservation and Newton's empirical impact law give

m_A v_A + m_B v_B = m_A u_A + m_B u_B,   v_B − v_A = e (u_A − u_B),  {#eq:restitution}

where e ∈ [0, 1] is the {{define:coefficient of restitution}}, characteristic of the colliding materials (≈ 5/9 for tightly wound wool, ≈ 15/16 for glass, and 1 for perfectly elastic bodies).
:::

::: figure apparatus
{{svg:ch09.apparatus}}
Newton's 10-foot collision pendulums drawn to scale: equal balls A and B suspended from C and D meet at the lowest point. Ball A is released from R along an arc of chord 9 ft (blue); swinging freely in air, it returns after one full oscillation to V, losing 11.4 in. of arc to air drag. Newton places the segment ST = ¼ RV symmetrically within RV (pink marks) to estimate the quarter-cycle drag loss during descent from S and rise after impact.
:::

Newton converts measured release and rebound arcs into impact speeds through a neat circle theorem. A bob suspended on a thread of length ℓ and released at an arc of chord c drops through a vertical height h related to the circle's diameter 2ℓ by similar right triangles in a semicircle ({{ref:ch:8}}): c² = 2 ℓ h. In vacuum, v² = 2 g h = g c²/ℓ, so the speed at the bottom is strictly linear in the chord even for arbitrarily large release angles:

v = c √(g/ℓ).  {#eq:chord-speed}

For ℓ = 10 English feet = 3.048 m and g = 9.8202 m/s², a 9-foot chord (2.7432 m) corresponds to v = 4.924 m/s and a 12-foot chord to 6.565 m/s. Newton's quarter-deficit drag correction ¼ RV assumes that each of the four quarter-swings of a complete cycle suffers equal arc loss; while accurate on the initial descent, it systematically overcorrects a slow post-collision rebound because quadratic aerodynamic drag scales as v² rather than linearly with amplitude.

Solving equation {{num:eq:restitution}} in the centre-of-mass frame exposes the exact energy budget of Newton's restitution law.

::: proof Two-body restitution kinematics and kinetic energy dissipation
Let M = m_A + m_B be the total mass, μ = m_A m_B / M the reduced mass, V = (m_A u_A + m_B u_B)/M the invariant centre-of-mass velocity, and u_{rel} = u_A − u_B the closing speed.

1. Transform to centre-of-mass velocities u′_A = u_A − V = (m_B/M) u_{rel} and u′_B = u_B − V = −(m_A/M) u_{rel}.
2. Momentum conservation fixes m_A v′_A + m_B v′_B = 0, while Newton's impact law v′_B − v′_A = e u_{rel} yields v′_A = −e u′_A and v′_B = −e u′_B: in the centre-of-mass frame, impact simply reverses both velocities and scales their magnitudes by e.
3. Transforming back to the inertial frame gives the exact post-collision velocities

   v_A = u_A − (1 + e) (m_B / M) (u_A − u_B),   v_B = u_B + (1 + e) (m_A / M) (u_A − u_B),

   showing that the transferred impulse is J = (1 + e) μ (u_A − u_B).
4. By Koenig's kinetic-energy split, K = ½ M V² + ½ μ u_{rel}². Since V is conserved and v_{rel} = −e u_{rel}, the change in total kinetic energy is

   ΔK = K_f − K_i = −½ μ (1 − e²) (u_A − u_B)².

   Thus passive mechanical impacts (ΔK ≤ 0) restrict e ≤ 1, with e = 1 corresponding to exact elastic energy conservation and e = 0 to maximal dissipation (completely inelastic sticking in the centre-of-mass frame).
:::

Newton's three illustrative cases (read for equal masses, so velocity is proportional to momentum parts) satisfy momentum conservation identically and yield e = 5/9 for the first two (wool) and e = 1 for the third (elastic exchange):

| Case | Before (A, B) | After (A, B) | Sum before | Sum after | Restitution e |
|---|---|---|---|---|---|
| A strikes B at rest | 9, 0 | 2, 7 | 9 | 9 | (7 − 2)/9 = 5/9 |
| A meets B | 12, −6 | −2, 8 | 6 | 6 | (8 + 2)/(12 + 6) = 5/9 |
| A overtakes B | 14, 5 | 5, 14 | 19 | 19 | (14 − 5)/(14 − 5) = 1 |

Newton's stated experimental precision of 3 inches across descents of 8 to 16 feet corresponds to relative momentum agreement within 1.6% to 3.1%.

::: figure collisions
{{svg:ch09.collisions}}
Post-impact momentum parts for two equal wool balls on 10-foot suspensions (striker's initial direction positive): Newton's reported parts (black) compared against contact-dynamics solutions. The 9-versus-0 collision is evaluated both from exact impact velocities and via Newton's chord-and-quarter-deficit reduction; the 12-versus-−6 head-on collision is compared against the prediction derived from the first collision's restitution ratio.
:::

::: sim
`worlds/book/NEWTON_COLLISION_PENDULUMS.scene` and `NEWTON_COLLISION_PENDULUMS_MEETING.scene` model two equal wool balls (radius 0.05 m, mass 0.157 kg) on 3.048 m threads from pivots 0.1 m apart under spherical-Earth gravity, regularized quadratic air drag R = ⅓ c |𝐯|² √(|𝐯|² + u²) (c = 0.00221 kg/m, u = 10⁻⁶ m/s), and a compliant viscoelastic contact (stiffness 20 000 N/m softened over 0.5 mm, linear damping 14.574 kg/s calibrated to yield e ≈ 5/9 at 5 m/s without hardcoding restitution). Emitted C code stepped by fourth-order Runge–Kutta at h = 0.125 ms (`tools/book_figures/emitted_runs.py` and `part1_newton_runs.py`; halving to 62.5 μs shifts post-impact speeds by < 5 × 10⁻⁵ m/s) reproduces Newton's measurements closely:

- 9 parts striking rest: the striker arrives at 4.794 m/s (2.6% below the vacuum chord speed 4.924 m/s), contact lasts 7.6 ms with 7.3 mm peak compression, and the balls separate at 1.063 and 3.732 m/s (1.995 and 7.006 parts; e = 0.557 against 5/9 = 0.556). Total momentum changes by only 3.2 × 10⁻⁴ kg m/s from external gravity and drag during the 7.6 ms contact. Reducing the rebound arcs by Newton's quarter-deficit rule (11.4 in. lone-ball loss) yields 2.23 and 7.08 parts, overcorrecting the slow striker by 0.23 parts (2.8 in. of chord, inside Newton's 3 in. tolerance).
- 12 parts meeting −6 parts: arrival speeds 6.335 and −3.223 m/s (12 and −6.106 parts) yield separation at −1.103 and 4.213 m/s (−2.090 and 7.981 parts against −2 and 8, matching the first collision's restitution prediction −2.096 and 7.990 parts).
:::

Every collision transfers momentum between partners without altering the total vector sum, regardless of internal inelasticity. Law III governs the conserved total momentum; the coefficient of restitution parametrizes the internal dissipation of relative kinetic energy, a constitutive contact law taken up in Chapter 15.

## Problems

::: problem quantity-of-motion computational
A 0.2 kg ball moving east at 5 m/s strikes a 0.3 kg ball moving west at 2 m/s; after impact the first ball moves west at 1 m/s. Find the second ball's post-impact velocity from Law III, the coefficient of restitution e, the fraction of total kinetic energy dissipated in the collision, and Descartes's unsigned quantity of motion before and after.
::: shows
Taking east positive: P_i = 0.2(5) + 0.3(−2) = 0.4 kg m/s. Conservation gives 0.2(−1) + 0.3 v_B = 0.4, so v_B = 2 m/s east. Relative speeds: closing u_{rel} = 7 m/s, parting v_{rel} = 2 − (−1) = 3 m/s, so e = 3/7. Reduced mass μ = (0.2 × 0.3)/0.5 = 0.12 kg, initial energy K_i = 2.5 + 0.6 = 3.1 J, dissipation |ΔK| = ½ μ (1 − e²) u_{rel}² = 0.06 × (40/49) × 49 = 2.4 J (77.4% of K_i; final K_f = 0.1 + 0.6 = 0.7 J). Descartes's unsigned sum drops from 1.6 to 0.8 kg m/s.
:::

::: problem lemma-two derivation
For a continuously increasing curve y = f(x) on [a, b], prove that the difference between the circumscribed and inscribed Darboux sums of Lemma II on a uniform partition of n subintervals equals (b − a)(f(b) − f(a))/n, and verify that for f(x) = x^p (p > 0) on [0, 1] the ratio L_n/U_n satisfies 1 − L_n/U_n = (p + 1)/n + O(n⁻²).
::: shows
On [x_{k−1}, x_k], the upper rectangle has height f(x_k) and the lower has f(x_{k−1}); summing their differences telescopes to (Δx) Σ_{k=1}^n [f(x_k) − f(x_{k−1})] = ((b − a)/n)(f(b) − f(a)). For f(x) = x^p on [0, 1], U_n − L_n = 1/n while U_n → ∫₀¹ x^p dx = 1/(p + 1), so 1 − L_n/U_n = (U_n − L_n)/U_n = (1/n)/(1/(p + 1) + O(n⁻¹)) = (p + 1)/n + O(n⁻²).
:::

::: problem lemma-seven computational
On a unit circle, evaluate chord/arc and tangent/arc for θ = 1° and θ = 4°, compare their deviations from unity with the asymptotic formulas −θ²/24 and +θ²/3, and verify the 16-to-1 scaling and 8-to-1 excess-to-shortfall ratio.
::: shows
At θ = 1° = 0.017 453 29 rad: chord/arc = 0.999 987 30 (shortfall 1.270 × 10⁻⁵ vs. θ²/24 = 1.269 × 10⁻⁵) and tangent/arc = 1.000 101 54 (excess 1.0154 × 10⁻⁴ vs. θ²/3 = 1.0154 × 10⁻⁴; ratio 8.00). At θ = 4° = 0.069 813 17 rad: chord/arc = 0.999 796 9 (shortfall 2.031 × 10⁻⁴, 16.0 times larger) and tangent/arc = 1.001 627 6 (excess 1.6276 × 10⁻³, 16.03 times larger).
:::

::: problem newton-pendulum estimate
Newton's suspensions were 11 ft long. How long would the gold box take to lead the wooden box by a quarter period if η = 10⁻⁴? What is the maximum permissible mismatch δℓ in effective pendulum length if that systematic error must stay below 10⁻⁴, and how does shortening the string to 3 ft affect both the observation time and the machining tolerance δℓ?
::: shows
A quarter-period lead needs N = (P/4)/(½ η P) = 1/(2η) = 5000 cycles. At ℓ = 11 ft (P = 3.671 s), N P = 5.10 hours; length tolerance δℓ < η ℓ = 0.335 mm. At ℓ = 3 ft = 0.9144 m (P = 1.917 s), the cycle count is still 5000, cutting the time to 2.66 hours, but tightening the length tolerance to δℓ < 0.091 mm—illustrating the trade-off between faster beat accumulation and tighter mechanical metrology.
:::

::: problem galilean-algebra derivation
Using the group composition law of Gal(3) proved in {{ref:sec:frames}}, compute the group commutator g₁ g₂ g₁⁻¹ g₂⁻¹ between: (a) a pure time translation g₁ = (I, 0, 0, s) and a pure boost g₂ = (I, 𝐕, 0, 0); and (b) a pure spatial rotation g₁ = (R, 0, 0, 0) and a pure boost g₂ = (I, 𝐕, 0, 0). Interpret both non-zero commutators geometrically.
::: shows
(a) g₁ g₂ = (I, 𝐕, 0, s), while g₂ g₁ = (I, 𝐕, 𝐕 s, s); hence g₁ g₂ g₁⁻¹ g₂⁻¹ = (I, 0, −𝐕 s, 0), a pure spatial translation by −𝐕 s: advancing the clock before boosting shifts the spatial origin by the distance travelled during s. (b) g₁ g₂ = (R, R 𝐕, 0, 0) and g₁⁻¹ g₂⁻¹ = (Rᵀ, −Rᵀ 𝐕, 0, 0), giving g₁ g₂ g₁⁻¹ g₂⁻¹ = (I, (R − I) 𝐕, 0, 0), a pure boost by the rotated velocity difference (R − I) 𝐕: boosts transform as vectors under spatial rotations.
:::

::: problem turntable-coriolis derivation
A puck slides outward along a frictionless radial groove cut into a turntable rotating at steady rate ω, maintained at constant radial speed u relative to the groove. Use equation {{num:eq:fictitious-all}} to find the exact normal force exerted by the groove wall as a function of time, verify the result directly from the inertial-frame angular momentum theorem dL_z/dt = τ_z, and show that the groove does positive mechanical work at rate P = 2 m ω² u r(t) in the inertial frame.
::: shows
In the rotating frame, 𝐫 = r(t) 𝐞′_r, 𝐯_{rot} = u 𝐞′_r, 𝐚_{rot} = 0, and 𝛀 = ω 𝐞′_z. Equation {{num:eq:fictitious-all}} gives 0 = 𝐅_{groove} − 2 m ω u 𝐞′_θ + m ω² r 𝐞′_r, so the radial constraint force (if any) must balance −m ω² r while the azimuthal groove wall exerts N_θ = 2 m ω u in the direction of rotation (forward). In the inertial frame, L_z = m r² ω, so τ_z = r N_θ = dL_z/dt = 2 m r ṙ ω = 2 m r ω u ⇒ N_θ = 2 m ω u identically. The inertial velocity of the contact point along 𝐞′_θ is ω r, so the groove delivers power P = N_θ (ω r) = 2 m ω² u r(t), supplying both the growing rotational kinetic energy ½ m ω² r² and the work against the radial constraint.
:::

::: problem foucault-precession derivation
For a long simple pendulum of length ℓ and natural frequency ω₀ = √(g/ℓ) swinging at small horizontal amplitudes (x, y ≪ ℓ) at northern latitude λ on the rotating Earth (ω ≪ ω₀), linearize equation {{num:eq:fictitious-all}} in the local east–north tangent plane (x, y) to obtain the coupled equations

ẍ − 2 ω sin λ · ẏ + ω₀² x = 0,   ÿ + 2 ω sin λ · ẋ + ω₀² y = 0.

Introduce the complex displacement ζ = x + i y, solve the resulting second-order ODE exactly, and show that to leading order in ω/ω₀ the plane of oscillation precesses clockwise (in the northern hemisphere) at the Foucault rate Ω_F = −ω sin λ.
::: shows
With 𝛀 = (0, ω cos λ, ω sin λ) and vertical velocity ż = O(x/ℓ) negligible at small angles, −2 𝛀 × 𝐯_{rot} has horizontal components (2 ω sin λ · ẏ, −2 ω sin λ · ẋ); combined with the restoring acceleration −ω₀² (x, y) this yields the coupled pair. Forming ζ = x + i y gives ζ̈ + 2 i Ω_z ζ̇ + ω₀² ζ = 0 where Ω_z = ω sin λ. Trying ζ = e^{i α t} gives α² + 2 Ω_z α − ω₀² = 0, so α = −Ω_z ± ω_1 with ω_1 = √(ω₀² + Ω_z²). Thus ζ(t) = e^{−i Ω_z t} (A cos(ω_1 t) + B sin(ω_1 t)): the oscillation ellipse (in particular a planar swing with A real, B = 0) rotates uniformly as e^{−i ω sin λ · t}, clockwise at rate ω sin λ in the northern hemisphere (period 24 h / sin λ).
:::

::: problem chord-rule computational
A ball on a 10-foot thread is released from an 8-foot chord and returns after one full swing to a 7-foot-9-inch chord. Apply Newton's quarter-deficit correction to determine the equivalent vacuum release chord and lowest-point speed, and estimate the error introduced by assuming linear rather than quadratic velocity dependence of drag on a rebound of half that chord.
::: shows
The full-cycle deficit is RV = 3 in.; one quarter is 0.75 in., giving an equivalent vacuum chord of 7 ft 11¼ in. = 2.4194 m and speed v = 2.4194 √(9.8202/3.048) = 4.343 m/s by equation {{num:eq:chord-speed}}. Under quadratic drag F_d ∝ v², the energy lost per quarter-swing scales as ∫ v² ds ∝ c³, whereas the potential energy at chord c scales as c², so fractional chord loss Δc/c scales linearly with c (Δc ∝ c²). On a rebound of chord c/2, the true quarter-swing loss is (1/4) of the full-chord loss (0.19 in.), so adding 0.75 in. overestimates the rebound chord by about 0.56 in. (1.2% of the 4-foot chord).
:::

::: problem weak-vs-strong-iii conceptual
Consider two unit masses connected by a massless rigid rod of length d that interact via equal and opposite forces 𝐅₁₂ = F₀ 𝐞̂_y and 𝐅₂₁ = −F₀ 𝐞̂_y perpendicular to the rod lying along the x-axis (weak Newton III satisfied, strong Newton III violated). Show explicitly that the centre of mass remains strictly at rest while the system spins up indefinitely with constant angular acceleration, violating conservation of angular momentum and energy. Explain briefly why a pair of moving electric charges interacting via magnetic Lorentz forces can violate mechanical Newton III without violating overall momentum conservation.
::: shows
Total force 𝐅₁₂ + 𝐅₂₁ = 0, so 𝐑̈ = 0 and the centre of mass stays fixed at the midpoint. The internal torque about the midpoint is (𝐫₁ − 𝐫₂) × 𝐅₁₂ = (d 𝐞̂_x) × (F₀ 𝐞̂_y) = d F₀ 𝐞̂_z ≠ 0, giving dL_z/dt = d F₀ > 0 and unbounded growth of angular momentum and rotational kinetic energy ½ I ω² = (d F₀ t)²/(2 I). For moving charges, the magnetic forces depend on velocities and need not be equal and opposite instantaneously; however, the electromagnetic field itself stores linear momentum density ε₀ 𝐄 × 𝐁 and angular momentum density ε₀ 𝐫 × (𝐄 × 𝐁), so d(𝐏_{mech} + 𝐏_{field})/dt = 0 and d(𝐋_{mech} + 𝐋_{field})/dt = 0 hold identically.
:::

## Further reading

- Isaac Newton, *The Principia: Mathematical Principles of Natural Philosophy*, translated by I. Bernard Cohen and Anne Whitman (1999), with Cohen's guide to the axioms, corollaries, and Book I lemmas.
- Ian Bruce, *Isaac Newton's Philosophiae Naturalis Principia Mathematica*, annotated third-edition Latin and English translation at 17centurymaths.com.
- S. Chandrasekhar, *Newton's Principia for the Common Reader* (1995), modern analytical reconstructions of the key propositions.
- Ernst Mach, *The Science of Mechanics* (1883; English 1893), chapter II, for the operational critique of mass, inertia, and absolute rotation.[@mach1893]
- V. I. Arnold, *Mathematical Methods of Classical Mechanics*, 2nd ed. (Springer, 1989), Chapter 1, for the Galilean group structure of classical spacetime.
- G.-G. Coriolis, *Du calcul de l'effet des machines* (1829) and "Sur les équations du mouvement relatif des systèmes de corps" (1835), for the original vector dynamics in rotating frames.[@coriolis1829calcul]
