# Contact

In the Scholium to the laws of motion Newton{{index:Newton, Isaac!collision experiments}} reports that two balls of wound wool, hung as pendulums and let swing into each other, came apart with a relative velocity "to the relative velocity with which they met as about 5 to 9", that balls of steel did almost the same, that cork did a little less, and that "in balls of glass the proportion was as about 15 to 16".[@newton1729, Axioms, Scholium] {{experiment:newton1687-collisions}} {{ref:ch:6}} read his experiments for what a collision keeps, and took his ratio as the *coefficient of restitution*{{index:coefficient of restitution}} e. Every collision Newton describes is between two balls hung side by side, which meet along the line joining their centres. The push between them points along that line, and a push through the centre moves a ball and leaves its spin alone.

A body with extent seldom meets another so obligingly. A box falling corner first strikes the floor at one corner, 0.22 m from its centre; a billiard cue strikes a ball off its centre; and {{ref:ch:10}} closed with two boxes spinning in opposite senses, the upper striking the lower's face with its lowest corner. In each case the question Newton's{{index:Newton, Isaac!collision experiments}} ratio answers, how fast the bodies part, must be asked at the point where they touch, and its answer turns the bodies as well as moving them. This chapter finds that point and the push at it. It asks four questions of every pair of shapes, in the order an engine asks them: which pairs might touch; do they touch; where, and along which line; and what impulse at that place sends them apart at Newton's ratio. Then it asks what happens when one body touches several others at once, and closes on what the rigid body of the whole calculation leaves out: a push that reaches the far side of a body in no time at all.

The order is logical. The geometry of touching comes first, because the dynamics needs its answer; the history enters where the methods came from, in the computational geometry of the 1990s and in Hertz's{{index:Hertz, Heinrich}} theory of elastic contact.

## Which pairs might touch, and the separating axis {#sec:sat}

A scene of N bodies has N (N − 1)/2 pairs, and the engine first discards the pairs that surely cannot touch. Around each shape it draws the smallest box with sides along the axes that holds it, its bounding box: for a disc of radius r at c, the box from c − (r, r) to c + (r, r); for a box turned by θ, the box from its corners' least to their greatest coordinates. Two bounding boxes are apart when, along some axis, one's interval lies surely below the other's, and then the shapes inside them are apart too (A7.2). This *broad phase*{{index:broad phase}} keeps the pairs whose boxes overlap. The three-box stack of [Three stacked boxes drift](preset:THREE_BOX_STACK) has a floor and three boxes, six pairs; the floor and the top box are far apart and drop out, and so do two more, leaving three pairs for the closer test.

The closer test rests on convexity. A shape is *convex* when the segment between any two of its points lies inside it; a disc and a box are convex, a crescent is not. Two convex shapes that do not overlap can be separated by a straight line, with one shape wholly on each side. We can see why. Let p be the point of the first shape nearest the second, and q the point of the second nearest the first. The line through the midpoint of pq at right angles to it has p's shape on one side: if any point of that shape crossed the line, the segment from it to p, which lies inside the shape by convexity, would pass closer to q than p does, against the choice of p. The same holds for q's shape on the other side. This is the *separating hyperplane theorem* of convex geometry, in a plane.[@boyd2004convex, §2.5.1, 46] Two convex shapes are apart exactly when a separating line exists.

For two convex polygons the search for that line is finite: if any line separates them, one parallel to a face of one of them does. The engine tries each face's outward unit normal n as an axis. Through a corner v of that face, the other polygon's corners w lie at the signed distances n · (w − v) beyond it, and the least of those distances,

s = min_w n · (w − v),  {#eq:separation}

is the separation of the two along the axis (A7.3). If s > 0 on any axis, every corner of the other polygon lies beyond the face, and the face's line separates them. If s ≤ 0 on every axis of both polygons, they overlap. Two discs are apart when the distance between their centres exceeds the sum of their radii; a disc and a box, when the disc's centre lies more than r beyond some face's line or beyond the nearest corner. This is the *separating axis test*,{{define:separating axis test}} the method of Gottschalk{{index:Gottschalk, S.}}, Lin{{index:Lin, M. C.}} and Manocha's{{index:Manocha, D.}} OBBTree of 1996 for boxes in three dimensions, and of Erin Catto's{{index:Catto, Erin}} engine box2d-lite in two.[@gottschalk1996obbtree, §5; @catto-box2dlite] {{chronology:gottschalk1996}}

{{ref:fig:sat}} applies it to [A box lands on its corner](preset:BOX_LANDS_ON_A_CORNER). A box of 2 kg, 0.4 m by 0.2 m, tilted 30°, falls from rest onto a floor. At the step ending at 0.2528 s its lowest corner lies 0.149 mm below the floor's top face. Along the floor's top normal the separation is −0.149 mm; along every other axis the overlap is far larger, from −0.94 m to −2.5 m. The axis of least penetration, the largest separation, is the floor's top face, and its normal is the direction of the push.

::: figure sat
{{svg:ch11.separating_axes}}
The separating axis test tries the outward normal of every face of both shapes, and the face along which they overlap least is the face the push acts across. Left: the box of BOX_LANDS_ON_A_CORNER, tilted 30°, with its lowest corner (pink) 0.149 mm below the floor at the step the contact is found; the arrows are the floor's top normal (pink) and the box's four normals (blue), each labelled with the engine's separation along it, the least overlap being the floor's −0.149 mm. Right: the same box set level, 0.1 mm into the floor; the engine finds two contact points at its bottom corners, each 0.1 mm deep, and the normal (0, 1).
:::

The bounding boxes alone would mistake a near miss for a contact: a box turned 45° has a bounding box with empty corners, and two such boxes can have overlapping bounding boxes with a visible gap between them. The broad phase passes such a pair to the separating axis test, which decides. A shape that is not convex, an L or a crescent, needs more: it is cut into convex pieces, each tested. The engine's shapes are a disc and a box, both convex; a rod and a dumbbell have no inside for another shape to enter, and pass through others as points do (A7.1, A7.13).

## The contact manifold {#sec:manifold}

Knowing that two polygons overlap, and along which face, the engine must say where the push acts. It takes the face of least penetration as the *reference face*, and on the other body the face whose normal points most nearly against it, the *incident face*. The incident face is clipped to the strip between the two lines through the reference face's ends at right angles to it; each of its ends that lies beneath the reference face after the clipping is a contact point, with its depth, set halfway between the two surfaces (A7.4). The set of points with their common normal and depths is the *contact manifold*.{{define:contact manifold}} A box lying flat on a floor gives two points, its two bottom corners, as on the right of {{ref:fig:sat}}; a box on its corner gives one; two discs give one, on the line of their centres.

Where along the normal the point is set makes no difference to the turning it causes. The turning effect of a push along n at the offset r is r × n, and r × n is unchanged when r moves along n, since n × n = 0. The depth makes no difference to the push either: the engine leaves a body that has sunk 0.149 mm into the floor where it is, and changes only its velocity (A7.11). Moving it out would move it by no law of motion. The depth is a record of how late the contact was found, a step's motion at most.

## The impulse at a point {#sec:impulse}

A contact lasts far less than a step: two steel balls 25 mm across, meeting at 1 m/s, are in contact for about 77 μs ({{ref:sec:sound}}), against the engine's steps of 0.1 to 1 ms. So the engine takes the whole push at once, as an *impulse*{{index:impulse}} J, the integral of the force over the contact, which changes momentum by J ({{ref:ch:6}}) and, applied at the offset r from a body's centre, changes its angular momentum by r × J ({{ref:ch:10}}). A surface without friction pushes only along its normal, since a push with a part along the surface would be friction; the impulse on the second body of a pair is J = j n, and on the first −j n, equal and opposite by the third law at one point.

The point of a rigid body at the offset r from its centre moves at

v_p = v + ω × r = v + ω r⊥,  r⊥ = (−r_y, r_x),  {#eq:point-velocity}

the centre's velocity plus the velocity of turning, at right angles to r and in proportion to its length; in a plane ω × r is ω times r turned a quarter turn counterclockwise. The *closing speed*{{define:closing speed}} of a contact is the part along n of the second body's point velocity less the first's,

u = n · v_b + (r_b × n) ω_b − n · v_a − (r_a × n) ω_a,  {#eq:closing}

using n · r⊥ = r × n. It is below zero while the points approach. The impulse j n on b changes its velocity by j n / m_b and its spin by j (r_b × n)/I_b, by Tier 6's torque integrated over the blow; −j n on a does the opposite. Putting these changes into equation {{ref:eq:closing}}, we find that the closing speed changes by j K, with

K = 1/m_a + 1/m_b + (r_a × n)²/I_a + (r_b × n)²/I_b.  {#eq:effective-mass}

K is the *inverse effective mass*{{define:inverse effective mass}} at the point along n: the change of closing speed per unit of impulse. A blow through both centres has r × n = 0 for each body and K = 1/m_a + 1/m_b, the inverse of the reduced mass of {{ref:ch:6}}; a blow off centre adds a term for each body's turning, so the same impulse changes the closing speed more, because part of it goes into spin.

Newton's{{index:Newton, Isaac}} ratio, applied at the point, says that the closing speed after is −e times the closing speed before: u′ = −e u. With u′ − u = j K,

j = −(1 + e) u / K   (A7.5, A7.6).  {#eq:impulse}

The impulse pushes, j ≥ 0, so a point already separating, u ≥ 0, gets none: a surface that could pull would glue a ball to the floor (A7.6).

::: example corner-blow A box lands on its corner
The 2 kg box of {{ref:fig:sat}}, 0.4 m by 0.2 m, meets the floor at its lowest corner falling at 2.48255 m/s without turning, with e = 0.5. The question is how fast it leaves and how fast it spins.

The strategy is to find the corner's offset and lever arm, then K, then j from equation {{ref:eq:impulse}}. The floor is a static body, with 1/m = 1/I = 0, so it drops out of K (A7.8). The box's moment of inertia is m (w² + h²)/12 = 2 × 0.2/12 = 0.0333 kg m². Its lowest corner, turned by 30°, is at r = (−0.123205, −0.186603) m from its centre, and the normal is n = (0, 1), so r × n = r_x = −0.123205 m.

Then K = 1/2 + 0.123205²/0.0333 = 0.95538 per kg, and with u = −2.48255 m/s, j = 1.5 × 2.48255/0.95538 = 3.8977 N s; the engine's run gives 3.89773 N s. The box's velocity becomes −2.48255 + 3.8977/2 = −0.5337 m/s, the run's −0.533689 ± 0.0015 m/s, and its spin 3.8977 × (−0.123205)/0.0333 = −14.41 rad/s, the run's −14.4066 ± 0.011 rad/s: clockwise, since the push acts to the left of the centre.

The result signifies that a box landing on its corner leaves nearly at rest and spinning hard. The corner's own closing speed after is −e u = 1.24 m/s upward, as Newton's{{index:Newton, Isaac}} ratio requires; the centre's is still downward, because most of the impulse went into the turn. Set level, the same box lands on two corners at once, each taking 4.20698 N s, and leaves at 1.40 m/s with no spin, 7.1 × 10⁻⁷ ± 7.3 × 10⁻⁷ rad/s, zero within its range: two equal blows at opposite offsets turn it by opposite amounts.
:::

{{ref:fig:corner-applet}} works the same impulse in the browser, on the port of the engine's arithmetic, for any tilt, speed and restitution.

::: figure corner-applet
{{applet:ch11.corner}}
A blow at a corner moves a box and turns it, and its far corner changes its velocity in the same instant; choose the tilt, the speed of the fall and the coefficient of restitution. The readout gives the corner's offset, its lever arm, K, the closing speed before and after, the impulse, the velocity and spin after, the energy lost beside (1 − e²) u²/2K, and the velocity of the far corner. At 30°, 2.48255 m/s and e = 0.5 it reproduces the example; at e = 1 the energy lost is zero within its range.
:::

## What a contact keeps {#sec:keeps}

The impulses on the two bodies of a pair are equal and opposite, so the pair's momentum is kept. They act at one point, so their angular impulses about any point O cancel: (p − O) × J + (p − O) × (−J) = 0. The pair's angular momentum, Σ ((x − O) × m v + I ω), is therefore kept about every point (A7.5). This is the strong form of the third law of {{ref:sec:10/momentum}}, satisfied because both halves of the impulse act along one line through one point. The engine logs every contact with the momentum, angular momentum and kinetic energy of the bodies it touched, before and after, and fails the step if an island of moving bodies has changed either of the first two beyond its range (A7.17). A static body stands outside the system, and its push changes the system's momentum: in [A ball bounces back to its height](preset:BALL_BOUNCES_BACK) the ball's momentum turns from −2.21642 to +2.21642 kg m/s at the first bounce, from the floor's impulse of 4.43285 N s.

Energy is kept only at e = 1. We can find the loss at a point exactly. The work an impulse does is j times the average of the closing speeds before and after, because the force acts along n at a point whose speed along n changes linearly with the impulse delivered, from u to u′. So

ΔE = j (u + u′)/2 = −(1 + e) u/K × (1 − e) u/2 = −(1 − e²) u²/(2K).  {#eq:energy-loss}

At e = 1 nothing is lost; at e = 0 the point stays closed and the most is lost; and the loss is the head-on loss of {{ref:ch:6}} with the reduced mass replaced by 1/K. For the box on its corner, (1 − 0.25) × 2.48255²/(2 × 0.95538) = 2.4191 J, which is the engine's 6.16307 J before less 3.74399 J after. A coefficient above 1 would make energy at every contact; {{ref:sec:6/bent}} ran that universe, and the engine refuses it (A7.6).

The lever of a blow decides how the impulse is shared between moving and turning. [A rod struck at its centre and off it](preset:ROD_STRUCK_OFF_CENTRE) sends a 1 kg puck at 1 m/s against a 1 kg rod 1 m long, at rest, with e = 1. Struck at its centre, the rod takes the whole motion: r × n = 0, K = 2 per kg, j = 1 N s, and the puck stops dead as in Newton's cradle. Struck 0.45 m from its centre, with I = 0.0835 kg m², K = 1 + 1 + 0.45²/0.0835 = 4.424, j = 2/K = 0.4521 N s: the rod slides at 0.4521 m/s and turns at 2.435 rad/s clockwise, and the puck goes on at 0.5479 m/s. {{ref:fig:rod}} draws every offset.

::: figure rod
{{svg:ch11.rod_struck}}
A puck's blow on a rod moves the rod less and turns it more as the blow moves out from the centre, and the puck keeps more of its own motion. Left: the rod's speed (blue), its spin (pink) and the puck's speed after (green, dashed), for a 1 kg puck at 1 m/s striking a 1 kg rod 1 m by 5 cm at the offset d, with e = 1, from the engine's impulse at a point; the dots mark d = 0.45 m, the preset's, at 0.4521 m/s, −2.435 rad/s and 0.5479 m/s. Right: the energies after, the rod's sliding (blue) and turning (pink) and the puck's (green), which sum to the 0.5 J the puck brought at every d.
:::

A disc without friction cannot be set spinning by another disc. Its contact point lies on the line of the two centres, so r × n = 0 for both, and the push passes through each centre. In [Two discs meet off centre](preset:DISCS_MEET_OFF_CENTRE) a 1 kg disc of radius 0.1 m, sliding at 2 m/s and spinning at 5 rad/s, strikes a disc like it at rest 0.1 m off the line of its motion. The normal makes 30° with the motion; along it the equal masses exchange their velocity components, so the struck disc leaves at 2 cos 30° = 1.7321 m/s and the striker at 2 sin 30° = 1 m/s, at right angles, and the striker's spin stays 5 rad/s. The engine's log reads momentum (2, 0) kg m/s before and (2 ± 0.014, 0 ± 0.011) after, angular momentum about the origin −0.075 kg m²/s before and after within 0.0016, and energy 2.0625 J before and after within 0.023 J; its ranges are proven, for a single point whose pair was surely apart at the step before (A7.9, A7.16). A real billiard ball does pick up spin from an oblique strike, through friction at the point of contact, which {{ref:ch:12}} adds.

A wall without friction changes the part of a velocity across it to −e times itself and passes the part along it unchanged, so a ball meeting it at the angle θ from the normal leaves at tan θ′ = tan θ / e. In [A ball off a wall](preset:BALL_OFF_A_WALL) two 0.2 kg balls meet a wall at 2 m/s, 30° from its normal: the one at e = 1 leaves at 30°, and the one whose pair with the wall has e = 0.5 leaves at 49.1° with 0.175 J of its 0.4 J. Two perpendicular walls reverse both parts of the velocity: in [A corner sends a ball back](preset:CORNER_SENDS_IT_BACK) a ball arriving at (2, −1) m/s leaves the corner at (−2, 1) m/s, along a path 9 cm beside the one it came in on. Three mutually perpendicular faces do the same in space, and that is the corner-cube reflector the Apollo crews left on the Moon, which returns a laser pulse to the telescope that sent it and gave {{ref:sec:10/moon}} its measurement of the Moon's moments.

## Restitution measured {#sec:measured}

Newton{{index:Newton, Isaac!collision experiments}} thought his ratio "certain and determined" for a pair of bodies, apart from bruising,[@newton1729, Axioms, Scholium] and the engine takes it so: e is a plain number chosen for the scene or for a pair, within 0 and 1 (A7.14). It is the input of every contact, and no theory of this tier predicts one. Measurements show how far it is a property of the pair alone.

The rules of tennis fix it as a standard. A ball of the standard type approved for play must rebound between 53 and 58 inches (135 to 147 cm) when dropped from 100 inches (254 cm) onto a smooth, rigid block of high mass.[@itf-rules, rule 3 and app. I] {{experiment:itf-rebound}} A ball dropped from rest through the height h meets the floor at the speed √(2gh) and rises from it at e times that speed to the height e² h, so the standard's window is a window on e:

√(53/100) = 0.728 < e < 0.762 = √(58/100),  {#eq:tennis}

taking the air's drag as nothing. A tennis ball loses a few per cent of its speed to the air over such a drop, so these are lower bounds on the ratio at the floor itself. The window is a bound written into a rule; the balls of a given make scatter inside it.

The ratio also depends on the speed of the meeting. F. G. Bridges{{index:Bridges, F. G.}}, A. Hatzes{{index:Hatzes, A.}} and D. N. C. Lin{{index:Lin, D. N. C.}} let spheres of ice collide at speeds of a fraction of a millimetre to a couple of centimetres a second, the speeds of the particles of Saturn's rings, and found the coefficient close to 1 at the lowest speeds and falling as the speed rose.[@bridges1984saturn] {{experiment:bridges1984-ice}}{{chronology:bridges1984}} Newton's{{index:Newton, Isaac!collision experiments}} "about 5 to 9" for wool was a ratio for one pair at the speeds of his pendulums. A scene that sets e = 0.5 for a pair asserts that ratio at every speed, and it is a model of the pair, to be checked against the pair's own measurements where they exist.

The height of a bounce gives the plainest test of the model. The engine has no uniform field near the ground; it pulls with the Earth's G M / r². A ball whose centre falls from R + h to R, R being its distance from the Earth's centre at the contact, gains u² = 2 G M (1/R − 1/(R + h)) = 2 G M h/(R (R + h)). Rising at e u, it stops at the height h′ where 2 G M h′/(R (R + h′)) = e² u², so

h′ = e² h / (1 + (1 − e²) h/R).  {#eq:bounce}

For h = 1 m and e = 0.5 the denominator is 1 − 1.18 × 10⁻⁷, and h′ differs from e² h = 0.25 m by 0.03 μm. In [Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER) the ball's lowest point tops at 0.2503 ± 0.0027 m, 0.0627 ± 0.0048 m and 0.0156 ± 0.0061 m after successive bounces, each range holding equation {{ref:eq:bounce}}'s 0.25, 0.0625 and 0.015625 m less a few hundredths of a micrometre. At e = 1 the factor is 1 exactly, and the ball of [A ball bounces back to its height](preset:BALL_BOUNCES_BACK) tops at 1.10089 ± 0.0044 m and 1.10177 ± 0.012 m for its centre, each holding 1.1 m; the creep of 0.9 mm a bounce is forward Euler's energy drift of {{ref:ch:5}}, declared in the ranges. On the Moon, [The same bounce on the Moon](preset:BALL_BOUNCES_ON_THE_MOON), the ball reaches the same heights later, by the factor √(9.82022/1.62422) = 2.459: the pull sets the times, and restitution alone sets the heights.

## Several points at once {#sec:sequential}

A box lying flat on a floor touches at two points, and a stack of three boxes on a floor at six. The impulse at each point changes the closing speed at the others: the impulse at a box's left corner pushes the box up and turns it, which changes the closing speed at its right corner, and the impulse between the bottom box and the middle one pushes the bottom box back into the floor. The points' equations are coupled. For the impulses P_k at the points k, with each point's closing speed u_k(P) linear in all of them, the conditions are

u_k(P) ≥ b_k,  P_k ≥ 0,  P_k (u_k(P) − b_k) = 0,  {#eq:complementarity}

with b_k the target, −e times the closing speed before: each point either reaches its target with a push, or separates faster than the target with none. A set of conditions of this form is a linear complementarity problem.

The engine solves it by *sequential impulses*,{{define:sequential impulses}} the method Erin Catto{{index:Catto, Erin}} presented in 2006.[@catto2006sequential] {{chronology:catto2006}} It takes the points one after another, each time applying the change of impulse that brings that point's closing speed to its target, dP = (b_k − u_k)/K_k, with the point's total impulse kept at zero or above: P_k ← max(P_k + dP, 0), and only the change of P_k applied. Each change spoils the points solved before it a little, and the method passes over all the points again, and again. It is the Gauss–Seidel iteration on the coupled equations, with the clamp of equation {{ref:eq:complementarity}}, and for a set of points like these it converges as the passes go on. Tier 7 makes ten passes a step, the number of box2d-lite's sample, and keeps no memory of the impulses of the step before (A7.7). What each point's closing speed still lacks of its target after the passes is its residual.

{{ref:fig:passes}} runs the engine's solver on a stack of three 1 kg boxes, each falling at the 9.82 mm/s one step of 1 ms of the Earth's pull gives it, with e = 0, as many times as the passes it is allowed.

::: figure passes
{{svg:ch11.sequential_impulses}}
Sequential impulses converge on a stack slowly at first: ten passes over the six points of three stacked boxes leave a third of the residual the first pass left, and only then does it fall fast. Left: the largest residual of the six points' closing speeds after 1 to 50 passes, from the engine's solver.resolve on the floor and three 1 kg boxes, 0.4 m by 0.2 m, each falling at 9.82 mm/s, e = 0; one pass leaves 5.4 mm/s, Tier 7's ten 1.7 mm/s, fifty 0.98 μm/s. Right: the impulse at each point after ten passes and after fifty, in mN s, beside the weights they must carry at rest, 14.73, 9.82 and 4.91 mN s a corner; after ten passes the top box still falls at 2.08 mm/s and turns at 7.65 mrad/s.
:::

After ten passes the impulses fall short of the weights they carry, and each pair's second corner takes more than its first, because the first was solved first and the second closes what is left: the floor's corners take 11.51 and 12.97 mN s against the 14.73 each needs. The top box keeps 2.08 mm/s of its fall and starts to turn at 7.65 mrad/s. Fifty passes bring every impulse within 0.01 mN s of the weight. The early passes are slow because the information has to travel through the stack one box per pass: the floor cannot push hard enough until the boxes above have pushed down on it, and they cannot until the floor holds them.

Step after step, the shortfall adds up. Run at 1 ms steps for 200 steps, the top box of [Three stacked boxes drift](preset:THREE_BOX_STACK) sinks 0.506 mm and tilts 1.207 mrad; each step's contact is declared as a new impact found a step late, its ranges widen, and at step 232, at 0.232 s, they can no longer place the middle box's outline, and the step refuses (A7.19). A stack that should rest for good drifts and stops the simulation. The remedy is memory: to start each step's solve from the impulses of the step before, which are nearly right for a resting stack, so that ten passes refine an answer in place of building it from nothing. Catto{{index:Catto, Erin}} calls it warm starting.[@catto2006sequential] It needs the contacts to persist from one step to the next, which is the first business of {{ref:ch:12}}.

## The rigid body and the speed of sound {#sec:sound}

In the example of {{ref:sec:impulse}} the floor pushes the box at one corner, and in the same step the box's opposite corner, 0.45 m away, moves sideways at 2.7 m/s, ω times its height above the centre, 14.4 × 0.187. Nothing in the box carried the news of the blow across it. The engine's bodies are *rigid*:{{define:rigid body}} their parts keep their distances, so a push anywhere moves the whole at once. A rigid body is the limit of a material in which sound travels infinitely fast (A7.21). The idealization is the contact's version of the action at a distance the engine has assumed for every force since Tier 2, and it marks the edge of the model.

A real push crosses a solid as a wave at the speed of sound. Along a thin bar the wave of compression travels at √(E/ρ), the stiffness over the density; in a body wide compared with the wave's length, at the faster speed of bulk waves. For iron the handbook gives 5960 m/s in bulk and 5200 m/s along a thin rod,[@crc-sound] so a push takes 1 m/(5200 m/s) = 0.19 ms to cross a bar 1 m long.

A contact between two elastic balls lasts as long as the balls take to squash and spring back. Heinrich Hertz{{index:Hertz, Heinrich}} worked out the force between two elastic bodies pressed together in 1882, and from it the duration of their impact.[@hertz1882, 168–171; @johnson1985contact, §11.1] {{chronology:hertz1882}} For two spheres meeting at the speed V,

t_c = 2.87 (m*² / (R* E*² V))^{1/5},  {#eq:hertz}

with m* = m₁m₂/(m₁ + m₂) the reduced mass, R* = R₁R₂/(R₁ + R₂) the reduced radius, and E* the reduced stiffness, 1/E* = (1 − ν₁²)/E₁ + (1 − ν₂²)/E₂, ν being Poisson's ratio. For two steel balls 25 mm across meeting at 1 m/s, with the typical E = 2.0 × 10¹¹ Pa, ν = 0.3 and ρ = 7850 kg/m³, each ball is 64.2 g, m* = 32.1 g, R* = 6.25 mm and E* = 1.10 × 10¹¹ Pa, and t_c = 77 μs. Sound crosses one ball in 25 mm/(5960 m/s) = 4.2 μs, eighteen times faster. The contact is slow beside the sound in the balls, and the balls have time to respond as wholes; that is why the rigid model serves a single collision well, and why Newton's{{index:Newton, Isaac}} ratio, a property of the whole squash and rebound, is a sound summary of it.

For two bodies meeting once, the idealization changes almost nothing: the contact lasts 77 μs against steps of 0.1 to 1 ms, and the bodies leave with the velocities the impulse gives. For a row of touching bodies it changes the answer. In a cradle of real steel balls the blow is a wave that spreads as it runs down the row, and the end balls do not behave as the rigid model says: the last ball leaves a little slower than the first arrived, the next to last follows it slowly, and the first does not quite stop.[@herrmann1982ballchain] The engine's [A Newton's cradle of discs](preset:NEWTONS_CRADLE) leaves 2 mm gaps between its five discs, so the blow passes as four separate contacts at 0.1001, 0.1021, 0.1042 and 0.1063 s, each an instant and each an exchange of velocities between equal masses; the last disc leaves at 1 ± 0.015 m/s and the others are at rest. Touching rigid discs would make a set of simultaneous contacts, which sequential impulses would solve one point at a time, and the answer would depend on the order of the points.

The finite speed of a push returns in {{ref:ch:14}}, where a body built of masses and springs carries a push at a speed the engine computes, and a slinky dropped from its top end falls with its bottom still, until the news of the release arrives. There the rigid body is recovered as the limit of infinite stiffness, with a bound on what it leaves out.

## What contact establishes {#sec:contact-conclusion}

Two convex shapes are apart exactly when a line separates them, and for polygons a line along one of their faces will do; the face along which they overlap least gives the direction of the push and, clipped against its partner, the points where it acts. At each point the closing speed is the relative velocity of the two bodies' material there along the normal, and an impulse j changes it by j K, K holding a term for each body's mass and each body's turning about the point. Newton's{{index:Newton, Isaac}} ratio, applied at the point, fixes j = −(1 + e) u/K; the pair keeps its momentum and its angular momentum about every point, and loses (1 − e²) u²/(2K) of energy. The coefficient of restitution is an input of the model, bounded by rules and varying with speed in the measurements. Several points at once are solved one after another, pass after pass, and the passes converge slowly enough that a stack of boxes, solved afresh each step, sinks and stops the step at 0.232 s. And every body of the calculation is rigid, the limit of a material that carries sound infinitely fast, which serves a single blow because the blow lasts many crossings of sound, and fails a row of touching bodies.

The stack asks for two things this chapter has not given: contacts that persist from step to step, with the impulses they carried, and a push along the surface as well as across it. {{ref:ch:12}} adds both, with Coulomb's and Amontons's laws of friction and their data, and treats a contact as one constraint among many.

## Problems

::: problem convex-proof conceptual
Explain why the separating axis test fails for an L-shaped body, and how cutting the L into two boxes restores it.
::: shows
An L is not convex: a shape can lie in the notch of the L, apart from it, with no straight line between them; each of two boxes is convex, and a shape is apart from the L exactly when it is apart from both boxes, each tested by its axes.
:::

::: problem lever-zero conceptual
Two frictionless discs meet off centre. Explain why neither spin changes, and why a real cue ball struck off centre by another ball does pick up spin.
::: shows
The contact point lies on the line of centres, so r × n = 0 and the impulse along n has no lever arm about either centre; the real ball's spin comes from the friction force along the surface at the contact, which has a lever arm equal to the radius.
:::

::: problem static-momentum conceptual
A ball bounces on a floor at e = 1. Its momentum reverses at each bounce. Explain why the engine stops promising the conservation of momentum in such a scene, and what system would keep it.
::: shows
The floor is a static body outside the system, and its impulse 2 m u changes the ball's momentum (A7.18); the system of the ball and the Earth, with the Earth's recoil, keeps it.
:::

::: problem K-derive derivation
Derive equation {{ref:eq:effective-mass}} by applying j n to b and −j n to a at the point and computing the change of the closing speed of equation {{ref:eq:closing}}.
::: shows
Δv_b = j n/m_b, Δω_b = j (r_b × n)/I_b, and the change of n · v_b + (r_b × n) ω_b as j/m_b + j (r_b × n)²/I_b; the same with signs reversed for a, the two sums adding.
:::

::: problem loss-derive derivation
Show that the work done by an impulse at a point is j (u + u′)/2, and derive equation {{ref:eq:energy-loss}} from it. Check it against the head-on loss of {{ref:ch:6}} for two bodies meeting along their line of centres.
::: shows
The power of the contact force along n at the point, integrated over the contact, with the closing speed linear in the impulse delivered so far; the product −(1 + e) u/K × (1 − e) u/2; and K = 1/μ for a head-on blow, giving ½ μ (1 − e²) u².
:::

::: problem bounce-derive derivation
Derive equation {{ref:eq:bounce}} from the energy in the Earth's 1/r potential, and find the largest drop height for which it differs from e² h by less than 1 μm at e = 0.5.
::: shows
½ u² = G M h/(R (R + h)) and its inverse at the speed e u; the relative difference (1 − e²) h/R, so that e² h × 0.75 h/R < 10⁻⁶ m gives h < about 5.8 m.
:::

::: problem tennis-estimate estimate
A tennis ball of 57 g and diameter 6.7 cm is dropped from 2.54 m. Estimate the speed it loses to the air on the way down, with a drag force ½ ρ C_d A v², ρ = 1.2 kg/m³ and C_d = 0.55, and say by how much the window of equation {{ref:eq:tennis}} on e moves when the drag is counted.
::: shows
The terminal speed √(2 m g/(ρ C_d A)), about 20 m/s, against a speed at the floor near 7 m/s; a loss of a few per cent of the speed each way, which raises both ends of the window on e by about that share.
:::

::: problem hertz-estimate estimate
From equation {{ref:eq:hertz}}, find how the duration of a steel-on-steel impact scales with the speed and with the size of the balls, and estimate it for two ball bearings 5 mm across meeting at 0.1 m/s. Is the rigid model good for them?
::: shows
t_c ∝ V^{−1/5} and, at fixed density, ∝ R (since m* ∝ R³ and R* ∝ R); about 77 μs × (5/25) × 10^{1/5} = 24 μs, against a sound crossing of 0.84 μs, so the contact still lasts many crossings and the rigid model serves.
:::

::: problem corner-run computational
Load [A box lands on its corner](preset:BOX_LANDS_ON_A_CORNER) and read the first contact with `python tools/run_preset.py BOX_LANDS_ON_A_CORNER --contacts`. Check the impulse and the spin against the example, and then set the box level and check that it leaves without turning.
::: shows
j = 3.89773 N s and ω = −14.4066 ± 0.011 rad/s against 3.8977 N s and −14.41 rad/s; level, two points of 4.20698 N s each and a spin of zero within its range.
:::

::: problem passes-run computational
With the engine's `solver.resolve`, solve the stack of {{ref:fig:passes}} with the points taken in the reverse order, top first, and compare the residual after ten passes. Explain the difference in terms of the direction in which the information must travel.
::: shows
A residual of 2.46 mm/s after ten passes against 1.70 mm/s, the top box still falling at 2.97 mm/s against 2.08 mm/s; solved first, the top pair's impulse drives the middle box down into the pairs below, which each pass must then undo, while the floor's points, which carry the whole stack's weight, are reached last in every pass.
:::

## Further reading

- Isaac Newton, *The Mathematical Principles of Natural Philosophy*, translated by Andrew Motte (1729), the Scholium to the laws of motion: the pendulum collisions and the ratios of restitution.
- Erin Catto, "Fast and Simple Physics using Sequential Impulses", Game Developers Conference, 2006, and the source of box2d-lite (`Collide.cpp`, `Arbiter.cpp`, `World.cpp`): the separating axis test between boxes, the clipping, the accumulated impulse and warm starting.
- Dirk Gregorius, "The Separating Axis Test between Convex Polyhedra", Game Developers Conference, 2013: the test in three dimensions, with the axes it must try.
- K. L. Johnson, *Contact Mechanics* (Cambridge University Press, 1985), chapters 4 and 11: Hertz's theory of elastic contact and the impact of elastic bodies.
- W. J. Stronge, *Impact Mechanics* (Cambridge University Press, 2000): the coefficient of restitution, its kinds, and their limits.
- F. Herrmann and M. Seitz, "How Does the Ball-Chain Work?", *American Journal of Physics* 50 (1982): the dispersion of the blow in a real Newton's cradle.
- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin, Lecture 16, "Collisions - Elastic and Inelastic - Center of Mass Frame of Reference", and Lecture 20, "Angular Momentum - Torques - Conservation of Angular Momentum".
- The engine's own account: Tier 7's notes, `docs/tier_notes/tier7.md`.
