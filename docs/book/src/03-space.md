# Space

{{ref:ch:2}} ended on a line. A falling body has one coordinate, its height, and the law of fall and the steps that follow it are statements about one number. A ball thrown across a field moves along the ground and up at once, and one number cannot place it. This chapter asks what a position must be to hold the two motions, why the two do not disturb each other, what a passenger on a steadily moving ship can learn of its motion, how space measures a length, and how a path bends. The order is logical: the history of each idea is told where the argument reaches it, and Galileo's{{index:Galilei, Galileo}} own geometry is shown before its modern form.

::: sim
The numbers of this stretch are read as the book is built from `tools/book_figures/ch03.py`, on the vectors, sines and calculator of Tier 1 (`physics/kinematics/`).

{{session}}
>>> from book_figures import ch01, ch03
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## Two motions at once {#sec:two-motions}

Galileo's{{index:Galilei, Galileo}} critics made of such a double motion an argument against the motion of the Earth. In the Second Day of his *Dialogue Concerning the Two Chief World Systems* (1632){{chronology:galileo1632-dialogue}}, the Aristotelian Simplicio puts it forward. A stone dropped from the top of a ship's mast falls at the foot of the mast when the ship stands still and some way behind it when the ship sails. If the Earth turned, a stone dropped from a tower would likewise fall behind the tower's foot; it falls at the foot; so the Earth stands still. Galileo's spokesman Salviati asks whether Simplicio has made the experiment of the ship. He has not, and Salviati answers that "anyone who does will find that the experiment shows exactly the opposite of what is written; that is, it will show that the stone always falls in the same place on the ship, whether the ship is standing still or moving with any speed you please." Pressed on whether he has made it himself, he replies: "Without experiment, I am sure that the effect will happen as I tell you, because it must happen that way".[@galileo2001dialogue, 167–169]

You might take Salviati's certainty for bluster. It rests on an argument, and the third speaker of the *Dialogue*, the Venetian Sagredo, sets out its two premises and draws from them a consequence stranger than the stone at the foot of the mast. In the first edition the passage opens: "Quando sia vero, che l'impeto, col quale si muoue la naue, resti impresso indelebilmente nella pietra, dopo che s'è separata dall'albero, e sia in oltre vero, che questo moto non arrechi impedimento, ò ritardamento al moto retto all'ingiù, naturale alla pietra, è forza, che ne segua vn'effetto merauiglioso in natura." If it is true that the impetus with which the ship moves stays impressed in the stone, indelibly, after the stone has left the mast, and true besides that this motion brings no hindrance or slowing to the straight downward motion natural to the stone, then a marvellous effect in nature must follow.[@galileo1632dialogo, 148]{{index:Galilei, Galileo!ship}}

The effect comes in two stages. Let the ship stand still, and let the stone take "due battute di polso", two beats of the pulse, to fall from the masthead. Let the ship move, and let the same stone go from the same place: by the two premises it still takes two beats, and in that time the ship has gone, for example ("v.g."), "venti braccia", twenty arm's lengths. The stone's true path is then a slanting line much longer than the mast, and the stone covers it in the time it took to fall the mast's length straight down; a faster ship makes the slant longer still, and the time stays two beats. Then Sagredo moves the experiment ashore. Put a gun on a tower, levelled ("colubrina liuellata"), and fire it "di punto bianco", parallel to the horizon, with more or less powder, so that the ball falls now a thousand braccia away, now four thousand, six thousand, ten thousand. All these shots, he says, take equal times, each equal to the time the ball would take to fall from the mouth of the gun to the ground if it were let go straight down, with no other push.[@galileo1632dialogo, 148] He then says it again with other numbers: in the brief time of the fall "dall'altezza v.g. di cẽto braccia", from a height of, say, a hundred braccia, the same ball driven by the fire may pass now four hundred, now a thousand, now four thousand, now ten thousand braccia, and stay in the air for equal times in every level shot.[@galileo1632dialogo, 148] A shot that carries ten times as far stays in the air no longer.

Sagredo's numbers are the illustration of a claim, as his "v.g." (*verbi gratia*, for example) says, and they are not the record of a trial. They can still be read as numbers, and reading them shows what the claim asks. A braccio is a Florentine arm's length, and a range of 0.5506 to 0.5836 m holds the braccio for cloth and the shorter braccio for land as the Tuscan tables of 1877 give them; Sagredo states no rate for the pulse, and a resting pulse of 60 to 120 beats a minute is a range we choose, labelled as ours. With the reading rules of {{ref:sec:1/ranges}}, the quotient taking its least value from the least numerator over the greatest denominator:

| Sagredo's figure | In metres and seconds | How it is read |
|---|---|---|
| two beats of the pulse | {{eval:number(ch03.sagredo_numbers()["beats"][0], 2)}} to {{eval:number(ch03.sagredo_numbers()["beats"][1], 2)}} s | two beats at 120 and at 60 a minute; a chosen range |
| twenty braccia | {{eval:number(ch03.sagredo_numbers()["twenty"][0], 4)}} to {{eval:number(ch03.sagredo_numbers()["twenty"][1], 4)}} m | 20 times the braccio's ends |
| the ship's speed | {{eval:number(ch03.sagredo_numbers()["speed"][0], 4)}} to {{eval:number(ch03.sagredo_numbers()["speed"][1], 4)}} m/s | twenty braccia over two beats, by the quotient's corners |
| the mast that falls in two beats | {{eval:number(ch03.sagredo_numbers()["mast"][0], 4)}} to {{eval:number(ch03.sagredo_numbers()["mast"][1], 4)}} m | ½ $g_R$ t², the law of squares of {{ref:ch:2}} |
| a thousand braccia | {{eval:number(ch03.sagredo_numbers()["shots"][0][0], 4)}} to {{eval:number(ch03.sagredo_numbers()["shots"][0][1], 4)}} m | the braccio's ends |
| ten thousand braccia | {{eval:number(ch03.sagredo_numbers()["shots"][3][0], 4)}} to {{eval:number(ch03.sagredo_numbers()["shots"][3][1], 4)}} m | the braccio's ends |

None of these numbers was measured. The range of the ship's speed spans a factor of two because the record fixes neither the beat nor the braccio, and the claim is about the time, which the record gives as "two beats" on both ships and as "equal" for every shot.

Sagredo's hundred braccia are 55.06 to 58.36 m. {{ref:fig:sagredo-gun}} draws the claim with a muzzle 50 m up, a round height a little below his. The time of a fall from rest through 50 m under the Earth's pull is {{eval:ch01.written(ch03.gun_fall_time())}}, and the four shots leave the muzzle at the speeds that carry them their thousands of braccia in that time. At each moment the five balls, the four shots and the stone let fall, are at one height.

::: figure sagredo-gun
{{svg:ch03.sagredo_gun}}
Sagredo's claim, drawn: level shots that land a thousand, four thousand, six thousand and ten thousand braccia from a tower stay in the air exactly as long as a stone let fall from the muzzle. The shaded column is the tower, 50 m high; the curves are the paths of the four shots and, along the tower's face, of the stone let fall, each computed from the law of {{ref:sec:independence}} with the braccio's midpoint, 0.5671 m; the dots are the five places at 1, 2 and 3 s, and each dotted level line joins the places of one moment. Heights are drawn 41 times larger than distances along the ground, so that the 50 m of fall can be seen beside the 5.7 km of the far shot.
:::

To say what Sagredo says, three things are needed that a line cannot give. A position must hold a place along the ground and a height at once, and a motion must be able to have a part along and a part up. The two premises must be made precise: the ship's motion stays with the stone after the release, and the motion along does not hinder the motion down. And the passenger's view and the shore's view of one stone must be related, since the stone falls straight down beside the mast as the sailor sees it and along a slant as the shore sees it. The next section builds the first, the vector; {{ref:sec:independence}} states and tests the second premise; {{ref:sec:ship}} takes up the two views, and {{ref:ch:4}} the first premise, which is the law of inertia.

::: sim
[Galileo's gun on the tower](preset:GALILEOS_CANNON_ON_THE_TOWER) fires the four level shots from 50 m under the Earth's pull $g_R$ and a braccio of 0.5671 ± 0.0165 m: the four landings are noticed in one window, 3.192 ± 0.001 s, which holds the calculator's 3.19109 s, at 567.1, 2268.4, 3402.6 and 5671.0 m, each with the braccio's 2.9 % as its range. The scene carries two model errors beside the readings: the uniform field's over the 50 m fall, 1.5 × 10⁻⁴ m/s², and the pull's turning over the far shot's 5.8 km, 9.0 × 10⁻³ m/s² ({{ref:sec:independence}}). [A stone from the masthead of a moving ship](preset:STONE_FROM_THE_MAST) lets the stone go from a 20 m mast on a ship at 5 m/s, a little outside the table's ranges at both ends: it falls in 2.01822 s and lands at the mast's foot.
:::

## A displacement, and why a position is a vector {#sec:vectors}

Start with a walk, which has nothing of a fall in it. You walk 3 m east and then 4 m north. Where are you? Not 7 m from the start: the two steps point different ways, and how far you end up depends on how their directions combine as well as on their sizes. A step of this kind, from one place to another, is a *displacement*{{index:displacement}}: it has a size, the distance between the two places, and a direction, the way from the first to the second. Two displacements combine by placing the second where the first ends, *tip to tail*, and the combination, the *sum*, is the single step from the start of the first to the end of the second.

::: example walk-orders The walk east and north, in both orders
The task is to find the sum of a step of 3 m east and a step of 4 m north, taken in either order, and to show that the order does not matter.

Lay the steps on a sheet with east to the right and north up ({{ref:fig:walk}}). East then north: the first step ends 3 m east of the start, and the second carries you from there 4 m north. North then east: the first step ends 4 m north of the start, and the second carries you 3 m east. The four steps are the four sides of a rectangle 3 m by 4 m, the two routes going round it by opposite corners, and both end at the corner diagonally across from the start. The sum, the diagonal, is the same for both orders.

The argument holds for any two steps a and b, at any angle, and uses one fact of plane geometry: a quadrilateral with one pair of opposite sides equal and parallel has its other pair equal and parallel as well (Euclid, *Elements* I.33). Walk a from the start S to a point P, then b from P to Q. Walk b from S instead, to a point P′. The sides SP′ and PQ are both the step b, so they are equal and parallel, and SPQP′ is a parallelogram; its side P′Q is then equal and parallel to SP, which is the step a. So a walked from P′ ends at Q, and

a + b = b + a.  {#eq:commute}

How far the sum takes you, 5 m, is the length of the diagonal ({{ref:sec:length}}).
:::

::: figure walk
{{svg:ch03.walk_both_orders}}
Two steps add in either order to the same sum. The solid arrows are 3 m east and then 4 m north; the dashed arrows are 4 m north and then 3 m east; the two routes go round a rectangle and meet at its far corner. The heavy arrow from the start to that corner is the sum, 3 m east and 4 m north in one step.
:::

To write a displacement as numbers, choose a *frame*{{index:frame}}: a point to measure from, the *origin*, and directions to measure along, the *axes*, at right angles to one another, each with a unit of length marked along it. Here the axes point east and north, and the unit is the metre. A displacement then has a *component*{{index:component}} along each axis, the distance it carries you that way, counted negative when it carries you the opposite way. The step 3 m east has components (3, 0) m, the step 4 m north (0, 4) m, and their sum (3, 4) m. The sum is found by adding along each axis:

(3, 0) m + (0, 4) m = (3, 4) m.  {#eq:sum}

Adding components is tip-to-tail addition written in numbers: walking the first step carries you its east component east and its north component north, and walking the second adds its own east component to the first and its north component to the first, so the end of the walk lies at the sum of the components along each axis. Addition of numbers is commutative, so equation {{num:eq:commute}} holds again, this time by the arithmetic.

A displacement may also be scaled. Twice the step 3 m east is 6 m east; half of it is 1.5 m east; −1 times it is 3 m west. A number times a displacement, a *scalar times a vector*, multiplies its size by the number's size and keeps its direction, reversing it when the number is negative; in components, every component is multiplied by the number. The number is the *scalar*: one number with a unit, of the kind {{ref:ch:1}} built, with its range. A *vector*{{index:vector}} is any object that adds tip to tail and scales in this way, and that a frame turns into a list of components. A displacement is the first example; there will be others.

A scalar with a range scales a vector with ranges component by component, each by the corner rule of {{ref:sec:1/ranges}}. Suppose a walker's velocity is read as (1.2, 0.5) m/s, each component to its last digit, so the east component lies in [1.15, 1.25] m/s and the north one in [0.45, 0.55] m/s, and the time is read as 4.0 s, in [3.95, 4.05] s. The displacement in that time is the time times the velocity, t v, and its east component lies between the least and the greatest product of the ends, 1.15 × 3.95 = 4.5425 m and 1.25 × 4.05 = 5.0625 m; its north component between 0.45 × 3.95 = 1.7775 m and 0.55 × 4.05 = 2.2275 m. The range of a vector in a frame is then a box, the set of places whose every component lies within its own range. The east side of the displacement's box is 5.0625 − 4.5425 = 0.52 m long: 4.0 s times the velocity's 0.1 m/s gives 0.40 m of it, and 1.2 m/s times the time's 0.1 s gives the other 0.12 m ({{ref:fig:scaled}}).

::: figure scaled
{{svg:ch03.scaled_velocity_figure}}
A scalar times a vector, with ranges. The short arrow is the velocity (1.2, 0.5) m/s, read to the last digit of each component, and the small shaded box at its tip is its range; the long arrow is the displacement t v in a time of 4.0 s, read to its last digit, with its range shaded at its tip, each side found by the corner rule from the velocity's component and the time. The two arrows point the same way, as a positive scalar keeps a direction.
:::

A displacement needs no origin. It is the step from one place to another, and two observers who measure from different points agree on it. A *position*{{index:position}} is the displacement from a chosen origin to the body, and it changes with the origin: you are 300 m east of the station and 200 m west of the church, at one place. The position is a vector, which is the answer to the question of {{ref:sec:two-motions}}: a ball in flight has, at every moment, a position with a component along the ground and a component up, and its motion is the motion of that one vector.

::: example origins One step seen from two origins
The task is to find the positions of two places A and B from two origins, and the displacement from A to B.

From an origin O, with axes east and north, A lies at (2, 3) m and B at (5, 4) m. A second observer measures from O′, which lies at (7, 0.5) m from O, with axes pointing the same ways. A position from O′ is the position from O less the step from O to O′, component by component: A lies at (2 − 7, 3 − 0.5) = (−5, 2.5) m from O′ and B at (5 − 7, 4 − 0.5) = (−2, 3.5) m. The positions differ. The step from A to B is the position of B less that of A: (5 − 2, 4 − 3) = (3, 1) m from O, and (−2 − (−5), 3.5 − 2.5) = (3, 1) m from O′.

The two agree because the step from O to O′ is subtracted from both positions and cancels in their difference: (B − c) − (A − c) = B − A for any shift c. Every quantity built from differences of positions is free of the origin in the same way ({{ref:fig:origin}}).
:::

::: figure origin
{{svg:ch03.origin_and_displacement}}
A position depends on the origin it is measured from, and a displacement does not. The solid arrows are the positions of A and B measured from O; the dashed arrows are the positions of the same two places measured from O′, 7 m along and 0.5 m up from O. The heavy arrow from A to B is the displacement, (3, 1) m, the same from either origin.
:::

A velocity is the rate of change of a position, a difference of two positions divided by the time between them, and an acceleration is a difference of two velocities divided by a time. The origin cancels from each difference as it did from B − A, so a velocity and an acceleration are vectors that two observers at rest with respect to one another agree on, whatever points they measure from. Observers moving with respect to one another do not agree on a velocity, and {{ref:sec:ship}} finds by how much.

On a line, as in {{ref:ch:2}}, a position has one component, and a vector of one component is a signed number: the height of {{ref:ch:2}}'s falling ball is the one component of its position, measured up from the ground. In a plane a position has two components, and in space three. The rules of this section, tip-to-tail addition, scaling and components, are the same for every number of axes, and nothing in this chapter depends on how many until the handedness of {{ref:sec:handedness}}. Two vectors of different numbers of axes do not combine: a step in a plane and a step in space are different kinds of object, and their sum has no meaning until one says how the plane sits in the space.

Galileo{{index:Galilei, Galileo}} composed motions at right angles in the Fourth Day of the *Two New Sciences*. The Fourth Day opens on the motion of a projectile, "compounded of two other motions, namely, one uniform and one naturally accelerated".[@galileo1914twonew, 244] Before the projectile, its second theorem takes two uniform motions: "When the motion of a body is the resultant of two uniform motions, one horizontal, the other perpendicular, the square of the resultant momentum is equal to the sum of the squares of the two component momenta." Its proof lays the two motions along the sides ab and bc of a right angle, covered in one time, and the body urged by both describes the diagonal ac.[@galileo1914twonew, 257] Later in the Day Salviati gives numbers ({{ref:fig:fig114}}). A body moves down the vertical ab with a uniform *impeto* of 3 and along bc with one of 4, "so that during the same time-interval it will traverse 3 cubits along the vertical and 4 along the horizontal". A body moving with the resultant motion "will, in the same time, traverse the diagonal ac, whose length is not 7 cubits — the sum of ab (3) and bc (4) — but 5, which is in potenza equal to the sum of 3 and 4, that is, the squares of 3 and 4 when added make 25, which is the square of ac".[@galileo1914twonew, 266–267]

::: figure fig114
{{svg:ch03.galileo_fig114}}
Galileo's composition of two uniform motions, redrawn after his Fig. 114: in one time a body urged down the vertical ab covers 3 cubits, a body urged along the horizontal bc covers 4, and a body urged by both covers the diagonal ac, 5 cubits. The small square at b marks the right angle Galileo's rule requires.
:::

| In the Fourth Day | In modern form | What changes |
|---|---|---|
| the *impeto* of a uniform motion, measured by the distance covered in a given time | the speed, the size of the velocity | carried over; the word *impeto*, rendered "momentum" by the translators, is no momentum of {{ref:ch:6}} |
| the two motions along ab and bc, covered in one time | the two velocities along perpendicular axes, the components of one velocity | reinterpreted: two motions become two components of one vector |
| the body urged by both describes the diagonal ac | the velocity is the tip-to-tail sum of its components | carried over unchanged |
| "in potenza", in power, said of ac against ab and bc | the square of a length: 5² = 3² + 4² | carried over; Salviati glosses *potenza* at once as the squares |
| motions at right angles only, one horizontal and one vertical | any two vectors, at any angle, in any number of axes | added: the sum at any angle, of which Galileo's is the case of a right angle |

What Galileo composed was a pair of uniform motions, at right angles, by their sizes; the vector adds any two displacements or velocities and keeps the direction of the result as well as its size. His rule for the size of the resultant is the length of a vector ({{ref:sec:length}}).

::: sim
`Vector` in `mathematics/vector.py` holds one `Quantity` per axis and states its number of axes; a scene of two axes or three is a choice per scene, and vectors of different numbers of axes never combine (A1.1, A1.2, A1.4). The sum, the difference and a scalar times a vector are Tier 0's arithmetic on each component, rounding counted: `ch03.scaled_velocity` gives the box of {{ref:fig:scaled}} with the ends {{eval:number(ch03.scaled_velocity()[2][0].lower, 6)}} and {{eval:number(ch03.scaled_velocity()[2][0].upper, 6)}} m east and {{eval:number(ch03.scaled_velocity()[2][1].lower, 6)}} and {{eval:number(ch03.scaled_velocity()[2][1].upper, 6)}} m north, the corner rule's ends rounded outward. [A ball thrown straight up, at its apex](preset:VERTICAL_THROW_APEX) draws a velocity as an arrow beside its components, (0, 20) m/s at the throw and (0, −0.00379497 ± 1.3 × 10⁻⁷) m/s at 2.037 s, 0.4 ms past the top under $g_R$.
:::

## The length of a vector, and the Fourth Day's rule {#sec:length}

Salviati does not stop at the 3, the 4 and the 5 of {{ref:fig:fig114}}. He turns the example into a rule: "As a fixed and certain rule for obtaining the momentum which results from two uniform momenta, one vertical, the other horizontal, we have therefore the following: take the square of each, add these together, and extract the square root of the sum, which will be the momentum resulting from the two."[@galileo1914twonew, 267] The Latin of Theorem II, which the translators print in a note, says the same in the vocabulary of Greek geometry: the *impetus* compounded from the two motions "erit potentia aequalis ambobus momentis priorum motuum", will be equal *in power* to both the momenta of the earlier motions, the power of a line being the square on it.[@galileo1914twonew, 257] The proof of the theorem takes one line from geometry, "the square of ac is equal to the sum of the squares of ab and bc", and that line is a theorem two thousand years older than the *Two New Sciences*.

*Pythagoras's theorem*{{index:Pythagoras's theorem}} states that in a triangle with a right angle the square on the side opposite the right angle equals the sum of the squares on the other two sides: with legs a and b and the third side c,

c² = a² + b².  {#eq:pythagoras}

Euclid proves it as Proposition 47 of his first book by a construction of congruent triangles and parallelograms. A shorter proof cuts one square in two ways ({{ref:fig:pythagoras}}). Take a square whose side is a + b, and set in its corners four copies of the triangle, each with its legs along two sides of the square, turned a quarter turn from the last. Along each side of the large square the four triangles meet so that a leg a and a leg b fill the side. What the triangles leave uncovered is a four-sided figure with four sides of length c. Its angles are right angles: at each corner of it, on a side of the large square, the straight angle of 180° is made up of the triangle's two acute angles and the figure's own angle, and the two acute angles of a right triangle sum to 90°, since the three angles of any triangle sum to 180° (Euclid I.32). So the uncovered figure is a square on c, and the large square's area is

(a + b)² = c² + 4 × ½ a b.

Now move the triangles. Put two of them together along their long sides to make an a by b rectangle, and the other two likewise, and set the two rectangles in opposite corners of the large square. What is left uncovered is a square on a and a square on b, so

(a + b)² = a² + b² + 4 × ½ a b.

The two areas are one area, the large square's, and the four triangles cover the same amount of it in both, so c² = a² + b². The proof uses areas, which add when figures are cut and moved, and the sum of a triangle's angles, which is a property of flat space: on a sphere the angles of a triangle sum to more than 180°, and the theorem fails there.

::: figure pythagoras
{{svg:ch03.pythagoras_rearranged}}
Pythagoras's theorem, by cutting one square in two ways, drawn with a = 3 and b = 4. Left: four right triangles with legs a and b (shaded alike) set in the corners of a square of side a + b leave a tilted square on the third side c. Right: the same four triangles, paired into two a by b rectangles, leave a square on a and a square on b. The four triangles cover the same area in both, so the square on c equals the two squares together.
:::

A displacement in a frame with axes at right angles is the sum of its parts along the axes, and the parts are the legs of a right triangle whose third side is the displacement. In a plane, d = (d₁, d₂) is the sum of (d₁, 0) and (0, d₂), of lengths |d₁| and |d₂|, at right angles; by equation {{num:eq:pythagoras}} its length is √(d₁² + d₂²), and squaring removes the signs. In space, d = (d₁, d₂, d₃) is the sum of (d₁, d₂, 0), which lies in the plane of the first two axes and has length √(d₁² + d₂²), and (0, 0, d₃), which is at right angles to every step in that plane. One more right triangle gives |d|² = d₁² + d₂² + d₃². Each further axis is one more application, and for any number N of axes the *length*{{index:length of a vector}} is

|d| = √(d₁² + d₂² + … + d_N²).  {#eq:euclid}

The walk of equation {{num:eq:sum}} has length √(3² + 4²) = 5 m, and a step of 3 m east, 4 m north and 12 m up has length √(5² + 12²) = √169 = 13 m, the 5 m along the ground being the first triangle's third side and a leg of the second ({{ref:fig:box}}).

::: figure box
{{svg:ch03.box_diagonal}}
Pythagoras's theorem applied twice. The step of 3 m east, 4 m north and 12 m up runs along the diagonal of a box. Along the ground, 3 m and 4 m at right angles make 5 m; that 5 m and the 12 m up, at right angles again, make the 13 m of the diagonal. The box is drawn in an oblique view, with north receding at 35° and at half scale.
:::

Two conditions are built into equation {{num:eq:euclid}}: the axes are at right angles, and they are marked in one unit of length. On axes at another angle the parts are no longer the legs of a right triangle, and on axes marked in metres along one and feet along another the squares add unlike quantities. The length does not depend on the origin, since a displacement does not, and {{ref:sec:metric}} proves that it does not depend on how the axes are turned either.

Multiplying a vector by a scalar k multiplies every component by k and every square by k², so |k d| = |k| |d|. Dividing a vector by its own length gives a vector of length one in the same direction, the *unit vector*{{index:unit vector}}

d̂ = (1/|d|) d.  {#eq:unit}

The walk's unit vector is (3/5, 4/5) = (0.6, 0.8). Any vector is its length times its unit vector, d = |d| d̂, and the two factors separate the two things a displacement has, how far and which way. A vector of length zero has no direction, and equation {{num:eq:unit}} does not apply to it.

### The range of a length

Lengths are computed from components that are measured, and the length carries a range. The rule follows from {{ref:sec:1/ranges}}: a length is a rising function of the size of each component, so over a box of components it is least at the corner nearest the origin and greatest at the corner farthest from it.

::: example walk-length The walk's length, from legs read to the centimetre
The task is to find the range of the walk's length when each leg is paced out and read to the centimetre, as 3.00 m east and 4.00 m north.

Each reading stands for every value within half a unit of its last digit, so the east leg lies in [2.995, 3.005] m and the north leg in [3.995, 4.005] m, and the tip of the sum lies in a box 1 cm on a side ({{ref:fig:length-range}}). Both components are positive, so the nearest corner is (2.995, 3.995) m and the farthest is (3.005, 4.005) m:

√(2.995² + 3.995²) = √24.930050 m and √(3.005² + 4.005²) = √25.070050 m.

The calculator, rounding each square and the root outward, gives the length as {{eval:number(ch03.walk_length()[1].lower, 8)}} to {{eval:number(ch03.walk_length()[1].upper, 8)}} m, 5 m with a half-width of 7.0 mm. The half-width is larger than either leg's 5 mm and smaller than their sum, 10 mm. To first order it is 0.6 × 5 mm + 0.8 × 5 mm = 7 mm: each leg's half-width counts in proportion to the component of the unit vector along it, since a small change δ in the east leg moves the length by (3/5) δ.
:::

::: figure length-range
{{svg:ch03.length_range}}
The range of a length. Left: the walk's sum, 3.00 m east and 4.00 m north, each read to the centimetre, with the dotted circle of radius 5 m through its tip. Right: the tip enlarged. The shaded box is the set of tips the two readings allow; the solid arcs are the circles through its nearest and farthest corners, of radii 4.9930001 m and 5.0070001 m, and every tip in the box lies between them.
:::

One case needs care. Two chalk marks on a floor, read to the centimetre as lying at the same place, are separated by a step whose components each lie in [−0.005, 0.005] m. Treating the square of such a component as the product of the component with itself, by the corner rule of {{ref:sec:1/ranges}}, would give the range [−2.5 × 10⁻⁵, 2.5 × 10⁻⁵] m², which holds negative numbers that no square is. The corner rule treats the two factors as free to vary apart, and here they are one number. The square of one number falls until 0 and rises after it, so over [−0.005, 0.005] m it runs from exactly 0 to 2.5 × 10⁻⁵ m². The distance between the marks then lies from 0 to {{eval:number(ch03.walk_length()[3].upper, 6)}} m: a length's range runs from no less than zero, and rounding that would carry its lower end below zero is cut at zero. The two marks may coincide, and then they have no direction from one to the other: the unit vector of a step whose range holds zero is undefined.

### Galileo's rule in modern form

Salviati's rule is equation {{num:eq:euclid}} for two axes, applied to a velocity in place of a displacement. A body that covers 3 cubits down and 4 along in one time has the velocity (3, 4) in cubits per that time, and its speed, the length of its velocity, is √(3² + 4²) = 5.

| In the Fourth Day | In modern form | What changes |
|---|---|---|
| the *impeto* resulting from two uniform *impeti*, one vertical and one horizontal | the speed \|v\|, the length of a velocity whose components are the two speeds | reinterpreted: two motions become two components of one vector |
| "take the square of each, add these together, and extract the square root of the sum" | \|v\| = √(v₁² + v₂²), equation {{num:eq:euclid}} | carried over unchanged |
| "potentia aequalis", equal in power, the power being the square on a line | \|v\|² = v₁² + v₂² | carried over; the square on a line becomes the square of a number |
| one vertical, the other horizontal | components along any two axes at right angles, or N axes | added: any number of axes, at right angles in one unit |
| the square of ac equals the squares of ab and bc | Pythagoras's theorem, equation {{num:eq:pythagoras}} | carried over unchanged |

The rule needs the right angle that Galileo states, and dropping it changes the answer.

::: example galileo-rule-angles Galileo's 3 and 4, at a right angle and at 60°
The task is to compose a speed of 3 and a speed of 4 when the two motions are at right angles and when they are at 60° to each other, and to compare the results with the rule.

At a right angle, with the first along one axis and the second along the other, the velocity is (3, 4) and the speed is 5. At 60°, take the first motion along the first axis, (3, 0), and the second at 60° to it, 4 (cos 60°, sin 60°) = (2, 3.4641). Their sum is (5, 3.4641), and since the axes are at right angles equation {{num:eq:euclid}} applies to it: √(25 + 12) = √37. The calculator, with the sine and cosine of {{ref:sec:ranges-table}} and their ranges, gives {{eval:ch01.written(ch03.resultant("3", "4", "60"))}}, and at 90° {{eval:ch01.written(ch03.resultant("3", "4", "90"))}}. The rule's √(3² + 4²) = 5 is wrong for the 60° composition by more than a unit: squaring and adding the speeds applies to the components along axes at right angles, and 3 and 4 at 60° are not such components ({{ref:fig:galileo-rule}}).
:::

::: figure galileo-rule
{{svg:ch03.galileo_rule}}
Galileo's rule needs a right angle. Left: a speed of 3 (black) composed with a speed of 4 at 90° (solid, sum 5) and at 60° (dashed, sum √37 = 6.083), each sum the arrow from the start to the end of the second speed. Right: the length of the sum of 3 and 4 against the angle between them, from 7 when they point one way to 1 when they point opposite ways; the dotted lines are the bounds 3 + 4 and 4 − 3 of equation {{num:eq:triangle}}.
:::

### The triangle inequality

The curve of {{ref:fig:galileo-rule}} never rises above 7, the sum of the two lengths, which is Salviati's "not 7 cubits". In the plane this is a consequence of equation {{num:eq:euclid}}. For a = (a₁, a₂) and b = (b₁, b₂), expanding the squares,

|a + b|² = (a₁ + b₁)² + (a₂ + b₂)² = |a|² + |b|² + 2 (a₁ b₁ + a₂ b₂).

The cross term is bounded by the product of the lengths. Multiplying out,

|a|² |b|² − (a₁ b₁ + a₂ b₂)² = (a₁² + a₂²)(b₁² + b₂²) − (a₁ b₁ + a₂ b₂)² = (a₁ b₂ − a₂ b₁)²,

the terms a₁² b₁² and a₂² b₂² cancelling and the rest completing a square. A square is never negative, so (a₁ b₁ + a₂ b₂)² ≤ |a|² |b|², and a₁ b₁ + a₂ b₂ ≤ |a| |b|. Then |a + b|² ≤ |a|² + |b|² + 2 |a| |b| = (|a| + |b|)², and since both sides are lengths, each at least zero,

|a + b| ≤ |a| + |b|.  {#eq:triangle}

Equality needs a₁ b₂ = a₂ b₁ and a₁ b₁ + a₂ b₂ ≥ 0, which say that a and b point the same way. Writing a = (a + b) + (−b) and applying equation {{num:eq:triangle}} gives |a| ≤ |a + b| + |b|, and with a and b exchanged, |a + b| ≥ ||a| − |b||: the sum of 3 and 4 is at least 1 and at most 7, whatever the angle. On one axis the vectors are signed numbers and equation {{num:eq:triangle}} is the triangle inequality |x + y| ≤ |x| + |y| of {{ref:ch:1}}. The proof for three axes runs the same way with three cross terms in place of one.

::: sim
`Vector.magnitude` in `mathematics/vector.py` is equation {{num:eq:euclid}}: each component is squared as a function of one number, its range [0, max] when the component's range holds zero (A1.3), the squares are added, a sum that rounding takes below zero is cut at zero, and the root is taken of each end rounded outward. `EUCLIDEAN.length` in `mathematics/metric.py` is the same length, beside the other metrics of {{ref:sec:metric}}. `EUCLIDEAN.direction` is equation {{num:eq:unit}}: for the walk read to the centimetre it gives {{eval:ch01.written(ch03.EUCLIDEAN.direction(ch03.walk_length()[0])).removesuffix(" 1")}}, a pure number on each axis, and for the two chalk marks it refuses, since the step's range holds zero (A1.28).
:::

## Rates of a vector, and the path against its clock {#sec:path}

Galileo{{index:Galilei, Galileo}} drew the time of a motion as a line. To build the path of a ball that leaves the end of a level plane, the Fourth Day says: "Draw the line be along the plane ba to represent the flow, or measure, of time; divide this line into a number of segments, bc, cd, de, representing equal intervals of time; from the points b, c, d, e, let fall lines which are parallel to the perpendicular bn. On the first of these lay off any distance ci, on the second a distance four times as long, df; on the third, one nine times as long, eh; and so on".[@galileo1914twonew, 249] The ends of the dropped lines are the ball's places, and the curve through them is its path. One line does two jobs in the construction. It is the time, divided into equal intervals; and because the ball crosses equal distances along in equal times, the same marks are also its distances along. Galileo's figure is a graph of the fall against the time, and the uniform motion along turns the time axis into the horizontal axis of the path, by the factor of the speed.

A body that moves in a plane has two coordinates at every moment, and the record of its motion can be drawn in two ways that show different things. The *path*{{index:path}} is the curve of its places, y against x. The *graphs* are each coordinate against the time, x against t and y against t. {{ref:fig:path-clock}} draws one throw both ways. The path shows where the body went and hides when: a dot on it carries no time unless a label is written beside it, and a body that went the same way twice as fast would leave the same curve. The graphs put the time on an axis, and their slopes are the components of the velocity. Passing from the graphs to the path eliminates the time; passing back needs the clock the path has dropped. Galileo's construction passes back at no cost, since in his motion the distance along is the clock.

::: figure path-clock
{{svg:ch03.path_and_clock}}
One throw, at 20 m/s and 45°, drawn as a path and as two graphs. Left: the path, y against x, with the dots labelled by the moments the body passes them; without the labels the curve would not say when. Right: x against t, a straight line whose slope is the steady horizontal velocity, and y against t, the parabola of {{ref:ch:2}}'s fall with an upward start.
:::

### The velocity as a limit

On a line, {{ref:ch:2}} defined the velocity at a moment as the limit of the average velocity over shorter and shorter times. A path in a plane or in space is handled the same way. Let r(t) be the position at time t. Over the time from t to t + h the body makes the displacement r(t + h) − r(t), the *chord*{{index:chord}} from one place on the path to the other, and the chord scaled by 1/h is a vector, the average velocity over the interval. The *velocity*{{index:velocity}} at t is its limit as h shrinks toward zero:

v(t) = lim (h → 0) [r(t + h) − r(t)] / h.  {#eq:vector-velocity}

A vector q tends to a vector v when the length |q − v| of their difference tends to zero; {{ref:sec:length}} supplied the length. In a frame whose axes are fixed, the limit can be taken one component at a time. For a vector c with components c₁, …, c_N the length obeys two bounds,

|c_i| ≤ |c| ≤ |c₁| + |c₂| + … + |c_N|,  {#eq:component-bounds}

the first because |c|² is a sum of squares of which c_i² is one, the second by the triangle inequality, equation {{num:eq:triangle}}, applied to c written as the sum of its parts along the axes. Put c = q − v. If |q − v| < ε then every |q_i − v_i| < ε, by the first bound; and if every |q_i − v_i| < ε/N then |q − v| < ε, by the second. So the vector quotient comes as close as one likes to v exactly when each component quotient comes as close as one likes to the matching component of v: the vector limit exists when the N limits of {{ref:ch:2}} exist, and it is the vector of them. The rules of {{ref:ch:2}} for the derivative of a sum and of a constant multiple carry over, each holding on every axis. A velocity is the derivative of the position, v = dr/dt, and an acceleration the derivative of the velocity, a = dv/dt. The same argument applied to the nested sums of {{ref:sec:2/area}} makes the integral of a vector in a fixed frame the vector of the integrals of its components, and for a constant acceleration it gives v(t) = v(0) + a t on every axis at once.

The fixed frame is a condition. The bounds of equation {{num:eq:component-bounds}} compare components along one set of axes at both ends of the interval; along axes that turn with the body, as {{ref:sec:curve}} will use, the components of a vector change even when the vector does not, and the derivative of a vector is no longer the list of the derivatives of its components.

::: example chord-quotients Chords of the 45° throw, closing on the velocity
The task is to compute the average velocity of the throw at 20 m/s and 45° over intervals that start at 0.5 s and grow shorter, and to watch it approach the velocity at 0.5 s.

Under a constant acceleration a, the position is r(t) = r(0) + v₀ t + ½ a t² on every axis ({{ref:ch:2}}), so the chord from t to t + h is

r(t + h) − r(t) = (v₀ + a t) h + ½ a h²,

and the average velocity is (v₀ + a t) + ½ a h, the velocity at t plus a part proportional to h. With a = (0, −9.8) m/s² the part along is zero, and every chord's quotient has the same x part as the velocity; the y part falls short of it by 4.9 h m/s. The calculator, taking each quotient from two positions it computes with ranges, gives:

| h | the chord's quotient | its y part less the velocity's |
|---|---|---|
| 0.8 s | ({{eval:number(ch03.chords()[1][0][2][0].value, 6)}}, {{eval:number(ch03.chords()[1][0][2][1].value, 6)}}) m/s, radius {{eval:ch03.radius_up(ch03.chords()[1][0][2][1])}} m/s | −3.92 m/s |
| 0.4 s | ({{eval:number(ch03.chords()[1][1][2][0].value, 6)}}, {{eval:number(ch03.chords()[1][1][2][1].value, 6)}}) m/s, radius {{eval:ch03.radius_up(ch03.chords()[1][1][2][1])}} m/s | −1.96 m/s |
| 0.2 s | ({{eval:number(ch03.chords()[1][2][2][0].value, 6)}}, {{eval:number(ch03.chords()[1][2][2][1].value, 6)}}) m/s, radius {{eval:ch03.radius_up(ch03.chords()[1][2][2][1])}} m/s | −0.98 m/s |
| 0.1 s | ({{eval:number(ch03.chords()[1][3][2][0].value, 6)}}, {{eval:number(ch03.chords()[1][3][2][1].value, 6)}}) m/s, radius {{eval:ch03.radius_up(ch03.chords()[1][3][2][1])}} m/s | −0.49 m/s |
| 0.01 s | ({{eval:number(ch03.chords()[1][4][2][0].value, 6)}}, {{eval:number(ch03.chords()[1][4][2][1].value, 6)}}) m/s, radius {{eval:ch03.radius_up(ch03.chords()[1][4][2][1])}} m/s | −0.049 m/s |

The velocity at 0.5 s, from v(t) = v₀ + a t, is {{eval:ch01.written(ch03.chords()[2][0]).removesuffix(" m/s")}} along and {{eval:ch01.written(ch03.chords()[2][1])}} up ({{ref:fig:chords}}). The chords turn toward the line that touches the path at 0.5 s, and the velocity points along that line: it is tangent to the path. The radii grow as h shrinks, from a few times 10⁻¹⁴ m/s to 2 × 10⁻¹² m/s, because the two positions each carry the rounding of their computation and their difference is divided by h. The limit is therefore taken in the algebra, where ½ a h vanishes exactly, and the computer's quotients at small h only confirm it.
:::

::: figure chords
{{svg:ch03.vector_chords}}
The velocity as the limit of chords. Left: the path of the 20 m/s throw at 45° (grey), the place at 0.5 s (black dot), and the chords to the places 0.8, 0.4 and 0.2 s later, turning toward the path's tangent. Right: each chord divided by its h, drawn from one point and labelled with its y part in m/s; the tips line up above one another, since the x part is 14.142 m/s for all, and close on the velocity at 0.5 s, (14.142, 9.242) m/s (black).
:::

### The state of a body

Under a given acceleration, the position at one moment does not fix the motion: a ball at the top of its path and a ball let go from rest at the same height are at one place and part company at once. The position and the velocity together do fix it, since the rule v(t) = v(t₀) + a (t − t₀) and its integral carry both forward from any moment. The pair is the *state*{{index:state}} of the body, 2N numbers in N axes, (x, y, v_x, v_y) in a plane. The state is a change of representation in its own right: it trades the whole curve for a point in a space of 2N numbers, and the motion becomes a curve in that space.

::: example four-states One throw's state at four moments
The task is to give the state of the 45° throw at 20 m/s at 0, 0.5, 1.5 and 2.5 s, to draw it two ways, and to say which drawing answers which question.

From r(t) = v₀ t + ½ a t² and v(t) = v₀ + a t with a = (0, −9.8) m/s², the calculator gives, each figure with its range:

| t | x | y | v_x | v_y |
|---|---|---|---|---|
| 0 s | 0 m | 0 m | {{eval:number(ch03.states()[0][2][0].value, 6)}} m/s | {{eval:number(ch03.states()[0][2][1].value, 6)}} m/s |
| 0.5 s | {{eval:number(ch03.states()[1][1][0].value, 6)}} m | {{eval:number(ch03.states()[1][1][1].value, 6)}} m | {{eval:number(ch03.states()[1][2][0].value, 6)}} m/s | {{eval:number(ch03.states()[1][2][1].value, 6)}} m/s |
| 1.5 s | {{eval:number(ch03.states()[2][1][0].value, 6)}} m | {{eval:number(ch03.states()[2][1][1].value, 6)}} m | {{eval:number(ch03.states()[2][2][0].value, 6)}} m/s | {{eval:number(ch03.states()[2][2][1].value, 6)}} m/s |
| 2.5 s | {{eval:number(ch03.states()[3][1][0].value, 6)}} m | {{eval:number(ch03.states()[3][1][1].value, 6)}} m | {{eval:number(ch03.states()[3][2][0].value, 6)}} m/s | {{eval:number(ch03.states()[3][2][1].value, 6)}} m/s |

Every radius is below 10⁻¹³ in the figure's unit, from the launch's sine and cosine and the rounding of each step. {{ref:fig:states}} draws the four states on the path, each place with its velocity as an arrow along the tangent, and on the two graphs. The path answers where: where the ball lands and how high it rises, and, with the arrows, which way it moves at each place. The graphs answer when: x against t is a straight line, so the motion along is uniform, and y against t rises to its top at 1.443 s, between 0.5 s and 1.5 s, where v_y changes sign from 9.242 to −0.558 m/s. The state at any one moment answers what comes next, since the whole of the rest of the flight follows from it and the acceleration.
:::

::: figure states
{{svg:ch03.state_four_moments}}
One throw's state at four moments. Left: the path (grey) with the places at 0, 0.5, 1.5 and 2.5 s (dots) and the velocity at each drawn as an arrow, at a drawing scale of 0.25 m of the figure for 1 m/s; each arrow is tangent to the path. Right: x against t and y against t with the same four moments marked. The path carries the places and the directions; the graphs carry the times.
:::

::: sim
`velocity_at` and `position_at` in `physics/kinematics/vector_closed_form.py` are v₀ + a t and x₀ + v₀ t + ½ a t² on every axis, the calculator of both examples; a body's state in a scene is its `Vector` position and `Vector` velocity, stepped together. [Ball launched at 45 degrees](preset:LAUNCH_45) runs the throw under the Earth's pull $g_R$ = 9.820223 m/s² in place of the 9.8 m/s² of the examples, and reads its state: at 0.5 s the place is (7.07107, 5.84599 ± 0.0025) m, the ± 0.0025 m being forward Euler's declared lag ½ $g_R$ t dt of {{ref:ch:2}}, and the velocity (14.1421, 9.23202) m/s, against 9.242 m/s under 9.8 m/s²; v_x stays 14.1421 m/s throughout the run.
:::

## The two motions do not disturb each other {#sec:independence}

Galileo{{index:Galilei, Galileo}} builds the path of a projectile from two motions laid side by side, and the construction of {{ref:sec:path}} rests on one hypothesis that the Fourth Day states only after it has used it. When Salviati has finished the proof that the path is a parabola, Sagredo grants that the argument is "new, subtle and conclusive, resting as it does upon this hypothesis, namely, that the horizontal motion remains uniform, that the vertical motion continues to be accelerated downwards in proportion to the square of the time, and that such motions and velocities as these combine without altering, disturbing, or hindering each other, so that as the motion proceeds the path of the projectile does not change into a different curve".[@galileo1914twonew, 250] Then he says that he thinks it impossible.

### The hypothesis in modern form

Begin with what the hypothesis says in the language of {{ref:sec:path}}. A body moves in a plane with an acceleration a that is the same at every moment. On each axis of a fixed frame the component of the acceleration is constant, so each component of the motion is a motion of {{ref:ch:2}}: v_i(t) = v_i(0) + a_i t, x_i(t) = x_i(0) + v_i(0) t + ½ a_i t². The vector built from these components is

x(t) = x₀ + v₀ t + ½ a t²,  {#eq:vector-position}

and it is the position, since {{ref:sec:path}} showed that the derivative and the integral of a vector in a fixed frame are taken one component at a time. The hypothesis is the statement that the acceleration on one axis does not depend on the position or the velocity along another. With a = (0, −g) the motion along is uniform and the motion up is the thrown ball of {{ref:ch:2}}, and nothing in the second reads the first.

::: example rolled-twin The ball rolled off a table, and its twin let go beside it
The task is to find when and where a ball rolled off the edge of a table 1.225 m high at 3 m/s reaches the floor, and to compare it with a ball let go from rest at the edge at the same moment.

Take the origin on the floor below the edge, x along and y up, and a = (0, −$g_R$) with $g_R$ = 9.820223 m/s², the Earth's pull at its mean radius from {{ref:sec:2/pull}}. Both balls start at (0, 1.225) m. The rolled ball has v₀ = (3, 0) m/s and the dropped one v₀ = (0, 0). The y component of equation {{num:eq:vector-position}} is the same for both, y = 1.225 − ½ $g_R$ t², since neither has an upward velocity at the start; it reaches 0 at t = √(2 × 1.225/$g_R$). The calculator gives {{eval:ch01.written(ch03.rolled_landing()[0])}}, and in that time the rolled ball's x component, 3 t, carries it {{eval:ch01.written(ch03.rolled_landing()[1])}} from the foot of the table. The dropped ball lands at the foot. At every moment before, the two heights are the same number, because they are the same function of t ({{ref:fig:rolled}}).
:::

::: figure rolled
{{svg:ch03.rolled_and_dropped}}
A ball rolled off a table 1.225 m high at 3 m/s falls exactly as fast as a ball let go beside it, so the two are level at every moment. The dots are the calculator's places every 0.05 s under the Earth's pull $g_R$, and at the landing; each dotted line joins the two places at one moment.
:::

The hypothesis can be put to a sharper test than one rolled ball. Two balls go up at 14.7 m/s, one moving along at 5 m/s and the other at 25 m/s. Under the hypothesis their heights are the same function of the time and they land together, 2 × 14.7/$g_R$ = 2.99382 s after the throw, 14.969 m and 74.846 m from the start. Before Galileo{{index:Galilei, Galileo}} many held that a body's motion along the ground slows its fall, and under that rule the faster ball would stay up longer.

::: sim
[Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) runs the pair under $g_R$, stepped every 0.1 ms: at 0.25 s both balls are 0.918241 ± 0.00013 m up, the rolled one 0.75 m out, and both landings are noticed in one step, each in the window 0.4995 ± 0.00011 s, which holds the calculator's 0.49948 s; at the stop, 0.4996 s, the rolled ball is 1.4988 m out. [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED) throws the pair at 14.7 m/s up: at 1.5 s both are 11.0096 ± 0.0074 m up, at 7.5 and 37.5 m along, and both landings fall in the window 2.9945 ± 0.0016 s, which holds 2.99382 s. In both scenes the two heights are the same numbers at every step, because forward Euler steps each axis from that axis alone (A1.5, A1.7).
:::

### Three objections

Sagredo's objection is about the far end of the curve. "The axis of the parabola along which we imagine the natural motion of a falling body to take place stands perpendicular to a horizontal surface and ends at the center of the earth; and since the parabola deviates more and more from its axis no projectile can ever reach the center of the earth or, if it does, as seems necessary, then the path of the projectile must transform itself into some other curve very different from the parabola." Simplicio adds two more. The level line is not level: "as one starts from the middle [of the line] and goes toward either end, he departs farther and farther from the center [of the earth] and is therefore constantly going uphill", so the motion along cannot stay uniform. And the medium must "destroy the uniformity of the horizontal motion and change the law of acceleration of falling bodies".[@galileo1914twonew, 250–251]

Salviati concedes all three. "I grant that these conclusions proved in the abstract will be different when applied in the concrete and will be fallacious to this extent, that neither will the horizontal motion be uniform nor the natural acceleration be in the ratio assumed, nor the path of the projectile a parabola, etc."[@galileo1914twonew, 251] His defence is the one every physicist since has made for an idealization: name it, and measure how much it costs. The first two objections are one, the direction of the pull, and the third is the air.

### The turning of the pull

For the direction of the pull Salviati appeals to Archimedes, who "In his Mechanics and in his first quadrature of the parabola he takes for granted that the beam of a balance or steelyard is a straight line, every point of which is equidistant from the common center of all heavy bodies, and that the cords by which heavy bodies are suspended are parallel to each other." The assumption is allowed because the instruments are small beside the distance to the centre, and if one refused it, "it would be necessary first of all to criticise the architects who presume, by use of a plumbline, to erect high towers with parallel sides".[@galileo1914twonew, 251] Then he gives the size that matters for projectiles: "The largest of these will be the range of our projectiles — and even here we need consider only the artillery — which, however great, will never exceed four of those miles of which as many thousand separate us from the center of the earth".[@galileo1914twonew, 252]

That sentence is a measurement of the error, given as a ratio, and it can be read as one. The pull on a body at the Earth's surface points to the centre ({{ref:sec:2/pull}}). At two places A and B a distance d apart along the ground the two pulls point along two radii, and the angle between the radii is the arc over the radius, φ = d/R ({{ref:fig:turning}}). The *uniform field*{{index:uniform field}} of this chapter takes the pull at A to hold at B as well. The two pulls have one size, $g_R$, and the angle φ between them, so the vector from one to the other is the base of an isosceles triangle with sides $g_R$ and apex angle φ, and its length is

|g_B − g_A| = 2 $g_R$ sin(φ/2) ≤ $g_R$ φ = $g_R$ d/R.  {#eq:turning}

The inequality is sin u ≤ u for u ≥ 0. Its proof is the mean value inequality of {{ref:sec:2/mvi}}: the function u − sin u is 0 at u = 0 and its derivative, 1 − cos u, is never negative, so the function never falls below 0. The bound $g_R$ d/R is the first term of the series for the exact miss, and the two differ by $g_R$ φ³/24 and smaller terms.

::: example turning-miles The pull's turning over Galileo's four miles
The task is to find the angle by which the pull turns over the greatest range Salviati allows, and the error it makes in a uniform field.

Salviati's ratio needs no length for his mile: four miles out of four thousand is φ = 4/4000 = 10⁻³ rad, about 3.4 minutes of arc. Equation {{num:eq:turning}} gives the miss as {{eval:ch01.written(ch03.turning_numbers()["exact"])}}, against the bound $g_R$ φ = {{eval:ch01.written(ch03.turning_numbers()["bound"])}}; the two agree to seven figures, their difference, 4 × 10⁻¹⁰ m/s², being the φ³ term. The miss is one part in a thousand of the pull, and it is the same at every range of four miles, whatever the mile measured. With the Earth's mean radius of the planet record, 6371.0088 km, four thousand of Salviati's miles to the centre make his mile {{eval:number(ch03.turning_numbers()["mile"].value, 5)}} m, a reading of his round figure and not a measure of the mile. The bound reaches a tenth of $g_R$ at a range of R/10 = {{eval:number(ch03.turning_numbers()["tenth"].value / 1000, 4)}} km.
:::

::: figure turning
{{svg:ch03.turning_pull}}
The pull turns along a range. At the two ends A and B of a range d on the Earth the pull points along the two radii (red), which meet at the centre at the angle d/R; the uniform field takes one direction for both (blue). The angle is drawn 420 times larger than Galileo's four miles in four thousand.
:::

### The air

The third objection Salviati treats as the serious one. "As to the perturbation arising from the resistance of the medium this is more considerable and does not, on account of its manifold forms, submit to fixed laws and exact description." The air retards a fast body more than a slow one and a light body more than a heavy one, and so "in order to handle this matter in a scientific way, it is necessary to cut loose from these difficulties; and having discovered and demonstrated the theorems, in the case of no resistance, to use them and apply them with such limitations as experience will teach".[@galileo1914twonew, 252–253] He then offers two experiments to show that the limitations are small for the bodies he means ({{ref:fig:air-tests}}).

The first is a drop. "Consider the case of two balls having the same dimensions, but one weighing ten or twelve times as much as the other; one, say, of lead, the other of oak, both allowed to fall from an elevation of 150 or 200 cubits." If the air retarded the oak much more than the lead, the lead would arrive well ahead, "but this does not happen; indeed, the gain in distance of one over the other does not amount to the hundredth part of the entire fall".[@galileo1914twonew, 253–254] The translators' cubit is Galileo's braccio. No time, no instrument of timing and no count of trials is recorded: the result is a bound, the lead ahead at the foot by less than a hundredth of the height.

Read with the braccio's range of {{ref:sec:two-motions}}, 0.5506 to 0.5836 m, the 200 braccia are {{eval:number(ch03.air_test_numbers()["h"][0], 5)}} to {{eval:number(ch03.air_test_numbers()["h"][1], 5)}} m, the hundredth part {{eval:number(ch03.air_test_numbers()["hundredth"][0], 4)}} to {{eval:number(ch03.air_test_numbers()["hundredth"][1], 4)}} m, and a fall from rest through that height without air takes √(2h/$g_R$) = {{eval:number(ch03.air_test_numbers()["t"][0], 4)}} to {{eval:number(ch03.air_test_numbers()["t"][1], 4)}} s. The bound converts into a bound on the air's effect without any model of the air. Let the air slow the oak's fall by an extra acceleration δa more than it slows the lead's, and suppose for the reduction that δa is constant. Over the fall's time t the oak then lags by ½ δa t², and the height is ½ $g_R$ t², so the reported bound reads

½ δa t² < (1/100) × ½ $g_R$ t², that is, δa < $g_R$/100.

The heights and the times cancel: Galileo's drop says that the difference of the air's retardations of the two balls averages less than one hundredth of the pull. The air's retardation grows with the speed, so δa is in truth an average over the fall, and the inequality holds for the average. Salviati's next sentence gives the speed at the foot in the measure of {{ref:ch:2}}: the speed acquired by the lead ball through 200 cubits is such that "if the motion remained uniform the ball would, in an interval of time equal to that of the fall, traverse 400 cubits".[@galileo1914twonew, 254] That is v t = 2h, the mean speed theorem of {{ref:sec:2/mean-speed}}: a body accelerated uniformly from rest ends at twice its mean speed; in modern form v = √(2 $g_R$ h) = {{eval:number(ch03.air_test_numbers()["v"][0], 4)}} to {{eval:number(ch03.air_test_numbers()["v"][1], 4)}} m/s, faster than any projectile of a bow or a sling, which is his reason for trusting the theorems for such projectiles.

The second experiment is meant to show that the air does not resist a fast body much more than a slow one. Two equal lead balls hang on threads of "four or five yards", one drawn aside "80 or more degrees, the other through not more than four or five degrees". Released, the first swings through arcs of 160, 150, 140 degrees, the second through arcs of 10, 8, 6 degrees, and two people counting the swings "will discover that after counting tens and even hundreds they will not differ by a single vibration", nor, he adds, by "a fraction of one".[@galileo1914twonew, 254–255] From equal times over unequal arcs Galileo concludes two things: that large and small swings take one time, and that the air, which slows both, slows them in one proportion.

The first conclusion is false, and the size of its failure can be computed. A pendulum's period grows with its amplitude; the exact ratio to the small-swing period is a complete elliptic integral, derived in the chapter on oscillation, and Gauss's arithmetic-geometric mean computes it with a proven range. At 80° the period is {{eval:number(ch03.air_test_numbers()["ratios"][80].value, 5)}} times the small-swing period, at 60° {{eval:number(ch03.air_test_numbers()["ratios"][60].value, 5)}} times, at 4° {{eval:number(ch03.air_test_numbers()["ratios"][4].value, 5)}} times. The period at 4° differs from the small-swing period by three parts in ten thousand, and the small pendulum is a clock of one time to that measure. The large one is not. The three arcs Galileo names for it, 160°, 150° and 140°, are swings to 80°, 75° and 70°, all above 60°, so on each of them the large pendulum falls behind the small one by more than 0.07 of a swing, and by more than 0.2 of a swing over the three together. Two counters starting together would differ by "a fraction of one" before they had counted three, and by a whole swing within the first fifteen if the arcs stayed above 120°. The count cannot have come out as it is printed. The pendulum's argument for the air rests on that count, and the drop is the better of Galileo's two tests.

::: figure air-tests
{{svg:ch03.galileo_air_tests}}
Galileo's two tests of the air, drawn from his description. Left: a lead ball and an oak ball of one size let fall together from 200 braccia (110 to 117 m); at the foot the lead is ahead by less than a hundredth of the fall, the bound he reports. Right: two equal lead balls on equal threads, drawn aside 80° and 4°. The ratio printed below is computed from the period's exact law; Galileo reports the two as keeping one count.
:::

::: sim
[A preview of the air](preset:AIR_PREVIEW) is the coupled effect: the 45° throw at 20 m/s under $g_R$ with a drag of 0.005 per metre times the square of the speed, taken for the preview from the vacuum velocity in windows of 0.25 s, the true law's solution being Tier 9's. The run's top comes in the window 1.3345 ± 0.00051 s, against 1.4405 ± 0.00051 s without air, and the landing in 2.7185 ± 0.0016 s; the run stops at 2.719 s with the ball 34.1073 ± 0.0016 m out, against 40.7576 m without. It carries the preview's own error on the range, 1.19 m, the full drag at the same coefficient landing at 35.27 m. The air couples the axes: the drag along depends on the speed up. [How far the uniform field holds](preset:LONG_SHOT) fires three 45° shots to 1, 10 and 100 km; the landings are noticed in the windows 14.2715, 45.1295 and 142.71 s, each ± 0.0016 s, and each shot carries the turning error of equation {{num:eq:turning}} over its range, 0.00154, 0.0154 and 0.154 m/s², and the uniform field's error over its height. Those are model errors carried beside the readings; the run cannot show their effect, which needs the point-mass pull of Tier 5.
:::

### A world in which the axes talk

Sagredo's "without altering, disturbing, or hindering each other" is a fact about nature, and a fact can be denied in a model to see what follows. Let the acceleration along depend on the velocity up, a_x = −k v_y, with the pull on y as before. The motion up is unchanged, so the flight still lasts T = 2 v_y0/$g_R$. The motion along is no longer uniform: integrating v_y = v_y0 − $g_R$ t once gives v_x = v_x0 − k (v_y0 t − ½ $g_R$ t²), and again,

x(t) = v_x0 t − k (½ v_y0 t² − ⅙ $g_R$ t³).  {#eq:axes-talk}

At the landing, with v_y0 = ½ $g_R$ T, the bracket is ¼ $g_R$ T³ − ⅙ $g_R$ T³ = $g_R$ T³/12, and since the height of the top is H = $g_R$ T²/8, the range is shortened by k $g_R$ T³/12 = ⅔ k H T. For the throw at 20 m/s and 45° the calculator gives the range {{eval:ch01.written(ch03.axes_talk("0"))}} at k = 0, {{eval:ch01.written(ch03.axes_talk("0.1"))}} at k = 0.1 per second and {{eval:ch01.written(ch03.axes_talk("0.2"))}} at 0.2 per second, a loss of 19.553 m for each unit of k ({{ref:fig:axes-talk}}). The top and the time of flight are those of our world; only the path along has bent. A world where the axes talk is a world in which the parabola fails and the drop and the throw no longer land together, and no measurement of falling bodies near the ground has found it.

::: figure axes-talk
{{svg:ch03.axes_talk_figure}}
The 45° throw at 20 m/s under $g_R$ in our world (solid) and in worlds where the acceleration along is −k times the velocity up, k = 0.1 and 0.2 per second (dashed, dotted). All three reach one height at one moment and land at one moment, 2.8802 s; the coupled worlds fall short by 19.553 m for each unit of k.
:::

::: sim
[A world where the axes talk](preset:A_WORLD_WHERE_THE_AXES_TALK) bends A1.5 to k = 0.1 per second before the run, stepped every 10 ms, and declares each step's error from the jerk −k a_y. Its landing is noticed in the window 2.895 ± 0.016 s, which holds the calculator's 2.8802 s; at the stop, 2.9 s, the ball is 39.0365 ± 0.031 m out, where the calculator's cubic gives 39.0572 m at that moment. Unbent, the scene refuses a call that couples the axes.
:::

### Independence from relativity

Galileo{{index:Galilei, Galileo}} had a reason to expect the hypothesis to hold, and it is the argument of the ship. Watch the rolled ball from a cart moving along the floor at 3 m/s, the ball's own speed along. From the cart the ball has no velocity along at all: it is a ball let go from rest, and it falls straight down as any such ball falls, if a steadily moving cart is as good a place to drop a ball as the floor. Seen from the floor, that straight fall is carried along at 3 m/s. The independence of the axes is relativity applied to a fall, and {{ref:sec:ship}} states relativity and derives the change of frame that this argument uses.

## The semi-parabola, in Galileo's geometry and in ours {#sec:parabola}

The first theorem of the Fourth Day names the curve: "A projectile which is carried by a uniform horizontal motion compounded with a naturally accelerated vertical motion describes a path which is a semi-parabola."[@galileo1914twonew, 245] Galileo{{index:Galilei, Galileo}} proves it from a property of the parabola that Apollonius had proved from its section of a cone, and which Salviati proves again for Sagredo: for any two points of a parabola, the squares of their distances from the axis are to each other as their distances along the axis from the vertex.[@galileo1914twonew, 246–247] The construction of {{ref:sec:path}} supplies the rest. The ball leaves the level plane at b and is carried along by equal distances in equal times, so its distances from the vertical through b, measured at the ends of the time's segments, are as 1, 2, 3; its fall below the level in the same times is as 1, 4, 9, the squares of the times. The falls are then as the squares of the distances along, which is the property, and every place of the ball lies on the one parabola through b and the first of them.[@galileo1914twonew, 249–250] Each step of the proof is a ratio of lengths, and the time appears only as the line on which the equal segments are laid.

### The path, the time of flight, the range and the height

In modern form the same argument eliminates the time. Launch from the origin over level ground at a speed v and an angle θ above the level, under a = (0, −g). Then v₀ = (v cos θ, v sin θ) and equation {{num:eq:vector-position}} gives x = v cos θ t and y = v sin θ t − ½ g t². The first gives t = x/(v cos θ) for θ below 90°, and putting it in the second,

y = x tan θ − g x² / (2 v² cos² θ),  {#eq:parabola}

a parabola with a vertical axis; at θ = 0 it is y = −g x²/(2v²), the fall as the square of the distance along, Galileo's semi-parabola. The height returns to zero when t (v sin θ − ½ g t) = 0, at t = 0 and at the *time of flight*{{index:time of flight}}, and in that time the body travels the *range*{{index:range}}:

T = 2 v sin θ / g,  R = v cos θ × T = 2 v² sin θ cos θ / g.  {#eq:range}

The top is reached when the velocity up, v sin θ − g t, vanishes, at T/2, and by v_y² = v_y0² − 2 g y of {{ref:ch:2}} the *height*{{index:height of a projectile}} there is H = v² sin² θ/(2g).

The product 2 sin θ cos θ is the sine of the double angle. Draw a circle of radius 1 and a chord subtending the angle 2θ at the centre O, from A on one radius to B on the other. The perpendicular from O bisects the chord and the angle, so the chord is 2 sin θ. The area of the triangle OAB is half the base times the height two ways: with the chord as base and the perpendicular cos θ as height it is ½ × 2 sin θ × cos θ; with OA as base, the height from B to the line OA is sin 2θ, and the area is ½ × 1 × sin 2θ. So sin 2θ = 2 sin θ cos θ for 2θ up to 180°, and

R = v² sin 2θ / g.  {#eq:range-double}

Two facts follow at once. The sine is at most 1, and equals 1 only at 90°, so the range is largest at 2θ = 90°, θ = 45°, and is v²/g there. And sin 2θ = sin(180° − 2θ), so the angles θ and 90° − θ, which exceed and fall short of 45° by equal amounts, give one range.

::: example forty-five The throw at 20 m/s and 45°
The task is to give the top and the landing of the throw at 20 m/s and 45° with their ranges, under the round 9.8 m/s² of the examples of {{ref:sec:path}}.

At 45°, sin θ = cos θ = 1/√2, so the top comes at v sin θ/g = 14.142/9.8 s, at x = v² sin θ cos θ/g = 200/9.8 m and H = v² sin² θ/(2g) = 100/9.8 m; the landing at twice the time and twice the distance. The calculator, with the sine and cosine carried as ranges, puts the top at 1.4430751 s, 20.408 m along and 10.204 m up, and the landing at 2.8861501 s, {{eval:ch01.written(ch03.landing("20", "45")[1])}} out, which is v²/g = 400/9.8 m. Five balls at 20 m/s and 15° to 75° show the equal ranges ({{ref:fig:angles}}). The range at 15° is {{eval:ch01.written(ch03.landing("20", "15")[1])}} and at 75° {{eval:ch01.written(ch03.landing("20", "75")[1])}}. The two midpoints differ in their last digits, and a test of the floats for equality would call the ranges unequal; the ranges overlap, so the two agree, which is all the arithmetic can prove and all the theorem asserts.
:::

::: figure angles
{{svg:ch03.launch_angles}}
At one speed, launches whose angles exceed and fall short of 45° by equal amounts land at one place. The curves are the calculator's paths at 20 m/s and 15°, 30°, 45°, 60° and 75° under 9.8 m/s², each labelled at its top with its angle; the solid curves are 15°, 45° and 75°, the dashed ones 30° and 60°. The pairs 15° and 75°, 30° and 60° share a range, 20.408 m and 35.348 m, and 45° reaches farthest, 40.816 m.
:::

::: sim
[Ball launched at 45 degrees](preset:LAUNCH_45) is the throw at 20 m/s under the Earth's pull $g_R$ = 9.820223 m/s² in place of the round 9.8 m/s² of the text, stepped every millisecond: the top is noticed in the window 1.4405 ± 0.00051 s, which holds the calculator's 1.44010 s under $g_R$, and the landing in the window 2.8815 ± 0.0016 s, which holds 2.88021 s, both validated; the run stops at 2.882 s with the ball 40.7576 m out, against 40.816 m under 9.8 m/s². It carries the uniform field's model error over the flight's 10.19 m of height, 3.14 × 10⁻⁵ m/s², and the field's turning over its 40.74 m of ground, 6.28 × 10⁻⁵ m/s². [Angles that land together](preset:COMPLEMENTARY_ANGLES) launches the five balls; `agrees` reports that the two ranges agree, and `==` on two quantities is refused (A0.9).
:::

### The gunners' rule, proved by argumentation

Galileo{{index:Galilei, Galileo}} proves the 45° rule by comparing semi-parabolas of one amplitude. Proposition VII: "If projectiles describe semi-parabolas of the same amplitude, the momentum required to describe that one whose amplitude is double its altitude is less than that required for any other."[@galileo1914twonew, 273] An amplitude double the altitude is a tangent at the end at 45° to the level, since the tangent meets the axis at twice the altitude ({{ref:fig:sublimity}}); and its corollary turns the statement round: of shots fired at one speed, the one at 45° goes farthest.[@galileo1914twonew, 275] Sagredo knew the fact already "from accounts given by gunners", who set the elevation "at the sixth point of the quadrant"; the sixth point being 45°, a point of the gunner's quadrant is 7½°. And Salviati adds the second result, proved "by argumentation alone" and one which "has perhaps never been observed in experience, namely, that of other shots those which exceed or fall short of 45° by equal amounts have equal ranges; so that if the balls have been fired one at an elevation of 7 points, the other at 5, they will strike the level at the same distance".[@galileo1914twonew, 275–276] Seven points and five are 52½° and 37½°, and their doubles 105° and 75° have one sine. Proposition VIII states it for elevations "which exceed and fall short of 45° by equal amounts", and proves it with a right isosceles triangle whose diagonal makes the 45° and two lines equally above and below it.[@galileo1914twonew, 276]

### Sublimity, altitude and amplitude

To compare semi-parabolas Galileo needs a measure of the speed along, and he takes it from a fall ({{ref:fig:sublimity}}). For a semi-parabola ab with its vertex at a, its axis ac and its end b on the level through c, he calls cb the *amplitude*{{index:amplitude (Galileo)}} and ac the *altitude*{{index:altitude (Galileo)}}, and extends the axis upward from a to a point e "just as far as is necessary" that a body let fall from rest at e reaches a with the speed the projectile has along; ae is the *sublimity*{{index:sublimity}}. "This speed will be such that, in the time of descent along ea, it will describe a horizontal distance twice the length of ea."[@galileo1914twonew, 260] The last clause is the mean speed theorem of {{ref:sec:2/mean-speed}}: a fall from rest ends at twice its mean speed.

The three lengths have modern equivalents for a semi-parabola whose end is reached at speed components v_x along and v_y down. The sublimity is the fall that gives v_x, S = v_x²/(2g); the altitude is the fall that gives v_y, H = v_y²/(2g); and the amplitude is v_x times the time of the fall through H, v_x × v_y/g. Multiplying the first two, S H = v_x² v_y²/(4g²), so the amplitude is

cb = 2 √(S H),  {#eq:amplitude}

twice the mean proportional between the sublimity and the altitude. Galileo's corollary to Proposition V says it in his terms: "half the base, or amplitude, of the semi-parabola (which is one-quarter of the entire amplitude) is a mean proportional between its altitude and the sublimity from which a falling body will describe this same parabola".[@galileo1914twonew, 273] For a launch at speed v and angle θ from the level, v_x = v cos θ and v_y = v sin θ, so S = (v²/2g) cos² θ, H = (v²/2g) sin² θ and the amplitude is (v²/2g) × 2 sin θ cos θ, half the range of equation {{num:eq:range-double}}, as a semi-parabola is half the full one.

Proposition X closes the circle: "The momentum [impetus seu momentum] acquired by a particle at the terminal point of any semi-parabola is equal to that which it would acquire in falling through a vertical distance equal to the sum of the sublimity and the altitude of the semi-parabola."[@galileo1914twonew, 279] In modern form, the speed at the end is v² = v_x² + v_y² by the rule of {{ref:sec:length}}, and v_x² + v_y² = 2g S + 2g H = 2g (S + H). This is v² = v₀² + 2g h of {{ref:ch:2}} with v₀ = v_x and h = H, now read along a curved path: the speed gained depends on the height fallen and not on the path. Shots fired with one speed have one sum S + H = v²/(2g), and the tables of Galileo's Propositions XII and XIII take that sum as 10 000.

::: example galileo-fifty Galileo's amplitude at 50°, by his construction
The task is to follow Galileo's computation of the semi-amplitude for an elevation of 50°, with the sum of sublimity and altitude 10 000, and to check each of his printed figures against its exact value, taking the least count of a printed figure as one unit of its last place.

His recipe: take the tangent of the angle in a table whose tangent of 45° is 10 000; halve it; add to the half the third proportional of the half and 5000 (the number x with half : 5000 = 5000 : x); the semi-amplitude is to 10 000 as 10 000 is to that sum.[@galileo1914twonew, 283] The recipe follows from the tangent at the end: it meets the axis at d with da = ca ({{ref:fig:sublimity}}), so tan θ = 2H/cb, and with cb = 2√(SH), S = cb/(2 tan θ) and H = cb tan θ/2; then S + H = cb (tan θ/2 + 1/(2 tan θ)), and with cb measured in units of 10 000 the bracket times 10 000 is his sum. In modern form, tan θ/2 + 1/(2 tan θ) = 1/(2 sin θ cos θ) = 1/sin 2θ, so the semi-amplitude is (S + H) sin 2θ, and the recipe computes 10 000 sin 100°.

| Galileo's step | printed | exact, with its range | printed less exact |
|---|---|---|---|
| tangent of 50° | 11918 | {{eval:number(ch03.galileo_50()["tangent"].value, 9)}} | +0.46 |
| its half, bf | 5959 | {{eval:number(ch03.galileo_50()["half"].value, 9)}} | +0.23 |
| third proportional, fo | 4195 | {{eval:number(ch03.galileo_50()["third"].value, 9)}} | −0.50 |
| bo = bf + fo | 10154 | {{eval:number(ch03.galileo_50()["bo"].value, 9)}} | −0.27 |
| semi-amplitude | 9848 | {{eval:number(ch03.galileo_50()["amplitude"].value, 9)}} | −0.08 |

Every radius is below 10⁻¹⁰. Each printed figure lies within half a unit of the exact one, and so within its least count. The third proportional sits on the edge: Galileo computed it from his rounded half, 5000²/5959 = 4195.33, and the exact value 4195.498 is within 0.002 of the half-unit at which the rounding would turn up. The semi-amplitude of the recipe is 10 000 sin 100° = {{eval:ch01.written(ch03.galileo_50()["modern"])}}, the same number by two routes, and Galileo's 9848 is its rounding. He adds that the full amplitudes are 19 696 and 20 000 at 50° and at 45°, and that 40° gives the same as 50°.
:::

::: figure sublimity
{{svg:ch03.sublimity}}
A semi-parabola in Galileo's terms, for an elevation of 50° at its end and a sum of sublimity and altitude of 10 000. The body leaves the vertex a moving along and reaches the level at b. On the axis: the altitude ca, H = 10 000 sin² 50°, and above it the sublimity ae, S = 10 000 cos² 50°, the fall that gives the speed along. The amplitude cb is 2√(SH) = 10 000 sin 100°. The tangent at b (dashed) meets the axis at d, with da = ca.
:::

::: sim
[Galileo's gun on the tower](preset:GALILEOS_CANNON_ON_THE_TOWER) fires four level shots, the semi-parabolas of Theorem I with altitude 50 m and four sublimities; its readings are in the block of {{ref:sec:two-motions}}.
:::

{{ref:fig:projectile-applet}} runs the launch in the browser at any speed and angle.

::: figure projectile-applet
{{applet:tier1.projectile}}
A launch at any speed and angle, on the arithmetic of vectors and sines with ranges: the calculator's parabola beside forward Euler's steps, with the time of flight, the range and the top, each with its range. Try two angles that sum to 90° and compare their ranges.
:::

## The table of ranges {#sec:ranges-table}

A gunner does not want a theorem; he wants a number for the elevation he has set. Galileo{{index:Galilei, Galileo}} ends the theory of the semi-parabola by turning it into two tables, and they are tables of ranges computed from a law of motion. Sagredo knew the farthest elevation from gunners; the tables give every other. Proposition XII sets the task: "To compute and tabulate the amplitudes of all semi-parabolas which are described by projectiles fired with the same initial speed [impetus]."[@galileo1914twonew, 281] Shots fired with one speed have one sum of sublimity and altitude ({{ref:sec:parabola}}), and Galileo fixes its size: "Let us also assume 10000 as the greatest amplitude for a parabola whose angle of elevation is 45°". The number is chosen for his instrument of calculation: "This number, 10000, is selected because in these calculations we employ a table of tangents in which this is the value of the tangent of 45°."[@galileo1914twonew, 282] His table gave each tangent as a whole number of parts of a radius of 10 000, the tangent of 45° being the radius itself, so that a tangent of 1.1918 is read as 11918 and every later step is kept in whole units.

### Galileo's two tables

Each entry of the first table is the recipe of {{ref:ex:galileo-fifty}} carried out at one elevation: the tangent read from the table, halved, the third proportional of the half and 5000 added to it, and 10 000 × 10 000 divided by the sum. Galileo prints it for elevations of 45° to 89°, and prints beside each its complement, 44° to 1°, since Proposition VIII gave the two one amplitude ("the same computation which is employed for the larger elevation will serve also for the smaller").[@galileo1914twonew, 282] Proposition XIII then turns the amplitudes into altitudes: "From the amplitudes of semi-parabolas given in the preceding table to find the altitudes of each of the parabolas described with the same initial speed." The altitude and the sublimity are two parts of the one line of 10 000, and the corollary to Proposition V fixes their product: half the amplitude is their mean proportional. So Galileo divides the line "that the rectangle contained by its parts shall be equal to the square of half the amplitude".[@galileo1914twonew, 285] A line of length L cut into parts p and L − p with p (L − p) = q² has p = L/2 ∓ √(L²/4 − q²), the two roots of a quadratic of {{ref:ch:2}}; the smaller root is the altitude of the lower shot and the larger the altitude of its complement, and the second table runs from 1° to 90°.

| Elevation | Amplitude, as printed | Elevation | Altitude, as printed | Elevation | Altitude, as printed |
|---|---|---|---|---|---|
| 45° | 10000 | 1° | 3 | 46° | 5173 |
| 50° (and 40°) | 9848 | 10° | 302 | 50° | 5868 |
| 60° (and 30°) | 8659 | 24° | 1685 | 60° | 7502 |
| 68° (and 22°) | 6944 | 30° | 2499 | 66° | 8346 |
| 75° (and 15°) | 5000 | 44° | 4827 | 80° | 9698 |
| 89° (and 1°) | 349 | 45° | 5000 | 90° | 10000 |

These are rows of the tables on pp. 284 and 285, as printed;[@galileo1914twonew, 284–285] the full tables, 45 amplitudes and 90 altitudes, are in the record named in the block below. No uncertainty is printed. Every entry is a whole number, so its least count is one unit, and an entry rounded correctly from the exact value lies within half a unit of it.

In modern form the tables are two functions of the elevation. With the sum of sublimity and altitude, v²/(2g), set to 10 000, {{ref:sec:parabola}} gave the amplitude of the semi-parabola as (S + H) sin 2θ and the altitude as (v²/2g) sin² θ:

amplitude = 10 000 sin 2θ,  altitude = 10 000 sin² θ.  {#eq:galileo-tables}

A unit of the tables is v²/(2g) divided by 10 000. For a ball fired at 20 m/s under $g_R$ it is {{eval:number(ch03.table_unit_mm(), 4)}} mm, and the table of amplitudes then gives that ball's semi-amplitudes, half its ranges, from {{eval:number(ch03.table_unit_mm() * 10, 4)}} m at 45° down to {{eval:number(ch03.table_unit_mm() * 0.349, 3)}} m at 89°. Testing the tables means computing every right side of equation {{num:eq:galileo-tables}} with a range narrow enough that the verdict on each entry is proven, and that needs sines that carry ranges.

### Sines with ranges

A sine is computed from its series, sin x = x − x³/3! + x⁵/5! − …, summed term by term until a term falls below a set size. The range must hold what the terms left out add up to, and a theorem of the calculus bounds it. *Taylor's theorem*{{index:Taylor's theorem}} with Lagrange's form of the remainder says that a function f with n + 1 derivatives on an interval about 0 has, for each x in it,

f(x) = f(0) + f′(0) x + f″(0) x²/2! + … + f⁽ⁿ⁾(0) xⁿ/n! + f⁽ⁿ⁺¹⁾(ξ) xⁿ⁺¹/(n + 1)!  {#eq:taylor}

for some ξ between 0 and x. The proof is Rolle's theorem of {{ref:sec:2/area}} applied n + 1 times. Let P(t) be the sum of the first n + 1 terms with t in place of x, and choose the number K so that g(t) = f(t) − P(t) − K tⁿ⁺¹ vanishes at t = x. Then g and its first n derivatives vanish at 0, since P matches f and its derivatives there, and g vanishes at x as well. Rolle's theorem gives a zero of g′ between 0 and x; with g′(0) = 0 it gives a zero of g″ between 0 and that point; and so on, until a zero ξ of g⁽ⁿ⁺¹⁾ = f⁽ⁿ⁺¹⁾ − (n + 1)! K, so that K = f⁽ⁿ⁺¹⁾(ξ)/(n + 1)!, which is equation {{num:eq:taylor}} at t = x. Every derivative of the sine is a sine or a cosine, at most 1 in size, so the sum stopped at the term in xⁿ errs by at most |x|ⁿ⁺¹/(n + 1)!, the size of the next term. That bound widens the range. sin 30° comes out as {{eval:ch01.written(ch03.sine_of_degrees("30"))}}, a range that holds ½ exactly. At 8 rad the terms climb to several hundred before they cancel to a sine below 1, the cancellation of {{ref:sec:1/verdict}}, and the radius grows a thousandfold; angles beyond 8 rad are first reduced by whole turns.

With these sines each right side of equation {{num:eq:galileo-tables}} is a range whose radius is at most {{eval:number(ch03.table_radius(), 2)}} units, ten billion times finer than the least count; a verdict on any printed entry is then a statement about the entry alone.

::: example table-rows Rows of Galileo's tables against the law
The task is to set rows of both tables beside equation {{num:eq:galileo-tables}} and to say of each whether it is the exact value rounded to a unit (a miss of at most ½), within one unit, or beyond.

| Table, elevation | printed | exact, from proven sines | printed less exact | verdict |
|---|---|---|---|---|
| amplitude, 50° | 9848 | {{eval:number(ch03.table_row("amplitudes", 50)[1], 7)}} | {{eval:number(ch03.table_row("amplitudes", 50)[2], 2)}} | rounded |
| amplitude, 60° | 8659 | {{eval:number(ch03.table_row("amplitudes", 60)[1], 7)}} | {{eval:number(ch03.table_row("amplitudes", 60)[2], 3)}} | beyond one unit |
| amplitude, 68° | 6944 | {{eval:number(ch03.table_row("amplitudes", 68)[1], 7)}} | {{eval:number(ch03.table_row("amplitudes", 68)[2], 3)}} | beyond one unit |
| amplitude, 75° | 5000 | 5000 | 0 | rounded |
| amplitude, 89° | 349 | {{eval:number(ch03.table_row("amplitudes", 89)[1], 7)}} | {{eval:number(ch03.table_row("amplitudes", 89)[2], 2)}} | rounded |
| altitude, 10° | 302 | {{eval:number(ch03.table_row("altitudes", 10)[1], 7)}} | {{eval:number(ch03.table_row("altitudes", 10)[2], 2)}} | rounded |
| altitude, 24° | 1685 | {{eval:number(ch03.table_row("altitudes", 24)[1], 7)}} | {{eval:number(ch03.table_row("altitudes", 24)[2], 4)}} | beyond one unit |
| altitude, 30° | 2499 | 2500 | −1 | one unit exactly |
| altitude, 44° | 4827 | {{eval:number(ch03.table_row("altitudes", 44)[1], 7)}} | {{eval:number(ch03.table_row("altitudes", 44)[2], 3)}} | beyond one unit |
| altitude, 80° | 9698 | {{eval:number(ch03.table_row("altitudes", 80)[1], 7)}} | {{eval:number(ch03.table_row("altitudes", 80)[2], 2)}} | rounded |

The 75° amplitude is 10 000 sin 150° = 5000 exactly, and the 30° altitude 10 000 sin² 30° = 2500 exactly; at 30° the range of the exact value holds the edge of one unit, so the arithmetic alone cannot place a miss of exactly 1 on either side of it, and the verdict there rests on sin 30° = ½, which the equilateral triangle proves. Across the whole first table, {{eval:len(ch03.table_verdicts("amplitudes")["rounded"])}} of the 45 amplitudes are correct roundings, {{eval:len(ch03.table_verdicts("amplitudes")["one"])}} miss by between half a unit and one, and {{eval:len(ch03.table_verdicts("amplitudes")["beyond"])}} by more, the largest {{eval:number(ch03.table_row("amplitudes", 68)[2], 3)}} at 68°. Of the 90 altitudes, {{eval:len(ch03.table_verdicts("altitudes")["rounded"])}} are correct roundings, {{eval:len(ch03.table_verdicts("altitudes")["one"])}} miss by up to one unit, the 30° entry by one exactly, and {{eval:len(ch03.table_verdicts("altitudes")["beyond"])}} by more ({{ref:fig:range-table}}).
:::

::: figure range-table
{{svg:ch03.range_table_figure}}
Galileo's printed entries less equation {{num:eq:galileo-tables}}, in units of their last place, at every elevation of the two tables: filled dots the amplitudes, hollow dots the altitudes. The grey band is a correct rounding, ±½. The amplitudes scatter about it by a unit or so; the altitudes stay inside it far from 45° and leave it near 45°, and the altitude at 24° misses by 31 units, drawn at the frame's edge with its value.
:::

### Where the tables miss, and why

A table computed in whole units carries a rounding at every step, and the steps can be replayed. Replay the recipe with each tangent rounded to a unit, the third proportional rounded, and the amplitude rounded: the replay gives the printed amplitude at {{eval:ch03.replay_counts()["amplitudes"][0]}} of the 45 elevations and differs by one unit at {{eval:ch03.replay_counts()["amplitudes"][1]}}. The misses of one unit are what three roundings in a row can produce: the tangent and the third proportional each err by up to half a unit, and these reach the amplitude through the division. At 67° and 68° the replay gives 7193 and 6947, within half a unit of the law, and the printed figures are 7191 and 6944; there the error lies in the tangent Galileo read or in the copying of the result, which the printed page cannot separate. Galileo's tangent table is not named in the text.

The altitudes inherit the amplitudes' errors, and near 45° they magnify them. Below 45° the altitude is H = 5000 − √(5000² − A²/4) for a printed amplitude A, and differentiating,

dH/dA = (A/4) / √(5000² − A²/4) = ½ |tan 2θ|,  {#eq:altitude-sensitivity}

since A/4 = 2500 sin 2θ and the root is 5000 |cos 2θ|. At 10° the factor is 0.18, and a half-unit in the amplitude moves the altitude by a tenth of a unit; at 44° it is ½ tan 88° = {{eval:number(ch03.altitude_sensitivity(44), 3)}}, and the same half-unit moves it by seven. The printed amplitude at 46°, 9994, exceeds the law by 0.09 units, and through the factor of 14.3 that becomes 1.3 units in each of the altitudes at 44° and 46°: the printed 4827 and 5173 miss by 1.497 either way, as the replay computed from the printed amplitude gives. The flatness of sin 2θ at its top that makes 45° the farthest shot is the same flatness that makes the altitude ill-determined by the amplitude there. Replayed from the printed amplitudes, the altitudes come out as printed at {{eval:ch03.replay_counts()["altitudes"][0]}} of 90 elevations and within one unit at {{eval:ch03.replay_counts()["altitudes"][1]}} more. The two altitudes of one amplitude are the two parts of 10 000, so the entries at θ and 90° − θ should sum to 10 000: {{eval:ch03.replay_counts()["pairs"]}} of the 44 pairs do, and all others by one or two units, but one. The altitude at 24° is printed 1685, and the root computed from the amplitude 7431 gives 1654, whose partner at 66°, 8346, is printed as computed. Two digits have changed places or been misread, in Galileo's working, the printing of 1638, or the translation's; the 1638 page decides which, and it is not read here.

The verdict on the tables is the verdict on the law. Every entry but one lies within three units of equation {{num:eq:galileo-tables}}, three parts in ten thousand of the scale; every miss beyond a unit is accounted for by the rounding of the steps, by the conditioning of equation {{num:eq:altitude-sensitivity}}, or by a slip of the pen. What the tables cannot test is the law's physics: they are computed from the theory and carry no measurement. Galileo says as much of the second of his results, which "has perhaps never been observed in experience",[@galileo1914twonew, 276] and the measurements that test the semi-parabola are of the kind of folio 116v, which follows.

::: sim
`sin` and `cos` in `mathematics/angles.py` sum the series in quantities, stop at the first term below 10⁻²⁰, and widen the range by that term, the bound of equation {{num:eq:taylor}} (A1.8); an angle beyond 8 rad is refused until `reduced` brings it within (A1.9). Galileo's two tables are the record `simulation/datasets/galileo_ranges.py`, read on the page images with their source and least count; `ch03.range_table` and `ch03.galileo_arithmetic` in `tools/book_figures/ch03.py` compute every verdict and the replay above as the book is built. [Galileo's gun on the tower](preset:GALILEOS_CANNON_ON_THE_TOWER) fires four level shots from one altitude, 50 m, with four sublimities: semi-parabolas of the tables' kind, compared at one altitude where the tables compare them at one speed; its readings are in the block of {{ref:sec:two-motions}}.
:::

### Folio 116v: Galileo's test of the semi-parabola

The parabola was a prediction, and Galileo{{index:Galilei, Galileo!folio 116v}} tested it. Folio 116v of the same manuscript as {{ref:ch:2}}'s folio 107v records the experiment. A ball rolled down an inclined plane from a chosen height above a table, was turned to the horizontal by a short level shelf at the foot of the plane, left the table's edge moving horizontally, and fell to the floor. Galileo recorded the height of release above the table and the distance from the table's foot at which the ball landed.[@dickey1995galileo, §2.1; @drake1975parabolic; @hill1988dissecting] The distances, as Drake{{index:Drake, Stillman}} read them and as Dickey{{index:Dickey, David A.}} and Arnold{{index:Arnold, J. Tim}} reprint them, are 800, 1172, 1328, 1340 and 1500 punti for heights of 300, 600, 800, 828 and 1000 punti.[@dickey1995galileo, Table 1b]

The theory of the experiment combines {{ref:ch:2}} with the independence of the axes. Equation {{num:eq:2/speed-place}} gives the speed at the foot of the plane: v² is in proportion to the height fallen, so v ∝ √h, and a ball that rolls keeps the proportion, since rolling takes a fixed fraction of the speed. The fall from the table's edge to the floor takes the same time for every throw, since it starts with no vertical velocity from the same height. The distance along the floor is the horizontal speed times that time:

d = k √h.  {#eq:root-law}

Galileo's{{index:Galilei, Galileo!folio 116v}} own arithmetic in the margin of the folio works this prediction from the first throw. He computes 800 √(600/300) as √(1600 × 800) = 1131, and in the same way 1306 for 800 punti, 1329 for 828 and 1460 for 1000.[@galileo-ms72, fol. 116v, C01, C06–C08] The measured distances exceed his predictions by 41, 22, 11 and 40 punti, between 0.8 % and 3.6 %.

The test of the table follows {{ref:ch:2}}'s. No uncertainty is stated, so σ is read from the scatter about equation {{num:eq:root-law}}: fitted in logarithms, k = {{eval:number(ch03.fit_116v(), 4)}} punti per square-root punto, and the readings scatter about it by {{eval:number(ch03.scatter_116v(), 2)}} %. By that measure the rival guess that the distance grows in proportion to the height, as it would if the speed at the foot grew in proportion to the height fallen, disagrees at four of the five readings, by {{eval:number(ch03.proportion_separations()[0], 2)}}σ to {{eval:number(ch03.proportion_separations()[1], 2)}}σ, and is in tension at the fifth. Fitting the power, d = c h^b, gives b = {{eval:number(ch03.exponent_116v()[0], 3)}} ± {{eval:number(ch03.exponent_116v()[1], 2)}}, {{eval:number((ch03.exponent_116v()[0] - 0.5) / ch03.exponent_116v()[1], 2)}}σ from ½ ({{ref:fig:folio116}}).

::: figure folio116
{{svg:ch03.folio_116v}}
The distances of Galileo's horizontal projections on folio 116v grow as the square root of the height from which the ball was released. The dots are the measured distances; the rings are Galileo's own predictions from the first throw, 800 √(h/300) punti, with the excess of each measurement marked; the solid curve is {{eval:number(ch03.fit_116v(), 4)}} √h punti fitted to all five, about which the readings scatter by {{eval:number(ch03.scatter_116v(), 2)}} %; the dashed line is a distance in proportion to the height, fitted the same way.
:::

The measured distances lie above Galileo's{{index:Galilei, Galileo!folio 116v}} predictions at every height, so the first throw, the anchor of his arithmetic, fell short of the line through the others; the fitted curve passes 14 punti above it. The folio does not say why, and Drake{{index:Drake, Stillman}} and Hill{{index:Hill, David K.}} reconstruct its apparatus differently: the height of the table, and what the shelf did to the ball, are read in two ways from the same wording and numbers.[@drake1975parabolic; @hill1988dissecting] What the numbers establish under either reconstruction is the law of equation {{num:eq:root-law}}, at the precision of their own scatter.

## Galileo's ship {#sec:ship}

The ship of {{ref:sec:two-motions}} comes back later in the Second Day of the *Dialogue*, and this time Salviati argues from a whole cabin of effects, prescribed as an experiment anyone with a ship can make. The first edition opens it: "Riserrateui con qualche amico nella maggiore stanza, che sia sotto couerta di alcun gran nauilio, e quiui fate d'hauer mosche, farfalle, e simili animaletti volanti".[@galileo1632dialogo, 180]{{index:Galilei, Galileo!ship}} In Drake's translation: "Shut yourself up with some friend in the main cabin below decks on some large ship, and have with you there some flies, butterflies, and other small flying animals. Have a large bowl of water with some fish in it; hang up a bottle that empties drop by drop into a narrow-mouthed vessel beneath it." With the ship standing still the passenger is to watch everything: the flies go "with equal speed to all sides of the cabin", the fish swim "indifferently in all directions", the drops fall into the vessel beneath, a thing thrown to the friend needs no stronger throw one way than another, "the distances being equal", and a jump with the feet together passes "equal spaces in every direction".[@galileo2001dialogue, 216–217] {{ref:fig:cabin}} draws the apparatus as the list gives it.

Then the ship is set moving: "have the ship proceed with any speed you like, so long as the motion is uniform and not fluctuating this way and that. You will discover not the least change in all the effects named, nor could you tell from any of them whether the ship was moving or standing still."[@galileo2001dialogue, 217] The Italian has the condition in a parenthesis: "fate muouer la naue con quanta si voglia velocità: che (pur che il moto sia vniforme, e non fluttuante in quà, e in là) voi non riconoscerete vna minima mutazione in tutti li nominati effetti".[@galileo1632dialogo, 181] Salviati goes down the list a second time with the ship under way. The jumps are no longer toward the stern, "despite the fact that during the time that you are in the air the floor under you will be going in a direction opposite to your jump"; the droplets "will fall as before into the vessel beneath without dropping toward the stern, although while the drops are in the air the ship runs many spans" ("la naue scorra molti palmi"). He names the cause: "the ship's motion is common to all the things contained in it, and to the air also" ("l'esser'il moto della naue comune a tutte le cose contenute in essa, & all'aria ancora").[@galileo2001dialogue, 217–218; @galileo1632dialogo, 181–182]

The cabin is below decks for a stated reason. On deck, in the open air, "which would not follow the course of the ship", the smoke of a little incense "would fall as much behind as the air itself", and the flies and butterflies, held back by the air, would fall behind if they strayed far from the ship; "But the difference would be small as regards the falling drops, and as to the jumping and the throwing it would be quite imperceptible."[@galileo2001dialogue, 218] Salviati is ranking the effects by how strongly the air acts on them, the ranking of {{ref:sec:independence}}: a fly is all air resistance, a jumper almost none.

Read as the record of an experiment, the passage gives the apparatus and the outcome and nothing between them. No ship, no speed, no height of the bottle, no count of trials is named; the speed is "any speed you like". The one report of an observation is Sagredo's, and it is a memory of a passenger's confusion: "Although it did not occur to me to put these observations to the test when I was voyaging, I am sure that they would take place in the way you describe. In confirmation of this I remember having often found myself in my cabin wondering whether the ship was moving or standing still; and sometimes at a whim I have supposed it going one way when its motion was the opposite."[@galileo2001dialogue, 218] Drake's "often" is the first edition's "cento volte", a hundred times.[@galileo1632dialogo, 182] The cabin, as printed, is a prediction. The drop gives it numbers once a height and a speed are chosen. Let the bottle hang 1.5 m above the vessel and the ship make 3 m/s, both our choices: a drop let go from rest on the deck falls the 1.5 m in √(2 × 1.5/$g_R$) = {{eval:ch01.written(ch03.cabin_drop()[0])}}, and in that time the ship runs {{eval:ch01.written(ch03.cabin_drop()[1])}}, Salviati's "many spans" in a unit the passage leaves unfixed. A drop that kept no share of the ship's motion would strike the deck that far toward the stern, wide of any narrow-mouthed vessel.

::: figure cabin
{{svg:ch03.cabin}}
Salviati's cabin, drawn from his list: a bottle dripping into a narrow-mouthed vessel below it, a bowl of fish, flies. Left: over the deck the drop falls straight down into the vessel. Right: the same drop over the water, the ship at 3 m/s, falls along a semi-parabola while the bottle and the vessel move on 1.658 m; the dashed line is where the bottle was at the release. The 1.5 m of fall and the 3 m/s are chosen; the passage gives neither.
:::

The experiment was made at sea, with the stone of {{ref:sec:two-motions}} in place of the drops. Pierre Gassendi{{index:Gassendi, Pierre}} reports it in the first of two letters on motion printed at Paris with the date 1642, ten years after the *Dialogue*. He asks the reader to picture ("Imaginare") a man who, his hand stretched out from the top of the mast of a moving galley, let a stone fall, and then reports what was seen: "apparebat quidem lapis ad perpendiculum cadere tam ipsi, quam omnibus nobis, qui vehebamur eadem triremi", the stone appeared to fall plumb, to him and to all of us who were carried in the same galley; seen from the other galley, standing still, "apparuisset describere expositae curvae dimidium", it would have appeared to describe half of the curve set out.[@gassendi1642motu, 16] The verbs are the record's grammar: the plumb fall was seen, by Gassendi among others aboard, and the half-curve from the still galley is inferred, in the conditional. The letter, in the pages read, gives no height of the mast, no speed of the galley and no measure of where the stone struck; its result is the one Salviati predicted, a stone at the foot of the mast, at the precision of an eye on a moving deck.

### One motion from two frames

Salviati's cause, a motion "common to all the things", becomes a calculation once each observer has a frame. Let S be the frame of the shore: its origin O a mark on the shore, x along the ship's course and y up. Let S′ be the frame of the deck: its origin O′ the foot of the mast, its axes parallel to those of S. The ship moves at a constant velocity u, and O′ passes O at t = 0, so on each axis the motion of O′ is the uniform motion of {{ref:ch:2}} and its position in S is u t. A body at a place P has the position x from O and x′ from O′. By {{ref:sec:vectors}}, the step from O to P is the step from O to O′ followed by the step from O′ to P, so x = u t + x′ ({{ref:fig:frames}}), and

x′ = x − u t,  t′ = t.  {#eq:galilean}

The second equation is a separate statement, and it is an assumption. It says the two observers read one clock, or two clocks that agreed once and go on agreeing however each is carried; the deck's time of an event is the shore's. Every number so far in this book has used it, and nothing in the kinematics proves it. It is the assumption of *absolute time*{{index:absolute time}}, and {{ref:part:IX}} shows it failing at speeds near that of light. Equation {{num:eq:galilean}} with its clock is the *Galilean transformation*{{index:Galilean transformation}}.

Differentiate x′ with respect to t′, which is t. In the fixed frame the derivative of a vector is taken one component at a time ({{ref:sec:path}}), and on each component the rules of {{ref:ch:2}} apply: the derivative of a difference is the difference of the derivatives, and the derivative of u t, a constant times t, is u. So v′ = v − u. Differentiate again: u is constant, its derivative is 0, and

v′ = v − u,  a′ = a.  {#eq:velocity-addition}

Velocities differ between the frames by the frame's velocity; accelerations are the same in both. Two more quantities are the same in both. The separation of two bodies, x₁′ − x₂′ = (x₁ − u t) − (x₂ − u t) = x₁ − x₂, has no u in it: it is a displacement, and a displacement needs no origin ({{ref:sec:vectors}}). Its length, and so every distance between bodies, is then the same in both frames, and so is every interval of time, by the one clock. Where a velocity is known as a range, the deck's velocity is a difference of two ranges, and its radius is the sum of their radii ({{ref:sec:1/ranges}}); the ship's own uncertainty enters every velocity read on deck, and none of the accelerations.

From these follows the principle Salviati states. A law of motion that speaks only of accelerations, of the separations of bodies, of intervals of time and of differences of velocities reads the same in S′ as in S, because each of those quantities has the same value in both. Each effect in Salviati's list is a statement of that kind: where a drop strikes, measured from the vessel, is a separation; how far a jump carries on the floor is a separation; the effort of a throw to a friend at a given distance is fixed by the velocity relative to the friend. None of them contains u, and no reading of them can return it. This is the *principle of relativity*{{index:relativity, principle of}}: of two frames moving steadily relative to each other, no experiment of mechanics tells which is moving. The open deck fits it as well. The air's resistance depends on a body's velocity relative to the air, a difference of velocities, and on deck the air keeps the shore's velocity while the cabin's air keeps the ship's; the smoke falls astern on deck because the air there is a body moving relative to the ship, and below decks it is not.

The independence of the two motions, {{ref:sec:independence}}, is this principle applied to a fall. Seen from a frame moving along with the rolled ball's speed, the rolled ball has no velocity along and falls as a ball let go from rest; equation {{num:eq:galilean}} carries that fall back to the floor's frame, where x = u t + x′ is the rolled ball's uniform motion along and y = y′ its fall.

::: example mast-two-frames The stone from the mast, from the shore and from the deck
The task is to find where a stone let go from the top of a 20 m mast lands, on a ship sailing at 5 m/s, in the frame of the shore and in the frame of the deck, and where it would land if it lost the ship's velocity on release, as Simplicio held.

In S the stone starts at (0, 20) m with the ship's velocity (5, 0) m/s, and a = (0, −$g_R$). Its height is y = 20 − ½ $g_R$ t², which is 0 at t = √(40/$g_R$) = {{eval:ch01.written(ch03.mast_numbers()[0])}}. In that time the stone has gone 5 t = {{eval:ch01.written(ch03.mast_numbers()[1])}} along the shore, and the foot of the mast, moving at 5 m/s from the origin, has gone the same distance: the stone lands at the foot. In S′, x′ = x − 5t = 5t − 5t = 0 at every moment and y′ = y: the stone falls straight down beside the mast, the fall of a stone from a mast at rest ({{ref:fig:mast}}).

Simplicio's stone starts in S with velocity (0, 0). It falls in the same time, since its motion up is the same, and lands at x = 0, while the foot has gone {{eval:number(ch03.mast_numbers()[1].value, 4)}} m: it strikes {{eval:number(ch03.mast_numbers()[1].value, 4)}} m astern. In S′ it moves aft at 5 m/s, its velocity (0, 0) − (5, 0). On Sagredo's own figures of {{ref:sec:two-motions}}, a fall of two beats while the ship goes twenty braccia, Simplicio's stone would strike twenty braccia astern, 11.0 to 11.7 m. A sailor could then measure the ship's speed with a stone and a tape, as the distance astern over the time of the fall, and one frame would be singled out from all the others: the frame in which stones fall at the foot of the mast.
:::

::: figure mast
{{svg:ch03.mast}}
A stone let go from the top of a 20 m mast on a ship sailing at 5 m/s, under the Earth's pull $g_R$, lands at the foot of the mast. Left: from the shore the stone follows a semi-parabola and lands at the foot of the mast, which has moved {{eval:number(ch03.mast_numbers()[1].value, 4)}} m in the {{eval:number(ch03.mast_numbers()[0].value, 5)}} s of the fall; the ring marks where Simplicio's stone, which loses the ship's velocity, would land. Right: from the deck the same stone falls straight down beside the mast, and the ring lies the same distance astern.
:::

::: example lob-two-frames A lob on a train, from the train and from the platform
The task is to follow a ball lobbed at (4, 4.91) m/s, measured on a train running at a steady 30 m/s, to a catcher standing 4 m ahead on the train, in the train's frame and in the platform's, under $g_R$.

In the train's frame S′ the throw is a lob from the origin, x′ = (4 t, 4.91 t − ½ $g_R$ t²). It is back at hand height when 4.91 = ½ $g_R$ t, at t = 2 × 4.91/$g_R$ = {{eval:ch01.written(ch03.lob()[0])}}, and then 4 t = {{eval:ch01.written(ch03.lob()[2])}} ahead: in the catcher's hands, short by {{eval:number((4 - ch03.lob()[2].value) * 1000, 2)}} mm because 4.91 m/s is a little less than half of $g_R$ × 1 s.

In the platform's frame S, equation {{num:eq:velocity-addition}} read backwards gives the ball's velocity, v = v′ + u = (34, 4.91) m/s. The motion up is the same, so the time is the same, and the ball comes down {{eval:ch01.written(ch03.lob()[1])}} along the track. The catcher started 4 m ahead and has moved 30 m/s for the same time, so the gap between ball and catcher is 34 t − (4 + 30 t) = 4 t − 4, the same number as on the train: a separation, the same in both frames. {{ref:fig:frames}} draws the ball at 0.6 s, x = u t + x′, and the whole flight in both frames: a lob of 4 m over the train and a flat curve of 34 m over the track, one motion.
:::

::: figure frames
{{svg:ch03.galilean_frames}}
One motion from two frames. Above: 0.6 s after the throw, the ball's position from the platform's origin O, x, is the train's origin O′'s displacement u t followed by the ball's position from O′, x′, tip to tail. Below: the whole flight of the lob, over the track (dashed, 34 m) and over the train (solid, 4 m); the two curves are one motion. Computed from the calculator under $g_R$; heights are drawn on a larger scale than distances.
:::

::: sim
`relative_velocity` and `relative_position` in `physics/kinematics/vector_closed_form.py` subtract one body's velocity and place from another's (A1.13), and `readings.relative` reads them out in the sandbox. [A stone from the masthead of a moving ship](preset:STONE_FROM_THE_MAST) runs the stone under $g_R$, stepped every millisecond: the landing is noticed in the window 2.019 ± 0.0011 s, which holds the calculator's 2.01823 s, and the run stops on that landing, at 2.019 s, with the stone and the mast's foot both at x = 10.095 m. [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN) throws the lob on a train at 30 m/s and on a platform, each ball given the round (0, −9.82) m/s² for the pull; at 0.5 s both balls are 1.22995 ± 0.0025 m up, the train's ball at 17 m and its thrower at 15 m, 2 m ahead as the platform's ball is 2 m from its thrower; both catches are noticed in the window 1 ± 0.0011 s, the train's at 34 m along the track and the platform's at 4 m. [Galileo's cabin](preset:GALILEOS_SHIP_CABIN) makes Salviati's jump: two jumps of ±2 m/s on a deck moving at 5 m/s carry 5.6 m and 2.4 m over the water in 0.8 s, and +1.6 m and −1.6 m over the deck. [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN) fires a ball at (−25, 9.82) m/s from a train at 25 m/s, under the same round 9.82 m/s²: over the track the ball goes straight up and down, its x 0 m at every reading while the cannon moves on 25 m each second, and it lands in the window 2.001 ± 0.0021 s. [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART) throws a ball straight up at 9.8 m/s from a cart at 2 m/s under $g_R$; it comes down in the window 1.99625 ± 0.00076 s at 3.993 m along, where the cart is.
:::

{{ref:fig:mast-applet}} lets the reader set the ship's speed.

::: figure mast-applet
{{applet:tier1.mast}}
The stone let fall from a 20 m mast on a moving ship, under $g_R$, seen from the shore and from the deck; change the ship's speed and the stone still lands at the foot of the mast.
:::

### Where the sum of velocities fails

Equation {{num:eq:velocity-addition}} adds velocities without limit: a ball thrown forward at v on a train at u moves at u + v over the track, however large both are. Measurements of light, and the theory built on them in {{ref:part:IX}}, replace the sum along one line by (u + v)/(1 + uv/c²), with c = 299 792 458 m/s the speed of light. The two agree when uv/c² is small. For the lob's 4 m/s on the train's 30 m/s, uv/c² = {{eval:number(ch03.light_speed_correction()[1] * 1e15, 4)}} × 10⁻¹⁵, and the corrected speed over the track is less than 34 m/s by {{eval:number(ch03.light_speed_correction()[0] * 1e14, 3)}} × 10⁻¹⁴ m/s. That is about six units of the last place of the binary64 number 34, whose spacing there is 2⁻⁴⁷ m/s = 7.1 × 10⁻¹⁵ m/s, so a computation in binary64 can see it; a measurement would have to fix the ball's speed to one part in 10¹⁵ to see it. At the speeds of ships and trains the sum is right to every figure any experiment of mechanics could read, which is why the cabin could not tell the old law from the new one.

::: sim
[Speeds that do not add](preset:SPEEDS_THAT_DO_NOT_ADD) bends A1.13 to a world whose limiting speed is 100 m/s and runs four ships, two at 60 m/s and two at 6 m/s, meeting head on. Each moves as in our world, 120 m in 2 s for the fast ones; what changes is the reading of one from another. Ship A seen from ship B moves at {{eval:ch01.written(ch03.bent_reading("60", "-60"))}}, against the sum's 120 m/s, and ship C seen from D at {{eval:ch01.written(ch03.bent_reading("6", "-6"))}}, against 12 m/s; a ship given 100 m/s is refused (A13.4).
:::

## The edge of relativity: an accelerating frame {#sec:accelerating}

Salviati's cabin carries a condition in its parenthesis, "pur che il moto sia vniforme, e non fluttuante in quà, e in là", and the condition marks where the principle ends. Two days later in the *Dialogue* Salviati crosses it on purpose. To show what a vessel's unsteady motion does to what it carries, he takes "vna di queste Barche, le quali continuamente vengono da Lizza fusina piene d'acqua dolce per vso della Città", one of those barges that come continually from Lizza Fusina full of fresh water for the use of the city, Venice.{{index:Galilei, Galileo!water barge}} Let such a barge cross the lagoon at a moderate speed, carrying its water calmly, and then be "notabilmente ritardata", noticeably slowed, by running aground or by some other obstacle: "non perciò l'acqua contenuta perderà al pari della Barca l'impeto già concepito; ma conseruandoselo scorrerà auanti verso la prua; doue notabilmente si alzerà, abbassandosi dalla poppa". The water will not lose the impetus it had already taken on as the barge loses it; it keeps it, runs forward toward the prow and rises there, sinking at the stern. Let the barge instead be given a notable increase of speed, and the water, "restando nella sua lentezza", staying in its slowness, "rimarrà indietro", stays behind and rises at the stern. "Questo effetto è indubitato, e chiaro, e puossi a tutte l'hore esperimentare": the effect is certain and clear, and it can be tried at any hour.[@galileo1632dialogo, 418] (The translations of this passage are made here from the first edition's page.) Salviati brings the barge as a model of the Mediterranean, carried unequally by the Earth's two motions, which was his cause of the tides.

As a record the passage is of the cabin's kind: an outcome claimed for an everyday event, with no speed, no slowing and no rise of the water given. It differs from the cabin in its outcome. In the steady ship nothing showed the motion; in the barge that slows, the water shows it, and shows which way the speed changed. Salviati's word for what the water keeps, its *impeto*, is the velocity it had: each part of the water goes on as it was going, and it is the barge that changes.

### The rule for an accelerating frame

Let the origin O′ of a frame S′ move along any path X(t) in the frame S, with its axes kept parallel to those of S. The step from O to a body's place is the step from O to O′ followed by the step from O′ to the place, as in {{ref:sec:ship}}, so x = X(t) + x′, and with the one clock of absolute time,

x′ = x − X(t),  t′ = t.  {#eq:moving-origin}

Differentiate with respect to t, component by component in the fixed axes ({{ref:sec:path}}): the derivative of a difference is the difference of the derivatives. Write V = dX/dt for the velocity of O′ and A = dV/dt for its acceleration. Then v′ = v − V, and differentiating again,

a′ = a − A.  {#eq:accelerating-frame}

The Galilean transformation of {{ref:sec:ship}} is the case X = u t, in which V = u and A = 0, and the accelerations agree. When A is not zero they disagree, and they disagree by the same vector A for every body in the frame, whatever its place, its velocity or what it is made of. Separations still need no origin, x₁′ − x₂′ = x₁ − x₂, and intervals of time are still the same; what an accelerating frame changes is the acceleration of everything in it. For a constant A and a frame whose origin passes O at t = 0 with velocity u, the motion of O′ is the law of squares of {{ref:ch:2}} along each axis, X(t) = u t + ½ A t².

Read the barge by equation {{num:eq:accelerating-frame}}. While a part of the water is not held by the hull, its velocity over the lagoon goes on unchanged, a = 0 along the barge; the barge slows, so its acceleration A points aft; in the barge's frame that part of the water has a′ = −A, toward the prow. The water runs forward because nothing pushes it.

The cabin of {{ref:sec:ship}} now becomes an instrument. Let the ship slow at a steady rate b, so that A = (−b, 0), and let a drop leave the bottle at rest on the deck, a height h above the vessel. In the deck's frame the drop's acceleration is a′ = (0, −$g_R$) − (−b, 0) = (b, −$g_R$). The motion up is unchanged, so the drop reaches the vessel's level in T = √(2h/$g_R$), the time of {{ref:sec:ship}}; along the deck it moves forward by ½ b T², so it strikes the deck ahead of the vessel by

d = ½ b T² = b h / $g_R$.  {#eq:braking-drop}

The ship's speed is absent from the result: the drop reads the ship's acceleration and is blind to its velocity, as Salviati's list requires. Read backwards, b = $g_R$ d / h, and a bottle, a vessel and a rule measure how hard the ship slows. With the cabin's 1.5 m of {{ref:sec:ship}} and a braking of 0.5 m/s², both chosen, the calculator gives the fall in {{eval:ch01.written(ch03.braking_drop()[0])}} and the drop ahead of the vessel by {{eval:ch01.written(ch03.braking_drop()[1])}}, a drop that misses a narrow-mouthed vessel. The same number comes from the shore, where the drop moves at the ship's 3 m/s from the start and the vessel slows beneath it: the difference of the two places at landing is {{eval:ch01.written(ch03.braking_drop()[2])}}, and equation {{num:eq:braking-drop}} gives {{eval:ch01.written(ch03.braking_drop()[3])}} ({{ref:fig:braking}}). The three agree within their ranges. A passenger who watched the drops would tell a ship that slows from one that sails steadily, as Galileo's water tells it in the barge.

::: figure braking
{{svg:ch03.braking_drop_figure}}
The cabin's drop on a ship slowing at 0.5 m/s². Left: from the deck the drop falls from the bottle along a curve (solid) and lands forward of the vessel; the dashed line is its fall on a steady ship, straight into the vessel. Right: the distance ahead, b h/$g_R$, against the braking b for the 1.5 m fall, a straight line through 0 for a steady ship. The height and the braking are chosen; Salviati's barge gives neither.
:::

::: example two-trains One ball, two trains
The task is to follow a ball tossed straight up at 4.91 m/s, measured beside the track, by a thrower on a train at a steady 10 m/s and by a thrower on a second train that passes the same place at 10 m/s while speeding up at 2 m/s², the ball released at the moment both hands pass; and to say where it comes down in each train's frame. The ball keeps the 10 m/s along the track that the hands had at the release, so over the track it starts with velocity (10, 4.91) m/s, under (0, −$g_R$).

On the platform, the ball is back at hand height when 4.91 t − ½ $g_R$ t² = 0, at T = {{eval:ch01.written(ch03.two_trains_numbers()["T"])}}, and then at x = 10 T = {{eval:ch01.written(ch03.two_trains_numbers()["ball"])}}. The steady thrower is at 10 T, the same place: the ball comes down in the hand. The speeding thrower is at X = 10 T + ½ × 2 × T² = {{eval:ch01.written(ch03.two_trains_numbers()["speeding"])}}.

In the steady train's frame, A = 0: the ball goes straight up and down, the fall of {{ref:sec:ship}}. In the speeding train's frame, equation {{num:eq:accelerating-frame}} gives a′ = (0, −$g_R$) − (2, 0) = (−2, −$g_R$) m/s²: the ball starts at rest along the train and moves backwards with a steady 2 m/s², coming down at x′ = −½ × 2 × T², which is {{eval:ch01.written(ch03.two_trains_numbers()["gap"])}}, the difference x − X of the platform's numbers ({{ref:fig:trains}}). A passenger who reads only the speeding train sees a ball pushed toward the rear by nothing in the train.

On a train braking at 3 m/s², the same toss comes down at x′ = +½ × 3 × T² = {{eval:ch01.written(ch03.two_trains_numbers("-3")["gap"])}}, ahead of the hand, as the barge's water runs to the prow.
:::

::: figure trains
{{svg:ch03.two_trains}}
One toss seen from the platform, from a steady train and from a speeding one, under $g_R$. Above: over the track the ball (black) follows a parabola to 10 m; the steady thrower (dots below the axis) keeps pace with it, and the speeding thrower (dots above) pulls ahead, by about 1 m at the landing. Below left: in the steady train the ball goes straight up and comes down in the hand. Below right: in the speeding train the same ball curves back with the acceleration (−2, −$g_R$) m/s² and comes down behind the hand (ring). Heights are drawn on a larger scale than distances.
:::

### What kinematics cannot decide

The rule of equation {{num:eq:accelerating-frame}} runs both ways. From the speeding train, the platform, the steady train and every thrower on them accelerate at −A, backwards at 2 m/s²; the ball has (−2, −$g_R$) m/s²; and the speeding passenger can describe all of it in the speeding frame's terms without contradiction. Nothing in the rules of this chapter says that the platform's description, in which the ball's acceleration is (0, −$g_R$), is the right one and the speeding train's is wrong. In the speeding train every free body acquires the same extra −A, whatever it is, which is also how the Earth's pull acts on bodies: a passenger who tosses balls in a closed carriage could take the train for steady and the pull for one tilted back by arctan(2/$g_R$), {{eval:number(ch03.apparent_tilt(), 3)}}°. Which frames are the steady ones, the frames in which a ball's acceleration comes from something acting on it, is a question about causes. {{ref:ch:4}} answers it with Newton's first law, which singles out the *inertial frames*{{index:inertial frame}} as those in which a body left alone keeps its velocity, and {{ref:part:X}} returns to the likeness between an accelerating frame and a pull.

::: sim
`relative_position` and `relative_velocity` in `physics/kinematics/vector_closed_form.py` read one body from another, and `python tools/run_preset.py KEY --frame BODY` reads a run's events in a body's frame. [One ball, two trains](preset:ONE_BALL_TWO_TRAINS) makes the toss with the round (0, −9.82) m/s² for the pull, stepped every millisecond. The ball's return to hand height is noticed in the window 1.001 ± 0.0021 s; at that step the ball is at x = 10.01 ± 8.1 × 10⁻¹³ m, the steady thrower at 10.01 m, and the speeding thrower at 11.011 ± 0.0011 m, so in the speeding frame the ball is 1.001 ± 0.0011 m behind the hand. At 0.5 s the ball is 1.22995 ± 0.0025 m up and the speeding thrower 5.2495 ± 0.00051 m along, against the calculator's 5.25 m.
:::

## The measure of length {#sec:metric}

Every length so far was measured by Pythagoras's rule of {{ref:sec:length}}, and the rule is far older than the Greek geometers who proved it. A small round tablet of clay in the Yale Babylonian Collection, catalogued as YBC 7289{{index:YBC 7289}}{{experiment:ybc7289-diagonal}}, carries it in numbers. The Cuneiform Digital Library Initiative dates it to the Old Babylonian period, about 1900 to 1600 BC, and records its place of finding as unknown. On its face a scribe drew a square with both its diagonals and wrote three numbers: 30 beside one side, a number of four places along a diagonal, and a number of three places below it ({{ref:fig:ybc}}). The back holds what the catalogue calls a "possibly erased exercise with right triangle".[@cdli-p255048]

The scribe wrote numbers by place in base sixty, each place a count from 0 to 59, and wrote no mark where the whole part of a number ends. The catalogue transliterates the three numbers place by place as 30, 1.24.51.10 and 42.25.35. In the modern notation a semicolon is put where the whole part is taken to end and commas between the other places, so that the number along the diagonal, read with its first place as units, is 1;24,51,10, and its value is

1;24,51,10 = 1 + 24/60 + 51/60² + 10/60³.  {#eq:sexagesimal}

Each place is worth a sixtieth of the place before it, as each decimal place is worth a tenth. Which place holds the units the tablet does not say, and the reading has to be chosen; the arithmetic below shows which choices make sense of the three numbers together.

::: figure ybc
{{svg:ch03.ybc_tablet}}
YBC 7289 and its ratio. Left: the face of the tablet as a schematic, the circle its outline, with the square, its two diagonals and its three numbers written in modern notation where the tablet carries them; the cuneiform signs and the tablet's proportions are not reproduced. Right: the number line near √2, magnified about four hundred thousand times. The shaded band is the range that 1;24,51,10 stands for, half a unit of its last place either side; √2 lies inside it, a quarter of the way from its middle to its upper end; the dashed mark is 577/408, which the averaging rule of this section reaches from 3/2 in two steps.
:::

::: example ybc-numbers The tablet's numbers, reduced
The task is to turn the tablet's two long numbers into fractions and decimals, to find what they are of, and to say how close each lies to it.

Write equation {{num:eq:sexagesimal}} over the common denominator 60³ = 216 000: the numerator is 216 000 + 24 × 3600 + 51 × 60 + 10 = 305 470, so 1;24,51,10 = 305 470/216 000 = {{eval:ch03.ybc_numbers()["numerator"]}}/{{eval:ch03.ybc_numbers()["denominator"]}}, which is {{eval:number(ch03.ybc_numbers()["ratio_float"], 10)}} in decimal. Its square is 933 119 209/466 560 000, short of 2 by {{eval:ch03.ybc_numbers()["square_short"].numerator}}/{{eval:ch03.ybc_numbers()["square_short"].denominator}}, about 1.7 × 10⁻⁶. The number along the diagonal is a value of √2, the diagonal of a square whose side is 1.

Multiply it by the 30 beside the side, place by place from the last, carrying sixties as a decimal multiplication carries tens: 30 × 10 = 300 = 5 × 60, which writes 0 and carries 5; 30 × 51 + 5 = 1535 = 25 × 60 + 35, which writes 35 and carries 25; 30 × 24 + 25 = 745 = 12 × 60 + 25, which writes 25 and carries 12; 30 × 1 + 12 = 42. The product is 42;25,35 exactly, the number below the diagonal. So the tablet reads: the side is 30, the diagonal is 30 times 1;24,51,10, which is 42;25,35. The same digits fit a second reading, with the side 0;30, a half, and the diagonal 0;42,25,35, which is half of 1;24,51,10 and so a value of 1/√2: the catalogue's note on the third number, "1.24.51.10 /2 = 42.25.35", reads it that way.[@cdli-p255048] The tablet cannot decide between the two, and the arithmetic is the same in both.

A number written to a last place stands for every number within half a unit of that place, as a decimal reading does ({{ref:sec:1/ranges}}). The last place of 1;24,51,10 is worth 1/216 000, and half of it is {{eval:number(ch03.ybc_numbers()["half_unit"], 3)}}. √2 exceeds the tablet's value by {{eval:number(ch03.ybc_numbers()["root_minus_ratio"], 3)}}, {{eval:number(ch03.ybc_numbers()["share_of_half_unit"], 2)}} of the half unit, so √2 lies within the range the figure stands for. The last place of 42;25,35 is worth 1/3600, half of it {{eval:number(ch03.ybc_numbers()["diagonal_half_unit"], 3)}}, and 30√2 exceeds the tablet's 42;25,35 by {{eval:number(ch03.ybc_numbers()["diagonal_error"], 3)}}, inside it again. Read as data whose last place is uniformly in doubt, each figure carries the standard uncertainty of half its last unit over √3 ({{ref:ch:1}}), and the two separations from Pythagoras's rule are {{eval:number(ch03.ybc_verdicts()[0][0], 2)}}σ and {{eval:number(ch03.ybc_verdicts()[1][0], 2)}}σ: both agree.

The digits of √2 itself in base sixty, computed exactly from the whole square root of 2 × 60¹², are {{eval:ch03.written_sexagesimal(ch03.ybc_numbers()["root_digits"])}}, …. The tablet's number is √2 cut after its third place; the fourth place, 7, is less than half of sixty, so rounding at the third place gives the same digits.
:::

The tablet records a computation. A scribe who laid a cord along the diagonal of a square drawn on clay could not have read it to its last place, one part in three hundred thousand of the diagonal; the places come from arithmetic, and the arithmetic is the rule that the diagonal of a square is its side times √2, which is Pythagoras's theorem for the square: d² = s² + s² = 2s².

How the scribe found 1;24,51,10 the tablet does not say. One method reaches it in two steps from a rough start, and it is worth knowing for its own sake, since it is the fastest of the simple ways to take a square root and it bounds its own error. If x is a guess for √2 that is too large, 2/x is too small, since their product is 2; their average

x′ = ½ (x + 2/x)  {#eq:heron}

lies between them. How much closer it lies is a line of algebra: x′ − √2 = (x² − 2√2 x + 2)/(2x) = (x − √2)²/(2x). The error of the new guess is the square of the old one divided by 2x. It is never negative, so every guess after the first lies above √2; and the number of correct places roughly doubles at each step. From 3/2, which is 1;30, the step gives 17/12, which is 1;25, then 577/408, whose sexagesimal digits are {{eval:ch03.written_sexagesimal(ch03.heron_steps()[2][2])}}, …, and then 665 857/470 832, whose digits begin {{eval:ch03.written_sexagesimal(ch03.heron_steps()[3][2])}}. The squares of the four exceed 2 by 1/4, 1/144, {{eval:"1/" + str(ch03.heron_steps()[2][1].denominator)}} and {{eval:"1/" + str(ch03.heron_steps()[3][1].denominator)}}. Cut after three places, 577/408 gives the tablet's 1;24,51,10; rounded at three places it would give 1;24,51,11. The third step gives 1;24,51,10 whether cut or rounded, and so does √2 itself. The digits alone do not reveal which route the scribe took, and this book does not claim one.

### Other ways to measure a length

The tablet's diagonal is 30√2 because the length of a step is Pythagoras's. The rule is a choice about space, and space could be measured otherwise. Three properties are what the arguments of this chapter have used of a length: it is positive for every step but the step of no length, which has length 0; scaling a step by k scales its length by |k|; and the length of a sum is at most the sum of the lengths, the triangle inequality of equation {{num:eq:triangle}}. Any rule that gives each displacement a number with these three properties is a *norm*{{index:norm}}, and the distance between two places is the norm of the step between them.

Two other norms are in common use. The *taxicab* or Manhattan length measures a step by the walk along a grid of streets, |d₁| + |d₂|; the largest-component length measures it by max(|d₁|, |d₂|). Both are norms: the first two properties are plain, and the triangle inequality holds for each because it holds for each component, |a₁ + b₁| ≤ |a₁| + |b₁| by {{ref:ch:1}}, and sums and maxima of the two sides keep the order. The tablet's square of side 30 has a diagonal of 30√2 by Pythagoras, 60 by taxicab and 30 by its largest component; the walk of equation {{num:eq:sum}} is 5 m, 7 m and 4 m.

The three differ in the set of places one unit from the origin ({{ref:fig:metrics}}): a circle under Pythagoras, a square standing on a corner under the taxicab length, and a square on its side under the largest component. A displacement of fixed Euclidean length turned about the origin keeps its Euclidean length and changes the other two.

::: example turned A 5 m step, turned
The task is to turn a displacement of 5 m along the first axis through 30° and 45°, and to measure it each time by the three norms.

Turned through an angle α, the step has components (5 cos α, 5 sin α) m. At 30° these are (4.330, 2.5) m, and the three lengths are √(4.330² + 2.5²) = 5 m, 4.330 + 2.5 = 6.830 m and 4.330 m; at 45° they are (3.536, 3.536) m, and the lengths are 5 m, 7.071 m and 3.536 m. The calculator, with the sines of {{ref:sec:ranges-table}} and their ranges, gives at 30° {{eval:ch01.written(ch03.turned_lengths()[1][1], ".6g")}}, {{eval:ch01.written(ch03.turned_lengths()[1][2], ".6g")}} and {{eval:ch01.written(ch03.turned_lengths()[1][3], ".6g")}}, and at 45° {{eval:ch01.written(ch03.turned_lengths()[2][1], ".6g")}}, {{eval:ch01.written(ch03.turned_lengths()[2][2], ".6g")}} and {{eval:ch01.written(ch03.turned_lengths()[2][3], ".6g")}}. Only the first is the same at every angle ({{ref:fig:metrics}}, right).
:::

::: figure metrics
{{svg:ch03.metrics}}
Only the Euclidean length of a displacement stays the same when the displacement is turned. Left: the places 1 m from the origin under the Euclidean metric (the circle), the taxicab metric (the square on its corner) and the largest-component metric (the square on its side). Right: the length of a displacement of 5 m, by Pythagoras, turned through 0° to 90°, under each metric: 5 m throughout, 5 to 7.07 m, and 5 to 3.54 m, computed for the turned vector at every 2°.
:::

The Euclidean length keeps its value for a reason a line of algebra shows. Turning the plane through α carries the unit step along the first axis to (cos α, sin α) and the unit step along the second to (−sin α, cos α), a quarter turn on from it. A displacement d = d₁ (1, 0) + d₂ (0, 1) is carried to d₁ (cos α, sin α) + d₂ (−sin α, cos α) = (d₁ cos α − d₂ sin α, d₁ sin α + d₂ cos α), and the sum of the squares of its new components is

(d₁ cos α − d₂ sin α)² + (d₁ sin α + d₂ cos α)² = (d₁² + d₂²)(cos² α + sin² α) = d₁² + d₂²,  {#eq:rotation-invariant}

the cross terms −2 d₁ d₂ cos α sin α and +2 d₁ d₂ sin α cos α cancelling. The taxicab length of (5, 0) m turned through 45° is |5 cos 45°| + |5 sin 45°| = 7.07 m, and no such cancellation saves it.

The converse holds as well, and it says how special Pythagoras's rule is. Suppose a norm N gives a step the same length however the step is turned. Any step d of Euclidean length |d| can be turned onto the first axis, where it becomes |d| (1, 0); so N(d) = N(|d| (1, 0)) = |d| N((1, 0)), by the scaling property. The norm is the Euclidean length times the fixed number N((1, 0)), which is a choice of unit. Among all ways of measuring length that are the same in every direction, Pythagoras's is the only one, up to the unit. A space measured by the taxicab length has preferred directions, its axes, and a law stated with lengths, a pull that weakens with distance or a limit on speed, reads differently along an axis and across it.[@krause1986taxicab]

### The dot product, and the angle

The Euclidean length brings a second quantity with it. Expanding |a + b|² for two steps a and b in a plane, as in {{ref:sec:length}},

|a + b|² = |a|² + |b|² + 2 a · b,  a · b = a₁ b₁ + a₂ b₂,  {#eq:dot}

and in space a · b has a third term a₃ b₃. The number a · b is the {{define:dot product}} of a and b. Equation {{num:eq:dot}} writes it with lengths alone, a · b = ½ (|a + b|² − |a|² − |b|²), and lengths are unchanged by turning, so the dot product is too. Turn the pair until a lies along the first axis, a = |a| (1, 0), and let θ be the angle from a to b, so that b = |b| (cos θ, sin θ). Then

a · b = |a| |b| cos θ.  {#eq:dot-angle}

Two steps are at right angles when their dot product is zero, and the component of a along a unit vector û is a · û, the length of a times the cosine of the angle between them. The 3 cubits down and 4 along of Galileo's figure ({{ref:fig:fig114}}) have the dot product 3 × 0 + 0 × 4 = 0 in a frame along the two motions, which is the right angle his rule needs.

For a = (4, 1) m and b = (1, 3) m, a · b = 4 × 1 + 1 × 3 = {{eval:number(ch03.dot_numbers()["dot"], 3)}} m², |a| = √17 m and |b| = √10 m, so cos θ = 7/√170 and θ = {{eval:number(ch03.dot_numbers()["angle"], 4)}}°; the component of b along a is 7/√17 = {{eval:number(ch03.dot_numbers()["along"], 4)}} m, the foot of the perpendicular dropped from b's tip onto the line of a ({{ref:fig:dot}}, left).

::: figure dot
{{svg:ch03.dot_parallelogram}}
The dot product and the parallelogram law on one pair of steps, a = (4, 1) m and b = (1, 3) m. Left: the two from one tail, the angle θ between them, and the component of b along a, the thick segment from the tail to the foot of the dashed perpendicular; its length times |a| is a · b = 7 m². Right: the parallelogram on a and b; its diagonals are a + b, from the common tail, and a − b, from the tip of b to the tip of a, and the squares of their lengths, 41 m² and 13 m², add to 54 m², twice the sum of the squares of the sides.
:::

The taxicab length has no dot product. Any length that comes from a dot product obeys the *parallelogram law*, found by adding equation {{num:eq:dot}} to the same equation for a − b:

|a + b|² + |a − b|² = 2 |a|² + 2 |b|².  {#eq:parallelogram}

For the pair of {{ref:fig:dot}} the left side is {{eval:number(ch03.dot_numbers()["sum_sq"], 3)}} m² + {{eval:number(ch03.dot_numbers()["diff_sq"], 3)}} m² = {{eval:number(ch03.dot_numbers()["sum_sq"] + ch03.dot_numbers()["diff_sq"], 3)}} m² and the right side 2 × 17 m² + 2 × 10 m² = {{eval:number(ch03.dot_numbers()["right"], 3)}} m². For a = (1, 0) m and b = (0, 1) m the left side is {{eval:number(ch03.parallelogram_check()["Euclidean"][0], 3)}} m² and the right side {{eval:number(ch03.parallelogram_check()["Euclidean"][1], 3)}} m² by Pythagoras; by taxicab the left side is {{eval:number(ch03.parallelogram_check()["taxicab"][0], 3)}} m² against {{eval:number(ch03.parallelogram_check()["taxicab"][1], 3)}} m², and by the largest component {{eval:number(ch03.parallelogram_check()["largest component"][0], 3)}} m² against {{eval:number(ch03.parallelogram_check()["largest component"][1], 3)}} m². No dot product gives either of the other two norms, and in a world measured by them the angle between two steps cannot be read from lengths.

### What the measure changes

The kinematics of this chapter survives any of the three norms. The law of {{ref:sec:independence}} is a statement about each axis separately, and the projectile's time of flight and range along the ground use no length at all. What the norm changes is every statement about a size. A launch at (14.14, 14.14) m/s has the speed 20 m/s by Pythagoras, 28.28 m/s by taxicab and 14.14 m/s by its largest component. Asked for the farthest throw at a given speed S, the three answer alike in the angle and differently in the distance. The range is 2 $v_x$ $v_y$/g. With $v_x$² + $v_y$² = S² it is S² sin 2θ/g, greatest at 45°; with $v_x$ + $v_y$ = S it is greatest where the product $v_x$ $v_y$ of two numbers of fixed sum is greatest, at $v_x$ = $v_y$, again 45°; with the larger of the two equal to S, both are S at best, again 45°. Each norm is unchanged when the two axes are exchanged, so each puts its best throw on the diagonal. The greatest ranges at S = 20 m/s under 9.8 m/s² are S²/g = {{eval:number(ch03.best_range_by_norm()["euclidean"], 4)}} m, S²/(2g) = {{eval:number(ch03.best_range_by_norm()["taxicab"], 4)}} m and 2S²/g = {{eval:number(ch03.best_range_by_norm()["largest"], 4)}} m.

The difference matters most once a pull depends on distance. A moon run round a planet in taxicab space with its pull taken from an energy that depends on the taxicab distance keeps that energy and lets the quantity that measures its turning, the angular momentum of {{ref:ch:7}}, swing; with its pull taken along the line between the bodies it keeps the angular momentum and loses the energy. Space that is the same in every direction lets both be kept at once, and {{ref:part:VI}} takes up that link between a symmetry of space and a quantity kept.

::: sim
`Scene.set_metric` takes "euclidean", "manhattan" or "chebyshev" (A1.3), the measure of a distance; `Scene.bend` sets the norm of a velocity apart from it (A1.26). `Metric.length` in `mathematics/metric.py` draws the right panel of {{ref:fig:metrics}}; `ch03.ybc_numbers` works the tablet's arithmetic in exact fractions. [The diagonal of a square of side 30](preset:YBC_7289_DIAGONAL) reads the place (30, 30) m by Euclid's norm, 42.4264 m, against the record `simulation/datasets/ybc_7289.py`, read from the catalogue's transliteration: 1.41421 against the tablet's 1.41421 ± 1.34 × 10⁻⁶, 0.45σ, and 42.4264 against 42.4264 ± 8.02 × 10⁻⁵, 0.22σ. [Seven headings, three norms](preset:NORMS_AROUND_THE_CIRCLE) sends seven bodies out at 10 m/s on headings from 0° to 90°; at 1 s they stand on one circle of radius 10 m. [Two norms at once](preset:TWO_NORMS_AT_ONCE) bends the speed to taxicab and keeps the distance Euclidean: two bodies 50 m apart close at a relative speed that reads 14 m/s and meet at 5 ± 0.0011 s. [The taxicab circle](preset:TAXICAB_CIRCLE) sends a stone round the square of taxicab radius 10 m in 8 s, at a taxicab speed of 10 m/s on every side. [A taxicab orbit, its force a potential's gradient](preset:TAXICAB_ORBIT_BY_POTENTIAL) keeps the energy, and its saved run reports the angular momentum changing from the first step, 25.8346 kg m²/s at the start and 25.05 ± 8.3 kg m²/s at 73 s; [a taxicab orbit, its force a law](preset:TAXICAB_ORBIT_BY_FORCE) keeps the angular momentum, 25.8346 ± 0.026 kg m²/s at 73 s, and reports its force the gradient of no energy.
:::

## Which way round: the handedness of axes {#sec:handedness}

Two axes in a plane can be set out in two ways: the second a quarter turn counterclockwise from the first, or clockwise. Turning the plane keeps the sense, and so does sliding it; reflecting it in a line reverses it. A pair of axes drawn on a sheet of glass and seen from the other side has the other sense, so in space the sense of two axes is no property of the axes alone. Three axes in space can also be set out in two ways, and these no turning in space carries into each other. Curl the fingers of the right hand from the first axis x toward the second, y: if the thumb then points along the third, z, the axes are *right-handed*{{index:right-handed axes}}; if it points along −z, *left-handed*. {{ref:fig:handed}} draws a right-handed set and its image in a mirror. The mirror reverses the axis across it and keeps the other two, and the image is left-handed.

::: figure handed
{{svg:ch03.handed_axes}}
Right-handed axes and their image in a mirror. Left: x, y and z set out so that the fingers of the right hand curled from x to y leave the thumb along z, z pointing out of the page toward the reader. Right: the image in a mirror standing upright between the two sets; it reverses x and keeps y and z, and no rotation brings it onto the set on the left. The arrows of each axis carry the axis's name.
:::

The two classes can be told apart by a number. For three vectors a, b and c in space, let

D(a, b, c) = a₁ (b₂ c₃ − b₃ c₂) + a₂ (b₃ c₁ − b₁ c₃) + a₃ (b₁ c₂ − b₂ c₁).  {#eq:orientation}

D is the *orientation number* of the three, in the order given. For the three unit steps along the axes, (1, 0, 0), (0, 1, 0) and (0, 0, 1), only the last bracket survives and D = 1 × (1 × 1 − 0 × 0) = 1. Two properties make D the test of handedness.

A mirror reverses D. A mirror in the plane z = 0 changes the sign of every third component and keeps the others. Each of the six products in equation {{num:eq:orientation}} holds exactly one third component, so each changes sign, and D becomes −D. The same holds for a mirror in any of the three coordinate planes.

A turning keeps D. Collect the terms of equation {{num:eq:orientation}} by their third components:

D = a₃ (b₁ c₂ − b₂ c₁) + b₃ (c₁ a₂ − c₂ a₁) + c₃ (a₁ b₂ − a₂ b₁).

A turning about the z axis through α keeps every third component and turns the first two of each vector as in equation {{num:eq:rotation-invariant}}. Each bracket has the form p₁ q₂ − p₂ q₁ for two of the vectors, and that form keeps its value under the turning:

(p₁ cos α − p₂ sin α)(q₁ sin α + q₂ cos α) − (p₁ sin α + p₂ cos α)(q₁ cos α − q₂ sin α) = (p₁ q₂ − p₂ q₁)(cos² α + sin² α),

the terms in p₁ q₁ and p₂ q₂ cancelling. So D is unchanged by turning about z. Renaming the axes in a cycle, x to y, y to z and z to x, leaves equation {{num:eq:orientation}} as it was, so D is unchanged by turning about x and about y as well, and every turning of space can be made as three turnings about the axes in turn ({{ref:ch:10}}). The axes turned through 30° about z and then 40° about x have D = {{eval:ch01.written(ch03.axes_orientation()[2], ".6g")}}; their mirror image across the x-y plane has D = {{eval:ch01.written(ch03.axes_orientation()[1])}}. A right-handed set has D = +1 however it is turned, a left-handed one D = −1, and since a turning cannot change D, no turning carries one into the other.

### The rates of a sine and a cosine

The helix below, like the whirled stone and the rolling wheel of the next two sections, goes round a circle at a steady rate, and its place is written with a sine and a cosine of the time. Its velocity needs their rates of change, and these rest on one limit.

The first step is the rule for a sum of angles. The point at the angle s + h on a circle of radius 1 is the point at the angle s turned through h. Turning carries the unit step along the first axis to (cos h, sin h) and the unit step along the second to (−sin h, cos h), as in {{ref:sec:metric}}; so it carries (cos s, sin s) = cos s (1, 0) + sin s (0, 1) to cos s (cos h, sin h) + sin s (−sin h, cos h), and

cos(s + h) = cos s cos h − sin s sin h,  sin(s + h) = sin s cos h + cos s sin h.  {#eq:angle-sum}

With s = h = x/2, and cos² + sin² = 1 for a point on the circle of radius 1, the first gives cos x = cos²(x/2) − sin²(x/2) = 1 − 2 sin²(x/2), and the second sin x = 2 sin(x/2) cos(x/2), the rule {{ref:sec:parabola}} drew for 2θ.

The second step is a comparison of three areas ({{ref:fig:sine-bounds}}). Take an angle x between 0 and a quarter turn, in radians, at the centre O of a circle of radius 1. Let A = (1, 0) be where the angle starts, P = (cos x, sin x) where its arc ends, and Q = (1, tan x) where the line OP meets the tangent at A. The triangle OAP lies inside the sector OAP, which lies inside the triangle OAQ. The first has the base 1 and the height sin x, so its area is ½ sin x; the sector is the share x/(2π) of the whole disc, whose area is π, so its area is ½ x; the larger triangle has the base 1 and the height tan x. So

sin x < x < tan x,  0 < x < π/2.  {#eq:sine-bounds}

The first inequality gives sin x/x < 1. The second, with tan x = sin x/cos x and cos x > 0, gives cos x < sin x/x. And 1 − cos x = 2 sin²(x/2) < 2 (x/2)² = x²/2 by the first inequality at x/2. Together,

1 − x²/2 < cos x < sin x/x < 1,  {#eq:sine-squeeze}

and since sin(−x)/(−x) = sin x/x and cos(−x) = cos x, the same holds for x between −π/2 and 0. The two ends close on 1 as x shrinks, so the middle does: sin x/x tends to 1. At x = 0.1 the four numbers are {{eval:number(ch03.sine_quotients()[1][1].value, 6)}}, {{eval:number(ch03.sine_quotients()[1][2].value, 7)}}, {{eval:number(ch03.sine_quotients()[1][3].value, 7)}} and 1; at 0.01, {{eval:number(ch03.sine_quotients()[2][1].value, 8)}}, {{eval:number(ch03.sine_quotients()[2][2].value, 11)}}, {{eval:number(ch03.sine_quotients()[2][3].value, 10)}} and 1, each from the proven sines of {{ref:sec:ranges-table}} with a radius below 2 × 10⁻¹⁵. The same bound gives 0 ≤ (1 − cos x)/|x| < |x|/2, so (1 − cos x)/x tends to 0.

::: figure sine-bounds
{{svg:ch03.sine_bounds}}
Why sin x/x tends to 1. Left: on a circle of radius 1, the angle x = 0.7 rad at O; the triangle OAP, of area ½ sin x, lies inside the sector OAP, of area ½ x, which lies inside the triangle OAQ, of area ½ tan x; the heavy segments are sin x and tan x. Right: sin x/x (solid) held between cos x (dashed) and 1, with 1 − x²/2 (dotted) below cos x, from 0 to 1.5 rad; the three curves meet at 1 as x shrinks to 0.
:::

The rate of the sine at s is the limit of its difference quotient, which equation {{num:eq:angle-sum}} splits into two pieces whose limits are known:

[sin(s + h) − sin s]/h = cos s × (sin h/h) − sin s × (1 − cos h)/h,

which tends to cos s × 1 − sin s × 0 = cos s, by the rules for the limit of a sum and of a multiple ({{ref:sec:2/derivative}}). In the same way [cos(s + h) − cos s]/h = −sin s × (sin h/h) − cos s × (1 − cos h)/h tends to −sin s. For the angle ωt, growing at a steady rate ω, a step h in time is a step ωh in angle, and the quotient over the time is ω times the quotient over the angle; as h shrinks so does ωh, and

d/dt sin ωt = ω cos ωt,  d/dt cos ωt = −ω sin ωt.  {#eq:sine-rates}

A point going round a circle of radius R at ω, at (R cos ωt, R sin ωt), has the velocity Rω (−sin ωt, cos ωt), of length Rω and a quarter turn ahead of the line from the centre.

::: example helix A helix and its image in a mirror
The task is to decide the handedness of the path of a point that goes round a circle of radius R = 0.5 m at ω = 2 rad/s about the z axis while climbing at c = 0.6 m/s, and of its image in the mirror z = 0.

The point is at r(t) = (R cos ωt, R sin ωt, c t). Its velocity, its acceleration and the rate of change of its acceleration are, by equation {{num:eq:sine-rates}} applied to each component in turn,

v = (−Rω sin ωt, Rω cos ωt, c),  a = (−Rω² cos ωt, −Rω² sin ωt, 0),  da/dt = (Rω³ sin ωt, −Rω³ cos ωt, 0).

In equation {{num:eq:orientation}} with these three, the first two brackets hold a factor 0 from the third components of a and da/dt, and the third bracket is (−Rω² cos ωt)(−Rω³ cos ωt) − (−Rω² sin ωt)(Rω³ sin ωt) = R²ω⁵. So

D(v, a, da/dt) = c R² ω⁵,  {#eq:helix-orientation}

the same at every moment. For the numbers given, D = 0.6 × 0.25 × 32 = 4.8 m³/s⁶; the calculator gives {{eval:ch01.written(ch03.helix_triad()[3], ".6g")}}. The image in the mirror has c = −0.6 m/s and D = {{eval:ch01.written(ch03.helix_triad("-0.6")[3], ".6g")}} ({{ref:fig:mirror-helix}}). The first is a right-handed helix, a common screw, which advances along its axis as it turns counterclockwise seen from the end it advances toward; the image is left-handed.

Running along the helix the other way, t to −t, reverses v and da/dt and keeps a, so D keeps its sign: the handedness belongs to the curve, as the handedness of a screw thread belongs to the screw whichever way it is turned. Turning the helix keeps D, and only a mirror changes it.
:::

::: figure mirror-helix
{{svg:ch03.mirror_helix}}
A helix and its image in a mirror, in an oblique view. Left: the point at radius 0.5 m going round at 2 rad/s while it climbs at 0.6 m/s, for 3 s; it rises as it turns counterclockwise seen from above, the turn of a right-handed screw, and D(v, a, da/dt) = +4.8 m³/s⁶. Right: its image in a mirror lying in the plane z = 0, which turns the same way while it descends; D = −4.8 m³/s⁶. The dot marks the common start at (0.5, 0, 0) m and the dotted line the axis.
:::

The choice of right-handed axes is a convention, and physics adopts it, since several laws to come name a direction by it: the axis of a turning wheel, the direction of an angular momentum and of a torque, and the magnetic field. A wheel turning counterclockwise as seen from above has, by the right hand, its axis pointing up. A quantity so named changes sign when the axes are changed to left-handed ones; a place, a velocity or an acceleration, and every length and angle, does not.

::: sim
A scene's axes are right-handed (A1.27), and `Scene.bend` can set a left-handed world. [A helix and its mirror image](preset:MIRROR_HELIX) is the example: both start at (0.5, 0, 0) m, at (0, 1, 0.6) and (0, 1, −0.6) m/s, and at 3 s stand at (0.480085, −0.139708, ±1.8) m, with the same radius of curvature, 0.68 m. [The right-hand rule on a wheel](preset:RIGHT_HAND_WHEEL) and [four valves, two senses](preset:HANDEDNESS_SWEEP) turn valves at 0.5 m about +z at ±2 and ±4 rad/s, each with its turning drawn along +z or −z; [the same wheel in a left-handed world](preset:LEFT_HANDED_WORLD) reads the valve's r × v as (0, 0, −0.5) m²/s where the right-handed world reads (0, 0, 0.5) m²/s, while its place, velocity and speed read the same; [the cross product in a plane](preset:FLAT_CROSS_PRODUCT) shows the bracket p₁ q₂ − p₂ q₁ as a number.
:::

## Motion along a curve {#sec:curve}

A projectile's acceleration points one way through its whole flight, and its path still bends. A stone whirled on a string bends more sharply, and at a steady speed. Its acceleration cannot then lie along its velocity, which would change the speed; it must turn the velocity. How an acceleration splits into the part that changes the speed and the part that turns the velocity, and how large the second part is, are the two questions of this section.

::: example stone The whirled stone
The task is to find the acceleration of a stone going round a circle of radius 2 m at 3 rad/s, from the change of its velocity.

At 3 rad/s the stone covers 2 m × 3 = 6 m of the circle each second, so its speed is 6 m/s at every moment, and a quarter turn, π/2 rad, takes π/6 = 0.5236 s. Start it at (2, 0) m, going counterclockwise: its velocity is (0, 6) m/s, and a quarter turn later, at (0, 2) m, it is (−6, 0) m/s ({{ref:fig:circle-velocity}}). The velocity has changed by Δv = (−6, −6) m/s, of length 6√2 = {{eval:number(ch03.stone_chords()[0][1], 4)}} m/s, in 0.5236 s, though the speed has not changed at all. The average acceleration over the quarter turn is Δv/Δt, of size {{eval:number(ch03.stone_chords()[0][2], 4)}} m/s², and it points along (−1, −1), toward the centre's side of the chord.

The acceleration at the start is the limit of the average as the time shrinks ({{ref:sec:path}}). Over an eighth of a turn the average has the size {{eval:number(ch03.stone_chords()[1][2], 4)}} m/s², over a sixteenth {{eval:number(ch03.stone_chords()[2][2], 4)}}, over a thirty-second {{eval:number(ch03.stone_chords()[3][2], 4)}}, and over 1/256 of a turn {{eval:number(ch03.stone_chords()[4][2], 6)}} m/s². The two velocities a time Δt apart have the same length v = 6 m/s and differ in direction by the angle ω Δt, so |Δv| = 2 v sin(ω Δt/2), and the average is 2 v sin(ωΔt/2)/Δt, which tends to v ω = 18 m/s² since sin x/x tends to 1 (equation {{num:eq:sine-squeeze}}). Its direction tends to the direction of Δv for a short time, at right angles to the velocity: toward the centre.
:::

::: figure circle-velocity
{{svg:ch03.circle_velocity}}
The stone whirled at 3 rad/s on a circle of 2 m changes its velocity though its speed stays 6 m/s. Left: the stone at the start and a quarter turn later, each with its velocity, drawn 0.12 m for each m/s. Right: the two velocities drawn from one tail, their tips on the dashed circle of radius 6 m/s, and the arrow from the first tip to the second, their difference Δv = (−6, −6) m/s, 8.49 m/s long. As the time between the two shrinks, Δv turns to point toward the centre of the stone's circle.
:::

The answer for any path needs a frame that moves with the body. Along a path on which the body moves, the direction of motion is the *unit tangent*{{index:unit tangent}} T, the velocity scaled by the reciprocal of its length,

T = (1/v) v,  v = |v|,  {#eq:tangent}

defined wherever the speed v is not zero, so that v = v T. The acceleration is the rate of change of a product, and two rules for rates are needed here and below.

The rate of a product comes from the definition of {{ref:sec:2/derivative}}. Let f and g have rates f′ and g′ at t, and write Δf = f(t + h) − f(t) and Δg = g(t + h) − g(t). Then f(t + h) g(t + h) − f(t) g(t) = g Δf + f Δg + Δf Δg, the three strips by which a rectangle of sides f and g grows when its sides grow ({{ref:fig:product-rule}}). Divided by h, the first two tend to g f′ and f g′ by the rule for a multiple. The third is Δf × (Δg/h); Δf = h × (Δf/h) tends to 0 × f′ = 0 while Δg/h tends to g′, and a product of two quantities that tend to limits tends to the product of the limits, since |PQ − LM| ≤ |P| |Q − M| + |M| |P − L| and both terms can be made as small as wished. So

(f g)′ = f′ g + f g′.  {#eq:product-rule}

It holds with g a vector and f a number, component by component in a fixed frame, and for a dot product, which is a sum of products of components: (a · b)′ = a′ · b + a · b′.

::: figure product-rule
{{svg:ch03.product_rule}}
The rate of a product, drawn. The product f g is the area of the rectangle of sides f and g; when f grows by Δf and g by Δg, the area grows by the strip g Δf, the strip f Δg and the corner Δf Δg. Divided by the step of time h, the strips tend to g f′ and f g′, and the corner, Δf times Δg/h, tends to zero.
:::

The rate of a function of a function is the second rule. Let g have the rate g′ at t and f the rate f′ at g(t), and let k = g(t + h) − g(t), which tends to 0 with h. Set Q(k) = [f(g(t) + k) − f(g(t))]/k when k is not zero and Q(0) = f′(g(t)); Q(k) tends to f′(g(t)) as k does. For every h, zero k or not, [f(g(t + h)) − f(g(t))]/h = Q(k) × k/h, and the two factors tend to f′(g(t)) and g′(t), so

d/dt f(g(t)) = f′(g(t)) g′(t),  {#eq:chain-rule}

the *chain rule*{{index:chain rule}}. Equation {{num:eq:sine-rates}} is its case g = ωt. Another case is the reciprocal: [1/(u + k) − 1/u]/k = −1/(u(u + k)) tends to −1/u², so 1/u has the rate −1/u², and 1/$v_x$ changes at −$a_x$/$v_x$².

Differentiating the product v T by equation {{num:eq:product-rule}}, component by component in a fixed frame, a = (dv/dt) T + v (dT/dt). The first term lies along the motion. The second is at right angles to it: T has length one at every moment, so T · T = 1, and differentiating by equation {{num:eq:product-rule}} gives 2 T · (dT/dt) = 0, and by equation {{num:eq:dot-angle}} dT/dt is at right angles to T.

How fast T turns depends on the path and on the speed. In a plane write T = (cos φ, sin φ), φ the angle of the motion above the first axis. Its derivative with respect to φ is (−sin φ, cos φ), a unit vector a quarter turn counterclockwise from T, so by the chain rule dT/dt = (dφ/dt)(−sin φ, cos φ). Let s be the distance along the path, with ds/dt = v. The turn per unit of distance, κ = |dφ/ds|, is the *curvature*{{index:curvature}} of the path, and its reciprocal ρ = 1/κ the {{define:radius of curvature}}. On a circle of radius R the motion's angle grows by one radian for each R of distance, so κ = 1/R and ρ = R; on any path, the circle of radius ρ tangent to the path on its inner side, the *osculating circle*, turns at the path's own rate. With N the unit vector at right angles to T on the side toward which the path turns, the unit normal, and dφ/dt = (dφ/ds)(ds/dt),

dT/dt = (v/ρ) N,  {#eq:frenet}

and the acceleration splits as

a = (dv/dt) T + (v²/ρ) N.  {#eq:intrinsic}

The first part, the *tangential acceleration*, changes the speed; the second, the *normal acceleration*, turns the velocity and changes no speed. This is a change of representation of a kind {{ref:sec:path}} warned of: from the components of a along fixed axes to its components along T and N, a pair of axes that turns as the body goes. In the fixed frame the derivative of a vector was the vector of its components' derivatives; along T and N it is not, since the axes themselves change, and the term v dT/dt is the derivative of the turning axis. In space the same holds with dT/ds in place of dφ/ds: the curvature is |dT/ds|, and N is dT/ds divided by its length.

On a circle of radius R at a steady angular rate ω, the speed v = Rω is constant, dv/dt = 0, and ρ = R, so

a = (v²/R) N = ω² R N,  {#eq:centripetal}

directed toward the centre, which for the whirled stone is (6 m/s)²/(2 m) = 18 m/s², the limit of {{ref:ex:stone}}.

The two parts can be computed from v and a alone. The tangential part is a · T = (v · a)/v. The normal part is the component of a along the unit vector (−$v_y$, $v_x$)/v a quarter turn on from T, which by equation {{num:eq:dot}} is ($v_x$ $a_y$ − $v_y$ $a_x$)/v; setting its size equal to v²/ρ,

ρ = v³ / |$v_x$ $a_y$ − $v_y$ $a_x$|,  {#eq:radius-from-motion}

defined wherever the bracket is not zero. Where it is zero the path does not turn at that moment, the curvature is zero, and N has no value: the point of inflection of an S-bend, where the path changes the side it turns toward.

::: example apex The projectile at its launch and its top
The task is to split the acceleration of a ball thrown at 20 m/s and 45° under a = (0, −g), with g = 9.8 m/s², into its two parts at the launch and at the top, and to find the radius of curvature at each.

With θ the velocity's angle above the level, T = (cos θ, sin θ), and a · T = −g sin θ: the speed falls at g sin θ while the ball rises. The normal part, by the bracket of equation {{num:eq:radius-from-motion}}, is ($v_x$ (−g) − $v_y$ × 0)/v in size, g cos θ, so ρ = v²/(g cos θ). At the launch θ = 45°, the tangential part is −g sin 45° and the normal part g cos 45°, equal in size: the calculator gives {{eval:ch01.written(ch03.projectile_split("0").tangential, "g")}} and {{eval:ch01.written(ch03.projectile_split("0").normal, "g")}}, and ρ = (20 m/s)²/(9.8 m/s² × cos 45°) = {{eval:number(ch03.apex_radius_check()[1], 4)}} m. At the top $v_y$ = 0, the tangential part vanishes, the normal part is the whole of g, and ρ = $v_x$²/g = (14.142 m/s)²/(9.8 m/s²) = {{eval:number(ch03.apex_radius_check()[0], 4)}} m; the calculator gives {{eval:ch01.written(ch03.projectile_split(ch03.apex_time()).radius, "g")}} ({{ref:fig:tangent-normal}}). The path bends most sharply at its top, where the speed is least and the whole pull turns the velocity.
:::

::: figure tangent-normal
{{svg:ch03.tangent_normal}}
Along a projectile's path the unit tangent points along the motion and the unit normal toward the centre of the path's bending, and the acceleration splits along the two. The thin curve is the path of the 20 m/s throw at 45° under 9.8 m/s²; at three moments, 0.3 s, the apex at 1.443 s and 2.5 s, the arrows of the first kind in the key are T and those of the second kind N, each drawn 3 m long. At the apex T is level and N points straight down; the dashed circle is the osculating circle there, of radius {{eval:number(ch03.projectile_split(ch03.apex_time()).radius.value, 4)}} m, which follows the path closely near the apex and leaves it away from it.
:::

The radius of curvature belongs to the path, and the clock drops out of it. Eliminate the time, as {{ref:sec:parabola}} did for the projectile's path (equation {{num:eq:parabola}}), and write the path as y(x). Its slope is y′ = $v_y$ × (1/$v_x$). By equation {{num:eq:product-rule}} and the reciprocal's rate, the slope changes in time at $a_y$/$v_x$ − $v_y$ $a_x$/$v_x$² = ($v_x$ $a_y$ − $v_y$ $a_x$)/$v_x$²; and since dy′/dt = (dy′/dx)(dx/dt) by the chain rule, its rate along x is that divided by $v_x$: y″ = ($v_x$ $a_y$ − $v_y$ $a_x$)/$v_x$³. The speed is v = |$v_x$| √(1 + y′²). Put both into equation {{num:eq:radius-from-motion}}:

ρ = (1 + y′²)^{3/2} / |y″|.  {#eq:radius-graph}

A body that went along the same curve twice as fast would have four times the normal acceleration and the same ρ. At the projectile's top y′ = 0 and y″ = −g/$v_x$², and ρ = $v_x$²/g once more.

### Polar components

A third pair of directions suits a body seen from a fixed point, the *pole*: a planet seen from the Sun, a stone on a string seen from the hand. Let r be the body's distance from the pole and θ the angle of the line to it, so that the position is r = r e_r, with e_r = (cos θ, sin θ) the unit vector pointing away from the pole. The unit vector a quarter turn on is e_θ = (−sin θ, cos θ). Both turn as θ changes ({{ref:fig:polar}}): differentiating their components by the chain rule, with the rates of the sine and cosine,

de_r/dt = θ′ e_θ,  de_θ/dt = −θ′ e_r,

where a prime is the rate of change in time. The velocity is the derivative of the product r e_r,

v = r′ e_r + r θ′ e_θ,  {#eq:polar-velocity}

a part along the line from the pole, the rate at which the distance grows, and a part across it, the distance times the rate of turning. Differentiating once more, with the two rules above for the turning vectors,

a = (r″ − r θ′²) e_r + (r θ″ + 2 r′ θ′) e_θ.  {#eq:polar-acceleration}

The term −r θ′² is the acceleration toward the pole that turning at distance r needs; on a circle r′ = r″ = 0 and it is the −ω² R of equation {{num:eq:centripetal}}. The term 2r′θ′ appears whenever the distance and the angle change together, and has no counterpart in the fixed frame: it is again the derivative of a turning axis. A wheel that speeds up while it turns has θ″ ≠ 0, and its rim's acceleration then has a part across the line to the centre, r θ″, beside the part along it: the acceleration does not point at the centre.

::: figure polar
{{svg:ch03.polar_components}}
The polar unit vectors turn with the angle. A body moving out along a spiral is drawn at two places, at the angles θ₁ and θ₂ from the first axis; at each, e_r points away from the pole along the dotted line and e_θ a quarter turn counterclockwise from it. Between the two places both have turned through θ₂ − θ₁, and each still has length one: their change in time is θ′ times the other, which is the source of the terms −r θ′² and 2 r′ θ′ in equation {{num:eq:polar-acceleration}}.
:::

### Where the tangent fails

A point on the rim of a rolling wheel traces a cycloid, and each time the point touches the ground it stops: the wheel's contact point is at rest at that moment, since the wheel rolls without slipping. There the speed is zero, equation {{num:eq:tangent}} divides by zero, and T has no value. The path has a *cusp*: it comes straight down to the ground and leaves straight up, and the arrows of T just before and just after point opposite ways ({{ref:fig:cusp}}). The acceleration there is not zero, Rω² straight up for a wheel of radius R rolling at ω, so the body is not at rest in the sense of staying put; the split into tangential and normal parts is what fails.

::: figure cusp
{{svg:ch03.cycloid_cusp}}
At a cycloid's cusp the speed is zero and the unit tangent has no value. The curve is the path of a point on a wheel of radius 1 m rolling at 1 rad/s, from 3 s to past 9 s; the arrows are T at six moments, each of the same drawn length. Approaching the cusp at 2π s the tangent points straight down, and leaving it straight up: T turns through half a turn in an instant, where the speed passes through zero.
:::

::: sim
`intrinsic` in `physics/kinematics/curvilinear.py` takes T, dv/dt = a · T, v²/ρ from the bracket of equation {{num:eq:radius-from-motion}} (its vector form in space), N and ρ from v and a alone, each with its range; where the speed's range holds zero it refuses T (A1.21), and where the normal part's range holds zero it reports the curvature and refuses N and ρ (A1.22). `polar_split` there is equation {{num:eq:polar-acceleration}}. [Uniform circular motion](preset:UNIFORM_CIRCLE) is the whirled stone; at the start it reads speed 6 ± 8.9 × 10⁻¹⁵ m/s, normal part 18 ± 3.6 × 10⁻¹⁴ m/s², ρ = 2 ± 9.8 × 10⁻¹⁵ m, and about the centre a_r = −18 m/s² and a_θ = 0. [The projectile decomposed](preset:PROJECTILE_DECOMPOSED) is the throw under $g_R$: at the launch both parts are 6.94395 ± 4.2 × 10⁻⁸ m/s² and ρ = 57.6041 ± 3.5 × 10⁻⁷ m, against 57.72 m under 9.8 m/s². [A wheel spun up](preset:ACCELERATION_OFF_CENTRE) starts from rest at 1 rad/s²: at 3 s its rim has a_r = −18 ± 2.1 × 10⁻¹³ m/s² and a_θ = 2 ± 2.2 × 10⁻¹³ m/s², the acceleration off the centre by arctan(2/18) = 6.3°, and at the start, at rest, the split is refused (A1.21). [A point on a rolling wheel](preset:CYCLOID_CUSP) refuses T at its cusp, where |a| = 134.4 m/s²; [an S-bend](preset:S_BEND) reports curvature 0 at its inflection and refuses N there (A1.22).
:::

## Huygens's centrifugal theorems and his evolutes {#sec:huygens}

The rule for the circle was found before the vector that states it, and from the other side. Christiaan Huygens{{index:Huygens, Christiaan}} studied a body on a turning wheel in 1659, in a treatise he did not publish, *De vi centrifuga*, printed after his death in 1703. He looked at the body from the turning wheel, where it tends to draw away from the centre, and measured that tendency by how far the body would recede from the circle in a short time if it were let go: a body let go moves on along the tangent, and its distance outside the circle grows as the square of the time, as a fall from rest does.[@huygens1703centrifuga, 268–274] Fourteen years later, at the end of the *Horologium oscillatorium* of 1673{{chronology:huygens1673-horologium}}, his book on the pendulum clock, he printed thirteen theorems on what he named the *vis centrifuga*, "ita enim eam vocare libet", for so it pleases me to call it, and left their proofs for another time, "demonstratione ipsorum in aliud tempus dilata".[@huygens1673bruce, Part V, 157]

His measure of the tendency can be made exact ({{ref:fig:recession}}). A body on a circle of radius R moving at speed v is let go at B. In a time t it moves a distance x = v t along the tangent at B, which is at right angles to the radius there, so by Pythagoras its distance from the centre is √(R² + x²), and its distance outside the circle is

d = √(R² + x²) − R = x² / (R + √(R² + x²)),  {#eq:recession}

the second form found by multiplying the first above and below by √(R² + x²) + R. The square root lies between R and R + x²/(2R), the second bound because (R + x²/(2R))² = R² + x² + x⁴/(4R²) exceeds R² + x². So

x² / (2R + x²/(2R)) ≤ d ≤ x² / (2R),

and as t shrinks the two bounds close on v²t²/(2R). The recession is ½ (v²/R) t², a fall from rest with the acceleration v²/R, and Huygens's measure of the centrifugal tendency is the size of the normal acceleration of equation {{num:eq:centripetal}}. For R = 1 m and v = 3.13 m/s, the body is {{eval:number(ch03.recession("0.1")[0], 5)}} m outside the circle after 0.1 s, between the bounds {{eval:number(ch03.recession("0.1")[1], 5)}} and {{eval:number(ch03.recession("0.1")[2], 5)}} m, and 2d/t² is {{eval:number(ch03.recession("0.1")[3], 4)}} m/s²; after 0.01 s, 2d/t² is {{eval:number(ch03.recession("0.01")[3], 5)}} m/s², against v²/R = 9.7969 m/s².

::: figure recession
{{svg:ch03.huygens_recession}}
A body let go from a circle recedes from it as the square of the time. Left: a body on a circle of radius 1, let go at B, moves along the tangent at B; the dots are its places after four equal times, and the heavy segments its distance outside the circle, measured along the line from the centre. Right: those four distances, in radii, against the number of times elapsed (dots), beside v²t²/(2R) (dashed), the fall from rest with the acceleration v²/R: 1, 4, 9 and 16 in proportion while the distances are small, and less as they grow.
:::

The first five theorems of 1673 and the thirteenth read, in the Latin as Ian Bruce transcribes it[^bruce-latin] and in his English:[@huygens1673bruce, Part V, 159–160]

- I. "Si mobilia dua aequalia, aqualibus temporius circumferentias inaequales percurrant; erit vis centrifuga in majori circumferentia, ad eam quae in minori, sicut ipsae inter se circumferentiae, vel earum diametri." "If two small equal moving objects travel round unequal circles in equal time intervals; the ratio of the centrifugal force on the circumference of the greater circle to that on the smaller, is thus as the ratio of the circumferences or diameters of these circles."
- II. "If two small equal objects are carried around the circumferences of unequal circles with the same speed, then the centrifugal forces of these are in the inverse ratio of the diameters."
- III. "If two small equal objects are carried around equal circumferences with unequal speeds, … then the centrifugal force of the faster, to the force of the slower, is in the ratio of the squares of the speeds."
- IV. "If two equal small bodies are carried around the circumferences of unequal circles with equal centrifugal forces, then the time to complete a revolution in the greater circumference, to the time to complete a revolution in the lesser circumference, is in the square root ratio of the diameters."
- V. "Si mobile in circumferentia circuli feratur ea celeritate, quam acquirit cadendo ex altitudine, quae sit quartae parti diameter aequalis; habebit vim centrifugam suae gravitati aequalem". "If a small object is carried around in the circumference of a circle with that speed acquired by falling from a height, which is equal to a quarter of the diameter; then the object will have a centrifugal force equal to its own weight; that is, the rope is stretched from the centre by the same force by which it is suspended."
- XIII. If a simple pendulum falls through the whole quadrant, at the lowest point it pulls its string, in Bruce's words, "with a force more than three times" the pull when it hangs at rest; the Latin, "triplo majori vi", says three times.

[^bruce-latin]: Bruce's Latin reads "dua", "aqualibus temporius" and "diameter" where the grammar of the sentences asks for "duo", "aequalibus temporibus" and "diametri"; the page of 1673 was not consulted, and the quotations keep his letters.

Theorems VI to XII treat a body circling inside a bowl shaped as a paraboloid, whose circuits all take one time, and the conical pendulum, a bob on a string swept round a cone. They need the pull of the string and the weight together, which {{ref:ch:4}} supplies.

The first four are proportions, the form in which Huygens, like Galileo, stated a law: a ratio of like quantities against a ratio of like quantities, with no unit ({{ref:fig:huygens-theorems}}). Each follows from v²/R. On equal circles v²/R grows as v², Theorem III. At equal speeds it falls as 1/R, Theorem II. In equal times T the speed is 2πR/T, so v²/R = 4π²R/T² grows as R, Theorem I. At equal accelerations 4π²R/T² is fixed, so T² grows as R and T as √R, Theorem IV.

| In Huygens's theorems | In modern form | What changes |
|---|---|---|
| the *vis centrifuga*, the tendency to recede from the centre, measured by the recession from the tangent | the size v²/R of the normal acceleration | reinterpreted: seen from the ground it is an acceleration toward the centre, and nothing pushes the body out |
| I: as the diameters, in equal times | 4π²R/T² ∝ R at fixed T | carried over unchanged |
| II: inversely as the diameters, at equal speeds | v²/R ∝ 1/R at fixed v | carried over unchanged |
| III: as the squares of the speeds, on equal circles | v²/R ∝ v² at fixed R | carried over unchanged |
| IV: the times as the square roots of the diameters, at equal forces | T = 2π √(R/a) ∝ √R at fixed a | carried over unchanged |
| V: the speed of a fall through a quarter of the diameter; a force equal to the weight | v² = 2g (R/2) = gR by equation {{num:eq:2/speed-place}}; v²/R = g | carried over; the "force" is read as an acceleration equal to g |
| XIII: three times the weight at the bottom of the quadrant | v² = 2gL, v²/L = 2g, upward, beside the g the string holds up at rest | carried over as an acceleration; the threefold pull needs the second law of {{ref:ch:4}} |
| measured from the turning wheel | measured from the ground, along N | added: the direction, and the frame in which no push outward is needed |

::: figure huygens-theorems
{{svg:ch03.huygens_theorems}}
Huygens's first four theorems as graphs of the normal acceleration v²/R. I: on circles taken round in 2 s, it grows in proportion to the radius. II: at a speed of 2 m/s, it falls as 1/R. III: on a circle of 1 m, it grows as the square of the speed. IV: at an acceleration of 9.8 m/s², the time of a circuit grows as the square root of the radius. Each curve is computed from v²/R alone.
:::

::: example theorem-v-numbers Theorem V on numbers
The task is to check Huygens's fifth theorem for a circle of radius 1 m under the Earth's pull $g_R$ of {{ref:ch:2}}.

A quarter of the diameter is R/2 = 0.5 m. A fall from rest through 0.5 m gives, by v² = 2 g h, v = √($g_R$ × 1 m) = {{eval:ch01.written(ch03.theorem_v()[0], ".6g")}}. On a circle of 1 m at that speed the normal acceleration is v²/R, and its ratio to $g_R$ is {{eval:ch01.written(ch03.theorem_v()[1])}}: one, to the rounding of the square root. The result is independent of R and of g: v²/R = 2g(R/2)/R = g. A stone whirled in a vertical circle on a string 1 m long at 3.13 m/s is at the edge of keeping the string taut at the top, where the pull alone supplies the turning ({{ref:fig:theorem-v}}).
:::

::: figure theorem-v
{{svg:ch03.theorem_v_figure}}
Huygens's fifth theorem on numbers. Left: a body falls from rest through 0.5 m, a quarter of the diameter of a circle of radius 1 m, and arrives at {{eval:number(ch03.theorem_v()[0].value, 4)}} m/s. Right: the circle of radius 1 m taken round at that speed; the arrow toward the centre is the normal acceleration v²/R, drawn to the same scale as the arrow of the pull $g_R$ beside it, and the two are equal.
:::

Huygens's frame, the turning wheel, is one in which a tendency to fly outward appears; from the ground the body is accelerated inward and nothing pushes it out. The two descriptions are related by the rule of {{ref:sec:accelerating}} for a frame whose origin accelerates, extended to a frame that turns, and which of them gives the causes is the question {{ref:ch:4}} answers.

### The evolute

Huygens needed the centre of curvature for his clock. A pendulum swinging on a circle keeps nearly equal times only in small swings; a bob that moved on a cycloid would keep equal times in swings of any size, as he proved in Part II of the *Horologium* ({{ref:ch:13}} proves it). To make a bob on a thread move on a cycloid he hung the thread between two curved cheeks, so that the thread wraps onto a cheek as the bob swings toward it, and he needed the shape of cheek that makes the thread's end trace a cycloid. Part III of the book defines the construction: "If … a thread or flexible line is understood to be wound around one of the curved lines; and by keeping one end of that thread fixed to the curve, with the other end drawn away thus so that the part which is free is always kept extended; then another curve is seen to be described by the free end of this thread". The curve on which the thread is wound "is called the Evolute", *evoluta*; the curve the end traces is "descripta ex evolutione", described by unwinding, today called the *involute*.[@huygens1673bruce, Part III, Defs. III–IV] Its Proposition VI answers the clockmaker: "From the evolute of a semicycloid, taken from the vertex, another semicycloid is described equal and similar to the evolute".[@huygens1673bruce, Part III, Prop. VI] Cheeks shaped as the halves of a cycloid make the bob trace an equal cycloid.

The link to curvature is the taut thread. At each moment the free part of the thread touches the evolute and is at right angles to the curve its end traces, so it lies along that curve's normal, and the point where it leaves the evolute is where two neighbouring normals meet. Huygens's Proposition XI finds the evolute of any given curve by that meeting point, the normals at two points taken closer and closer together.[@huygens1673bruce, Part III, Prop. XI] In the language of this section the meeting point of neighbouring normals is the centre of the osculating circle, the *centre of curvature*

c = r + ρ N,  {#eq:centre-curvature}

and the {{define:evolute}} of a curve is the path of its centre of curvature.

::: example cycloid-evolute The evolute of a cycloid
The task is to find the centre of curvature of a cycloid at every point and to show that its path is an equal cycloid.

A wheel of radius R rolls along the ground without slipping, turning through φ = ωt. Its centre moves R φ along, and a point on its rim that started at the bottom has turned through φ about the centre, so

r = R (φ − sin φ, 1 − cos φ).  {#eq:cycloid}

Differentiating with dφ/dt = ω, v = Rω (1 − cos φ, sin φ) and a = Rω² (sin φ, cos φ). With 1 − cos φ = 2 sin²(φ/2) and sin φ = 2 sin(φ/2) cos(φ/2), the velocity is 2Rω sin(φ/2) (sin(φ/2), cos(φ/2)): the speed is 2Rω |sin(φ/2)|, zero at the cusps, and T = (sin(φ/2), cos(φ/2)) between them. The bracket of equation {{num:eq:radius-from-motion}} is R²ω³ ((1 − cos φ) cos φ − sin² φ) = R²ω³ (cos φ − 1) = −2R²ω³ sin²(φ/2). It is negative, so the path turns clockwise, toward the right of T, and N = (cos(φ/2), −sin(φ/2)). Then

ρ = 8R³ω³ |sin(φ/2)|³ / (2R²ω³ sin²(φ/2)) = 4R |sin(φ/2)|,

4R at the top of an arch, twice the wheel's diameter, and zero at the cusps. By equation {{num:eq:centre-curvature}}, with 4 sin(φ/2) cos(φ/2) = 2 sin φ and 4 sin²(φ/2) = 2(1 − cos φ),

c = R (φ + sin φ, cos φ − 1).

Write φ = ψ + π. Then sin φ = −sin ψ and cos φ = −cos ψ, and

c = R (ψ − sin ψ, 1 − cos ψ) + (πR, −2R),  {#eq:cycloid-evolute}

the cycloid of equation {{num:eq:cycloid}} itself, moved πR along and 2R down ({{ref:fig:evolute}}). Its cusps lie under the tops of the first cycloid's arches, and its arches touch the line 2R below the ground at the first cycloid's cusps: Huygens's equal semicycloid, hung from the cusp. For a wheel of 1 m at 1 rad/s, at the top of the arch, φ = π, ρ = 4 m and the centre of curvature is (π, −2) m, the cusp of the evolute.
:::

::: figure evolute
{{svg:ch03.cycloid_evolute}}
The evolute of a cycloid is an equal cycloid. The upper curve is the path of a point on the rim of a wheel of radius 1 m rolling along the line y = 0; the lower curve is the path of its centre of curvature, equation {{num:eq:cycloid-evolute}}. The dashed segments are normals from five points of the cycloid to their centres of curvature, each of length ρ = 4R |sin(φ/2)|; the longest, from the top of the arch, ends at the evolute's cusp. A thread fixed at that cusp and wrapped on the lower curve would, unwound and kept taut, carry its end along the upper one.
:::

::: sim
`ch03.recession` works equation {{num:eq:recession}} and its bounds, and `ch03.cycloid_centre` equation {{num:eq:cycloid-evolute}}. [Huygens's De vi centrifuga](preset:HUYGENS_CENTRIFUGA) puts a ball on a 1 m circle at the speed of a fall through 0.5 m, 3.13199 ± 0.0024 m/s under Huygens's own fall in a second, 15 Rhineland feet 7½ inches (`simulation/datasets/huygens_centrifuga.py`), and reads its normal part, 9.80938 ± 0.03 m/s², the pull that gives that fall; [Huygens's theorems on circles](preset:HUYGENS_THEOREMS_ON_CIRCLES) runs bodies in threes and fours for Theorems I to III: at 3 m/s on circles of 1, 2 and 4 m its run reads normal parts of 9, 4.5 and 2.25 m/s² (Theorem II); on a circle of 2 m at 1, 2, 3 and 4 m/s, 0.5, 2, 4.5 and 8 m/s² (Theorem III); with a period of 2π s on circles of 1, 2 and 4 m, 1, 2 and 4 m/s² (Theorem I). [The evolute of a cycloid](preset:CYCLOID_EVOLUTE) rolls a wheel of radius 1 m at 1 rad/s: at π s its rim point reads ρ = 4 ± 4 × 10⁻¹⁴ m and its centre of curvature (3.14159 ± 3.2 × 10⁻¹⁴, −2 ± 6.8 × 10⁻¹⁴) m.
:::

## The Moon's fall {#sec:moon}

The Moon goes round the Earth on a path that is nearly a circle, so by equation {{num:eq:centripetal}} it accelerates toward the Earth's centre at 4π²r/T², r the radius of its orbit and T its period. The Moon falls toward the Earth in the sense of Huygens's recession: in each moment it drops below the line it would follow if let go. Isaac Newton{{index:Newton, Isaac}} compared that fall with the fall of a stone at the Earth's surface in Proposition IV of the third book of the *Principia*, whose title begins "That the moon gravitates towards the earth".{{experiment:newton-moon-test}}[@newton1846principles, bk. 3, prop. 4, 391–392]

The figures he used, as Motte's English prints them in the third edition, are these.[@newton1846principles, bk. 3, prop. 4, 391–392]

| Newton's figure | As printed | What it is |
|---|---|---|
| the Moon's mean distance | 59 (Ptolemy), 60 (Vendelin, Huygens), 60⅓ (Copernicus), 60⅖ (Street), 56½ (Tycho, "about 60½" with his refractions corrected); taken as 60 | in semi-diameters of the Earth, at the syzygies |
| the Moon's revolution "in respect of the fixed stars" | 27 d 7 h 43 min | the sidereal month |
| the Earth's circumference | "123249600 Paris feet, as the French have found by mensuration" | Picard's degree of the meridian, times 360 |
| the Moon's fall in one minute | "nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 inch, and 1 line 4/9" | the versed sine of a minute's arc at 60 semi-diameters |
| a seconds pendulum at Paris | "3 Paris feet, and 8 lines 1/2 in length, as Mr. Huygens has observed" | its length |
| a body's fall in one second at the surface | "15 Paris feet, 1 inch, 1 line 7/9" | from the pendulum |

A Paris foot is 12 inches (*pouces*) of 12 lines, 144 lines in all, and the law of 1799 fixed it at {{eval:number(ch03.newton_moon()["foot_m"], 6)}} m. The *versed sine* of an arc of a circle is the distance from the arc's end to the tangent at its start, measured parallel to the radius, R(1 − cos θ) for an arc of θ: the drop below the tangent of {{ref:fig:moon-fall}}.

::: figure moon-fall
{{svg:ch03.moon_fall}}
The Moon's fall, and the inverse square. Left: a body on a circle about the Earth, let go, would move along the tangent; the heavy segment is how far below that line it lies after a while, the versed sine of the arc, drawn for an arc of half a radian so that it can be seen (the Moon's arc in one minute is 1.6 × 10⁻⁴ rad and its fall about 4.9 m in 384 000 km). Right: the acceleration toward the Earth's centre against the distance from it, both on logarithmic scales: the dot at one Earth radius is the pull at the equator, $g_E$; the dot at 60.27 Earth radii is the Moon's 4π²a/T² from today's distance and period; the dashed line is $g_E$ (a_E/r)², the inverse square through the first. The Moon lies 1.1 % above the line, and within a hundredth of a per cent of it once the omitted terms of {{ref:ex:moon}} are put back.
:::

The reduction can be replayed from his figures. The Earth's semi-diameter is 123 249 600/(2π) = {{eval:number(ch03.newton_moon()["radius_ft"], 8)}} Paris feet, and sixty of them put the Moon at {{eval:number(ch03.newton_moon()["distance_ft"], 8)}} feet. The month is 27 × 86 400 + 7 × 3600 + 43 × 60 = 2 360 580 s, and in one minute the Moon moves through the arc θ = 2π × 60/2 360 580 = {{eval:number(ch03.newton_moon()["theta"], 5)}} rad. The versed sine of that arc is r(1 − cos θ) = {{eval:number(ch03.newton_moon()["versed"], 7)}} feet. It is the fall ½ a t² with a = 4π²r/T², since 1 − cos θ = θ²/2 − θ⁴/24 + …, and ½ (4π²r/T²)(60 s)² = rθ²/2; the two differ by rθ⁴/24, below a millionth of a foot. The calculator gives ½ a t² = {{eval:number(ch03.newton_moon()["half_a_t2"], 7)}} feet.

Newton's "more accurately" is larger, and the difference is the Sun's. The Sun's pull on the Moon and the Earth differs across the Moon's orbit, and in Proposition III Newton estimates that this difference takes from the Moon's pull toward the Earth a part 1 in 178 29/40, and directs that the mean pull be augmented in the proportion of 177 29/40 to 178 29/40 before it is compared with gravity.[@newton1846principles, bk. 3, prop. 3, cor., 391] Multiplied by that factor, {{eval:number(ch03.newton_moon()["sun"], 7)}}, the Moon's fall in one minute becomes {{eval:number(ch03.newton_moon()["corrected"], 7)}} feet, which is 15 feet, 1 inch and {{eval:number(ch03.newton_moon()["corrected_fil"][2], 4)}} lines. Newton printed 1 line 4/9, 1.4444 lines; the replay agrees with his figure to a hundredth of a line, the rounding of his inputs.

At the surface Newton took the fall from Huygens's pendulum. A seconds pendulum, which takes one second for each swing, has a length L such that a body falls ½ π² L in a second, a rule of Huygens's that {{ref:ch:13}} proves. With L = 3 × 144 + 8½ = 440½ lines, ½ π² L = {{eval:number(ch03.newton_moon()["surface"] * 144, 6)}} lines, which is 15 feet, 1 inch and {{eval:number(ch03.newton_moon()["surface_fil"][2], 4)}} lines: Newton's 1 line 7/9, 1.7778.

If the pull toward the Earth falls as the inverse square of the distance from its centre, at 60 semi-diameters it is 1/60² of the pull at the surface, and a body there falls in 60 s what a body at the surface falls in 1 s: ½ (g/3600)(60 s)² = ½ g (1 s)². Newton's two figures, 15 feet 1 inch 1 4/9 lines from the Moon and 15 feet 1 inch 1 7/9 lines from the pendulum, differ by a third of a line, 0.75 mm in 4.9 m, and he concluded that "the force by which the moon is retained in its orbit is that very same force which we commonly call gravity".[@newton1846principles, bk. 3, prop. 4, 392]

How closely the test can agree is set by the distance, which Newton took as 60 from a spread of authorities. The test compares the Moon's acceleration 4π²r/T² with g/n², where n = r/R is the distance in semi-diameters; with r = nR, their ratio is 4π²n³R/(gT²), and it changes as the cube of n. Over the five distances he lists, Tycho's corrected, n runs from 59 to 60½; the ratio runs over a span of {{eval:number(100 * ((60.5 / 59) ** 3 - 1), 3)}} %. Newton's agreement to a third of a line, 1.5 parts in ten thousand, is an agreement of his arithmetic once n is taken as 60; the test itself establishes the inverse square to a few per cent.

### The inverse square from Kepler's rule

Newton was testing a law already suspected. In the first book of the *Principia*, Proposition IV finds the acceleration toward the centre of bodies going round circles at steady speeds, and its sixth corollary reads: "If the periodic times are in the sesquiplicate ratio of the radii", that is, as the 3/2 power, "the centripetal forces will be in the duplicate ratio of the radii inversely", as the inverse squares. Its scholium adds that "the case of the 6th Corollary obtains in the celestial bodies (as Sir Christopher Wren, Dr. Hooke, and Dr. Halley have severally observed)", and that Huygens, in the *Horologium*, "compared the force of gravity with the centrifugal forces of revolving bodies".[@newton1846principles, bk. 1, prop. 4, cor. 6 and schol., 107–109] The corollary is one line from equation {{num:eq:centripetal}}: with a = 4π²r/T² and T² = k r³ for one constant k,

a = 4π² / (k r²).  {#eq:kepler-inverse-square}

The planets' periods do go as the 3/2 power of their distances from the Sun, Kepler's third rule, which {{ref:part:III}} takes from the data. The Moon test asks whether the pull that holds the Moon is the pull that drops a stone, with one Earth and two distances, and the corollary supplies the law by which to scale the one to the other.

::: example moon The Moon's acceleration today
The task is to compare the Moon's acceleration toward the Earth, from today's distance and period, with the pull at the Earth's surface carried out to the Moon by the inverse square, and to read the exponent of the law from the two.

The Moon's mean distance is the semimajor axis of the mean ellipse fitted to the Jet Propulsion Laboratory's lunar ephemeris, a = 384 400 km, printed to the kilometre; its sidereal month, worked from the mean longitude of the IERS Conventions with lunar laser ranging's correction to the precession, is {{eval:number(ch03.moon_modern()["month_days"], 9)}} days ({{ref:ch:1}}'s rules for a printed last digit give each its uncertainty). Their 4π²a/T² is {{eval:number(ch03.moon_modern()["a"].value.value, 6)}} m/s², with the standard uncertainty {{eval:number(ch03.moon_modern()["a"].sigma.value, 2)}} m/s². The pull at the equator, $g_E$ = 9.780 327 8 m/s² at the equatorial radius $a_E$ = 6 378 136.6 m, puts the Moon at a/$a_E$ = {{eval:number(ch03.moon_modern()["ratio_d"], 6)}} Earth radii, and carried out by the inverse square it gives $g_E$ ($a_E$/a)² = {{eval:number(ch03.moon_modern()["bare"].value, 6)}} m/s², 1.1 % below the Moon's acceleration.

That is far beyond the measured σ, and it is the size of the terms the bare inverse square leaves out. Each is a first omitted term, a share of the result ({{ref:ch:1}}): the Moon's own mass, since the two bodies accelerate toward each other and the Earth's part adds the Moon-to-Earth mass ratio, {{eval:number(ch03.moon_modern()["shares"][0][1] * 100, 3)}} %; the Earth's spin, since $g_E$ is the pull at the equator less the acceleration of the turning ground, {{eval:number(ch03.moon_modern()["shares"][1][1] * 100, 3)}} %; the Earth's flattening, {{eval:number(ch03.moon_modern()["shares"][2][1] * 100, 3)}} %; the Sun's tide, Newton's correction of Proposition III, {{eval:number(ch03.moon_modern()["shares"][3][1] * 100, 3)}} %; and the orbit's eccentricity, ±{{eval:number(ch03.moon_modern()["shares"][4][1] * 100, 3)}} %, of undecided sign. Combined in quadrature they are {{eval:number(ch03.moon_modern()["bare_share"] * 100, 3)}} %, and in that model error the bare inverse square lies {{eval:number(ch03.moon_modern()["bare_sep"], 2)}}σ from the Moon: it agrees. With the first four put back the prediction is {{eval:number(ch03.moon_modern()["fixed"].value, 6)}} m/s², and in the remaining model error, the eccentricity's {{eval:number(ch03.moon_modern()["fixed_share"] * 100, 2)}} %, it lies {{eval:number(ch03.moon_modern()["fixed_sep"], 2)}}σ from the Moon.

Suppose instead that the pull falls as r⁻ⁿ with n unknown. The two accelerations then stand as ($a_E$/a)ⁿ, and

n = ln($g_E$/a_Moon) / ln(a/$a_E$).  {#eq:exponent}

From the bare figures n = {{eval:number(ch03.moon_modern()["n_bare"], 5)}} ± {{eval:number(ch03.moon_modern()["n_bare_sigma"], 2)}}, the σ being the model error divided by ln(a/$a_E$); with the four terms put back, n = {{eval:number(ch03.moon_modern()["n_fixed"], 6)}} ± {{eval:number(ch03.moon_modern()["n_fixed_sigma"], 2)}}. The Moon's fall reads the exponent as 2 to about one part in two thousand.
:::

The Moon's fall in one minute today, from the same figures, is ½ × 4π²a/T² × (60 s)² = {{eval:number(ch03.answers()["moon_minute"], 5)}} m, which is 15 Paris feet, 1 inch and {{eval:number(ch03._feet_inches_lines(ch03.answers()["moon_minute"] / ch03.newton_moon()["foot_m"])[2], 3)}} lines. The bare figure from Newton's own distance and month, 15.009 feet, lies half a per cent below it, about the shortfall of his 60 semi-diameters against today's 60.27; his figure with the Sun's share restored lies within half a line of it.

::: sim
`ch03.newton_moon` replays Proposition IV from `simulation/datasets/moon_test.py`, which holds Newton's figures as printed with the Paris foot of 1799; `ch03.moon_modern` reads `simulation/datasets/lunar_orbit.py`, its sources the IERS Conventions (2010), lunar laser ranging's precession and JPL's mean elements. [The Moon's centripetal acceleration](preset:MOON_CENTRIPETAL) runs the Moon on a circle of 384 400 km at its sidereal rate: speed 1023.16 ± 0.14 m/s, normal part 0.00272333 ± 1.1 × 10⁻⁶ m/s², and the evidence the sandbox prints, the bare inverse square 0.82σ from the Moon and the corrected one 0.02σ. [The Moon as Newton had it](preset:MOON_CENTRIPETAL_AS_NEWTON) runs it at 60 of Picard's semi-diameters in 27 d 7 h 43 min: 1017.62 m/s and 0.00270862 m/s², and its fall in one minute, 4.87551 m, against Newton's printed 4.90292 ± 0.0449 m, 0.61σ, σ the scatter of the five distances; the gap between the two is the Sun's factor of Proposition III.
:::

Every acceleration in this chapter has been given. A ball falls at g by assumption, a stone goes round its circle because a string is assumed, the train speeds up because it is told to, and the Moon's acceleration is read off its orbit. The Moon test showed that one pull, scaled by the inverse square, could serve for the stone and the Moon; it did not say what a pull is, why the same push moves a shopping cart far more than a car, or which frames are the steady ones in which a body left alone keeps its velocity. Kinematics has no word for a push or for heaviness. {{ref:part:II}} asks why bodies accelerate as they do, and opens with those frames.

## Problems

::: problem p-scaled-box computational
(★) A walker's velocity is read as (2.0, 3.0) m/s and the time as 2.0 s, each to its last digit. Find the box of the displacement t v by the corner rule, and say which part of the east side's width comes from the velocity and which from the time.
::: shows
The east component of the velocity lies in [1.95, 2.05] m/s, the north in [2.95, 3.05] m/s and the time in [1.95, 2.05] s. The east side of the box runs from 1.95 × 1.95 = 3.8025 m to 2.05 × 2.05 = 4.2025 m, 0.40 m wide, of which 2.0 s × 0.1 m/s = 0.20 m comes from the velocity and 2.0 m/s × 0.1 s = 0.20 m from the time, to first order; the north side runs from {{eval:number(ch03.answers()["scaled_north"][0], 5)}} to {{eval:number(ch03.answers()["scaled_north"][1], 5)}} m.
:::

::: problem p-three-origins derivation
(★★) Two places A and B are measured from three origins whose axes point the same ways. Show that the step from A to B is the same from all three, whatever the origins, and say what changes if the third observer's axes are turned through 90°.
::: shows
From an origin shifted by c, A − c and B − c; their difference is B − A for every c. Turned axes give the same step with its components turned, (d₁, d₂) becoming (d₂, −d₁): the step is one vector, its components depend on the axes, and its length is unchanged by equation {{num:eq:rotation-invariant}}.
:::

::: problem p-lengths conceptual
(★) Find the lengths of (3, 4, 12) m, (−1, −1) m and (0.6, 0.8), and the unit vector of each. Which has no unit?
::: shows
13 m, √2 m = 1.414 m and 1; the unit vectors (3/13, 4/13, 12/13), (−0.7071, −0.7071) and (0.6, 0.8). The third is already a unit vector and is a pure number on each axis: a direction with no length unit.
:::

::: problem p-triangle-3d derivation
(★★) Prove the triangle inequality |a + b| ≤ |a| + |b| for vectors with three components, following {{ref:sec:length}}, and show that equality needs a and b to point the same way.
::: shows
|a + b|² = |a|² + |b|² + 2 a · b, and |a|²|b|² − (a · b)² = (a₁b₂ − a₂b₁)² + (a₂b₃ − a₃b₂)² + (a₃b₁ − a₁b₃)² ≥ 0 (Lagrange's identity, checked by multiplying out), so a · b ≤ |a||b|; equality needs every bracket zero, which makes the components proportional, and a · b ≥ 0.
:::

::: problem p-chord-velocity computational
(★) A ball is at (4.0, 3.0) m at 1.00 s and at (4.5, 3.4) m at 1.05 s. Find its average velocity over the interval and its speed, and say what more is needed to call either the velocity at 1.00 s.
::: shows
(10, 8) m/s, of length 12.8 m/s; the velocity at a moment is the limit of such quotients as the interval shrinks, so positions at shorter intervals, or the law of the motion, are needed.
:::

::: problem p-state conceptual
(★★) For the throw of {{ref:fig:path-clock}}, which of these questions does the path answer, and which need the graphs against time: how high it rose; when it was highest; how far it went; how fast it moved along the ground; whether it went faster on the way up than at the same height coming down.
::: shows
The path gives the height reached and the range; the moment of the top and the speed along the ground need the clock; the last needs the speeds, which the path hides and the graphs give as slopes (they are equal at equal heights).
:::

::: problem p-rolled computational
(★) A ball rolls off a table 0.8 m high at 2 m/s. How long does it take to reach the floor under $g_R$, and how far from the table's edge does it land? A second ball is dropped from the edge at the same moment: where is it when the first lands?
::: shows
t = √(2 × 0.8 m/$g_R$) = {{eval:number(ch03.answers()["table_time"], 4)}} s; x = 2 m/s × t = {{eval:number(ch03.answers()["table_x"], 4)}} m; the dropped ball lands at the same moment, at the foot of the edge (equation {{num:eq:vector-position}} on each axis).
:::

::: problem p-turning-error estimate
(★★★) Over a range d along the ground the pull turns through d/R, R the Earth's radius. At what range does the sideways part of the pull reach a tenth of g, and what does that say of Galileo's "four of those miles"?
::: shows
The sideways part is g sin(d/R) ≈ g d/R, a tenth of g at d ≈ 0.1 R = {{eval:number(ch03.answers()["turn_distance_km"], 4)}} km. Galileo's four miles against his four thousand to the centre turn the pull by a thousandth of a radian, a sideways part of a thousandth of g: a hundredth of the range asked for.
:::

::: problem p-ranges-30-60 computational
(★) Find the range of a ball thrown at 20 m/s at 30° and at 60° under 9.8 m/s², and explain why they agree.
::: shows
R = v² sin 2θ/g = {{eval:number(ch03.answers()["range_30"], 4)}} m for both, since sin 60° = sin 120°: elevations equally above and below 45° give equal ranges, Galileo's Proposition VIII.
:::

::: problem p-prop-x derivation
(★★) Galileo's Proposition X: the speed at the end of a semi-parabola is that acquired in a fall through the sublimity and the altitude together. Write it in modern form and derive it from equation {{num:eq:2/speed-place}}.
::: shows
The sublimity is the height of fall that gives the level speed, $v_x$² = 2 g s; the altitude H gives $v_y$² = 2 g H; so v² = $v_x$² + $v_y$² = 2 g (s + H), a fall through s + H.
:::

::: problem p-amplitude derivation
(★★) Show that the amplitude (the whole range) of a semi-parabola launched level is 2√(sublimity × altitude), and check it on the 45° throw at 20 m/s.
::: shows
A semi-parabola leaves its top level, with $v_x$² = 2 g s, and falls the altitude H in √(2H/g); its amplitude is √(2 g s) × √(2H/g) = 2√(sH). The 45° throw at 20 m/s under 9.8 m/s², seen from its top, has s = H = 10.2 m, and 2√(sH) = 20.4 m, half its range of 40.8 m.
:::

::: problem p-table-rows computational
(★★) Check three rows of Galileo's table of amplitudes by hand, at 50°, 60° and 70°, against 10 000 sin 2θ, and say whether each misses by more than a unit of its last place.
::: shows
10 000 sin 100° = {{eval:number(ch03.table_row("amplitudes", 50)[1], 6)}}, 10 000 sin 120° = {{eval:number(ch03.table_row("amplitudes", 60)[1], 6)}} and 10 000 sin 140° = {{eval:number(ch03.table_row("amplitudes", 70)[1], 6)}}; the printed {{eval:ch03.table_row("amplitudes", 50)[0]}} and {{eval:ch03.table_row("amplitudes", 70)[0]}} lie within half a unit, and the printed {{eval:ch03.table_row("amplitudes", 60)[0]}} misses by {{eval:number(ch03.table_row("amplitudes", 60)[2], 3)}} units, beyond one unit ({{ref:fig:range-table}}).
:::

::: problem p-altitudes computational
(★★★) Galileo's table of altitudes gives, at each elevation, the height of the semi-parabola of a shot fired with the one speed whose sum of sublimity and altitude is 10 000. Derive the altitude as 10 000 sin² θ from the range and height of {{ref:sec:parabola}}, and check the rows at 30° and 24°.
::: shows
With the semi-amplitude at 45° as the scale, 10 000 = v²/(2g), the height is v² sin² θ/(2g) = 10 000 sin² θ: {{eval:number(ch03.table_row("altitudes", 30)[1], 6)}} at 30°, printed {{eval:ch03.table_row("altitudes", 30)[0]}}, one unit off; {{eval:number(ch03.table_row("altitudes", 24)[1], 6)}} at 24°, printed {{eval:ch03.table_row("altitudes", 24)[0]}}, a miss of {{eval:number(ch03.table_row("altitudes", 24)[2], 3)}} units that {{ref:sec:ranges-table}} traces.
:::

::: problem p-backwards computational
(★) A passenger on a train moving at 30 m/s throws a ball toward the rear at 12 m/s, level. How fast does the ball move over the track, and which way?
::: shows
By v = v′ + u along the track, −12 + 30 = {{eval:ch03.answers()["backward_shore"]}} m/s forward: the ball goes forward over the ground, more slowly than the train.
:::

::: problem p-ship-speed computational
(★★) A stone let go from the masthead of a ship sailing steadily falls for 2 s, and an observer on the shore sees it land 10 m along from the point of the shore beside which it was let go. How fast does the ship sail, where on the deck does the stone land, and what did Simplicio's argument assume that this denies?
::: shows
The stone keeps the ship's speed u along, so the shore sees it move u × 2 s = 10 m: u = {{eval:number(ch03.answers()["ship_speed"], 2)}} m/s. The mast moves the same 10 m in the 2 s, so the stone lands at the mast's foot. Simplicio assumed the stone loses the ship's motion when released.
:::

::: problem p-florence estimate
(★★★) The ground at Florence, latitude 43.77°, is carried east by the Earth's turning, once in a sidereal day of 86 164 s, on a circle of radius R cos λ with R = 6371 km. Find its speed, and bound how far east of a 50 m tower's foot a stone dropped from its top can land, using the top's extra speed.
::: shows
v = ω R cos λ = {{eval:number(ch03.answers()["florence"], 4)}} m/s, ω = 7.292 × 10⁻⁵ rad/s; the top moves faster by ω h cos λ, and over the fall of √(2h/$g_R$) the stone gets ahead of the foot by at most that times the time, {{eval:number(ch03.answers()["florence_tower_bound"] * 1000, 3)}} mm (the turning of the ground during the fall makes the drift smaller; {{ref:ch:4}} finds the forces of a turning frame that settle it).
:::

::: problem p-braking-train computational
(★★) The toss of {{ref:ex:two-trains}}, 4.91 m/s straight up from the hand, is made in a train braking at 1 m/s². Where does the ball come down in the train's frame?
::: shows
a′ = a − A puts +1 m/s² forward on the ball; it lands ½ × 1 × T² = {{eval:number(ch03.answers()["braking_gap"], 4)}} m ahead of the hand, T = 2 × 4.91/$g_R$.
:::

::: problem p-ybc computational
(★) Write 42;25,35 as a decimal, and find how far it lies from 30√2 in units of its last place.
::: shows
42 + 25/60 + 35/3600 = {{eval:number(ch03.answers()["ybc_diagonal"], 10)}}; 30√2 exceeds it by 1.80 × 10⁻⁵, which is 0.065 of the last place's 1/3600.
:::

::: problem p-taxicab-circle derivation
(★★) Find the perimeter of the taxicab circle of radius 3 m, measured by the taxicab length, and the ratio of the perimeter to the diameter. What is that ratio for the largest-component length?
::: shows
The square on its corner has four sides from (3, 0) to (0, 3) and so on, each of taxicab length 6 m: the perimeter is {{eval:ch03.answers()["taxicab_perimeter"]}} m and the ratio 24/6 = 4. The largest-component circle is a square of side 6 m, each side of that length 6 m, perimeter 24 m and the ratio 4 again.
:::

::: problem p-only-euclid derivation
(★★★) Prove that of the three norms of {{ref:sec:metric}} only the Euclidean is unchanged by every turning, and that any norm unchanged by every turning is a multiple of the Euclidean.
::: shows
Equation {{num:eq:rotation-invariant}} for the Euclidean; (5, 0) m turned through 45° for the other two (7.07 m and 3.54 m); for the converse, turn any d onto the first axis and use N(k d) = |k| N(d).
:::

::: problem p-handedness conceptual
(★) Three axes point east, north and down. Are they right-handed? And east, up and north?
::: shows
D of (1, 0, 0), (0, 1, 0), (0, 0, −1) is −1: left-handed. East, up, north: D of (1, 0, 0), (0, 0, 1), (0, 1, 0) in east-north-up components is −1 as well: left-handed. East, north, up is right-handed.
:::

::: problem p-stone computational
(★) A stone on a string 0.8 m long goes round at 2 revolutions a second. Find its speed and its acceleration, and compare the second with g.
::: shows
v = 2π × 0.8 m × 2/s = 10.05 m/s; v²/R = 126.3 m/s², about 13 g, toward the hand.
:::

::: problem p-launch-rho computational
(★★) Find the radius of curvature of the 20 m/s, 45° throw at its launch, under 9.8 m/s², from equation {{num:eq:radius-from-motion}} and from equation {{num:eq:radius-graph}}, and explain why it is larger than at the top.
::: shows
ρ = v³/|$v_x$ g| = v²/(g cos 45°) = {{eval:number(ch03.answers()["rho_launch"], 4)}} m; from the graph, y′ = 1 and y″ = −g/$v_x$², giving 2^{3/2} $v_x$²/g, the same. At the top ρ = {{eval:number(ch03.answers()["rho_apex"], 4)}} m: the speed is least there and the whole pull is normal.
:::

::: problem p-spiral derivation
(★★★) A bead moves out along a spoke of a wheel at a steady 1 m/s while the wheel turns at a steady 1 rad/s. Find the polar components of its acceleration when it is 2 m from the hub, and say which term has no counterpart in a fixed frame.
::: shows
r′ = 1 m/s, r″ = 0, θ′ = 1 rad/s, θ″ = 0: a_r = −r θ′² = −2 m/s², a_θ = 2 r′ θ′ = 2 m/s². The 2 r′ θ′ comes from the turning of e_r and e_θ.
:::

::: problem p-theorem-i derivation
(★★) Derive Huygens's Theorem I from v²/R, and find by how much the acceleration of a horse at the rim of a carousel exceeds that of a child at a third of the radius.
::: shows
At a common period T, v = 2πR/T and v²/R = 4π²R/T², in proportion to R: the horse's is three times the child's.
:::

::: problem p-parabola-evolute derivation
(★★★) Find the evolute of the parabola y = x²/2. Show that it is the curve (Y − 1)³ = (27/8) X², the semicubical parabola, and compare the distance from its cusp to the parabola's vertex with Huygens's Proposition VIII of Part III, where the curve y³ = M x² unwound from its cusp draws a parabola whose vertex lies 8/27 of M from the cusp.
::: shows
y′ = x, y″ = 1, ρ = (1 + x²)^{3/2}; N = (−x, 1)/√(1 + x²); c = (x, x²/2) + (1 + x²)(−x, 1) = (−x³, 1 + 3x²/2). With X = −x³ and Y − 1 = 3x²/2, (Y − 1)³ = (27/8) x⁶ = (27/8) X². Here M = 27/8, and the cusp (0, 1) is 1 = (8/27) M from the vertex (0, 0), as Huygens has it.
:::

::: problem p-chain estimate
(★★★) In the Fourth Day Salviati says that a chain hung by its two ends "bends and fits itself to the parabola", the more closely "as the parabola is drawn with less curvature".[@galileo1914twonew, 290] A balance of the tensions along a hanging chain gives its curve as y = a (cosh(x/a) − 1), where cosh u = 1 + u²/2 + u⁴/24 + …. Show that the chain and the parabola y = x²/(2a) have the same radius of curvature at the lowest point, and find by what fraction of its height the chain exceeds the parabola at x = 0.1 a.
::: shows
Both have y′ = 0 and y″ = 1/a there, so ρ = a for both; the chain exceeds the parabola by a (x/a)⁴/24 + …, a fraction (x/a)²/12 of the parabola's height, {{eval:number(ch03.answers()["chain_share_10"] * 100, 3)}} % at x = 0.1 a: close for a shallow chain, and growing as the square of the span, as Salviati says.
:::

::: problem p-moon-minute computational
(★★) From today's figures, the Moon at 384 400 km and its sidereal month of 27.32166 days, find how far the Moon falls below its tangent in one minute, and compare it with Newton's 15 feet 1 inch 1 4/9 lines.
::: shows
½ (4π²a/T²)(60 s)² = {{eval:number(ch03.answers()["moon_minute"], 5)}} m, against Newton's 15.0934 Paris feet = 4.9029 m, his figure including the Sun's factor of Proposition III; the bare figure from his own distance and period is 15.009 feet, 4.8755 m.
:::

## Further reading

- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems*, translated by Stillman Drake (Modern Library, 2001), Second Day, pp. 167–169 and 216–218: the stone from the mast and the cabin below decks.
- Galileo Galilei, *Dialogues Concerning Two New Sciences*, translated by Henry Crew and Alfonso de Salvio (Macmillan, 1914), Fourth Day, pp. 244–294: the semi-parabola, the tables of ranges and altitudes, and the hanging chain.
- Stillman Drake and James MacLachlan, "Galileo's Discovery of the Parabolic Trajectory", *Scientific American* 232, no. 3 (1975), and David K. Hill, "Dissecting Trajectories", *Isis* 79 (1988): two readings of folio 116v.
- David A. Dickey and J. Tim Arnold, "Teaching Statistics with Data of Historic Significance", *Journal of Statistics Education* 3, no. 1 (1995): folio 116v's data and its companion table, with a discussion of fitting them.
- Cuneiform Digital Library Initiative, artifact P255048, YBC 7289: the tablet's transliteration and photographs.
- Christiaan Huygens, *De vi centrifuga*, in the *Œuvres complètes*, vol. 16 (1929), pp. 268–274 for Propositions II to V: the centrifugal force, in Latin with a French translation.
- Christiaan Huygens, *Horologium oscillatorium* (Paris, 1673), translated by Ian Bruce: Part III on evolutes and Part V on the centrifugal force, in Latin and English.
- Isaac Newton, *The Mathematical Principles of Natural Philosophy*, translated by Andrew Motte (New York, 1846), Book I, Proposition IV with its corollaries and scholium, and Book III, Propositions III and IV: the inverse square from Kepler's rule, and the Moon test.
- Eugene F. Krause, *Taxicab Geometry* (Dover, 1986): the geometry of the taxicab metric.
