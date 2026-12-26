# Momentum and collisions

In the Scholium that follows his laws of motion, Newton{{index:Newton, Isaac!collision experiments}} describes experiments he made to test the third law. He hung two balls side by side from threads ten feet long, drew one or both aside along their arcs, and let them go so that they met at the bottom. The height to which each swung back after the blow measured its speed, and the product of its "body" and its speed measured its motion. "Thus trying the thing with pendulums of ten feet, in unequal as well as equal bodies, and making the bodies to concur after a descent through large spaces, as of 8, 12, or 16 feet, I found always, without an error of 3 inches, that when the bodies concurred together directly, equal changes towards the contrary parts were produced in their motions."{{experiment:newton1687-collisions}} If a body struck another at rest with nine parts of motion and kept two, the other went off with seven.[@newton1729, Axioms, Scholium]

The experiment asks what a collision keeps. Something is lost in every real collision: Newton's{{index:Newton, Isaac!collision experiments}} balls of wool came apart more slowly than they met, and two lumps of clay that meet stop together. Something else, Newton found, is never lost, and his measurements of it were good to a few inches in sixteen feet. This chapter identifies the quantity, momentum, and asks why it is kept. The answer comes in two forms. The first is Newton's: every interaction is a pair of equal and opposite forces, so a pair can only pass momentum between its members ({{ref:sec:third-law}}, {{ref:sec:momentum}}). The second goes deeper and explains the first: the laws of force are the same at every place, and a law that is the same everywhere cannot push a pair along ({{ref:sec:homogeneity}}). With momentum and the energy of {{ref:ch:5}} together the outcome of a collision can be predicted ({{ref:sec:elastic}}, {{ref:sec:sticking}}), and Newton's experiments can be read again with the predictions in hand ({{ref:sec:newton-experiments}}). Two universes in which collisions break the laws close the chapter ({{ref:sec:bent}}).

## The third law, and a pair that cannot push itself along {#sec:third-law}

Newton's{{index:Newton, Isaac!collision experiments}} third law reads, in Motte's translation:

> To every Action there is always opposed an equal Reaction: or the mutual actions of two bodies upon each other are always equal, and directed to contrary parts.[@newton1729, Axioms, Law III]

In symbols, if F₁₂ is the force body 1 exerts on body 2 and F₂₁ the force body 2 exerts on body 1, at every instant

F₁₂ = −F₂₁.  {#eq:third-law}

Newton's{{index:Newton, Isaac!collision experiments}} commentary gives the plain cases, a finger pressing a stone and pressed by it, a horse drawing a stone by a rope and drawn back by it. His argument for the law, in the Scholium, is better than an example, because it shows what would follow if the law failed. Let two bodies A and B attract each other, and put an obstacle between them to keep them apart. If A were drawn toward B more strongly than B toward A, A would press the obstacle harder than B does, and the system of the two bodies and the obstacle "will make the system ... to move directly towards the parts of which B lies; and in free spaces, to go forward in infinitum with a motion perpetually accelerated; which is absurd and contrary to the first Law".[@newton1729, Axioms, Scholium] Newton tried it: a lodestone and a piece of iron, each set in its own vessel to float on still water, pulled each other together, and "neither of them will propel the other; but, by being equally attracted, they will sustain each other's pressure, and rest at last in an equilibrium".

The engine makes every interaction between two bodies as such a pair, one force the other's reaction: a push set between two bodies, the pulls of gravitation, a collision's impulses, the impulse at a point of contact. After every step it lists every pair and sums it, and a step at which a sum's range excludes zero fails, naming the pair (A2.18). In [Skaters push apart](preset:SKATERS_PUSH_APART) the pair is (200, 0) N on the heavy skater and (−200, 0) N on the light one; it sums to (0, 0) N exactly at each of the 2000 steps of the push.

## Momentum, impulse and the centre of mass {#sec:momentum}

Newton's{{index:Newton, Isaac!collision experiments}} Definition II named the quantity that the third law protects: "The Quantity of Motion is the measure of the same, arising from the velocity and quantity of matter conjunctly."[@newton1729, Def. II] It is now called {{define:momentum}}:

p = m v,  {#eq:momentum}

a vector along the velocity, in kilogram metres per second. A force acting on a body for a time changes its momentum by the force's {{define:impulse}}. For a body of constant mass the second law reads F = dp/dt, and integrating over the time the force acts,

J = ∫ F dt = p₁ − p₀.  {#eq:impulse}

Impulse is measured in newton seconds, and 1 N s = 1 kg m/s. This is the identity promised in {{ref:ch:5}}: a force integrated over time changes the quantity of motion, as a force integrated over distance changes the kinetic energy. In [An impulse moves a sled](preset:SLED_PUSH) a push of 200 N for 2 s gives a sled of 20 kg 400 N s, and it goes on at 20 m/s. In [A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS) a blow of 340 N for 5 ms gives a puck 1.7 N s across its path; the momentum along its path is untouched, and the puck turns through 45°.

For a system of bodies the {{define:total momentum}} is the vector sum P = Σ mᵢ vᵢ. Its rate of change is the sum of every force on every body. Each force between two members of the system is one end of a pair, and by {{ref:eq:third-law}} the two ends cancel in the sum, so only the forces from outside the system remain:

dP/dt = Σ F_ext.  {#eq:total-momentum}

With no force from outside, the total momentum is constant, whatever the forces inside the system are and however violently they act. [Four pucks on an air table](preset:AIR_TABLE) collide four times in 2 s and keep their total momentum, (0.2, 0.25) kg m/s, with a range of 2.9 × 10⁻¹¹ kg m/s, through all four. A force from outside changes the total by its impulse and no more: in [Balls thrown at each other](preset:THROWN_AT_EACH_OTHER) two balls of 0.8 kg together collide in the Earth's field, the collision passes momentum between them and leaves the total as it was, and the field takes 7.84 N s of upward momentum from the pair every second, before the collision and after.

Divide the total momentum by the total mass M = Σ mᵢ. The result is the velocity of the point

R = Σ mᵢ xᵢ / M,  {#eq:centre-of-mass}

the {{define:centre of mass}}, since differentiating R gives Σ mᵢ vᵢ/M = P/M. A system with no force from outside has a centre of mass that moves in a straight line at a steady speed. Two bodies cannot, by any push between them, move the point between them that their masses mark. This is Newton's{{index:Newton, Isaac!collision experiments}} absurdity stated as a theorem: with the third law, a pair cannot push itself along. Chapter 4 showed the converse in a universe with a negative mass, where the total mass is zero, the centre of mass is undefined, and the pair runs away (the chapter on force and mass, §4.5).

## Momentum from space the same everywhere {#sec:homogeneity}

The third law can be derived from a property of space. Let two bodies interact through a potential energy U(x₁, x₂) that depends on their two positions, so that the force on each is minus the gradient of U with respect to its own position: F₂₁ = −∇₁U on body 1, F₁₂ = −∇₂U on body 2. Suppose that the law of the interaction is the same everywhere, so that moving both bodies by the same displacement s changes nothing:

U(x₁ + s, x₂ + s) = U(x₁, x₂) for every s.  {#eq:homogeneous}

The left side does not depend on s, so its derivative with respect to s, taken at s = 0, is zero. By the chain rule that derivative is ∇₁U + ∇₂U, and therefore

F₂₁ + F₁₂ = −(∇₁U + ∇₂U) = 0,  {#eq:third-from-space}

which is the third law. A potential with this property depends on the two positions only through their difference, x₁ − x₂; gravitation, which depends on the distance between the bodies, is such a potential. The derivation reverses the order of the explanation in {{ref:sec:momentum}}. Momentum is kept because the laws of interaction are the same at every place; the third law is the form that sameness takes for a pair of bodies.

The argument is the second instance of the theorem that {{ref:ch:5}} met for energy: a law unchanged by a shift of time keeps the energy, and a law unchanged by a shift of place keeps the momentum. {{ref:ch:10}} adds the third instance, a law unchanged by a rotation, which keeps the angular momentum, and {{ref:ch:16}} states Noether's{{index:Noether, Emmy}} theorem that unites them. An external field breaks the symmetry. The Earth's field is the same at every place only along the horizontal, so in [Balls thrown at each other](preset:THROWN_AT_EACH_OTHER) the horizontal momentum is kept and the vertical momentum is not: the symmetry that holds and the conservation law that holds are the same one.

The derivation assumes that the force on each body depends on where the other body is at the same instant: the action at a distance of the spec's assumption A5. Where a push takes time to travel, the forces on the two bodies at one instant need not be equal, and the momentum missing from the bodies is carried, for a while, by whatever carries the push. Between moving charges the magnetic forces are unequal, and the field holds the difference; {{ref:ch:19}} follows the momentum into it.

## Elastic collisions {#sec:elastic}

A {{define:collision}} is a brief interaction between two bodies, strong enough that any force from outside does nothing measurable while it lasts. By {{ref:eq:total-momentum}} the total momentum is the same just before and just after. Momentum alone does not fix the outcome: in a head-on collision it gives one equation for two unknown velocities. The second equation must say what happens to the energy. In an {{define:elastic collision}} the kinetic energy is kept too.

Two bodies of masses m₁ and m₂ move along one line with velocities u₁ and u₂ before the collision and u₁′ and u₂′ after, each a signed number. The two conservation laws read

m₁ u₁ + m₂ u₂ = m₁ u₁′ + m₂ u₂′,  ½ m₁ u₁² + ½ m₂ u₂² = ½ m₁ u₁′² + ½ m₂ u₂′².  {#eq:elastic-laws}

We gather each body's terms on one side: m₁ (u₁ − u₁′) = m₂ (u₂′ − u₂) and m₁ (u₁² − u₁′²) = m₂ (u₂′² − u₂²). The second, factored, is m₁ (u₁ − u₁′)(u₁ + u₁′) = m₂ (u₂′ − u₂)(u₂′ + u₂). Unless nothing happens, u₁′ = u₁, we can divide it by the first, and obtain u₁ + u₁′ = u₂ + u₂′, or

u₂′ − u₁′ = −(u₂ − u₁).  {#eq:relative-reversed}

In an elastic collision the velocity of one body relative to the other is reversed: they part as fast as they met. Solving {{ref:eq:relative-reversed}} with the conservation of momentum gives

u₁′ = ((m₁ − m₂) u₁ + 2 m₂ u₂)/(m₁ + m₂),  u₂′ = ((m₂ − m₁) u₂ + 2 m₁ u₁)/(m₁ + m₂).  {#eq:elastic}

The result is simplest seen from the centre of mass. Its velocity, V = (m₁u₁ + m₂u₂)/(m₁ + m₂), is unchanged by the collision, and the solution, {{ref:eq:elastic}}, can be written u′ = 2V − u for each body: in the frame moving with the centre of mass each velocity is reversed. Christopher Wren{{index:Wren, Christopher}} put it in those terms in the paper he sent to the Royal Society in December 1668{{chronology:wren1668-collision}}. Bodies, he wrote, have their "proper and most natural" velocities when these are inversely proportional to the bodies, which is when the centre of gravity is at rest, and a collision of bodies with their proper velocities "is equivalent to a balance oscillating about the centre of gravity".[@wren1668, 867] The bodies keep their proper velocities after the blow, reversed. Christiaan Huygens's{{index:Huygens, Christiaan}} general rule, published a few months later{{chronology:huygens1669-rules}}, is the same construction drawn on a line: mark the centre of gravity C of the two bodies, lay off CE equal to CD, and E gives the velocities after the collision.[@huygens1669, 927–28] Newton{{index:Newton, Isaac!collision experiments}}, in the Scholium, gives the order of the three solutions submitted to the Royal Society: John Wallis{{index:Wallis, John}}{{chronology:wallis1668-motion}} "was something more early in the publication; then followed Sir Christopher Wren, and, lastly, Mr. Huygens", the three "exactly agreeing among themselves as to those rules".[@newton1729, Axioms, Scholium; @wallis1668]

Three cases follow from the solution, {{ref:eq:elastic}}, and the sandbox shows each. Equal masses exchange their velocities, Huygens's{{index:Huygens, Christiaan}} first and second rules: a striker meeting an equal body at rest stops dead, and the other goes off with the striker's speed. In [The stop shot](preset:STOP_SHOT) a cue ball of 0.17 kg at 2 m/s meets an object ball at rest; stepped every 0.1 ms, the engine finds them touching at 0.2216 s, a tenth of a millisecond after their first touch at 0.2215 s, and leaves the cue ball at (2.2 × 10⁻¹⁶ ± 3.8 × 10⁻¹², 0) m/s and the object ball at (2 ± 3.8 × 10⁻¹², 0) m/s. A heavy striker goes on and a light one comes back: in [A bowling ball and a pin](preset:BOWLING) a ball of 6 kg at 5 m/s leaves a pin of 1.5 kg moving at 8 m/s and goes on at 3 m/s, with 75 J of kinetic energy before and after ({{ref:fig:head-on}}).

::: figure head-on
{{svg:ch06.head_on}}
Two head-on elastic collisions, each body's velocity along the line of centres against time, from runs of the presets stepped every millisecond. Left, the stop shot: two billiard balls of 0.17 kg exchange their velocities, the cue ball stopping dead. Right, a bowling ball of 6 kg at 5 m/s and a pin of 1.5 kg: the pin leaves at 8 m/s, the ball goes on at 3 m/s, as {{ref:eq:elastic}} gives. The dashed line marks the step at which the engine finds the bodies touching.
:::

In two or three dimensions two smooth bodies push on each other only along the line through their centres at the moment of contact, so each velocity changes only along that line, and the collision is {{ref:eq:elastic}} along it. The engine writes this as one vector formula, v₁′ = v₁ − (2m₂/(m₁ + m₂)) ((v₁ − v₂) · n) n with n = d/|d| the unit vector along d = x₁ − x₂, and its mirror for the second body (`collisions.elastic`). One result in two dimensions is worth deriving. Let equal masses meet, one at rest. Momentum gives v₁ = v₁′ + v₂′ and energy gives |v₁|² = |v₁′|² + |v₂′|². Squaring the first, |v₁|² = |v₁′|² + |v₂′|² + 2 v₁′ · v₂′, and comparing with the second,

v₁′ · v₂′ = 0:  {#eq:right-angle}

after a glancing blow the two balls leave at right angles, as every billiard player knows. In [A cut shot](preset:CUT_SHOT) the cue ball strikes the object ball with the line of centres at 36.9° to its path, and leaves at (0.72, −0.96) m/s while the object ball leaves at (1.28, 0.96) m/s ({{ref:fig:cut}}). With unequal masses the angle is less than a right angle when the striker is the heavier, as [Glancing pucks of unequal mass](preset:GLANCING_PUCKS) shows; there the engine's answer, (4.7978, 3.6006) m/s for the light puck against the (4.8, 3.6) m/s of first contact, carries the small turn of the line of centres during the 10 μs step in which the engine finds the contact.

::: figure cut
{{svg:ch06.cut_shot}}
The cut shot's velocities, by the engine's closed form at the moment of first contact. The cue ball's velocity before (pink) is the sum of the two after (blue and red), the dashed side closing the triangle, and the two after stand at right angles: their dot product is zero to rounding, as {{ref:eq:right-angle}} requires for equal masses.
:::

## Sticking collisions, and the energy a collision loses {#sec:sticking}

At the other extreme from the elastic collision, two bodies meet and stick: clay, a car crash, a tackle. They share one velocity afterward, and momentum alone fixes it:

v′ = (m₁ v₁ + m₂ v₂)/(m₁ + m₂).  {#eq:stuck}

The kinetic energy is not kept. To find how much is lost, we split the kinetic energy of the pair into a part that belongs to the centre of mass and a part that belongs to the motion of the bodies relative to it. Write each velocity as vᵢ = V + wᵢ, with V the velocity of the centre of mass; then m₁w₁ + m₂w₂ = 0, the cross terms vanish, and with u = v₁ − v₂ the velocity of approach,

K = ½ M V · V + ½ μ u · u,  μ = m₁m₂/(m₁ + m₂).  {#eq:konig}

The first term cannot change in a collision, since V does not. The second, the energy of the bodies' relative motion, is what a collision can take away. The mass μ is the {{define:reduced mass}}. A sticking collision leaves no relative motion, so it loses exactly ½ μ |v₁ − v₂|². In [Gliders that stick](preset:GLIDERS_STICK) a glider of 2 kg at 3 m/s strikes one of 1 kg at rest; they go on together at 2 m/s, and the kinetic energy falls from 9 J to 6 J, the 3 J lost being ½ × (2/3 kg) × (3 m/s)². In [A head-on tackle](preset:TACKLE) a runner and a tackler with equal and opposite momenta stop dead and all 1050 J are lost. Momentum is a vector, so in [A crash at a crossroads](preset:CROSSROADS) two cars meeting at right angles slide off together at (8, 6) m/s, the direction their two momenta set, while the kinetic energy falls from 275 kJ to 125 kJ. The energy lost is the heat, sound and deformation of {{ref:ch:5}}, which the engine, keeping mechanical energy alone, does not follow.

Between the two extremes lie the collisions of real bodies, which part with a relative velocity smaller than the one they met with, in a ratio Newton{{index:Newton, Isaac!collision experiments}} called "given", the {{define:coefficient of restitution}}:

u₂′ − u₁′ = −e (u₂ − u₁).  {#eq:restitution}

The elastic collision's {{ref:eq:relative-reversed}} is the case e = 1, and the sticking collision the case e = 0. Since the relative velocity is multiplied by e, {{ref:eq:konig}} shows that the energy of relative motion is multiplied by e²: a collision keeps the share e² of the energy of approach and loses the share 1 − e² ({{ref:fig:restitution}}).

::: figure restitution
{{svg:ch06.restitution}}
The share of the energy of the bodies' relative motion that a collision keeps, e², worked in the engine's arithmetic, against the ratio e of the speed of parting to the speed of meeting. Newton's balls of wool, e = 5/9, kept 0.309 of it; his balls of glass, e = 15/16, kept 0.879. Past e = 1 (shaded) a collision would make energy: the universe of {{ref:sec:bent}}.
:::

::: figure collide
{{applet:ch06.collide}}
Two bodies meeting head on, worked on the engine's arithmetic. Choose the masses, the velocities and the ratio e, from sticking through Newton's wool and glass to elastic, and past it to 6/5. Momentum is kept for every choice; the kinetic energy is lost for e below 1, kept at 1, and made from nothing above it.
:::

## Newton's experiments, read again {#sec:newton-experiments}

Newton's{{index:Newton, Isaac!collision experiments}} method can now be followed step by step. A pendulum's speed at the bottom of its swing is proportional to the chord of the arc it fell through: a bob released at an angle θ from a thread of length L falls a height L(1 − cos θ) = 2L sin²(θ/2), so by the energy of {{ref:ch:5}} it arrives at the speed

v = 2 √(g L) sin(θ/2) = c √(g/L),  {#eq:chord}

where c = 2L sin(θ/2) is the chord. "It is a proposition well known to geometers", Newton{{index:Newton, Isaac!collision experiments}} wrote, "that the velocity of a pendulous body in the lowest point is as the chord of the arc which it has described in its descent."[@newton1729, Axioms, Scholium] Marking where a ball was let go and where it swung back to after the blow, he had its speed before and after in the same units, and multiplying by the ball's weight, its motion.

He corrected for the air. A ball let go alone from a point R swung back after one full oscillation to a point V short of R; the shortfall RV was the air's toll on a whole swing. Newton{{index:Newton, Isaac!collision experiments}} took a fourth part of it, ST, set in the middle of RV, as the toll on the descent from S to the bottom, and so "the velocity thereof in the place of reflexion A, without sensible error will be the same as if it had descended in vacuo from the point T". The heights to which the balls rose after the blow were corrected the same way, "and thus everything may be subjected to experiment", as though the pendulums swung in a vacuum.[@newton1729, Axioms, Scholium]

He reports three cases, in parts of motion ({{ref:fig:newton}}). A body A with 9 parts struck a body B at rest, kept 2 parts, and B went off with 7. With A at 12 parts meeting B at 6 parts from the other side, A came back with 2 and B with 8, each changed by 14 parts. With both moving the same way, A at 14 parts overtaking B at 5, A went on with 5 and B with 14, 9 parts having passed from A to B. In each case the sum of the motions, counted with their directions, was the same after the blow as before: 9, 6 and 19.

::: figure newton
{{svg:ch06.newton_parts}}
Newton's three collisions from the Scholium to the laws of motion, in his "parts of motion", body A blue and body B red, each first body's direction counted positive. The sums are unchanged by each blow. Read as velocities of two equal bodies, the first two cases part at 5/9 of the speed at which they meet, Newton's own figure for his balls of wool; the third parts as fast as it meets.
:::

Newton{{index:Newton, Isaac!collision experiments}} introduces the cases with "As if", and he gives neither the bodies' weights nor the arcs, so the numbers are best read as illustrations of the rule his measurements bore out, and the book reads them so. They carry, all the same, a check that Newton does not point out. If the two bodies were equal, parts of motion are velocities, and the ratio of the speed of parting to the speed of meeting can be read off: (7 − 2)/9 = 5/9 in the first case and (8 − (−2))/(12 − (−6)) = 10/18 = 5/9 in the second, exactly the ratio Newton reports, a page later, for balls of wool. The third gives (14 − 5)/(14 − 5) = 1, an elastic exchange.

That later passage answers an objection: that the rule might hold only for bodies "absolutely hard, or at least perfectly elastic". Newton{{index:Newton, Isaac!collision experiments}} found it held as well for soft bodies, which part with a relative velocity "in a given ratio to that relative velocity with which they met". He determined the ratio for balls of wool, tightly wound and compressed, by letting them strike and measuring the rebound, then predicted the rebounds in other collisions from it and found agreement: "the balls always receding one from the other with a relative velocity, which was to the relative velocity with which they met as about 5 to 9. Balls of steel returned with almost the same velocity: those of cork with a velocity something less; but in balls of glass the proportion was as about 15 to 16."[@newton1729, Axioms, Scholium][^steel] He regarded the ratio as a property of the pair of bodies, "certain and determined", unless the bodies are bruised. This is {{ref:eq:restitution}}, and the engine's Tier 7 sets it per pair of bodies, a plain number within 0 and 1, chosen before a run (A7.14); {{ref:ch:11}} measures it for bouncing balls.

[^steel]: "Almost the same velocity" for steel is read in two ways: as almost the same ratio as the wool's, which is the reading of the sentence's order, or as almost the speed of meeting, which is what hardened steel does. Motte's English allows both, and the book does not decide between them.

How good were the measurements? Newton's{{index:Newton, Isaac!collision experiments}} claim, an error under 3 inches in descents of 8 to 16 feet, is an error of about 3 % of the arc in the shortest descents and 1.6 % in the longest, and his three illustrative cases each balance exactly. His conclusion stands with the precision he claimed: "By the congress and collision of bodies, the quantity of motion, collected from the sum of the motions directed towards the same way, or from the difference of those that were directed towards contrary ways, was never changed."

## Universes where collisions break the laws {#sec:bent}

The engine refuses a coefficient of restitution above 1 (A7.14), and it fails any step at which a pair of forces or impulses does not sum to zero (A2.18). Each refusal encodes a law, and each can be broken on paper.

Let e exceed 1. By {{ref:fig:restitution}} a collision then keeps more than all the energy of approach: with e = 6/5 it multiplies the energy of relative motion by 1.44. A ball dropped on a floor that can be treated as an immovable body rebounds at 6/5 of the speed it arrived with, rises to 1.44 times the height it fell from, and after ten bounces is 38 times higher than it started. Momentum is kept, since the impulses on ball and floor are still a pair, and the energy comes from nowhere. Our universe has no such floor, and the reason is the conservation of energy of {{ref:ch:5}}: a collision can turn mechanical energy into heat but has no store to draw on for more.

Let the impulses of a collision be unequal: in a collision between A and B, let B receive the impulse −λJ when A receives J, with λ different from 1. The total momentum changes by (1 − λ)J in every collision, and two bodies bouncing between two walls would gain momentum on every round, their centre of mass accelerating with no force from outside, Newton's{{index:Newton, Isaac!collision experiments}} "motion perpetually accelerated". By {{ref:sec:homogeneity}} such a universe has a preferred place or a preferred direction built into its laws of interaction, and its space is not the same everywhere. Every experiment that has looked for such a preference has found the momentum kept.

## What momentum and collisions establish {#sec:conclusion}

The third law makes every interaction a pair of equal and opposite forces, and so the total momentum of a system changes only by the impulse of forces from outside, and its centre of mass moves steadily when there are none. The third law itself follows from a law of interaction that is the same at every place, as the conservation of energy followed from a law that is the same at every moment. A collision keeps momentum always; it keeps kinetic energy only when it is elastic, and then the two laws together fix the outcome: the velocity of approach reversed, the velocities in the centre-of-mass frame reversed, as Wren{{index:Wren, Christopher}} and Huygens{{index:Huygens, Christiaan}} found in 1668 and 1669. Real bodies part more slowly than they meet, in the fixed ratio Newton{{index:Newton, Isaac!collision experiments}} measured with his pendulums, 5 to 9 for wool and 15 to 16 for glass, and lose the share 1 − e² of the energy of their relative motion.

Part II has given the causes of motion: force and mass, and the two conservation laws that the laws of force imply. Every force in it so far has been given from outside or has acted at a touch. The chapter on universal gravitation takes up a force that acts between bodies across empty space, the same for the falling apple and the Moon, and asks how Newton{{index:Newton, Isaac!collision experiments}} could know it was one force. And the glancing blow of the cut shot, which sets a real billiard ball spinning, leaves a question for {{ref:ch:10}}: the engine's bodies are points, and a point cannot turn.

## Problems

::: problem recoil conceptual
A rifle of 4 kg fires a bullet of 10 g at 800 m/s. Explain, using the centre of mass, why the rifle must move, and find its speed. Why does the shooter feel the rifle's recoil far more than the bullet's momentum would suggest?
::: shows
The centre of mass of rifle and bullet stays at rest, so 4 kg × V = 0.010 kg × 800 m/s and V = 2 m/s backward; equal and opposite momenta, but the bullet's 3200 J of kinetic energy against the rifle's 8 J, and the shoulder stopping the rifle in a short distance.
:::

::: problem third-law-pairs conceptual
A book rests on a table. Name the pair partner of the book's weight and the pair partner of the table's push on the book. Explain why the weight and the table's push, though equal and opposite, are not a third-law pair.
::: shows
The book's pull on the Earth and the book's push on the table; the weight and the table's push act on one body, the book, and are equal by the first law, since the book does not accelerate; a third-law pair acts on two bodies, one force on each.
:::

::: problem elastic-derivation derivation
Derive the solution, {{ref:eq:elastic}}, from the two conservation laws, {{ref:eq:elastic-laws}}, and show that they can be written u′ = 2V − u, with V the velocity of the centre of mass.
::: shows
The relative velocity reversed, {{ref:eq:relative-reversed}}; the two linear equations solved; 2V − u₁ = ((m₁ − m₂)u₁ + 2m₂u₂)/(m₁ + m₂).
:::

::: problem konig derivation
Derive {{ref:eq:konig}}, and from it and {{ref:eq:restitution}} show that a collision with coefficient e loses ½ μ (1 − e²) |u|² of kinetic energy, u the velocity of approach.
::: shows
vᵢ = V + wᵢ with Σ mᵢwᵢ = 0; the cross term M V · (Σ mᵢwᵢ)/M vanishes; w₁ = (m₂/M)u and w₂ = −(m₁/M)u give ½ μ |u|²; after the collision the relative velocity is −e u.
:::

::: problem homogeneity derivation
Let two bodies interact through U = −G m₁ m₂/|x₁ − x₂|. Verify {{ref:eq:homogeneous}} for it and compute ∇₁U and ∇₂U directly. Then add an external potential m₁ g y₁ and find which components of the total momentum are still kept.
::: shows
U depends only on x₁ − x₂; ∇₁U = −∇₂U, the pair of gravitation; the external term breaks invariance along y alone, so the horizontal momentum is kept and the vertical is not.
:::

::: problem newton-chords estimate
Newton's pendulums were 10 feet long and fell through arcs of 8, 12 or 16 feet. Find the angle of each arc, its chord, and by {{ref:eq:chord}} the speed at the bottom, and the error in speed that an error of 3 inches in a chord represents.
::: shows
For L = 3.048 m the arcs subtend 0.8, 1.2 and 1.6 rad; chords 2L sin(θ/2) of 2.37, 3.44 and 4.37 m; with √(g/L) ≈ 1.79 s⁻¹, speeds of about 4.3, 6.2 and 7.9 m/s; 3 inches, 0.076 m, is 0.14 m/s, from 3.2 % of the speed in the shortest descent to 1.7 % in the longest.
:::

::: problem bounce estimate
A ball dropped from 1 m on a hard floor rebounds to 0.81 m. Find its coefficient of restitution with the floor, and the height after five bounces. Then do the same in a universe where e = 6/5, and say which law the second answer breaks.
::: shows
e = √0.81 = 0.9; heights multiply by e² = 0.81, so 0.81⁵ = 0.35 m after five; with e = 6/5, 1.44⁵ = 6.2 m, energy made in every bounce, which breaks the conservation of energy.
:::

::: problem stop-shot computational
Load [The stop shot](preset:STOP_SHOT) and read the collision's time and the two velocities after it, with their ranges. Halve the step and run again. Explain why the time moves and the velocities do not.
::: shows
Collision found at 0.2215 s at dt = 0.1 ms, the moment of first touch: the centres stand 0.057 m apart to within the rounding of the steps, an exact touch, and the scene takes it as touching. The velocities are exchanged exactly, since a head-on line of centres does not depend on where along the line the balls touch.
:::

::: problem glancing-lag computational
Load [Glancing pucks of unequal mass](preset:GLANCING_PUCKS) and compare the light puck's velocity after the collision with the first-contact answer (4.8, 3.6) m/s. Rerun at steps of 100 μs and 1 μs and tabulate the difference. What order in dt is the error?
::: shows
(4.7978, 3.6006) m/s at 10 μs; a difference that shrinks with the step, read from the table, since the overlap at detection, and so the turn of the line of centres, is bounded by the distance closed in one step.
:::

::: problem air-table computational
Load [Four pucks on an air table](preset:AIR_TABLE), read the total momentum and the total kinetic energy before the first collision and after the last, and state for each whether the run keeps it and why the ranges grow.
::: shows
Momentum (0.2, 0.25) kg m/s kept, range about 3 × 10⁻¹¹; kinetic energy kept in elastic collisions; each collision's formula adds the rounding of its arithmetic, so the ranges grow with the number of collisions.
:::

## Further reading

- Isaac Newton, *The Mathematical Principles of Natural Philosophy*, translated by Andrew Motte (1729): Law III, its commentary, and the Scholium to the laws, with the pendulum experiments.
- Christopher Wren, "Lex Naturae de Collisione Corporum", John Wallis, "A Summary Account of the General Laws of Motion" (both 1668), and Christiaan Huygens, "A Summary Account of the Laws of Motion" (1669), in the *Philosophical Transactions* 3 and 4.
- MIT 8.01, *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin, Lectures 15, 16 and 17: momentum and the centre of mass, elastic and inelastic collisions in the centre-of-mass frame, impulse.
- The engine's account of this chapter's laws: Tier 4's notes, `docs/notes/tier_notes/tier4.md`, and the guide to two points meeting, `docs/lab/guide/tier4_two_points_meet.html`.
