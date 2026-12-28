# Newton's laws

A stone let go from a sling flies off along the tangent, as Huygens's ball did when its thread was cut ({{ref:ch:8}}). A puck struck across a frozen pond slides a long way, slowing a little, and the smoother the ice the farther it goes. Neither is ever left wholly alone: the Earth pulls the stone down, the ice and the air rub the puck. Nobody has seen a body on which nothing acts, and yet the first law of motion is a statement about such a body. It says what the body does, and on the way it has to say what "nothing acts" means, and what the body's motion is reckoned against.

Isaac Newton set the laws at the head of his *Philosophiae naturalis principia mathematica*, printed in London in 1687 and twice revised, in 1713 and 1726. The book opens with eight definitions, a scholium on time, space and motion, and three axioms, which Newton also calls the laws of motion, with six corollaries. The three books that follow apply them: the first to bodies moving under forces directed to centres, the second to bodies moving in resisting media, the third to the system of the world. The Latin quoted below is that of the third edition; the English follows Ian Bruce's translation of it, closely but not always word for word.[@newton1726principia, Defs. and Axioms]

## Definitions and Axioms {#sec:axioms}

The first definition names the property of a body that the laws are about.

::: forms Principia, Definition I
"Quantitas materiae est mensura eiusdem orta ex illius densitate et magnitudine conjunctim." The quantity of matter is a measure of the same arising jointly from the density and the magnitude. "Innotescit ea per corporis cuiusque pondus: Nam ponderi proportionalem esse reperi per experimenta pendulorum accuratissime instituta, uti posthac docebitur." It becomes known through the weight of each body, for I have found it proportional to the weight by experiments with pendulums made most accurately, as will be shown later.[@newton1726principia, Def. I]
::: modern
The quantity of matter is the {{define:mass}} m, in kilograms. Newton's product of density and bulk, m = ρV with ρ the density and V the volume, gives no measure until density has one of its own, and density is mass in a volume. The second sentence gives the measure that is used: the weight, which a balance compares. That the weight is proportional to the mass is a claim of experiment, and {{ref:sec:pendulums}} follows the experiment.
:::

::: forms Principia, Definition II
"Quantitas motus est mensura eiusdem orta ex velocitate et quantitate materiae conjunctim." The quantity of motion is a measure of the same arising from the velocity and the quantity of matter jointly.[@newton1726principia, Def. II]
::: modern
The quantity of motion is the {{define:momentum}}, 𝐩 = m𝐯, in kilograms metres per second: the mass times the velocity, a directed quantity with the direction of the velocity.
:::

Descartes's quantity of motion was size times speed, counted without regard to direction, and it failed the collisions of {{ref:ch:7}}. Wallis and Huygens counted motions in contrary directions with contrary signs, and their signed sum survived every collision of hard and soft bodies there. Newton's definition is the same product, and the laws treat it as theirs did: a change of motion is made "along the right line" of the force, motions toward contrary parts subtract, and two motions in different directions compound by the parallelogram, his first corollary. With the directed segments of {{ref:ch:6}}, the quantity of motion is the vector m𝐯. A body of 2 kg moving east at 3 m/s and a body of 3 kg moving west at 2 m/s have quantities of motion 6 kg m/s east and 6 kg m/s west; their sum is zero, where Descartes's sum is 12 kg m/s.

The third and fourth definitions separate what a body has in itself from what is done to it.

::: forms Principia, Definitions III and IV
"Materiae vis insita est potentia resistendi, qua corpus unumquodque, quantum in se est, perseverat in statu suo vel quiescendi vel movendi uniformiter in directum." The innate force of matter is a power of resisting, by which each body, as much as in it lies, perseveres in its state either of rest or of moving uniformly straight forward. It may be called, "nomine significantissimo", by a most significant name, the force of inertia, "vis Inertiae".

"Vis impressa est actio in corpus exercita, ad mutandum eius statum vel quiescendi vel movendi uniformiter in directum. Consistit haec vis in actione sola, neque post actionem permanet in corpore." The impressed force is an action exercised on a body to change its state of rest or of uniform motion straight forward. This force consists in the action alone, and does not remain in the body after the action.[@newton1726principia, Defs. III–IV]
::: modern
The "force of inertia" is not a force in the modern sense. It is the property of keeping one's state, now called {{define:inertia}}, and its measure is the mass. The impressed force is what is now called the {{define:force}} 𝐅, in newtons. The last sentence of Definition IV parts company with the impetus of Buridan ({{ref:ch:7}}), a force given to a thrown body that resides in it and carries it along. On Newton's account nothing resides in the body to keep it moving; a body keeps moving because nothing changes its state.
:::

A body left alone, then, is a body on which no impressed force acts. The three laws follow.

::: forms Principia, the laws of motion
Lex I. "Corpus omne perseverare in statu suo quiescendi vel movendi uniformiter in directum, nisi quatenus a viribus impressis cogitur statum illum mutare." Every body perseveres in its state of rest or of moving uniformly straight forward, except in so far as it is compelled to change that state by impressed forces.

Lex II. "Mutationem motus proportionalem esse vi motrici impressae, & fieri secundum lineam rectam qua vis illa imprimitur." The change of motion is proportional to the motive force impressed, and is made along the right line in which that force is impressed.

Lex III. "Actioni contrariam semper & aequalem esse reactionem: sive corporum duorum actiones in se mutuo semper esse aequales & in partes contrarias dirigi." To an action there is always a contrary and equal reaction: or the actions of two bodies on each other are always equal and directed to contrary parts.[@newton1726principia, Axioms]
::: modern
I. If no force acts on a body, its velocity 𝐯 does not change.

II. The change of a body's momentum is proportional to the force impressed on it and has the force's direction. For a blow, Δ𝐩 = 𝐉, the change of momentum equals the impulse 𝐉 of the blow. For a force 𝐅 that acts steadily through the time t, in equal times it makes equal changes, and

𝐅 t = m𝐯 − m𝐯₀.  {#eq:impulse}

III. If body A acts on body B with the force 𝐅_AB, B acts on A with 𝐅_BA = −𝐅_AB, at every moment.
:::

Newton's second law compares changes of motion with the forces that make them; it is a proportion, and the proportion needs a unit of force to become an equation. With the newton defined as the force that changes the momentum of a body by 1 kg m/s in each second, equation {{num:eq:impulse}} holds with the constant of proportion 1. Read for a steady force, it is Galileo's uniformly accelerated motion of {{ref:ch:5}}. The weight of a falling body is a force that does not change as it falls, so it adds equal quickenings in equal times: dividing equation {{num:eq:impulse}} by m t,

(𝐯 − 𝐯₀)/t = 𝐅/m,

the velocity grows by the same amount, 𝐅/m, in each second, as Galileo's v = a t has it. A body of 1 kg falling at the Earth's surface gains 9.82 m/s in each second, so its weight is 9.82 N.

The second law also says how forces combine. Two forces that act together on one body each make the change of motion they would make alone, along its own line, and the changes compound as two motions do in Stevin's parallelogram of {{ref:ch:6}}. Newton's first corollary states it: a body acted on by two forces together describes the diagonal of a parallelogram in the time in which it would describe its sides under the forces separately.[@newton1726principia, Axioms, Cor. I] A body of 1 kg pulled by 3 N east and 4 N north for 2 s gains 6 kg m/s east and 8 kg m/s north, 10 kg m/s along the diagonal: it moves as if pulled by 5 N along that line.

## First and last ratios {#sec:ratios}

The second law, read as equation {{num:eq:impulse}}, holds for a blow and for a force that does not change. The forces of the third book change from moment to moment: a planet's pull toward the Sun grows as the planet comes nearer and turns as it goes round. A rule for a force that changes needs a way to treat a stretch of time as short as one likes, in which the force has not had time to change. Newton gives the way in the eleven lemmas of the first section of Book I, on the method of first and last ratios of quantities.

::: forms Principia, Book I, Lemma I
Quantities, and the ratios of quantities, "quae ad aequalitatem tempore quovis finito constanter tendunt", which in any finite time tend constantly to equality, and before the end of that time approach nearer to each other than by any given difference, "fiunt ultimo aequales", become ultimately equal.[@newton1726principia, Bk. I, Lemma I]
::: modern
If two quantities depending on a parameter come closer than any given difference as the parameter approaches its end, their difference has the limit zero, and their last ratio is the ratio of equality, 1.
:::

The proof is two sentences long, and it is an argument by contradiction of the kind Euclid used.

::: proof Lemma I
1. Suppose the quantities do not become equal at last, and let D be their last difference.
2. Then they cannot come nearer to equality than by the difference D.
3. That is against the hypothesis, which lets them come nearer than by any given difference, D included.
:::

The lemma is a definition of a limit in the language of geometry, and the lemmas after it apply it. The second is the one Newton uses for areas under curves.

::: forms Principia, Book I, Lemma II
In a figure AacE bounded by the straight lines Aa and AE and the curve acE, let any number of parallelograms be inscribed on equal parts of the base AE, and as many be described about the curve. If the breadth of the parts is diminished and their number increased without end, the last ratios which the inscribed figure, the circumscribed figure and the curvilinear figure have to one another are ratios of equality.[@newton1726principia, Bk. I, Lemma II]
::: modern
The area under a curve is the common limit of sums of rectangles taken under it and over it, as the rectangles are made narrower and more numerous.
:::

Newton's proof is a single observation. Under a curve that falls from a to E, each circumscribed rectangle exceeds the inscribed rectangle on the same part of the base by a strip, and the strips, slid sideways onto the first part of the base, stack into one rectangle whose height is Aa and whose breadth is one part. As the parts are made narrower, that rectangle becomes less than any given area, and Lemma I does the rest.

::: figure lemma2
{{svg:ch09.lemma2}}
Lemma II for the curve whose height above AE is 1 − x², with AE and Aa of length 1. Left: four inscribed rectangles (blue, shaded) and four circumscribed ones (pink outlines); the strips between them stack into the shaded rectangle on the first part, of breadth 1/4 and height Aa. Right: the excess of the circumscribed figure over the inscribed one, 1/n of the rectangle AE × Aa for n parts, falls as the parts multiply.
:::

For the curve of {{ref:fig:lemma2}} the sums can be written out. With n equal parts, the inscribed figure is the sum of the heights at the right ends of the parts, times 1/n; the circumscribed figure the sum of the heights at the left ends, times 1/n.

| Parts n | Inscribed | Circumscribed | Excess | Inscribed ÷ circumscribed |
|---|---|---|---|---|
| 4 | 0.531 25 | 0.781 25 | 0.25 | 0.680 |
| 16 | 0.634 77 | 0.697 27 | 0.0625 | 0.910 |
| 64 | 0.658 81 | 0.674 44 | 0.015 625 | 0.977 |

The excess is 1/n each time, and the ratio of the two figures comes nearer to 1 than any given difference as n grows. Both close in on the area of the curvilinear figure, which lies between them for every n: it is 2/3, as Archimedes found for the parabola.

The seventh lemma carries the same method to a single small arc of a curve.

::: forms Principia, Book I, Lemma VII
"dico quod ultima ratio arcus, chordae, & tangentis ad invicem est ratio aequalitatis." If the points A and B of a curve come together, I say that the last ratio of the arc, the chord and the tangent to one another is the ratio of equality.[@newton1726principia, Bk. I, Lemma VII]
::: modern
For an arc of a smooth curve, the chord and the tangent cut off on it are as long as the arc in the limit as the arc shrinks: chord/arc and tangent/arc both have the limit 1.
:::

On a circle of radius 1, let the arc AB subtend the angle θ at the centre, and let the tangent at A meet the radius through B, produced, at D. The arc is θ, the chord AB is 2 sin(θ/2) and the tangent AD is tan θ, each in units of the radius. {{ref:fig:lemma7}} draws the construction and the two ratios. The numbers:

| Arc AB | Arc (radii) | Chord ÷ arc | Tangent ÷ arc |
|---|---|---|---|
| 40° | 0.698 132 | 0.979 816 | 1.201 922 |
| 20° | 0.349 066 | 0.994 931 | 1.042 698 |
| 10° | 0.174 533 | 0.998 731 | 1.010 279 |
| 5° | 0.087 266 | 0.999 683 | 1.002 546 |
| 2.5° | 0.043 633 | 0.999 921 | 1.000 635 |

The chord falls short of the arc and the tangent exceeds it, and both differences shrink. They shrink faster than the arc: each halving of the arc divides the chord's shortfall and the tangent's excess by four, very nearly. A ratio that comes to 1 this fast lets a proof replace an arc by its chord or its tangent over a small stretch, and the error of the replacement vanishes even beside the arc itself.

::: figure lemma7
{{svg:ch09.lemma7}}
Lemma VII on a circle of unit radius. Left: the arc AB of 40 degrees, its chord (blue) and the tangent AD at A (pink), cut off by the radius through B produced. Right: the chord and the tangent divided by the arc, as the arc shrinks from 40 degrees; the dots are the rows of the table. Both ratios come to 1.
:::

The tenth lemma joins the method to the second law.

::: forms Principia, Book I, Lemma X
The spaces which a body describes under any finite force, whether that force is fixed and unchanging or is continually increased or decreased, "sunt ipso motus initio in duplicata ratione temporum", are at the very beginning of the motion in the duplicate ratio of the times.[@newton1726principia, Bk. I, Lemma X]
::: modern
A body starting from rest under any force that stays finite covers, in the limit of short times, a distance proportional to t²: the distance divided by t² has a limit, ½F/m with F the force at the start.
:::

Galileo's squares of the times, {{ref:eq:5/squares}}, hold for a force that never changes, for every time. Lemma X says that they hold for any force at the start, in the last ratio. Huygens's wheel in {{ref:ch:8}} gave an instance before the lemma was written. The ball leaving the wheel recedes from the man by EC = s²/(2r + EC) when it has covered s on the tangent; with s = v t, the recession is v² t²/(2r + EC), and its ratio to v² t²/(2r) is 2r/(2r + EC), which comes to 1 as the arc shrinks. For arcs of 12 degrees the recessions ran 1, 3.9, 8.3, 14.0 against the squares 1, 4, 9, 16; for arcs of 2 degrees, 1, 4.0, 9.0, 15.9. The tendency to recede is a force of the kind Lemma X describes, and the squares appear as the arc goes to nothing.

The scholium at the end of the section answers the objection that vanishing quantities have no last ratio, since before they vanish the ratio is not the last, and after they vanish there is none. Newton's answer is that the last ratio is the ratio "non antequam evanescunt, non postea, sed quacum evanescunt": not before they vanish, not after, but with which they vanish.[@newton1726principia, Bk. I, Sect. I, Schol.] He gives an instance from motion. The last velocity of a body arriving at a place where its motion ends is neither the velocity before it arrives nor the velocity after, but the velocity with which it arrives. Then he says what the last ratio is: not the ratio of last quantities, but the limit to which the ratios of the quantities, decreasing without end, always approach, nearer than by any given difference, and which they never pass. He adds why he set out the lemmas at all: to escape the tedium of long demonstrations by contradiction in the manner of the old geometers, and because the hypothesis of indivisibles is harsher.

These lemmas are the mathematics of the *Principia*. The calculus of Leibniz, with its differentials and its integral sign, was printed in 1684 and 1686, and Newton had his own method of fluxions from the 1660s; the book comes nearest to either in a lemma of Book II on the moments of quantities, and nowhere uses their symbols. Its proofs are geometry with limits, and {{ref:ch:11}} tells how the limit was made a definition with no geometry in it.

## Mass, weight, and the pendulums of Book III {#sec:pendulums}

Definition I promised an experiment. Nothing in the three laws makes the weight of a body proportional to its quantity of matter. The weight is a force, the pull of the Earth on the body; the quantity of matter measures how hard the body is to set moving. A magnet pulls iron and leaves wood alone, and a wind pushes a light ball and a heavy one with nearly the same force: the force a body suffers need not follow its matter at all. To tell the two apart, give them names. Let m be the quantity of matter, the mass of the second law, and let the weight be W = m_g g₀, where m_g, the {{define:gravitational mass}}, measures how strongly the Earth pulls this body and g₀ is the pull on unit gravitational mass at the place. Definition I claims that m_g/m is the same for every body.

Galileo's bodies falling together ({{ref:ch:5}}) test the claim, but a fall is over in seconds and the air spoils it. Newton turned to the pendulum, in the sixth proposition of the third book.

::: forms Principia, Book III, Proposition VI
All bodies gravitate toward every planet, and their weights toward any one planet, at equal distances from its centre, are proportional to the quantities of matter in them. Newton writes that heavy bodies fall to the Earth from equal heights in equal times, the small resistance of the air set aside, and that the equality of the times is found most accurately with pendulums. "I have tested the matter with gold, silver, lead, glass, common salt, wood, water, and with wheat. I have prepared two equal small round wooden boxes." One he filled with wood, and "I suspended a weight of gold at the other centre of oscillation", equal to the weight of the wood. Hanging "from equal eleven feet strings", the two were pendulums alike in weight, in shape and in the resistance of the air, and placed side by side "they were going and coming together for a long time". A difference of matter "less than a thousandth part of the whole matter" could have been found in these experiments.[@newton1726principia, Bk. III, Prop. VI]
::: modern
At equal weight, the two bobs have equal gravitational mass m_g. Their periods are equal only if their masses m are equal too. The experiment bounds the difference of m_g/m between gold and wood, and between each pair of the eight materials, at 1 part in 1000.
:::

The centre of oscillation of a swinging body is Huygens's, from the fourth part of the *Horologium*: the point whose distance from the pivot is the length of the simple pendulum that keeps the body's time. Gold hung at that point leaves the centre of oscillation where it was, so the box with the gold and the box full of wood keep the time of simple pendulums of one length.

How the period depends on the two masses follows from Huygens's rule and the second law. A body of mass m whose weight is W falls with the quickening W/m, which is g for every body if m_g/m is the same for all. Huygens's swing time on a thread of length l, {{ref:eq:8/swing}}, is π√(l/g), and Huygens obtained it with g the quickening of the body's free fall. A bob whose weight is larger than its matter warrants by the factor 1 + η, at equal weight, falls with the quickening (1 + η)g, and swings in

T′ = π √(l/((1 + η) g)) = T/√(1 + η).

Its swings are shorter in the ratio 1 to √(1 + η). For small η that is very nearly 1 − η/2:

::: proof 1/√(1 + η) is 1 − η/2, with an error of the order of η²
1. (1 − η/2)² = 1 − η + η²/4.
2. (1 − η/2)² (1 + η) = 1 − η + η²/4 + η − η² + η³/4 = 1 − 3η²/4 + η³/4.
3. So (1 − η/2) √(1 + η) differs from 1 by about 3η²/8, and 1/√(1 + η) differs from 1 − η/2 by a quantity of the order of η².
4. For η = 10⁻³ the difference is about 4 × 10⁻⁷, four ten-thousandths of η itself.
:::

Newton's boxes went and came: one going and returning is two swings, the period P = 2T. With l = 11 English feet = 3.3528 m and g = 9.820 22 m/s², the Earth's pull at the bobs' height, P = 2π√(3.3528/9.820 22) = 3.6713 s for small swings. A gold bob with η = 10⁻³ gains on the wooden one, at each going and returning,

P − P′ = P (1 − 1/√(1 + η)),

very nearly η P/2 = 10⁻³ × 3.6713 s/2 = 1.836 ms; without the approximation, 3.6713 s × 4.996 × 10⁻⁴ = 1.834 ms.

The two boxes are half a period apart, one coming as the other goes, when the gains have added up to P/2. That takes

N = (P/2)/(η P/2) = 1/η = 1000 goings and returnings,  {#eq:half-period}

1000 × 3.6713 s = 61 minutes. In six minutes, a hundred goings and returnings, the gold box would be ahead by 0.18 s, a twentieth of a period. Newton gives neither the time he watched nor the width of the swings. On the reckoning above, a thousandth shows within minutes as a lead the eye can see, and within the hour as two boxes moving opposite ways; a millionth would take 10⁶ goings and returnings, 42 days, to show as plainly, and the air and the thread stop free pendulums long before.

::: figure pendulums
{{svg:ch09.pendulums}}
The run of Newton's pendulums: how far the gold bob is ahead of the wooden one, in milliseconds, each time the two pass the vertical, over the sixteen goings and returnings of a one-minute run. With weight and matter in proportion (rings) the gold keeps time with the wood; the 1.6 μs between their passages, too small to draw, is the lean of plumb lines 1 m apart on a round Earth. With its weight one part in a thousand above its matter (dots) it gains 1.835 ms a going and returning, on the dashed line η P/2.
:::

::: sim
`worlds/book/NEWTON_PENDULUMS_BOOK_III.scene` hangs three bobs on threads of 3.3528 m from pivots 4 m above the ground and lets them go together 0.2 m from the vertical. Each bob is written with two masses. Its mass m is the mass of its kinetic term; its gravitational mass is the mass in its potential energy in the Earth's pull, −GM m_g/r from the Earth's centre, with the engine's GM and radius. The wooden and the gold bob have m = m_g = 1 kg. The third is gold in a universe where weight exceeds matter by η = 10⁻³ at equal weight: m_g = 1 kg and m = 0.999 000 999 kg. The air resists each box alike, with the force c|𝐯|𝐯 of a box 0.1 m across, written as the dissipation R = ⅓ c|𝐯|³ with c = 0.00236 kg/m. The compiler forms the Lagrangian of the three angles and steps it by the fourth-order Runge–Kutta rule at 10 ms for 60 s. The run gives:

- the wooden and the gold bob keep one period, 3.672 127 s, to 2 × 10⁻⁹ s, through sixteen goings and returnings; the gold crosses the vertical 1.6 μs after the wood at every passage, because its pivot stands 1 m away and on a round Earth its plumb line leans by 1 m/6371 km = 1.6 × 10⁻⁷ rad;
- the period is 1.7 × 10⁻⁵ s shorter than Huygens's period with the release's width added, 2π√(l/g)(1 + θ₀²/16) = 3.672 144 s, by the narrowing of the swing in the air, from 0.0596 to 0.0585 rad in a minute, alike for all three;
- the bent gold has the period 3.670 292 s and gains 1.8347 ms at each going and returning, against P(1 − 1/√(1 + η)) = 1.8347 ms from the run's own period; it would be half a period ahead after 1001 goings and returnings, 61.2 minutes, as equation {{num:eq:half-period}} has it.

The energy, −1.877 × 10⁸ J with the potential reckoned from infinity, falls by 7 mJ in the minute, the work of the air on the three boxes. The crossings are read from the run by `tools/book_figures/part1_newton_runs.py`.
:::

The equality Newton found to a thousandth has been tested since with instruments that integrate a difference without waiting for pendulums to drift apart. Eötvös, Pekár and Fekete's torsion balance of 1922 found no difference between platinum and eight other materials to a few parts in 10⁹,[@eotvos1922, 65–66] and the MICROSCOPE satellite, carrying cylinders of a titanium alloy and of platinum in free fall round the Earth, found η = (−1.5 ± 2.7) × 10⁻¹⁵, the two uncertainties of its final result combined.[@touboul2022] The laws of motion give no reason for the equality; Einstein made it the ground of a theory of gravitation, in Part VI.

## Frames {#sec:frames}

The first law speaks of rest and of uniform motion in a straight line, and both have to be reckoned against something. The scholium to the definitions answers with an absolute space, always the same and immovable, and an absolute time that flows evenly, and it admits that the parts of absolute space cannot be seen. The fifth corollary to the laws says what follows for the motions that can be seen.

::: forms Principia, Corollary V
"Corporum dato spatio inclusorum iidem sunt motus inter se, sive spatium illud quiescat, sive moveatur idem uniformiter in directum sine motu circulari." The motions of bodies included in a given space are the same among themselves, whether that space is at rest or moves uniformly straight forward without circular motion. Newton gives a ship as the proof by experience: all motions on a ship happen in the same way whether it is at rest or moves uniformly straight forward.[@newton1726principia, Axioms, Cor. V]
::: modern
If the laws of motion hold in one frame, they hold in every frame moving relative to it with a constant velocity 𝐕. A body at 𝐫 in the first frame is at 𝐫′ = 𝐫 − 𝐕t in the second, its velocity is 𝐯′ = 𝐯 − 𝐕, and every change of velocity is the same in both. Such frames are called {{define:inertial frame|inertial frames}}.
:::

The corollary follows from the second law. Let two bodies have velocities 𝐯_A and 𝐯_B in the first frame; in the second they have 𝐯_A − 𝐕 and 𝐯_B − 𝐕. The differences of their velocities are the same in both frames, and so are their places relative to each other. The forces they impress on each other, in a collision or by an attraction, depend on those relative places and motions. So the forces are the same, the changes of motion they make are the same, and a change of motion is a difference of velocities, the same in both frames. Every motion of the bodies among themselves goes on alike. Galileo's cabin below decks ({{ref:sec:6/ship}}) and Huygens's boat ({{ref:sec:7/boat}}) are this corollary before it was stated: the flies, the drops and the colliding balls of the boat do not tell a ship in uniform motion from a ship at rest.

The sixth corollary goes one step further. If bodies moving in any way among themselves are all urged by equal accelerating forces along parallel lines, they go on moving among themselves as they would without those forces.[@newton1726principia, Axioms, Cor. VI] A ship that speeds up uniformly in a straight line carries everything in it along equally, and nothing inside it shows the speeding up by the motions of its contents among themselves.

The fifth corollary excludes "motu circulari", and the scholium to the definitions says why. Circular motion shows itself.

::: forms Principia, Scholium to the Definitions, the vessel of water
"Si pendeat situla a filo praelongo, agaturque perpetuo in orbem, donec filum a contorsione admodum rigescat," if a vessel hangs from a long thread and is turned round many times until the thread is strongly twisted, then filled with water and held at rest with the water, and then set going by a sudden force so that it turns the contrary way while the thread untwists: at first the surface of the water is plane, as it was before the vessel moved. Then the vessel, by little and little communicating its motion to the water, makes it begin to revolve sensibly, to recede by little and little from the middle, and to climb the sides of the vessel, "figuram concavam induens, (ut ipse expertus sum)", taking on a concave figure, as I have myself found by experiment.[@newton1726principia, Defs., Schol.]
::: modern
At the start the water turns relative to the vessel, and its surface is flat. Later the water turns with the vessel, at rest relative to it, and its surface is curved. The curving goes with the water's turning relative to the inertial frames, not relative to the vessel.
:::

Newton concluded that the endeavour of the water to recede from the axis measures its true circular motion, and needs no relation to the bodies around it. Whether a turning can be absolute was argued from Leibniz and Berkeley to Mach, who held that the water turns relative to the distant masses of the universe. Without settling that, the laws of motion give an operational answer: the frames in which a free body moves uniformly in a straight line are the frames in which the laws hold as written, and the water climbs when it turns relative to them.

The same scholium gives a turning with nothing round it to see it against.

::: forms Principia, Scholium to the Definitions, the two globes
"Ut si globi duo ad datam ab invicem distantiam filo intercedente connexi, revolverentur circa commune gravitatis centrum; innotesceret ex tensione fili conatus globorum recedendi ab axe motus, & inde quantitas motus circularis computari posset."[@newton1687principia, Defs., Schol.] In Motte's English: if two globes, kept at a given distance one from the other by means of a cord that connects them, were revolved about their common centre of gravity, we might from the tension of the cord discover the endeavour of the globes to recede from the axis of their motion, and from thence compute the quantity of their circular motion. Equal forces pressed at once on the alternate faces of the globes would raise or lower the tension, and show which faces follow in the turning and which precede. "And thus we might find both the quantity and the determination of this circular motion, ev'n in an immense vacuum, where there was nothing external or sensible with which the globes could be compar'd."[@newton1729, Defs., Schol.]
::: modern
Each globe of mass m goes round a circle of radius r at the angular speed ω, and by the second law it needs the force m ω² r toward the centre ({{ref:ch:8}}). Only the cord pulls it, so the cord's tension is T = m ω² r, and ω = √(T/(m r)). A tension measured on the cord gives the rate of turning relative to the inertial frames, with no other body in sight.
:::

Let the cord be a stiff spring of natural length L and stiffness k, whose tension is k δ when it is stretched by δ. The globes then turn on a circle of radius r = (L + δ)/2, and the second law for either globe gives

k δ = m ω² (L + δ)/2.

Collecting the terms in δ, (2k − m ω²) δ = m ω² L, so

δ = m ω² L/(2k − m ω²).  {#eq:cord-stretch}

For globes of 1 kg on a cord of 1 m with k = 10 000 N/m, turning once in 2π seconds, ω = 1 rad/s and δ = 1/19 999 m = 5.000 25 × 10⁻⁵ m; the tension is 0.500 025 N. At 2 rad/s the stretch is 4/19 996 m = 2.000 40 × 10⁻⁴ m and the tension 2.000 40 N: twice the turning and four times the pull, and 1.5 parts in 10⁴ more, because the longer stretch also widens the circle. A pair at rest has no stretch.

::: sim
`worlds/book/TWO_GLOBES.scene` writes two such pairs in empty space, 3 m apart and joined by no law: globes of 1 kg, each cord a potential ½ k (d − L)² of the distance d between its globes, with k = 10 000 N/m and L = 1 m. One pair starts turning at 1 rad/s, the other at 2 rad/s, each with its cord already stretched by equation {{num:eq:cord-stretch}}. The compiler forms the Lagrangian of the eight coordinates and steps it by the implicit midpoint rule at 1 ms for 6.3 s, one turn of the slower pair. The slower cord stays stretched between 5.000 250 0 and 5.000 252 5 × 10⁻⁵ m, the faster between 2.000 400 1 and 2.000 400 4 × 10⁻⁴ m, against 5.000 25 and 2.000 40 from the equation; the mean tensions are 0.500 025 N and 2.000 40 N. The energy, 1.250 637 7 J, is kept to 4 × 10⁻¹⁴ J. `tools/book_figures/part1_newton_runs.py` reads the stretch from the run.
:::

A frame that turns, the frame of a turntable or of the turning Earth, is not one of them, and a body left alone does not move straight in it. Take a smooth turntable turning at the steady angular speed ω, and a puck lying at rest on it at the distance r₀ from the axis, held there by a pin. Pull out the pin. Among the stars the puck has the speed of the table's rim at r₀, ω r₀, at right angles to the radius, and no force acts on it. By the first law it moves straight on along the tangent, covering s = ω r₀ t in the time t. Its distance from the axis is then the hypotenuse of a right triangle with sides r₀ and s:

r = √(r₀² + ω² r₀² t²) = r₀ √(1 + ω² t²).  {#eq:puck-radius}

On the table, the puck moves away from the axis, and the table turns under it, so that it trails behind the radius it started on. Its departure from its starting circle grows at first as the squares of the times. By the difference of two squares, r² − r₀² = s², so

r − r₀ = s²/(r + r₀),

and as the time shrinks r + r₀ comes to 2r₀, and the departure to s²/(2r₀) = ½ ω² r₀ t². It is Huygens's recession from the wheel, and to a rider on the table the puck falls away from the axis as if pushed by a force m ω² r₀ = m v²/r₀. Nothing pushes it. A force that has to be added to make the laws hold in a turning frame, and that no body exerts, is a {{define:fictitious force}}; this one, directed away from the axis, is the {{define:centrifugal force}}, the tendency to recede of {{ref:ch:8}} read in the turning frame.

The centrifugal force is not the only one. Let a second puck lie at rest among the stars at r₀, while the table turns beneath it. A rider on the table sees it go round the axis backward, on the circle of radius r₀, at the speed ω r₀. A body moving on a circle at the speed v needs, by the second law, a force toward the centre of m v²/r₀ ({{ref:ch:8}}). In the turning frame the centrifugal force points away from the axis, with the same size m ω² r₀. So a second fictitious force must act toward the axis with twice that size, 2 m ω² r₀ = 2 m ω v, on a body that moves across the table at the speed v. It is the {{define:Coriolis force}}, which acts at right angles to the body's motion on the table and vanishes when the body is at rest there; its rule for any motion is written with the vectors of the equation of motion, in a later chapter.

::: example turntable-forces The fictitious forces on a record player
A turntable turns at 33⅓ turns a minute, ω = 2π × 33⅓/60 = 3.4907 rad/s. A puck at rest among the stars 0.1 m from the axis is seen from the table to move backward at v = ω r₀ = 0.3491 m/s on the circle of radius 0.1 m. The force toward the centre that this circle needs, per kilogram, is v²/r₀ = 1.2185 m/s². The centrifugal force per kilogram is ω² r₀ = 1.2185 m/s², away from the axis. The Coriolis force per kilogram is 2 ω v = 2.4369 m/s², toward the axis. Their sum, 2.4369 − 1.2185 = 1.2185 m/s² toward the axis, is what the circle needs. A puck let go at rest on the table instead is, after 1 s, by equation {{num:eq:puck-radius}}, at r = 0.1 m × √(1 + 3.4907²) = 0.3631 m from the axis.
:::

::: figure turntable
{{svg:ch09.turntable}}
The run of two free pucks on a smooth turntable turning at 3.4907 rad/s, for one second, drawn in the table's axes (left) and among the stars (right); filled dots at the start, rings at the end. The pink puck, let go at rest on the table 0.1 m from the axis, spirals outward and trails behind on the table, and among the stars runs straight at a steady speed. The blue puck, let go at rest among the stars, stays where it was among the stars and goes round backward on the table, on the dotted circle of radius 0.1 m.
:::

::: sim
`worlds/book/TURNTABLE_FREE_PUCKS.scene` writes the two pucks in axes that turn with the table, the row `frame turning` with the rate 3.490 6585 rad/s. The kinetic energy is then ½ m |𝐯 + 𝛚 × 𝐫|², with 𝐯 the velocity on the table, and no force is typed: the centrifugal and Coriolis forces come out of the compiler's Lagrange equations. The first puck starts at rest on the table at (0.1 m, 0); the second at (0, 0.1 m) with the velocity (0.349 065 85 m/s, 0) on the table, which is rest among the stars. Stepped by the fourth-order Runge–Kutta rule at 0.5 ms for 1 s, and turned back into the axes of the stars by `tools/book_figures/part1_newton_runs.py`, the first puck stays on its straight line to 2 × 10⁻¹⁴ m and runs along it at its steady speed to 1 × 10⁻¹³ m; at 1 s it is 0.363 107 377 557 m from the axis, against 0.363 107 377 557 m from equation {{num:eq:puck-radius}}, and on the table it trails 126 degrees behind the radius it started on. The second stays at rest among the stars to 1 × 10⁻¹⁴ m. The energy reckoned in the turning axes, which the steady turning leaves constant, is kept to 4 × 10⁻¹⁴ J.
:::

Newton's globes can be written the same way, in axes that turn with the slower pair. In those axes the globes are at rest, and the cord is still stretched. A rider in the turning axes balances the cord's pull on each globe against the centrifugal force m ω² r, and from the stretch he finds the rate at which his axes turn.

::: sim
`worlds/book/TWO_GLOBES_TURNING.scene` writes the slower pair of `TWO_GLOBES` in axes turning at 1 rad/s, the row `frame turning`, with the globes at rest in them, 1.000 05 m apart. Nothing else in the world differs, and no force but the cord's is typed. Stepped by the implicit midpoint rule at 10 ms for 6.3 s, no globe moves in the turning axes by more than 6 × 10⁻¹⁶ m, and the stretch stays at 5.000 250 0 × 10⁻⁵ m to 2 × 10⁻¹⁵ m: the centrifugal term of the compiler's Lagrange equations balances the cord, as equation {{num:eq:cord-stretch}} says.
:::

A world for Newton's vessel itself needs water whose surface the run finds, a fluid with its own laws, and waits for the chapter on fluids.

## The third law {#sec:third-law}

Newton's commentary on the third law begins with pressures and pulls. Whatever presses or draws another is pressed or drawn by it as much. If you press a stone with a finger, the finger is pressed by the stone. If a horse draws a stone tied to a rope, the horse is drawn back equally toward the stone.[@newton1726principia, Axioms, Law III]

For attractions he gives an argument, in the scholium to the laws, that shows what would follow if the law failed. Let two bodies A and B attract each other, and set an obstacle between them that keeps them apart. If A were drawn toward B more than B toward A, the obstacle would be pressed harder by A than by B, and would not be in equilibrium. The stronger pressure would prevail, and the system of the two bodies and the obstacle would move off toward B, and in free space go on with a motion accelerated without end, against the first law. Newton tried it with a lodestone and a piece of iron, each set in its own vessel floating on still water: neither drives the other, but they press on each other equally and come to rest in equilibrium.[@newton1726principia, Axioms, Schol.]

The argument is the first law applied to a pair. A pair of bodies acting only on each other, with no force from outside, cannot set itself moving: the changes of motion the two impress on each other are equal and contrary, and their sum is zero. The quantity of motion of the pair, counted with directions, does not change. It is the signed sum of Wallis and Huygens in {{ref:ch:7}}, and the uniform motion of the centre of gravity that Huygens called a wonderful law; the third law derives both from a statement about one action and its reaction.

The same scholium tells the experiments with pendulums by which Newton tested the third law in collisions.

::: forms Principia, Scholium to the laws, the collisions of pendulums
Two bodies A and B hang on equal threads from the points C and D so that they meet at the bottom. It is a proposition known to geometers that the velocity of a pendulum at its lowest point is as the chord of the arc it has fallen through. A body let go from R comes back after one going and returning not to R but to V, short of it by RV, the retardation from the resistance of the air. Take ST, a fourth part of RV, set in the middle of RV: a body let go from S reaches the lowest point with very nearly the velocity it would have if it had fallen in a vacuum from T. Measure in the same way, by the chords and with the same correction, the places to which the bodies rise after the blow. Trying the thing with pendulums of ten feet, with unequal as well as equal bodies, and making them meet after a descent through large spaces, as of 8, 12 or 16 feet, Newton always found, within an error of less than 3 inches, that the changes of motion were equal and toward contrary parts. If A with 9 parts of motion strikes B at rest, and keeps 2, B goes off with 7. If A with 12 parts meets B with 6, and A goes back with 2, B goes back with 8, each changed by 14 parts. If A with 14 parts overtakes B with 5, and goes on with 5, B goes on with 14, 9 parts having passed from A to B. Bodies that are not perfectly hard separate with a smaller relative velocity than they met with; balls of wool, wound tight, parted with a relative velocity to the one they met with as about 5 to 9, balls of steel with almost the same, balls of cork with a little less, and balls of glass as about 15 to 16.[@newton1726principia, Axioms, Schol.]
::: modern
For two bodies meeting head-on with velocities u_A and u_B and parting with v_A and v_B,

m_A v_A + m_B v_B = m_A u_A + m_B u_B,  v_B − v_A = e (u_A − u_B),  {#eq:restitution}

with e the {{define:coefficient of restitution}}, a property of the pair of bodies: 5/9 for wool, 15/16 for glass, 1 for bodies perfectly hard.
:::

::: figure apparatus
{{svg:ch09.apparatus}}
Newton's pendulums of ten feet, drawn to scale from the run of the first collision world: the balls A and B hang from C and D and touch at the bottom. A is let go from R, where the chord of its arc to the bottom (blue) is 9 feet. A ball let go alone from R comes back after one going and returning to V, short of R by the air's toll, 11.4 inches of arc in the run. Newton sets ST, a fourth part of RV, in the middle of RV (pink marks) and lets the ball go from S; the run lets it go from R and takes the fourth part from R, the same correction moved along the arc.
:::

The chord rule is a theorem of the means of the period. A bob let go at the end of an arc whose chord is c, on a thread of length l, falls through the height h below its starting point. The chord drawn from the lowest point is the mean proportional between the diameter of the circle and the height, as in the semicircle of {{ref:ch:8}}:

c² = 2l h.

A fall through h gives the speed v with v² = 2 g h, whatever the path. So v² = g c²/l, and

v = c √(g/l):  {#eq:chord-speed}

the speed at the bottom is as the chord. On a thread of 10 feet, 3.048 m, with g = 9.8202 m/s², a chord of 9 feet, 2.7432 m, gives 4.924 m/s; a chord of 12 feet 6.565 m/s.

Newton's cases are introduced with "as if", and he gives neither the weights of the bodies nor the arcs. Read for two equal bodies, so that parts of motion are as velocities, each one keeps the sum of the motions counted with their directions, and each fixes the ratio of parting to meeting:

| Case | Before (A, B) | After (A, B) | Sum before | Sum after | Parting ÷ meeting |
|---|---|---|---|---|---|
| A strikes B at rest | 9, 0 | 2, 7 | 9 | 9 | (7 − 2)/9 = 5/9 |
| A meets B | 12, −6 | −2, 8 | 6 | 6 | (8 + 2)/(12 + 6) = 5/9 |
| A overtakes B | 14, 5 | 5, 14 | 19 | 19 | (14 − 5)/(14 − 5) = 1 |

The first two give Newton's ratio for wool, the third the exchange of perfectly hard bodies. His claim of 3 inches in descents of 8 to 16 feet is a claim of 3 per cent in the shortest descents and 1.6 per cent in the longest.

::: figure collisions
{{svg:ch09.collisions}}
Parts of motion after the blow, for two equal balls of wool on threads of ten feet, the striking ball's direction counted positive: Newton's numbers (black) beside the runs. The run of nine parts against a ball at rest is read two ways, from the true velocities and as Newton read it, by the chords of the rebounds corrected for the air by the lone ball's fourth part of RV. The run of twelve against six is set beside the parts predicted from the first run's ratio of parting to meeting.
:::

::: sim
`worlds/book/NEWTON_COLLISION_PENDULUMS.scene` and `NEWTON_COLLISION_PENDULUMS_MEETING.scene` hang two equal balls of wool, 0.05 m in radius and 0.157 kg, on threads of 3.048 m from pivots 0.1 m apart, so that they touch at the bottom. The laws are the Earth's pull from its centre, the air's resistance with the Rayleigh function R = ⅓ c|𝐯|³, c = 0.00221 kg/m, for each ball (written ⅓ c|𝐯|²√(|𝐯|² + u²) with u = 10⁻⁶ m/s, which differs from it by less than a part in 10⁶ above 1 mm/s and keeps a finite derivative where a ball turns back), and a contact: a stiff spring of 20 000 N/m between the balls that acts only while they overlap, softened over 0.5 mm, with a friction of 14.574 kg/s on their relative motion that acts with it. Nothing in the contact names a ratio of parting to meeting; the spring and the friction were set so that two balls meeting at 5 m/s part near 5/9 of it. In the first world the striking ball is let go from rest where the chord of its arc is 9 feet, and a third ball swings alone from the same chord for Newton's correction. In the second the striking ball falls from a chord of 12 feet and the struck ball swings on the other side with a chord of 6 feet, started part way up its swing so that the two reach the bottom together. The compiler forms the Lagrangian of the angles and emits one step of the fourth-order Runge–Kutta rule as C; its run in intervals widens through the stiff contact until it stops, so `tools/book_figures/emitted_runs.py` runs the same step on doubles, at 0.125 ms. Halved to 62.5 μs, the step changes no velocity after the blow by more than 5 × 10⁻⁵ m/s. `tools/book_figures/part1_newton_runs.py` reads the runs:

- nine parts against a ball at rest: the striker reaches the bottom at 4.794 m/s, where the chord rule in a vacuum gives 4.924 m/s, the air having taken 2.6 per cent. The blow lasts 7.6 ms, and the balls overlap by at most 7.3 mm. They part at 1.063 m/s and 3.732 m/s, which are 1.995 and 7.006 of the striker's 9 parts, against Newton's 2 and 7. Parting is to meeting as 0.557, and 5/9 is 0.556;
- the signed sum of the motions is 0.753 08 kg m/s before the blow and 0.752 76 kg m/s after it. The difference, 3.2 × 10⁻⁴ kg m/s, is the impulse that the weights and the air give the two balls in the 7.6 ms;
- read as Newton read it, by the chords: the lone ball comes back 11.4 inches of arc short of where it was let go. Without the correction for the air, the rebound chords give 1.94 and 6.69 parts. With the fourth part of RV taken off the descent and added to each rise, they give 2.23 and 7.08. The correction fits the descent: the corrected chord gives 4.808 m/s at the bottom, 0.3 per cent above the true 4.794 m/s. It overcorrects the slow striker's small rebound, which loses less to a resistance that goes as the square of the speed. Its error is 0.23 parts, 2.8 inches of chord where a part is a foot, inside Newton's 3 inches;
- twelve parts meeting six: the balls reach the bottom at 6.335 m/s and −3.223 m/s, 12 parts and −6.106 parts. The air has slowed the faster ball more than the slower. They part at −1.103 m/s and 4.213 m/s, −2.090 and 7.981 parts, against Newton's −2 and 8. The ratio of the first run predicts −2.096 and 7.990 parts. The signed sum goes from 0.488 48 to 0.488 28 kg m/s, with the same impulse of the weights and the air in the 7 ms of the blow.
:::

A blow between two bodies passes motion from one to the other and loses none of it, whatever the bodies are made of; the motion lost in Wallis's soft bodies and in Newton's wool is the relative motion, which the third law does not ask to keep. Newton's conclusion, that by the meeting and collision of bodies the quantity of motion, collected from the sum of the motions toward the same parts and from the difference of those toward contrary parts, is never changed, is equation {{num:eq:restitution}}'s first half. The second half is a property of the bodies, which the chapter on contact and impact measures.

## Problems

::: problem quantity-of-motion computational
A ball of 0.2 kg moving east at 5 m/s strikes a ball of 0.3 kg moving west at 2 m/s, and after the blow the first ball moves west at 1 m/s. Find the second ball's velocity from the third law, the ratio of parting to meeting, and Descartes's unsigned quantity of motion before and after.
::: shows
Signed sum before 0.2 × 5 − 0.3 × 2 = 0.4 kg m/s; after −0.2 + 0.3 v = 0.4, v = 2 m/s east. Parting (2 + 1) = 3 m/s, meeting 7 m/s, ratio 3/7. Descartes's sum 1.6 before, 0.8 after.
:::

::: problem lemma-two derivation
For a curve that rises from A to E, show that the excess of the circumscribed figure of Lemma II over the inscribed one is again a single rectangle on one part of the base, and give its height.
::: shows
Each circumscribed rectangle uses the height at the right end of its part, each inscribed the height at the left end; the strips stack into one rectangle of breadth AE/n and height equal to the difference of the heights at E and at A.
:::

::: problem lemma-seven computational
On a circle of radius 1, take the arc of 1 degree. Compute the chord and the tangent as fractions of the arc, and check that the shortfall and the excess are about a sixteenth of those for 4 degrees.
::: shows
θ = 0.017 453 3; chord/arc = 0.999 987 3, tangent/arc = 1.000 101 5. For 4 degrees, 0.999 797 and 1.001 628: the shortfall and the excess are 16 times larger, as the squares of the arcs.
:::

::: problem newton-pendulum estimate
Newton's threads were 11 feet long. How long would the gold box take to be a quarter of a period ahead of the wooden one if its weight exceeded its matter by one part in ten thousand? And with threads of 3 feet?
::: shows
A quarter period needs N = (P/4)/(η P/2) = 1/(2η) = 5000 goings and returnings: 5000 × 3.671 s = 5.1 hours. With 3 feet, P = 1.917 s, and 2.7 hours: the count of swings is the same, and shorter threads give it sooner.
:::

::: problem turntable-coriolis derivation
A puck slides straight outward along a radius of a turntable, at the steady speed u relative to the table, guided by a smooth groove. Seen among the stars, its speed across the radius grows from ω r₁ to ω r₂ as it goes from r₁ to r₂. Using the second law in the form of equation {{num:eq:impulse}}, show that the groove must push the puck sideways with a force of about 2 m ω u when r₂ is close to r₁.
::: shows
The puck's speed across the radius changes by ω(r₂ − r₁) through the table's turning, and its direction of motion outward turns by ω t; together the sideways motion changes by about ω u t + ω u t = 2 ω u t in the time t, so the groove impresses 2 m ω u.
:::

::: problem chord-rule computational
A ball on a thread of 10 feet is let go where the chord of its arc is 8 feet, and after one going and returning comes back to a chord of 7 feet 9 inches. Using Newton's correction, find the chord from which it would have fallen in a vacuum to reach the bottom at the speed it has, and that speed.
::: shows
RV is 3 inches of chord, nearly of arc for so small a difference; a fourth part is 0.75 inch, so the chord in a vacuum is 7 feet 11¼ inches, 2.4194 m, and by equation {{num:eq:chord-speed}} v = 2.4194 × √(9.8202/3.048) = 4.343 m/s.
:::

## Further reading

- Isaac Newton, *The Principia: Mathematical Principles of Natural Philosophy*, translated by I. Bernard Cohen and Anne Whitman (1999), with Cohen's guide to the book, the standard modern translation.
- Ian Bruce, *Isaac Newton's Philosophiae Naturalis Principia Mathematica*, the Latin of the third edition with an annotated English translation, at 17centurymaths.com.
- S. Chandrasekhar, *Newton's Principia for the Common Reader* (1995), the propositions worked through in modern terms.
- Ernst Mach, *The Science of Mechanics* (1883; English 1893), chapter II, for the critique of Newton's definitions and of absolute space and the bucket.
- Richard S. Westfall, *Force in Newton's Physics* (1971), for how the concept of force reached the form of the laws.
