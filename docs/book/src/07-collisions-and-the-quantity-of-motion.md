# Collisions and the quantity of motion

In the second part of his *Principia philosophiae*, printed at Amsterdam in 1644, René Descartes gave seven rules for what happens when two bodies meet head on.[@descartes1644, II.46–52] He took the bodies to be perfectly hard and alone in the world, so that nothing but their meeting changes their motion, and he named them B and C, B coming from the right and C from the left. The rules, with his own numbers where he gave them:

1. B and C equal, and equally fast: each rebounds with its own speed.
2. B a little larger than C, equally fast: C alone rebounds, and both go on to the left with the same speed.
3. Equal, but B a little faster: both go to the left, and B gives C half the difference of their speeds. With 6 degrees of speed in B and 4 in C, each goes to the left with 5.
4. C at rest and a little larger than B: however fast B comes, it never moves C, and rebounds.
5. C at rest and smaller than B: however slowly B comes, it carries C along, giving it such a share of its motion that the two go on equally fast. If B is twice C, it gives C a third of its motion.
6. C at rest and exactly equal to B: B partly pushes C and is partly driven back. If B comes with 4 degrees of speed, it gives C one and rebounds with three.
7. Both moving to the left, B overtaking C, C the larger: if B's excess of speed is greater than C's excess of size, B gives C enough motion that they go on together; if smaller, B rebounds and keeps all its motion. With C twice B, 2 degrees in C and 5 in B, B gives up 2 degrees, which make 1 in C, and both go on with 3.

He added: "Nec ista egent probatione, quia per se sunt manifesta", these need no proof, being evident in themselves.[@descartes1644, II.52]

Six of the seven are wrong. Rule 4 says that a ball rolled against a slightly larger ball at rest bounces back and leaves it where it was, however hard it is thrown; anyone with two billiard balls of nearly the same size can see the struck ball go off. The rules are wrong in a way that can be traced to one idea, and the idea is right in its spirit and wrong in its letter: that collisions only pass a fixed amount of motion from body to body.

## Impetus and the quantity of motion {#sec:impetus}

A thrown stone keeps moving after it leaves the hand. Aristotle's physics required a mover in contact with anything that moves against its nature, and his followers had looked for it in the air pushed round behind the stone. In the fourteenth century John Buridan, teaching at Paris, rejected the air and put the mover in the stone:

> Thus we can and ought to say that in the stone or other projectile, there is impressed something which is the motive force of that projectile.... It is by that impetus that the stone is moved after the projector ceases to move.[@clagett1959, 534–535]

The impetus is given in the direction in which the hand moved the stone, "either up or down, or laterally, or circularly", and it grows with what it is given to. "If light wood and heavy iron of the same volume and of the same shape are moved equally fast by a projector, the iron will be moved farther because there is impressed in it a more intense impetus, which is not so quickly corrupted."[@clagett1959, 535] Buridan's impetus grows with the speed and with the quantity of matter, and it lasts as long as nothing resists it: the impetuses God impressed on the celestial spheres at the creation "were not decreased nor corrupted afterwards", because nothing in the heavens opposes them.[@clagett1959, 536] For Buridan it was a quality inside the body, used up by the resistance of the air and the body's weight. He gave it no measure.

Descartes gave it one, and made it a property of the whole world. God, who created matter with motion and rest, conserves by his ordinary concourse "as much motion and rest in it as he put there then". Motion has "a certain and determinate quantity", which is the same in the whole universe though it changes in each part:

::: forms Principia philosophiae, II, article 36
> Ita scilicet ut putemus, cùm una pars materiae duplò celeriùs movetur quàm altera, & haec altera duplò major est quàm prior, tantundem motûs esse in minore quàm in majore; ac quantò motus unius partis lentior fit, tantò motum alicujus alterius ipsi aequalis fieri celeriorem.[@descartes1644, II.36]

So that we think, when one part of matter moves twice as fast as another and that other is twice as large as the first, that there is as much motion in the smaller as in the larger; and that by as much as the motion of one part becomes slower, by so much the motion of some other part equal to it becomes faster.
::: modern
A body of size s moving with speed v holds the quantity of motion s v, and in every collision the sum over the bodies is the same before and after:

s_B v_B + s_C v_C = s_B v′_B + s_C v′_C,  {#eq:descartes}

where the primes mark the speeds after the collision. A speed here has no sign: Descartes's quantity counts motion to the left and motion to the right alike. Size stands in for what Chapter 9 calls mass, for bodies of one matter.
:::

Three laws of nature follow in Descartes's book.[@descartes1644, II.37–40] Each thing, so far as in it lies, stays in the same state, so that what once moves goes on moving. Every motion of itself is in a straight line. And the third, from which the rules are drawn: a body that meets a stronger one loses none of its motion, only its direction; a body that meets a weaker one loses as much motion as it gives. Speed and direction are separate things in this law, and only the speed is conserved; the direction, the "determination", can change freely.

Every one of the seven rules keeps the sum in equation {{num:eq:descartes}}. In rule 3, 6 + 4 = 5 + 5; in rule 5, B of size 2 at speed 1 and C of size 1 at rest hold 2, and after the collision both move at 2/3, which is 2 × 2/3 + 1 × 2/3 = 2; in rule 6, 4 = 1 + 3; in rule 7, 1 × 5 + 2 × 2 = 9 = 1 × 3 + 2 × 3. What the rules do not keep is any account of direction. In rule 4, B comes in at 4 to the left and goes out at 4 to the right, and nothing else moves.

::: figure descartes-rules
{{svg:ch07.descartes_rules}}
Descartes's seven rules, each pair drawn on its own line with speeds read as metres per second and sizes as kilograms. The hollow marks are the velocities before the meeting (C's in blue, B's in pink, left negative), the squares Descartes's velocities after it, the filled dots the run of the two bodies under a repulsion that depends on their distance alone. Rule 1 agrees; in the other six, Descartes and the run part, in rule 3 by 9 m/s.
:::

::: sim
The world is `worlds/book/DESCARTES_RULES_BY_CONTACT.scene`: seven pairs of bodies on one line, far apart, each pair started with Descartes's sizes as masses in kilograms and his degrees of speed as metres per second. The only law is a repulsion between the two bodies of a pair, the potential energy U = 1 J × (0.1 m/r)¹², r their distance: negligible at 1 m, steep at 0.1 m, so the bodies touch for a few milliseconds and part. Hard bodies are the limit of a steep repulsion, and in one dimension the outcome does not depend on how steep: a potential that depends on the distance alone keeps the sum of the masses times the velocities and the energy, two conditions that fix the two velocities after the meeting. The compiler forms the Lagrangian, derives the equations and steps them by the implicit midpoint rule at 0.1 ms for 0.8 s. The velocities after are read from the run by `tools/book_figures/part1_motion_runs.py`; the closed form beside them is Huygens's rule ({{ref:eq:huygens-rule}} below). In every case the velocities after the meeting agree with Huygens's rule to 3 × 10⁻¹³ m/s ({{ref:fig:descartes-rules}} and the table in {{ref:sec:conserved}}). The energy of the seven pairs together, 75.7 J, ends where it started to 5 × 10⁻¹² J; while the bodies touch it wanders by up to 0.013 J, the step's error inside the steep part of the repulsion, and returns as they part.
:::

## The Royal Society's call of 1668 {#sec:call}

Twenty-four years later the question was still open. In the autumn of 1668 several Fellows of the Royal Society of London urged that "the weighty argument of the rules of motion", discussed among them more than once and left unsettled, be submitted at last to a rigorous examination. The Society asked those of its members who had worked most on motion to bring forward what they had found, and to gather what Galileo, Descartes, Honoré Fabri, Joachim Jungius, Giovanni Borelli and others had written on it, so that the rules that agreed best with careful experiments might be adopted.[@huygens1669, preface] Three answered. John Wallis, Savilian Professor of Geometry at Oxford, sent his principles in a letter dated 15 November 1668. Christopher Wren showed his "Law of nature concerning the collision of bodies" to the Society on 17 December. Christiaan Huygens's letter, written at Paris on 5 January 1669 by the new calendar, arrived on 4 January by the English one, with four rules and their demonstrations. Henry Oldenburg, the Society's secretary, had a copy of Wren's paper in hand that same day, and when the two were compared at the Society, they agreed.[@huygens1669, preface]

### Wallis: soft bodies and signs

Wallis started from force and time. A force $V$ moving a weight $P$ over a length $L$ in a time $T$ is to the product of weight and length as $m V$ acting for $n T$ is to $m P$ moved over $n L$, and so, with the speed $C$ as the length covered in a given time, $V : P C = m V : m P C$. The product of weight and speed, $P C$, he called the *impetus*.[@wallis1668, §§1–8] Then the collision of bodies that stay together:

::: forms Wallis, section 9
> Si Pondus P, Vi V, Celeritate C, latum, in pondus quiescens (non impeditum) m P directe impingat; ferentur utraque Celeritate 1/(1 + m) C.[@wallis1668, §9]

If a weight P, carried with force V at speed C, strikes directly on a weight mP at rest and free to move, both are carried on with speed C/(1 + m).
::: modern
A body of size $M$ at speed $u$ strikes a body of size $m M$ at rest, and the two go on together at

v = M u/(M + m M) = u/(1 + m),

since the same force now moves the weight (1 + m)P, and its speed falls in the same ratio: the impetus P C before is (1 + m) P × C/(1 + m) after.
:::

Wallis's tenth and eleventh sections do the same for bodies moving the same way and for bodies meeting from opposite sides. In the eleventh, the two impetuses subtract, and to keep the cases apart he gave them signs: "posito + signo dextrorsum, & − sinistrorsum significante", + meaning to the right and − to the left.[@wallis1668, §11] The quantity he conserved, weight times speed added with its sign over the bodies, the signed quantity of motion, keeps the direction that Descartes's third law had thrown away. For bodies that stay together after meeting, it fixes the outcome by itself: one condition for one common speed. His thirteenth section adds that bodies "not absolutely hard but yielding", able to restore themselves with some force, may rebound "more or less, as this restoring force is greater or less".[@wallis1668, §13]

::: figure wallis-run
{{svg:ch07.wallis_run}}
Wallis's soft collision run from its laws: a body of 1 kg at 3 m/s strikes one of 2 kg at rest. The two velocities (blue and pink) meet at 1 m/s, the speed C/(1 + m) of Wallis's section 9 with m = 2, and stay there; the dashed line is the sum of the masses times the velocities, 3 kg m/s, unchanged through the meeting.
:::

::: sim
`worlds/book/WALLIS_SOFT_BODIES.scene` writes a soft body as two laws. A cohesion, the potential energy 1 J × ((0.1 m/r)¹² − 2 (0.1 m/r)⁶), repels the bodies when they are closer than 0.1 m and holds them together near it; an internal friction, Lord Rayleigh's dissipation function ½ × 200 kg/s × (0.1 m/r)¹² × (v_P − v_Q)², resists their relative motion only while they touch. Body P, 1 kg, starts at 3 m/s; Q, 2 kg, at rest. After 0.8 s both move at 1 m/s, P to 9 × 10⁻¹¹ m/s and Q to 5 × 10⁻¹¹ m/s, against Wallis's C/(1 + m) = 1 m/s; the two still tremble a little against each other in the cohesion's well. The sum of the masses times the velocities is 3 kg m/s throughout, to 1.5 × 10⁻¹⁴ kg m/s. The energy of motion falls from 4.5 J to 1.5 J, and the friction takes 4 J in all: the 3 J of motion lost and the 1 J by which the cohesion's well binds the pair.
:::

### Wren: proper speeds and a balance

Wren's paper is a page long, written as a law and a table of cases:

::: forms Wren, Lex Naturae de Collisione Corporum
> Velocitates Corporum propriae & maxime naturales sunt ad Corpora reciproce proportionales. Itaque Corpora R, S, habentia proprias Velocitates, etiam post Impulsum retinent proprias. Et Corpora R, S, improprias Velocitates habentia ex Impulsu restituuntur ad aequilibrium; hoc est, quantum R superat & S deficit a propria Velocitate ante Impulsum, tantum ex Impulsu abstrahitur ab R & additur ipsi S, & e contra. Quare Collisio Corporum proprias Velocitates habentium aequipollet Librae oscillanti super Centrum Gravitatis.[@wren1668, 867]

The proper and most natural speeds of bodies are reciprocally proportional to the bodies. So bodies R and S that have their proper speeds keep them after the impact. Bodies with improper speeds are brought back by the impact to equilibrium: as much as R exceeds and S falls short of its proper speed before the impact, so much is taken from R and added to S by the impact, and conversely. So the collision of bodies with proper speeds is equivalent to a balance swinging about its centre of gravity.
::: modern
Bodies R and S approach with speeds $u_R$ and $u_S$. Their speeds are proper when $u_R : u_S = S : R$, that is, when $R u_R = S u_S$: the centre of gravity of the two is then at rest, as the fulcrum of a balance is when the two arms swing. A pair with proper speeds rebounds, each body with its own speed reversed. A pair with any other speeds is a pair with proper speeds carried along by a common motion, the motion of their centre of gravity, and its collision is the collision of the proper speeds with that common motion added back after.
:::

Wren's paper says the law had been "verified by many experiments", made by himself and by Lawrence Rooke before the Society.[@wren1668, 867] No numbers from those experiments were printed. Wren also needed no sign rule: his "proper speeds" are speeds about the centre of gravity, toward it before and away from it after, and his balance carries the directions.

### Huygens: seven rules

Oldenburg printed Huygens's rules in Latin in the *Philosophical Transactions* of 1669, after they had appeared in French in the *Journal des Sçavans* of 18 March.[@huygens1669, rules 1–7] Huygens wrote for hard bodies of one matter, their bodies measured by their weights:

1. A hard body at rest, struck by an equal hard body, takes the striker's speed, and the striker comes to rest.
2. If the equal body is moving too, along the same line, the two exchange their speeds.
3. A body however large is set moving by a body however small striking it at any speed.
4. The general rule: let A move with speed AD, and B meet it or move the same way with speed BD (or rest, D falling at B). Divide AB at C, the centre of gravity of A and B, and take CE equal to CD. Then EA is A's speed after the impact and EB is B's, each in the direction the order of the letters shows.
5. The quantity of motion of two bodies can be increased or decreased by their meeting, but the same quantity toward the same side always remains, the quantity of the contrary motion being taken away.
6. The sum of the products of the size of each hard body by the square of its speed is the same before and after their meeting.
7. A hard body at rest receives more motion from a larger or smaller body through a third of intermediate size placed between them than if struck directly; most when the third is the mean proportional between the other two.

He added "a wonderful law of nature", which he could prove for spherical bodies and believed general, for bodies hard or soft, meeting directly or obliquely: the common centre of gravity of two, three or more bodies moves uniformly in the same direction in a straight line, before and after their impact.[@huygens1669, after rule 7] Rule 5 is Wallis's signed quantity; rule 6 is new. Neither rule says where it comes from. The proofs were in a treatise Huygens had written in 1656 and did not publish.

## Huygens's boat {#sec:boat}

*De motu corporum ex percussione* was printed in 1703, eight years after Huygens's death.[@huygens1703motu] It begins with three hypotheses. The first is the law of inertia: a body once moving goes on moving at the same speed in a straight line, if nothing hinders it. The second settles one case by symmetry: two equal hard bodies meeting directly with equal speeds each rebound with the speed it came with. The third is the one on which the treatise turns:

::: forms De motu corporum, Hypothesis III
> Motum corporum, celeritatesque aequales aut inaequales respective intelligendas esse, factâ relatione ad alia corpora quae tanquam quiescentia considerantur, etsi fortasse & haec & illa communi alio motu involvantur. Ac proinde cum corpora duo sibi mutuo occurrunt; etiamsi alteri praeterea motui aequabili utrumque simul obnoxium fuerit; haud aliter illa se invicem impellere respectu ejus, qui eodem communi motu defertur, ac si omnibus adventitius ille motus abesset.
>
> Veluti si quis navi vectus, quae aequabili motu progrediatur, globulos duos aequales aequali celeritate in se invicem impingere faciat, suo nimirum & partium navis respectu, dicimus aequali quoque celeritate utrumque resilire debere ejusdem vectoris respectu, plane sicut contingeret, si in navi quiescente, aut in terra consistens, eosdem globulos aequali celeritate collidi faceret.[@huygens1703motu, Hyp. III]

The motion of bodies, and their speeds equal or unequal, are to be understood relative to other bodies considered as at rest, though perhaps both these and those are carried along by another, common motion. So when two bodies meet, even if both together are subject besides to another uniform motion, they push each other, relative to one who is carried along by that same common motion, no differently than if that added motion were absent from all of them. For example, if someone carried in a ship that moves uniformly makes two equal balls strike each other with equal speeds, relative to himself and the parts of the ship, we say that each must rebound with an equal speed relative to the same passenger, just as it would happen if he made the same balls collide with equal speeds in a ship at rest, or standing on land.
::: modern
If a collision turns the velocities u₁, u₂ into v₁, v₂, then for every constant velocity V it turns u₁ − V, u₂ − V into v₁ − V, v₂ − V. The rule of impact is the same for an observer at rest on the shore and for one carried by a boat at the uniform velocity V.
:::

This is Galileo's ship, in which flies, fish and falling drops behave the same in the cabin whether the ship rests or sails smoothly, made into a tool for calculation. Huygens uses it to turn the one case that symmetry settles into every case.

### The equal bodies

Proposition I: a body at rest, struck by an equal body, takes the striker's speed, and the striker comes to rest.[@huygens1703motu, Prop. I] Huygens proves it with a boat carried downstream so close to the bank that a man standing in it can give his hands to a companion on the bank ({{ref:fig:boat}}).

1. The man in the boat holds in his hands A and B two equal balls E and F hung on threads, and G is the midpoint of EF. He brings his hands together at equal speeds relative to himself and the boat, and the balls meet with equal speeds. By Hypothesis II they rebound with equal speeds, relative to him and the boat.
2. Meanwhile the boat moves to the left with the speed GE, the speed at which his left hand A moves to the right.
3. Relative to the bank, then, hand A stays still, and hand B moves to the left at FE, twice GE.
4. Let the companion on the bank take hand A, and with it the top of the thread that holds E, in his own hand C, and hand B, with the thread of F, in his hand D. He only follows the motion of the hands and hinders nothing, so the collision is the same. For him, a ball F moving at FE has struck the ball E at rest.
5. After the meeting, relative to the boat, E goes to the left at GE and F to the right at GE. Add the boat's motion, GE to the left: relative to the bank, F is at rest and E goes to the left at 2 GE, which is FE.

So for the man on the bank, the striking ball stops and the struck ball takes its whole speed. Proposition II runs the same argument with a boat moving at half the sum of two unequal speeds, and shows that equal bodies meeting at any speeds exchange them.[@huygens1703motu, Prop. II]

::: figure boat
{{svg:ch07.boat}}
Huygens's boat for Proposition I, drawn after his Figure 1. Above, in the boat: the hands A and B bring the equal balls E and F together at equal speeds toward their midpoint G. The boat moves to the left at the speed GE. Below, the same collision seen from the bank: E is at rest, and F, carried by hand D, strikes it at FE, twice GE. After the meeting the boat's observer sees E and F go apart at equal speeds; the bank's observer sees F stop and E go off at FE.
:::

::: sim
`worlds/book/HUYGENS_BOAT.scene` holds two pairs of equal balls of 1 kg, each pair with the same repulsion as Descartes's world, U = 1 J × (0.1 m/r)¹². The upper pair is the collision as the man in the boat makes it, at +1 and −1 m/s; the lower pair is the same collision seen from the bank, the boat moving at 1 m/s to the left: E at rest, F at −2 m/s. The world contains no boat. One law, which depends only on the distance between the balls, acts on both pairs. After 0.9 s the upper balls move at −1 and +1 m/s, each with its own speed reversed; the lower ball F is at rest and E moves at −2 m/s, the whole speed of F. The second pair is the first with 1 m/s to the left added to every velocity, before and after, as Hypothesis III requires; the closed forms, Propositions I and II, are met to 2 × 10⁻¹³ m/s.
:::

### The unequal bodies

Bodies of different sizes need more than the boat. Huygens adds two hypotheses: a larger body striking a smaller one at rest gives it some motion and loses some of its own (Hypothesis IV), and if one of two hard bodies keeps all its motion in a collision, the other neither loses nor gains any (Hypothesis V).[@huygens1703motu, Hyp. IV–V] From these and the boat he proves Proposition IV: in every collision of two hard bodies, they separate with the same relative speed with which they approached.[@huygens1703motu, Prop. IV]

Proposition IV leaves one unknown: it fixes the difference of the two speeds after the impact, and the speeds themselves stay open. Huygens settles one case and lets the boat do the rest. The case is Wren's proper speeds:

::: forms De motu corporum, Proposition VIII
> Si corpora duo sibi ex adverso occurrant, quorum magnitudinibus celeritates contrariâ ratione respondeant, utrumque eâdem quâ accessit celeritate resiliet.[@huygens1703motu, Prop. VIII]

If two bodies meet from opposite sides, and their speeds answer to their sizes in the inverse ratio, each rebounds with the speed it came with.
::: modern
If $m_A u_A = m_B u_B$, with $u_A$ and $u_B$ the speeds of approach, then the speeds after are $u_A$ and $u_B$ again, each reversed.
:::

He granted that this "is not as evident as what was assumed for equal bodies, though not foreign to reason and agreeing very well with experiments", and proved it from Galileo.[@huygens1703motu, Prop. VIII] Two facts of falling enter. The heights from which two bodies fall are in the duplicate ratio of the speeds they acquire, the square of the ratio, as Galileo showed in the third day of the *Discorsi*. And the speed acquired by a falling body can carry it back up to the height from which it fell. Huygens supposes that body A got its speed CA by falling from the height HA and turning its fall into horizontal motion, and B its speed CB by falling from KB. After the collision each can turn its horizontal motion back into a rise. Then he uses an axiom of mechanics, which Torricelli had used before him:

> certissimum enim in mechanicis est axioma, motu corporum qui a gravitate ipsorum proficiscitur, centrum commune gravitatis ipsorum non posse attolli.[@huygens1703motu, Prop. VIII]

It is a most certain axiom in mechanics that by a motion of bodies that comes from their weight, their common centre of gravity cannot be raised.

Suppose A rebounded more slowly than it came, with CD less than CA. By Proposition IV, B rebounds faster, with CE greater than CB, so that the relative speed is kept, DE = AB. Huygens shows by the geometry of the heights that the two bodies, rising after the collision to L and M, would then lift their common centre of gravity from N to a point O above it. If A rebounded faster than it came, the same holds with the roles exchanged. Either way the centre of gravity would rise by a motion that came from the bodies' weight alone, which the axiom forbids. So each rebounds with its own speed.

::: proof Proposition VIII in modern form
With the relative speed fixed, the rebound with the proper speeds is the one that raises the bodies least, and it raises them exactly to where they fell from.

Let the sizes be $m_A$ and $m_B$, the speeds of approach $u_A$ and $u_B$ with $m_A u_A = m_B u_B$, and the speeds of rebound $a$ and $b$. Proposition IV gives $a + b = u_A + u_B$.

1. A body moving at speed $w$ rises to the height $w²/2g$, by Galileo's duplicate ratio with the constant fixed by one fall; g is the same for both bodies and cancels from every comparison below.
2. The common centre of gravity stands at the height $(m_A h_A + m_B h_B)/(m_A + m_B)$, so it rises after the collision above where it fell from exactly when $m_A a² + m_B b² > m_A u_A² + m_B u_B²$.
3. Put $a = u_A + δ$. Then $b = u_B − δ$, and $m_A a² + m_B b² = m_A u_A² + m_B u_B² + 2δ (m_A u_A − m_B u_B) + (m_A + m_B) δ²$.

4. The middle term vanishes, because $m_A u_A = m_B u_B$. So $m_A a² + m_B b²$ exceeds its value before the collision by $(m_A + m_B) δ²$, which is positive unless $δ = 0$.
5. The axiom forbids the rise; hence $δ = 0$, $a = u_A$ and $b = u_B$.

Huygens's comparison of the excesses of squares, (EC² − CB²) : (AC² − CD²), is step 3 written as a ratio of rectangles; his argument that O lies above N is step 4.[@huygens1703motu, Prop. VIII]
:::

::: figure prop8
{{svg:ch07.prop_viii}}
Proposition VIII for A three times B, A coming at 1 and B at 3. The heights from which each must fall to reach its speed are the bars HA and KB, and N is their common centre of gravity. If A rebounded at three-quarters of its speed and B, by Proposition IV, at 3¼, the heights they could rise to would be AL and BM, and the common centre of gravity O would stand above N. The curve on the right gives the height of the centre of gravity for every rebound that keeps the relative speed: it is least, and equal to the height of N, for the rebound with the bodies' own speeds.
:::

::: sim
`worlds/book/HUYGENS_INVERSE_SPEEDS.scene` is Huygens's example in his Figure 10: A three times B, with B's speed three times A's. A body of 3 kg at 1 m/s meets one of 1 kg at −3 m/s, through the same repulsion. After 0.6 s they move at −1 and +3 m/s: each comes back with its own speed, to 2 × 10⁻¹³ m/s. The run's energy, kept by the implicit midpoint rule to 10⁻¹² J away from the contact, wanders by up to 3.9 × 10⁻⁴ J while the bodies touch and returns as they part.
:::

### Any speeds

With Proposition VIII and the boat, every collision of two hard bodies is settled. Let A and B meet with any speeds. Their common centre of gravity moves uniformly. Put the observer in a boat that moves with the centre of gravity: relative to the boat, the bodies come with speeds inverse to their sizes, since the centre of gravity is at rest there, and by Proposition VIII each rebounds with its speed reversed. Add the boat's motion back. This is Huygens's Proposition IX, and the construction of rule 4 of 1669:

::: forms De motu corporum, Proposition IX; rule 4 of 1669
Let A move with speed AD and B with speed BD toward the same point D. Divide AB at C so that A : B = BC : CA, and take CE equal to CD on the other side of C. After the impact A moves with speed EA and B with speed EB.[@huygens1703motu, Prop. IX]
::: modern
Draw velocities as segments laid off from the bodies' places one unit of time before the meeting: A reaches D in that time, and so does B. The point C that divides AB inversely as the sizes is the centre of gravity, and CD is its velocity,

V = (m_A u_A + m_B u_B)/(m_A + m_B).

The point E is D reflected through C. The velocity after the impact is the segment from E to the body's place, EA, so $v_A = A − E = A − 2C + D$, while $u_A = D − A$ and $V = D − C$. Hence

v_A = 2V − u_A,  v_B = 2V − u_B.  {#eq:huygens-rule}

Each body's velocity relative to the centre of gravity is reversed, and the centre of gravity keeps its velocity.
:::

::: figure construction
{{svg:ch07.construction}}
The construction of Proposition IX for A of size 2 at +3 and B of size 1 at −3. A and B are the bodies one second before they meet at D; C divides AB in the ratio BC : CA = 2 : 1 and is the centre of gravity, whose velocity is CD = +1. E is D reflected through C. After the impact A moves with velocity EA = −1 and B with EB = +5, as equation {{num:eq:huygens-rule}} gives: 2 × 1 − 3 and 2 × 1 + 3.
:::

Equation {{num:eq:huygens-rule}} decides Descartes's cases at once. In his rule 4, C of size 1.1 rests and B of size 1 comes at −4 (to the left). The centre of gravity moves at V = (1 × (−4))/2.1 = −1.905, so C goes off at 2V = −3.810 and B at 2V + 4 = +0.190: the larger ball is driven off at nearly the striker's speed, and the striker, far from rebounding with all its speed, almost stops. The run of {{ref:fig:descartes-rules}} gives −3.809 523 809 5 and +0.190 476 190 5, and 1.1 × (−3.810) + 1 × 0.190 = −4.000, the signed quantity it started with.

### The third body between

Rule 7 of 1669 is Proposition XIII of the treatise.[@huygens1703motu, Prop. XII–XIII] A body at rest struck by a smaller body takes from it, by equation {{num:eq:huygens-rule}}, the speed 2m u/(m + M), where m and u are the striker's size and speed and M its own size. Put a third body of size x between them, at rest. The striker gives it 2m u/(m + x), and it passes on to the last body

w = [2m/(m + x)] × [2x/(x + M)] × u.

The product is greatest when x(m + x)⁻¹(x + M)⁻¹ is. Its reciprocal is $(m + x)(x + M)/x = x + (m + M) + m M/x$, and the sum of $x$ and $m M/x$, two quantities whose product $m M$ does not depend on $x$, is least when they are equal, at $x = √(m M)$: the mean proportional between the striker and the struck. For m = 1 and M = 4, the struck body takes 2 × 1/(1 + 4) × 3 = 1.2 at a direct blow from a striker at speed 3, and through x = 2 it takes (2/3) × (4/6) × 3 = 4/3, a ninth more.

::: sim
`worlds/book/HUYGENS_INTERPOSED.scene` sets the two cases side by side: a striker of 1 kg at 3 m/s against 4 kg at rest, and the same striker against 2 kg at rest with the 4 kg beyond it, every pair joined by the same repulsion. After 1 s the struck body moves at 1.200 000 000 000 m/s when struck directly and at 1.333 333 333 9 m/s through the body between, against Huygens's 1.2 and 4/3. In the second case the striker goes back at −1.000 000 011 m/s and the middle body at −0.666 666 662 m/s, as equation {{num:eq:huygens-rule}} gives for each blow in turn, −1 and −2/3; the parts in 10⁸ that remain come from the start, where neighbouring bodies stand only 0.5 m apart and the repulsion between them, 4 × 10⁻⁹ J, already pushes.
:::

## What is conserved {#sec:conserved}

Three sums have now been proposed as the measure of motion that collisions keep:

- Descartes's $s|v|$, size times speed with no sign, summed over the bodies;
- Wallis's and Huygens's signed quantity, size times velocity with motion to the left taken as negative, rule 5 of 1669;
- Huygens's sum of the size times the square of the speed, rule 6.

The runs test all three on the same collisions. The table gives, for each of Descartes's seven cases, the velocities before the meeting, Descartes's velocities after it and the run's, and each sum before the meeting and after it in the run. Sizes are in kilograms and velocities in metres per second, negative to the left.

| Rule | Sizes C, B | Before | Descartes after | Run after | Signed quantity | Sizes × squares | Descartes's sum |
|---|---|---|---|---|---|---|---|
| 1 | 1, 1 | 2, −2 | −2, 2 | −2, 2 | 0, 0 | 8, 8 | 4, 4 |
| 2 | 1, 1.1 | 2, −2 | −2, −2 | −2.19, 1.81 | −0.2, −0.2 | 8.4, 8.4 | 4.2, 4.181 |
| 3 | 1, 1 | 4, −6 | −5, −5 | −6, 4 | −2, −2 | 52, 52 | 10, 10 |
| 4 | 1.1, 1 | 0, −4 | 0, 4 | −3.81, 0.19 | −4, −4 | 16, 16 | 4, 4.381 |
| 5 | 1, 2 | 0, −3 | −2, −2 | −4, −1 | −6, −6 | 18, 18 | 6, 6 |
| 6 | 1, 1 | 0, −4 | −1, 3 | −4, 0 | −4, −4 | 16, 16 | 4, 4 |
| 7 | 2, 1 | −2, −5 | −3, −3 | −4, −1 | −9, −9 | 33, 33 | 9, 9 |

The signed quantity is kept in every case, by the run as by equation {{num:eq:huygens-rule}}: from that equation, $m_A v_A + m_B v_B = 2(m_A + m_B)V − (m_A u_A + m_B u_B) = m_A u_A + m_B u_B$. The sum of the sizes times the squares is kept too, for hard bodies. Descartes's sum is kept by the run in five cases and broken in two: it falls from 4.2 to 4.181 in rule 2 and grows from 4 to 4.381 in rule 4. Where it holds, it holds for reasons of its own: equal bodies exchange their speeds in rules 1, 3 and 6, and any sum of the two speeds survives an exchange; in rules 5 and 7 both bodies move the same way before and after, and the unsigned quantity is then the signed one. Descartes's own answers keep his sum in all seven cases, and the signed one only in rules 1, 5 and 7.

The two sums Huygens kept part company when the bodies are soft. In Wallis's run the signed quantity is 3 kg m/s before the meeting and after, while the sum of the sizes times the squares falls from 9 to 3 kg m²/s². Huygens stated rule 6 for hard bodies, and it needs what only hard bodies do, Proposition IV's restoring of the relative speed. The signed quantity needs nothing of the kind. The laws written into the two worlds, a repulsion in one, a cohesion and an internal friction in the other, depend only on the distance between the two bodies and on their relative velocity. None of them tells one place on the line from another, or a pair at rest from a pair carried along together, and laws of that kind keep the signed quantity whatever their shape, hard or soft.

The uniform motion of the centre of gravity, Huygens's "wonderful law", is the signed quantity in another form. With the sizes as weights, the centre of gravity of two bodies at $x_A$ and $x_B$ is at $(m_A x_A + m_B x_B)/(m_A + m_B)$, and its velocity is $(m_A u_A + m_B u_B)/(m_A + m_B)$, the signed quantity divided by the whole size. If the sum is the same before and after, so is the velocity of the centre of gravity. Descartes's rule 4 sets it moving to the left at 1.905 before the impact and to the right at 1.905 after: the centre of gravity of two bodies would reverse at the moment they touched, though nothing outside them acted. Wren's balance and Huygens's boat both forbid it.

::: proof Centre-of-momentum reduction, König's theorem, and impact dissipation
Let two bodies of masses m₁, m₂ collide along a line with initial velocities u₁, u₂ and final velocities v₁, v₂. Set total mass M = m₁ + m₂, reduced mass μ = m₁ m₂/M, centre-of-momentum velocity V = (m₁ u₁ + m₂ u₂)/M, and relative velocity u_rel = u₁ − u₂.

1. *Decomposition into centre-of-momentum coordinates.* Write u₁ = V + (m₂/M) u_rel and u₂ = V − (m₁/M) u_rel. Expanding the total quadratic kinetic measure yields *König's theorem*:

   ½ m₁ u₁² + ½ m₂ u₂² = ½ M V² + ½ μ u_rel²,

   because the cross term V u_rel (m₁ m₂/M − m₂ m₁/M) cancels identically.
2. *General restitution law.* Momentum conservation fixes V′ = V identically for every internal interaction (hard or soft). Writing the post-impact relative velocity as v₁ − v₂ = −e u_rel with Newton's coefficient of restitution 0 ≤ e ≤ 1 gives the unique post-impact velocities

   v₁ = V − e (m₂/M) u_rel,   v₂ = V + e (m₁/M) u_rel,

   which reduce to Huygens's reflection rule v_i = 2 V − u_i for elastic impact (e = 1) and to Wallis's sticking speed v₁ = v₂ = V for completely inelastic impact (e = 0).
3. *Exact energy dissipation.* Applying König's decomposition after impact gives the change in kinetic energy

   ΔK = ½ μ (v_rel² − u_rel²) = −½ μ (1 − e²) u_rel² ≤ 0.

   Thus Huygens's Rule 6 (conservation of Σ m_i v_i²) holds for arbitrary initial speeds if and only if e = 1; any partial inelasticity drains the Galilean-invariant internal kinetic energy ½ μ u_rel² by the exact fraction 1 − e², independent of the observer's frame V.
:::

::: example ballistic-pendulum-dissipation
*Momentum conservation versus energy loss in a ballistic pendulum.* A musket ball of mass m₁ = 0.010 kg travelling at u₁ = 400 m/s embeds completely (e = 0) in a wooden pendulum bob of mass m₂ = 2.00 kg initially at rest (u₂ = 0).
1. *Common recoil speed:* Total signed momentum P = m₁ u₁ = 4.00 kg m/s is conserved across the brief impact, giving V = P/(m₁ + m₂) = 4.00/2.01 = 1.990 m/s.
2. *Kinetic energy dissipated:* The initial kinetic energy is K_i = ½(0.010)(400)² = 800.0 J, whereas the reduced mass is μ = (0.010 × 2.00)/2.01 = 9.950 × 10⁻³ kg. By the theorem above, the impact dissipates ΔK = −½ μ u_rel² = −½(9.950 × 10⁻³)(400)² = −796.0 J—fully 99.5 % of the bullet's energy turns into heat and wood deformation! Only K_f = 4.0 J (0.5 %) survives as bulk motion ½ M V², lifting the pendulum to height h = V²/(2 g) = 0.202 m.
:::

::: example stacked-drop-amplification
*Huygens's velocity amplification in a stacked vertical drop.* Drop a light ball m directly atop a heavy ball M (m ≪ M) from height h, so both strike the floor at downward speed u = √(2 g h). The heavy ball rebounds elastically off the floor at +u while the light ball still descends at −u, giving relative approach speed u_rel = 2 u. In the limit m/M → 0, the centre-of-momentum velocity is V ≈ +u, so Huygens's reflection rule v_m = 2 V − (−u) sends the light ball upward at

v_m = 2 u + u = 3 u,

reaching nine times the drop height (h_max = (3 u)²/(2 g) = 9 h). Stacking N balls with masses decreasing steeply (m₁ ≫ m₂ ≫ ⋯ ≫ m_N) amplifies the top speed at each bounce as v_k = 2 v_{k−1} + u, yielding v_N = (2^N − 1) u—showing how energy transfers preferentially from heavy to light bodies in elastic collisions while keeping total vector momentum and total Σ m_i v_i² exact.
:::

Huygens's boat established that one impact leaves two quantities intact: the signed quantity of motion Σ m_i v_i in every impact, and the sum Σ m_i v_i² whenever bodies rebound elastically. All of those motions still ran along straight lines. Chapter 8 bends the trajectory around a circle and asks what inward pull holds a stone on a sling, a bob on a cycloid, and the air above a turning Earth.

## Problems

::: problem descartes-five derivation
Descartes's rule 5 has B, twice the size of C, strike C at rest. Find the velocities after the impact by Huygens's rule, equation {{num:eq:huygens-rule}} when B comes at 3, and compare with Descartes's. Which of Descartes's rules give the outcome of Wallis's soft bodies?
::: shows
V = 2 × 3/3 = 2, so B goes on at 2V − 3 = 1 and C at 2V = 4, against Descartes's 2 and 2. Rules 5 and 7 give the common speed V of soft bodies; the others do not.
:::

::: problem boat-two derivation
Prove Huygens's Proposition II with a boat: equal bodies E and F, E moving to the right at 5 and F to the left at 1, meet. Choose the speed of the boat so that, relative to it, the bodies meet at equal speeds, apply Hypothesis II, and return to the bank.
::: shows
A boat at 2 to the right sees E at 3 and F at −3; they rebound at −3 and 3, which on the bank are −1 and 5: the speeds are exchanged.
:::

::: problem wren-proper conceptual
In Wren's language, a pair whose speeds are improper is "brought back to equilibrium". For bodies of sizes 1 and 3 meeting at +6 and −4, find their proper speeds, the excess and defect of each, and the speeds after the impact. Check against equation {{num:eq:huygens-rule}}.
::: shows
V = (6 − 12)/4 = −1.5; about the centre of gravity the speeds are 7.5 and −2.5, proper since 1 × 7.5 = 3 × 2.5. They rebound at −7.5 and 2.5 about the centre, −9 and 1 on the bank; 2V − u gives −9 and 1.
:::

::: problem vis-viva-proof derivation
Show from equation {{num:eq:huygens-rule}} that $m_A v_A² + m_B v_B² = m_A u_A² + m_B u_B²$ for any sizes and velocities. Hint: write each velocity as V plus its velocity relative to the centre of gravity, and use the fact that the sizes times the relative velocities sum to zero.
::: shows
With u = V + w, Σ m u² = (Σ m) V² + 2V Σ m w + Σ m w², and Σ m w = 0; the rule reverses each w and keeps V, so neither term changes.
:::

::: problem interposed-chain computational
A body of 1 kg at 1 m/s strikes a row of bodies at rest whose sizes rise in the ratio 2 at each step: 2, 4, 8, ... up to 1024 kg. Find the speed of the last body, and compare it with the speed 2/1025 m/s it would take from a direct blow. How does the energy of motion of the last body compare with the striker's?
::: shows
Each blow gives 2m/(m + 2m) = 2/3 of the striker's speed, so the last body moves at (2/3)¹⁰ = 0.0173 m/s, 8.9 times 2/1025; its share of the energy is 1024 × 0.0173² = 0.31 of the first body's.
:::

::: problem centre-reverses estimate
In Descartes's rule 4, take C of 0.11 kg at rest and B of 0.10 kg at 4 m/s, touching for 1 ms. By the rule, B leaves at 4 m/s the way it came. What average push from outside the pair would that need, in newtons?
::: shows
The signed quantity would change from −0.40 to +0.40 kg m/s, by 0.80 kg m/s in 1 ms: an outside push of about 800 N, with nothing outside to give it. The centre of gravity would reverse from −1.905 to +1.905 m/s.
:::

## Further reading

- René Descartes, *Principles of Philosophy*, translated by V. R. Miller and R. P. Miller (1983), part II, articles 36–53.
- Christiaan Huygens, "De motu corporum ex percussione", in *Œuvres complètes*, volume 16 (1929), the Latin with the editors' French and notes.
- Marshall Clagett, *The Science of Mechanics in the Middle Ages* (1959), chapter 8, for Buridan and the impetus.
- Richard S. Westfall, *Force in Newton's Physics* (1971), chapters 2 and 4, for Descartes's and Huygens's dynamics.
- A. Rupert Hall, "Mechanics and the Royal Society, 1668–70", *British Journal for the History of Science* 3 (1966), for the call of 1668 and its three answers.
