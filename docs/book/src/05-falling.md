# Falling

Among the papers on motion that Galileo{{index:Galilei, Galileo!inclined plane experiment}} kept, bound today as manuscript 72 of the Biblioteca Nazionale Centrale in Florence, is a sheet whose reverse, folio 107v, carries a small table of three columns. The middle column counts from 1 to 8. The left column holds the squares of those counts, 1, 4, 9 and so on to 64. The right column holds eight lengths in the small unit Galileo called the *punto*, the point: 33 as Stillman Drake{{index:Drake, Stillman}} read the first, 32 as the electronic edition of the manuscript transcribes it, then 130, 298, 526, 824, 1192, 1620 and 2104.[@galileo-ms72, fol. 107v, C01; @drake1975music, 100–101, as quoted by R. Pisano and V. Cioci (2018)] Divide each by the first. The quotients, 1, 3.94, 9.03, 15.94, 24.97, 36.12, 49.09 and 63.76, lie close to the squares in the left-hand column.

The page says nothing about where the lengths came from. Drake read them as the distances a ball had rolled down an inclined plane from rest at the ends of eight equal times, and the rest of the sheet supports him. If he is right, Galileo had found the law of falling bodies in a form that needs no clock with a scale and no ruler of known length: the distances from rest grow as the squares of the times. Kepler's laws, in the chapter before, held the motions of bodies nobody could touch. This law holds a motion anyone can make on a table, and it can be tested as hard as one likes.

## The mean-speed rule {#sec:mean-speed}

The law was within reach of mathematics for almost three centuries before Galileo measured it. At Oxford, in the 1330s, scholars found a rule for a motion whose speed grows uniformly: the distance it covers in a given time is the distance it would cover in the same time at a steady speed equal to its speed at the middle instant.[@kirschner2025oresme, 2.6] The rule is usually called the Merton rule, or the mean-speed theorem.

The first proof of it is by a figure, and it is due to Nicole Oresme{{index:Oresme, Nicole}} (about 1323 to 1382), master of theology in 1355 and later bishop of Lisieux.[@oconnor-oresme] In his *Tractatus de configurationibus qualitatum et motuum*, the treatise on the configurations of qualities and motions, Oresme represented any quality that varies over a stretch, the heat along a rod or the speed through a time, by a figure: the stretch is a base line, the *longitudo*, and over each of its points a perpendicular, a *latitudo*, stands as high as the intensity there.[@kirschner2025oresme, 2.6] A uniform speed gives a rectangle. A speed that grows uniformly from rest gives a right triangle, its height rising in proportion to the distance along the base. The perpendiculars fill the figure, and Oresme took the figure's area as the measure of the whole quantity: for a motion, the distance covered.

With that reading the mean-speed rule becomes a theorem about triangles ({{ref:fig:configuration}}). Let the base $AB$ be the time, and let $EB$, at right angles to it, be the last speed. The triangle $AEB$ is the motion from rest. Bisect $EB$ at $F$, and draw $FG$ parallel to $AB$, meeting the perpendicular at $A$ in $G$ and the slanting side $AE$ in $I$. The rectangle $AGFB$ is a uniform motion at half the last speed, the speed at the middle instant.

::: figure configuration
{{svg:ch05.configuration}}
A motion from rest whose speed grows uniformly, drawn as Oresme drew a uniformly varying quality and as Galileo drew his Theorem I: the time is the base $AB$, the speed at each instant the parallel standing there, the last speed $EB$. The rectangle $AGFB$ stands at half of $EB$. What the rectangle lacks in the shaded triangle $IEF$ it holds in the shaded triangle $AGI$, so the two figures have equal areas.
:::

::: proof The triangle AEB and the rectangle AGFB have equal areas
The rectangle and the triangle share the trapezium $AIFB$, and the two pieces left over are congruent.

- $F$ bisects $EB$, so $EF = FB$, and $FB = GA$ because $AGFB$ is a rectangle; hence $EF = GA$.
- The angles at $F$ and at $G$ are right, and the angles at $I$ are vertically opposite and so equal.
- Two triangles with two angles and a side opposite one of them equal are congruent (Euclid, *Elements* I.26), so the triangles $IEF$ and $AGI$ are congruent, and their areas are equal.
- The triangle $AEB$ is the trapezium $AIFB$ with $IEF$ added; the rectangle $AGFB$ is the same trapezium with $AGI$ added. The two areas are equal.
:::

The proof needs nothing but Euclid. What it does not supply is a reason to think that any motion in nature has a speed growing uniformly in time. That is the question folio 107v answers.

## The inclined plane {#sec:plane}

### The folio

The folio's table, transcribed with the signs Galileo wrote beside four of its entries:

| Count | Square | Distance, punti | Sign |
|---|---|---|---|
| 1 | 1 | 33 (Drake), 32 (edition) | |
| 2 | 4 | 130 | − |
| 3 | 9 | 298 | + |
| 4 | 16 | 526 | + |
| 5 | 25 | 824 | |
| 6 | 36 | 1192 | − |
| 7 | 49 | 1620 | |
| 8 | 64 | 2104 | |

The page does not say what the signs mean, and they do not all fit one comparison. Against the first distance times the square, two fit: 130, marked minus, is a little less than 4 × 33 = 132, and 298, marked plus, a little more than 9 × 33 = 297. Two do not: 526, marked plus, is less than 16 × 33 = 528, and 1192, marked minus, is more than 36 × 33 = 1188. The page states no apparatus, no date and no uncertainty.

Drake's reconstruction supplies the apparatus. A grooved inclined plane "slightly over 2100 punti long had been tilted 60 punti, to an angle of 1.7 degrees with the horizontal", a bronze ball descended the groove from rest "repeatedly, while Galileo divided the time into 8 equal intervals, probably by singing a tune at beats of 0.55 second each", and the third column records where the ball was at the end of each interval.[@drake1990pioneer, 10] The tilt, the beat and the song are Drake's inferences; the page gives none of them. Renn, Damerow, Rieger and Camerota have read the same table as a record of a different kind, the heights of a hanging chain.[@vergaracaffarelli2005, 8–9] What follows reads the table as Drake did and says where the argument depends on it.

The margins show how the distances were measured. Several are written as a whole number of sixties and a remainder:

::: forms Folio 107v, the margin calculations
| sixties | remainder | sum |
|---|---|---|
| 4 × 60 | 58 | 298 |
| 8 × 60 | 46 | 526 |
| 13 × 60 | 44 | 824 |
| 19 × 60 | 49 | 1189 |
::: modern
The edition transcribes four blocks of arithmetic in the margin, each a multiple of 60 punti and a remainder.[@galileo-ms72, fol. 107v, C02–C05] Three give the entries of the table; the fourth gives 1189, three punti short of the 1192 in the table.
:::

This is the arithmetic, Drake argued, of someone who laid a rule of 60 punti end to end along the groove and read the remainder off its divisions.[@drake1975music, 101; @vergaracaffarelli2005, 2–3] The finest division of such a rule was one punto. Its length is not on the folio. Drake measured a line that folio 166r labels 180 punti and found it 174 mm long, a punto of 29/30 mm; he later used 0.94 mm, from the divisions of Galileo's proportional compass; Vergara Caffarelli{{index:Vergara Caffarelli, Roberto}} argues for 2.29 mm, a 240th of a Florentine braccio.[@drake1975music, 101; @drake1990pioneer, 10; @vergaracaffarelli2005, 7] Another block on the same sheet lists the odd numbers 1, 3, 5, …, 15.[@galileo-ms72, fol. 107v, C08]

### The reduction by ratios

The times are counted in equal units, so whatever the unit was, the time of the *n*-th entry is $n$ units, and the ratio of two times is a ratio of whole numbers. A ratio of two distances does not depend on the length of a punto. The folio can therefore be read without knowing either unit, by asking whether the ratio of each distance to the first is the ratio of the squares of their times, $n² : 1$.

| $n$ | $d_n$, punti | $d_n/d_1$, first 33 | $d_n/d_1$, first 32 | $n²$ |
|---|---|---|---|---|
| 1 | 33 or 32 | 1 | 1 | 1 |
| 2 | 130 | 3.94 | 4.06 | 4 |
| 3 | 298 | 9.03 | 9.31 | 9 |
| 4 | 526 | 15.94 | 16.44 | 16 |
| 5 | 824 | 24.97 | 25.75 | 25 |
| 6 | 1192 | 36.12 | 37.25 | 36 |
| 7 | 1620 | 49.09 | 50.62 | 49 |
| 8 | 2104 | 63.76 | 65.75 | 64 |

With the first distance 33, every quotient is within 1 % of its square. With 32, the quotients run 2 to 3 % high from the third row on, because every one of them is divided by the shortest distance on the page, where a single punto is 3 % of the whole.

A second reading uses the distances covered in each beat, the differences of successive entries, against the odd numbers in the folio's margin:

| beat | gain $d_n − d_{n−1}$, punti | gain ÷ 33 | odd number |
|---|---|---|---|
| 1 | 33 | 1 | 1 |
| 2 | 97 | 2.94 | 3 |
| 3 | 168 | 5.09 | 5 |
| 4 | 228 | 6.91 | 7 |
| 5 | 298 | 9.03 | 9 |
| 6 | 368 | 11.15 | 11 |
| 7 | 428 | 12.97 | 13 |
| 8 | 484 | 14.67 | 15 |

The two readings are one fact seen twice. If the distances at the ends of the beats are as 1, 4, 9, 16, …, the distances within the beats are as the differences 1, 3, 5, 7, …, because the square of $n$ exceeds the square of $n − 1$ by $2n − 1$. The section on the difference table below proves it by a figure the Greeks knew.

### How close is close

The quotients and the gains lie near the squares and the odd numbers, but not on them. The question is whether the misses are the size the measurement allows, and for that each distance needs its uncertainty.

A reading to a rule whose finest division is one punto has a least count of 1 punto, and by the Prologue's rule its standard uncertainty is 1/√12 = 0.29 punto ({{ref:sec:P2/propagation}}). That is one error among several, and the smallest: the rule was laid end to end up to 35 times, each joint adding an error, and the ball's place at the end of a beat had to be marked while it moved. The record shows how large the other errors were. If the law of squares holds, the quotient $d_n/n²$ is the same number for every row, the distance covered in the first beat. The eight quotients, with the first distance 33, are

33, 32.5, 33.11, 32.88, 32.96, 33.11, 33.06, 32.88 punti.

Their mean and spread, by the Prologue's Type A evaluation:

- the mean is $q̄$ = 263.49/8 = 32.94 punti;
- the experimental standard deviation is $s$ = 0.20 punto, 0.61 % of the mean;
- the standard uncertainty of the mean is $s/√8$ = 0.071 punto.

The least count's share of the spread is far smaller. A reading uncertainty of 0.29 punto in $d_n$ becomes 0.29/$n²$ in $d_n/n²$: 0.29 in the first row, 0.032 in the third and 0.0045 in the last. The six rows from the third on scatter by $s$ = 0.11 punto, three to twenty-five times the least count's reach ({{ref:fig:folio}}). Something else was larger: the timing, or the marking of the ball's place.

::: figure folio
{{svg:ch05.folio_figure}}
Folio 107v read as Drake read it. Left: the eight distances against the count of beats, and the curve 32.94 $n²$ through them. Right: each distance divided by the square of its count. The bars are the least count's reach, half a punto divided by $n²$; they shrink from the first row to the last, but the quotients do not draw together as the bars do. The band is the mean plus and minus the spread $s$ of the eight. The hollow point is the first distance read as 32.
:::

The size of the timing error the scatter implies can be found from the law itself. When a distance goes as the square of the time, an error of a fraction $ε$ in the time makes an error of $2ε$ in the distance. A spread of 0.11/33 = 0.34 % in the quotients of the later rows, near the fifth beat, is then an error of 0.17 % in the time, and 0.17 % of 5.5 beats is a hundredth of a beat: 5 ms if Drake's beat of 0.55 s is right. The same spread could equally come from marking the ball 3 to 7 punti from where it was at the longer distances. The folio cannot tell the two apart. Either way, the record was made to about a hundredth of a beat, or a few punti in two thousand.

The spread gives the test its strength. Suppose the distances grew not as $n²$ but as $n^b$ for some other power $b$. Then the quotient $d_n/n²$ would grow along the rows as $n^{b − 2}$, slowly for $b$ near 2 but steadily. Split the rows into halves, as Kater's runs were split in {{ref:sec:P2/verdict}}:

- rows 1 to 4: mean 32.87 punti, standard uncertainty 0.13;
- rows 5 to 8: mean 33.00 punti, standard uncertainty 0.053;
- difference 0.13 ± 0.14 punto, $z$ = 0.91.

The halves agree. The ratio of their means, 33.00/32.87 = 1.0040, measures how much $n^{b − 2}$ grew between the halves. In common logarithms, the mean of log $n$ over rows 5 to 8 exceeds the mean over rows 1 to 4 by 0.461, so

b − 2 = log 1.0040 / 0.461 = 0.001 73/0.461 = 0.004 ± 0.004,

the uncertainty carried from the halves' uncertainties by the Prologue's rule for a quotient.

At three standard uncertainties the power lies between 1.992 and 2.016. Read with the first distance 32, the same test gives $b − 2$ = 0.011 ± 0.007, which also holds 2 within two standard uncertainties. A distance growing in proportion to the time, $b$ = 1, would make the eighth distance 8 times the first; it is 64 times the first, and the rival is not in the running.

The power is all the folio fixes. The distance of the first beat, 32.94 punti, becomes a length only with the punto, and the beat becomes a time only with Drake's 0.55 s; neither is on the page.

::: sim
`worlds/book/GALILEO_INCLINED_PLANE.scene` is Drake's reconstruction as a world, written from its laws: a bronze ball rolls from rest down a straight groove that rises 60 parts in 2100, in the Earth's pull computed from the planet's mass at the ball's place. The program names one coordinate, the distance along the groove, gives the ball's place as a function of it, and states the energy of the ball's spin for rolling without slipping, a fifth of $m v²$; the compiler forms the Lagrangian from the places, the spin and the field, derives the equation of the coordinate itself, and steps it at 0.002 s. Nothing in the program states the law of squares. Watches report the moment the ball passes each of the folio's distances, with the punto taken as 0.94 mm:

| distance, punti | passed at, s | ÷ first time | count $n$ |
|---|---|---|---|
| 33 | 0.556 382 | 1 | 1 |
| 130 | 1.104 302 | 1.985 | 2 |
| 298 | 1.671 955 | 3.005 | 3 |
| 526 | 2.221 310 | 3.992 | 4 |
| 824 | 2.780 226 | 4.997 | 5 |
| 1192 | 3.343 910 | 6.010 | 6 |
| 1620 | 3.898 290 | 7.006 | 7 |
| 2104 | 4.442 624 | 7.985 | 8 |

The ball passes the folio's distances at intervals of 0.555 s, within 0.3 % of whole multiples of the first, the same agreement the folio shows; Drake's beat, 0.55 s, agrees to 1 %. The check beside the run is the closed form for a ball rolling on a plane in a uniform pull, $d = (5/14) g (h/l) t²$, with $h/l$ = 60/2100 and $g$ = 9.820 223 m/s², the pull at the planet's surface: it gives 0.556 382 23 s for 33 punti, and the run's moment, 0.556 382 24 s, agrees to the eighth decimal place.
:::

### The plane of 1638

Galileo published an account of such trials in 1638, in the Third Day of the *Two New Sciences*, and it describes an apparatus larger and steeper than Drake's reconstruction. Salviati tells it:

> A piece of wooden moulding or scantling, about 12 cubits long, half a cubit wide, and three finger-breadths thick, was taken; on its edge was cut a channel a little more than one finger in breadth; having made this groove very straight, smooth, and polished, and having lined it with parchment, also as smooth and polished as possible, we rolled along it a hard, smooth, and very round bronze ball.[@galileo1914twonew, 178]

One end was raised "some one or two cubits above the other" ({{ref:fig:apparatus}}). They measured the time of a descent until "the deviation between two observations never exceeded one-tenth of a pulse-beat"; then

> we now rolled the ball only one-quarter the length of the channel; and having measured the time of its descent, we found it precisely one-half of the former. Next we tried other distances, comparing the time for the whole length with that for the half, or with that for two-thirds, or three-fourths, or indeed for any fraction; in such experiments, repeated a full hundred times, we always found that the spaces traversed were to each other as the squares of the times, and this was true for all inclinations of the plane.[@galileo1914twonew, 179]

The clock was a vessel of water raised above the plane, with a thin pipe soldered to its bottom. The water that ran out during a descent was caught in a glass and "weighed, after each descent, on a very accurate balance; the differences and ratios of these weights gave us the differences and ratios of the times".[@galileo1914twonew, 179] The clock, like the folio's beats, gives ratios of times and needs no unit.

::: figure apparatus
{{svg:ch02.plane_apparatus}}
The inclined plane and water clock of the Third Day, drawn to the dimensions Salviati gives. The board is 12 cubits long; its upper end is raised one cubit (solid) or two (dashed), so that the plane rises at about 4.8° or 9.6°. The inset is the board's section, half a cubit wide and three finger-breadths thick, with the channel cut along its edge. The water that drains from the vessel into the cup on the balance while the ball rolls is weighed, and its weight is the time.
:::

The account of 1638 gives no table, and its precision is stated in words. A tenth of a pulse-beat is roughly a tenth of a second, a much coarser timing than the hundredth of a beat that the folio's scatter implies. The two records are not the same experiment, and the account does not say which numbers its "full hundred times" produced.

## The Third Day {#sec:third-day}

### Two rules for speed

The Third Day of the *Two New Sciences* treats "naturally accelerated motion", and it opens on a choice between two rules. Sagredo proposes the first: that a falling body's speed grows in proportion to the distance it has fallen, so that a body falling from four cubits strikes with twice the speed of one falling from two. Simplicio agrees: these propositions, he says, "ought to be conceded without hesitation or controversy".[@galileo1914twonew, 167–168] Salviati answers that they are "as false and impossible as that motion should be completed instantaneously":

> If the velocities are in proportion to the spaces traversed, or to be traversed, then these spaces are traversed in equal intervals of time; if, therefore, the velocity with which the falling body traverses a space of eight feet were double that with which it covered the first four feet (just as the one distance is double the other) then the time-intervals required for these passages would be equal. But for one and the same body to fall eight feet and four feet in the same time is possible only in the case of instantaneous [discontinuous] motion.[@galileo1914twonew, 168]

The argument compares two motions point by point. Under the first rule, the body at each place of the eight feet goes twice as fast as it went at the corresponding place of the first four, the place at half the distance. A stretch twice as long covered everywhere at twice the speed takes the same time. So the first four feet and the whole eight take equal times, and the second four feet take none. The same argument applied to the first four feet and the first two shows that the second two take no time, and so on down: under this rule a body could never leave its place of rest, or else it would cover every distance at once. Galileo takes the other rule.

### The definition and the assumption

::: forms Third Day, the definition of uniformly accelerated motion
A motion is said to be equally or uniformly accelerated when, starting from rest, its momentum (*celeritatis momenta*) receives equal increments in equal times.[@galileo1914twonew, 169]
::: modern
For a body starting from rest at the time 0, the speed $v$ at the time $t$ is

v = a t,  {#eq:uniform-acceleration}

with $a$ the same at every instant: the *acceleration*, the speed gained per unit of time.
:::

Galileo's *momenta* of speed are degrees of speed; the quantity later called momentum is another thing. The definition is a choice among possible motions. To claim that falling bodies make this motion, Galileo needs one more thing, and he states it: "the Author makes a single assumption",

> The speeds acquired by one and the same body moving down planes of different inclinations are equal when the heights of these planes are equal.[@galileo1914twonew, 169]

The height of a plane is the vertical drop from its top to the level of its foot. The speed at the foot of any plane is the speed the body would have after falling that height straight down. Sagredo accepts it at once for hard, smooth planes and a perfectly round ball, with "all resistance and opposition having been removed". Salviati wants more, and offers an experiment with a pendulum ({{ref:fig:nail}}).

A lead bullet of one or two ounces hangs from a nail $A$ in a wall by a fine thread $AB$, four to six feet long. A horizontal line $CD$ is drawn on the wall. Pulled aside to $C$ and let go, the bullet swings down the arc $CB$ and up the arc $BD$ "till it almost reaches the horizontal $CD$, a slight shortage being caused by the resistance of the air and the string". Then a second nail is driven into the wall below $A$, at $E$, so that when the bullet passes $B$ the thread catches on it and the bullet swings on a shorter thread about $E$, along a steeper arc $BG$:

> Now, gentlemen, you will observe with pleasure that the ball swings to the point G in the horizontal, and you would see the same thing happen if the obstacle were placed at some lower point, say at F, about which the ball would describe the arc BI, the rise of the ball always terminating exactly on the line CD.[@galileo1914twonew, 171]

The speed at $B$ is the same in every case, since the bullet has come down the same arc $CB$. What that speed can do, it does through every arc: it lifts the bullet back to the height it came from, whatever the path. Read backwards, the speed gained in falling through any of the arcs $DB$, $GB$, $IB$ to $B$ is the speed that lifts the bullet through it, and these are all equal. The speed at the bottom depends on the height fallen and not on the path. When the nail is placed so low that the thread below it cannot reach the height of $CD$, the thread "leaps over the nail and twists itself about it": the bullet still has speed to spare at the top of its small circle.

::: figure nail
{{svg:ch05.nail_pendulum}}
The pendulum with a nail, after the Third Day's figure. Let go from $C$, the bullet swings through $B$ to $D$ on the horizontal line $CD$. With a nail at $E$ the thread is caught as the bullet passes $B$, and it rises along the steeper arc $BG$ about $E$; with a nail at $F$, along the arc $BI$. Every arc ends on the line $CD$.
:::

Salviati is careful about what the experiment shows. It concerns arcs, and the assumption concerns planes; a ball running down one plane and up another meets an angle where the planes join, and loses speed there. He takes the assumption as a postulate, "the absolute truth of which will be established when we find that the inferences from it correspond to and agree perfectly with experiment".[@galileo1914twonew, 172]

### Theorems I and II

::: forms Third Day, Theorem I, Proposition I
The time in which any space is traversed by a body starting from rest and uniformly accelerated is equal to the time in which that same space would be traversed by the same body moving at a uniform speed whose value is the mean of the highest speed and the speed just before acceleration began.[@galileo1914twonew, 173]
::: modern
A body that starts from rest and reaches the speed $v$ in the time $t$ under a uniform acceleration covers the distance

d = ½ v t.  {#eq:mean-speed}
:::

Galileo's proof is Oresme's figure, with the time as the line $AB$, the speeds as the parallels to $EB$ standing on it, and the rectangle $AGFB$ at half the last speed ({{ref:fig:configuration}}). He argues from the parallels, and areas do not enter: "the sum of all the parallels contained in the quadrilateral is equal to the sum of those contained in the triangle $AEB$; for those in the triangle $IEF$ are equal to those contained in the triangle $GIA$, while those included in the trapezium $AIFB$ are common".[@galileo1914twonew, 173] Each parallel is a speed at an instant, and the whole set of them, the "sum of all the parallels", stands for the distance. The step from instants to the distance is the step Oresme took when he read area as quantity, and neither of them justifies it further. It becomes a theorem with the integral, in Chapter 11.

::: forms Third Day, Theorem II, Proposition II
The spaces described by a body falling from rest with a uniformly accelerated motion are to each other as the squares of the time-intervals employed in traversing these distances.[@galileo1914twonew, 174]
::: modern
For two times $t₁$ and $t₂$ of one uniformly accelerated motion from rest,

d₁ : d₂ = t₁² : t₂²,  {#eq:squares}

or, with equations {{num:eq:uniform-acceleration}} and {{num:eq:mean-speed}}, $d = ½ a t²$.
:::

The proof is two steps of proportion.

::: proof Theorem II
Replace each accelerated motion by its uniform motion at half its last speed, then compound two ratios.

1. By Theorem I, the distance covered in the time $t₁$ is the distance covered in $t₁$ at the uniform speed $½ v₁$, and likewise for $t₂$ with $½ v₂$.
2. For uniform motions, the ratio of the distances is the ratio of the speeds compounded with the ratio of the times (Proposition IV of the book on uniform motion that opens the Third Day): $d₁ : d₂ = (½ v₁ : ½ v₂)$ compounded with $(t₁ : t₂)$.
3. Under uniform acceleration the speeds are as the times, by the definition: $½ v₁ : ½ v₂ = v₁ : v₂ = t₁ : t₂$.
4. So $d₁ : d₂$ is the ratio $t₁ : t₂$ compounded with itself, the duplicate ratio, which is $t₁² : t₂²$.
:::

The ratio of the times "compounded with itself" is what Kepler called the duplicate ratio in {{ref:sec:4/harmonices}}: the ratio of the squares. Galileo never writes $d = ½ a t²$. An equation between a distance and the square of a time would multiply quantities of different kinds, which Euclid's theory of proportion does not do ({{ref:sec:P1/proportion}}); a ratio of distances equal to a ratio of squared times compares like with like.

### The odd numbers and the mean proportional

Two corollaries follow, and each turns the theorem into something that can be measured with no unit at all.

::: forms Third Day, Theorem II, Corollary I
Hence it is clear that if we take any equal intervals of time whatever, counting from the beginning of the motion, such as AD, DE, EF, FG, in which the spaces HL, LM, MN, NI are traversed, these spaces will bear to one another the same ratio as the series of odd numbers, 1, 3, 5, 7.[@galileo1914twonew, 175]
::: modern
The distances covered in successive equal times from rest are as 1 : 3 : 5 : 7 : …, because

n² − (n − 1)² = 2n − 1.  {#eq:odd}
:::

This is the folio's second column of differences. Corollary II is the inclined plane's rule for timing:

::: forms Third Day, Theorem II, Corollary II
… starting from any initial point, if we take any two distances, traversed in any time-intervals whatsoever, these time-intervals bear to one another the same ratio as one of the distances to the mean proportional of the two distances.[@galileo1914twonew, 180]
::: modern
For distances $d₁$ and $d₂$ from rest, with $m$ the mean proportional of the two, $d₁ : m = m : d₂$, or $m = √(d₁ d₂)$,

t₁ : t₂ = d₁ : m.  {#eq:mean-proportional}
:::

Applied to the trial of 1638: a quarter of the channel against the whole, $d₁ : d₂$ = 1 : 4. The mean proportional of 1 and 4 is 2, since 1 : 2 = 2 : 4, so the times are as 1 : 2. That is the "precisely one-half" Salviati reports. The mean proportional is constructed with straightedge and compass (*Elements* VI.13), so Corollary II turns a ratio of distances into a ratio of times by a drawing.

### Planes and chords

The folio's ball rolled down a plane; it did not fall. For the plane to stand in for the fall, the motion on a plane must be the same kind of motion, uniformly accelerated, and it must be related to the fall by a rule. The rule comes from a lemma of statics, which Salviati attributes to a treatise on mechanics written at Padua for students. The passage that proves it is not in the edition of 1638: Vincenzo Viviani wrote it at Galileo's suggestion for a later edition, as the translators note.[@galileo1914twonew, 180, n.]

::: forms Third Day, the lemma on the inclined plane
Place upon the plane FA a body G connected to the weight H by means of a cord passing over the point F … in order to hold the weight G at rest, one must give H a weight smaller in the same ratio as the distance CF is smaller than FA. If we do this, FA : FC = weight G : weight H; then equilibrium will occur.[@galileo1914twonew, 182–183]
::: modern
On a smooth plane of length $l$ and height $h$, the part of a body's weight $W$ that acts along the plane is

W_∥ = W h/l.  {#eq:plane-weight}
:::

The argument is the lever's, in the form of displacements. When $G$ moves up the whole length $FA$, it rises only the height $FC$, and moving horizontally costs a heavy body nothing, since it brings it neither nearer to nor farther from the common centre of heavy things. Meanwhile $H$, hanging from the cord, falls the whole length $FA$. Two weights balance when their weights are inversely as the heights they rise and fall together, so $G : H = FA : FC$. The weight that holds $G$ on the plane is the measure of its tendency to descend there, and the tendency along the plane is to the tendency straight down as $FC$ to $FA$.

A body on a plane therefore gains speed as in a fall, uniformly, but more slowly, in the ratio of height to length. Theorem III follows from the assumption of equal speeds at equal heights and Theorem I.

::: forms Third Day, Theorem III, Proposition III
If one and the same body, starting from rest, falls along an inclined plane and also along a vertical, each having the same height, the times of descent will be to each other as the lengths of the inclined plane and the vertical.[@galileo1914twonew, 185]
::: modern
For a plane of length $l$ and height $h$, the time down the plane and the time to fall the height are in the ratio

t_plane : t_fall = l : h.  {#eq:plane-time}
:::

::: proof Theorem III, by Theorem I
Both motions end at the same speed and start from rest, so their mean speeds are equal.

1. By the assumption, the body reaches the foot of the plane and the foot of the vertical with the same speed $v$, since the heights are equal.
2. By Theorem I, each distance is covered in the time it would take at the uniform speed $½ v$, the same for both.
3. Two distances covered at the same uniform speed take times in the ratio of the distances. So $t_plane : t_fall = l : h$.
:::

Sagredo gives this proof; Salviati's is longer.[@galileo1914twonew, 186] With the planes of 1638 the ratio is easy to state: the board, 12 cubits long and raised 1 cubit, makes the time down the board 12 times the time to fall 1 cubit. On Drake's plane, 2100 punti long and raised 60, the ratio is 35. With the punto at 0.94 mm the height is 56 mm, a fall of 0.107 s, over before a beat of a song; a ball sliding the plane would take 35 times as long, 3.75 s, and the folio's rolling ball took eight beats of 0.55 s, 4.4 s. The plane stretches a fall too fast to time into one that can be timed, by a known ratio, and leaves the law unchanged. The difference between 3.75 s and 4.4 s is the ball's rolling, which turns part of what the descent gives it into spin.

The same proportions give one of the most striking results of the Third Day.

::: forms Third Day, Theorem VI, Proposition VI
If from the highest or lowest point in a vertical circle there be drawn any inclined planes meeting the circumference the times of descent along these chords are each equal to the other.[@galileo1914twonew, 188–189]
::: modern
A body that slides from rest from the top of a vertical circle of diameter $D$ along any chord reaches the circle in the time it takes to fall the diameter, $√(2D/g)$ in the language of a later chapter.
:::

::: proof Theorem VI, by Theorem III and Corollary II
The time down a chord is to the time of falling its height as the chord to that height (Theorem III); the time of falling its height is to the time of falling the diameter as that height to the chord (Corollary II, since the chord is the mean proportional of its height and the diameter). The two ratios cancel.

Let the circle have its top at $A$ and its bottom at $F$ ({{ref:fig:chords}}), and let $AB$ be a chord, with $D$ the foot of the perpendicular from $B$ to the diameter $AF$.

1. The angle $ABF$ is right, as the angle in a semicircle (*Elements* III.31). In the right triangle $ABF$ the perpendicular $BD$ falls on the hypotenuse, so $AD : AB = AB : AF$ (*Elements* VI.8): $AB$ is the mean proportional of $AD$ and $AF$.
2. By Theorem III, the plane $AB$ and the vertical $AD$ have the same height, so $t(AB) : t(AD) = AB : AD$.
3. By Corollary II, the falls through $AD$ and $AF$ from rest take times in the ratio $t(AD) : t(AF) = AD : AB$, since $AB$ is their mean proportional.
4. Compounding, $t(AB) : t(AF)$ is $(AB : AD)$ compounded with $(AD : AB)$, which is the ratio of equality.
:::

::: figure chords
{{svg:ch05.chords}}
A vertical circle with its top $A$ and its bottom $F$. Chords from $A$ to $B$ and to $C$, with $BD$ and $CE$ perpendicular to the diameter. A body let go at $A$ reaches $B$ down the chord $AB$, $C$ down $AC$ and $F$ down the diameter in the same time.
:::

::: sim
`worlds/book/GALILEO_CHORDS.scene` lets three beads slide from rest on straight frictionless wires from the top of a vertical circle 2 m across, one down the diameter and two down chords at 30° and 60° from it, in the Earth's pull computed from the planet's mass at each bead's place. The program names a coordinate for each bead, the distance along its wire, and places the bead as a function of it; the compiler forms the Lagrangian and derives the equations. The run reports the moments the beads reach the circle: 0.638 218 355 s down the diameter, 0.638 218 367 s down the chord at 30° and 0.638 218 392 s down the chord at 60°. The check beside them is $√(2D/g)$ with $D$ = 2 m and the planet's surface pull 9.8202 m/s², 0.638 22 s. The three times agree to six parts in a hundred million. They differ at all because the pull grows by about three parts in ten million per metre of descent, and the beads descend different heights.
:::

### A rolling ball

Galileo's ball rolled. A rolling ball turns as it descends, and part of what the descent gives it goes into the turning, so it gains speed more slowly than a ball that slides without friction. For a solid ball rolling without slipping the ratio is 5/7: on any plane, at any tilt, its speed at each instant is 5/7 of the sliding ball's, a result of the mechanics of rigid bodies (Chapter 14). Because the ratio is the same at every instant, the rolling ball's motion is uniformly accelerated too, and every proportion above holds for it: the folio's squares and odd numbers, the mean proportional, Theorem III between two planes. What the rolling changes is the scale. The assumption of equal speeds at equal heights fails between a rolling ball and a falling one, and the folio's first beat, 32.94 punti, is 5/7 of what a sliding ball would cover. Galileo's proportions never compare a rolling ball with a falling one, and so never meet the factor. Folio 116v, in the next chapter, does.

::: example galileo-rolling-vs-sliding
*Time dilation and rotational inertia on Galileo's inclined channel.* On Drake's reconstruction of folio 107v, the plane has length l = 2100 punti = 1.974 m and height h = 60 punti = 0.0564 m (sin θ = h/l = 1/35), with g = 9.806 m/s².
1. *Frictionless sliding:* The tangential acceleration is a_slide = g sin θ = 9.806/35 = 0.2802 m/s². Descent over the full board takes t_slide = √(2 l/a_slide) = √(2 × 1.974 / 0.2802) = 3.754 s—exactly 35 times the vertical free-fall time t_fall = √(2 h/g) = 0.1073 s, verifying Theorem III.
2. *Solid sphere rolling without slip:* Because rotational kinetic energy ½ I ω² = ½ (⅖ m R²)(v/R)² = ⅕ m v² adds ⅖ to the translational inertia m, total kinetic energy is (7/10) m v² = m g s sin θ, giving acceleration a_roll = (5/7) g sin θ = 0.2001 m/s². The full descent takes t_roll = √(7/5) t_slide = 4.442 s. Over eight equal musical beats (Δt = 0.555 s each), the first beat covers d₁ = ½ a_roll (Δt)² = 0.0308 m = 32.8 punti, matching Galileo's folio 107v entry of 33 punti to within a single punto!
:::

::: example chord-isochronism-quantified
*Isochronous chords and the radial-gravity perturbation.* Consider a vertical circle of diameter D = 2.00 m with chords drawn from the top A at angles θ = 0° (vertical diameter), 30°, and 60° from the vertical. By Thales's theorem, each chord has length L(θ) = D cos θ and downward slope component sin(90° − θ) = cos θ. Under uniform vertical gravity g, a frictionless bead has acceleration a(θ) = g cos θ along the chord, so the transit time is

t(θ) = √(2 L(θ)/a(θ)) = √(2 D cos θ / (g cos θ)) = √(2 D/g),

cancelling cos θ identically: for D = 2 m and g = 9.8202 m/s², every chord yields t = 0.638 22 s. On the real spherical Earth of radius R_E = 6.371 × 10⁶ m, gravity increases with depth y by Δg/g ≈ 2 y/R_E. Because the 60° chord descends only y = D cos² 60° = 0.50 m while the vertical diameter descends 2.00 m, the mean pull along the diameter exceeds that along the 60° chord by ~Δy/R_E ≈ 1.6 × 10⁻⁷, shortening the diameter's transit time by Δt ≈ 5 × 10⁻⁸ s—precisely matching the 37 ns difference seen in the Lagrangian simulation above!
:::

## Riccioli's drops {#sec:riccioli}

A plane slows a fall by a ratio; a pendulum can time the fall itself. Giovanni Battista Riccioli{{index:Riccioli, Giovanni Battista}}, a Jesuit astronomer at Bologna, printed timed falls from the towers of the city in his *Almagestum novum* of 1651, in a chapter on the growth of the speed of falling bodies.[@riccioli1651almagestum, IX.4.26, 384–387] He had suspected, from "ruder experiments" made before he read Galileo, that the distances fallen in successive equal times grew "continually triple, as in these numbers: 1, 3, 9, 27". Then he read Galileo's *Dialogue* and found there the odd numbers 1, 3, 5, 7, …, and he set out in 1640 to find "nearer to the truth" with experiments of his own.[@graney2012doubting, 15–16]

The clock was a pendulum. Riccioli chose the shortest of his pendulums, "whose length measured to the center of the little bob is one and fifteen hundredths of the twelfth part of an old Roman foot", and whose single swing, half a period, he had calibrated against the passages of fixed stars across the meridian: six swings to a second, so each "stroke" was 1/6 s.[@graney2012doubting, 9] Strokes that fast cannot be counted by eye, so the observers counted in the dialect of Bologna, "Vn, du, tri, quatr, cinq, sei, sett, ott, nov, dies", raising a finger at each ten, a rhythm trained against the pendulum until it kept the pendulum's beat.[@graney2012doubting, 10] Francesco Maria Grimaldi and Giorgio Cassiani stood at the top of the Asinelli tower with one pendulum and Riccioli at the foot with another, each noting on paper the strokes that passed while a clay ball fell:

> In repeated experiments, the difference between us never reached one whole little stroke.[@graney2012doubting, 10]

The balls were of clay, eight ounces each, a basket full of them. The heights were measured by plumb line: the windows of the college for the shorter drops, the towers of St Francis (150 Roman feet), St James (189), St Petronius (200) and St Peter (208) for the longer, and above all the Asinelli, 312 feet in all and 280 from its crown to the parapet below.[@graney2012doubting, 10–11]

Riccioli did not time drops from given heights. He looked for the height from which the ball took a given number of strokes, then multiplied the count and looked again. The table of p. 387 holds three such experiments:

| Experiment | strokes $n$ | seconds | $n²$ | height, Roman feet | height ÷ $n²$ |
|---|---|---|---|---|---|
| I | 5 | 0 s 50 thirds | 25 | 10 | 0.400 |
| | 10 | 1 s 40 | 100 | 40 | 0.400 |
| | 15 | 2 s 30 | 225 | 90 | 0.400 |
| | 20 | 3 s 20 | 400 | 160 | 0.400 |
| | 25 | 4 s 10 | 625 | 250 | 0.400 |
| II | 6 | 1 s 0 | 36 | 15 | 0.417 |
| | 12 | 2 s 0 | 144 | 60 | 0.417 |
| | 18 | 3 s 0 | 324 | 135 | 0.417 |
| | 24 | 4 s 0 | 576 | 240 | 0.417 |
| | 26 | 4 s 20 | 676 | 280 | 0.414 |
| III | 6½ | 1 s 5 | 42 | 18 | 0.426 |
| | 13 | 2 s 10 | 169 | 72 | 0.426 |
| | 19½ | 3 s 15 | 381 | 162 | 0.426 |
| | 26 | 4 s 20 | 676 | 280 | 0.414 |

The time is printed in seconds and thirds, sixtieths of a second, 10 thirds to a stroke; the square of 19½ is printed 381 for 380¼.[@riccioli1651almagestum, 387] Within each experiment the heights are exactly as the squares of the counts: 10, 40, 90, 160, 250 are 10 times 1, 4, 9, 16, 25, and their differences, 10, 30, 50, 70, 90, are as 1, 3, 5, 7, 9. Riccioli's words are: "I have acknowledged the growth to follow the proportion of 10, 30, 50, 70, 90 feet, which expressed in smallest numbers is just 1, 3, 5, 7, 9".[@graney2012doubting, 16] The exactness is a property of the method. Each later height was found by searching for the place from which the ball took the multiplied count, and "in the greater distances one or another foot less or more does not introduce a difference of one whole stroke".[@graney2012doubting, 16] A height found that way is the height of the law to within the feet a stroke can tell apart.

The three experiments do not share one factor: 0.400, 0.417 and 0.426 feet per stroke squared. Each first drop was found independently, and, as Graney notes, only the first drops and the Asinelli's 280 feet are free of the multiplying ({{ref:fig:riccioli}}).[@graney2012doubting, 17] The power of the time the whole table supports, fitted with each count's uncertainty, is 1.992 ± 0.059; the air, which slows a light clay ball more the longer it falls, shifts that power by about 0.06, an estimate built from Riccioli's own drops of light and heavy balls, below.

::: figure riccioli
{{svg:ch05.riccioli_figure}}
Riccioli's heights against the squares of the strokes, from the table of p. 387. Each experiment lies on a line through the origin; the three lines differ by 6 %. The horizontal bars are one standard uncertainty in the count, a stroke over √3, carried into the square; they are longest for the longest drops.
:::

Riccioli's numbers give an acceleration in his own units. A height $h$ fallen from rest in $n$ strokes of 1/6 s gives, by $d = ½ a t²$,

g = 2h/t² = 2h/(n/6)² = 72 h/n².

The four independent drops give:

- 10 feet in 5 strokes: 72 × 10/25 = 28.8 ft/s²;
- 15 feet in 6 strokes: 72 × 15/36 = 30.0 ft/s²;
- 18 feet in 6½ strokes: 72 × 18/42.25 = 30.7 ft/s²;
- 280 feet in 26 strokes: 72 × 280/676 = 29.8 ft/s².

Their mean is 29.8 Roman feet per second squared, their standard deviation 0.8; Graney, who translated the passage, gives 29.8 ± 0.7.[@graney2012doubting, 17] To set it beside a modern value the Roman foot must be turned into metres, and there the record fails. The old Roman foot is "commonly given today as 0.296 m", which makes Riccioli's figure 8.8 m/s², 10 % below the modern value at Bologna; the Asinelli tower, 312 of Riccioli's feet and 97.38 m by the modern survey Graney cites, makes his foot 0.312 m and his figure 9.3 m/s², 5 % below.[@graney2012doubting, 17] The two readings of the foot differ by 5 %, as much as the figure's own scatter.

The comparison is cleaner in time than in acceleration, because a run can be put beside the count directly. Riccioli's longest drop is 280 feet in 26 strokes, and the count's uncertainty is its stated maximum, one stroke, taken as the half-width of an even spread: 1/√3 = 0.58 stroke.

::: sim
`worlds/book/RICCIOLI_ASINELLI.scene` lets two balls go from rest 280 Roman feet above the parapet, one with the foot at 0.296 m (82.88 m) and one at 0.312 m (87.36 m), in the Earth's pull computed from the planet's mass at each ball's place, with no air. The run proves the moments they reach the parapet: [4.1080, 4.1090] s and [4.2180, 4.2190] s, that is 24.65 and 25.31 strokes. Against Riccioli's 26 ± 0.58 strokes:

- foot 0.296 m: (26 − 24.65)/0.58 = 2.3 standard uncertainties;
- foot 0.312 m: (26 − 25.31)/0.58 = 1.2.

Both agree. The planet's pull here is a sphere's, 9.820 m/s² at the surface, against 9.806 m/s² for the GRS80 ellipsoid at Bologna's latitude, 44.5°;[@moritz2000grs80] the difference changes the times by 0.07 %, a fiftieth of a stroke. Stepped at one stroke, 1/6 s, in place of 0.001 s, the same run can say only which stroke the ball lands in: between the 24th and the 25th for the shorter foot, between the 25th and the 26th for the longer. That is the resolution of Riccioli's own count.
:::

The air was in Riccioli's drops and is not in the run. He measured its effect himself. In a fourth class of experiments he let go together, from the Asinelli's 280 feet, a hollow clay ball of 10 ounces and a solid one of 20 of the same size, and the lighter was 15 feet behind when the heavier struck.[@riccioli1651almagestum, 387] A resistance that goes as the ball's cross-section, acting on a ball whose inertia goes as its mass, holds a ball back by an amount that goes as the ratio of the two, so the 10-ounce ball lost twice what the 20-ounce one lost: the 20-ounce ball was about 15 feet short of a fall in a vacuum. A solid clay ball of 8 ounces is smaller, and its cross-section per unit of mass is larger by the cube root of 20/8:

15 ft × (20/8)^{1/3} = 15 ft × 1.357 = 20.4 ft,

or 7.3 % of 280 feet. Over the same time, a fall short by 7.3 % takes, to reach the same depth, longer by about half that share, 3.6 %, which moves the runs' 24.65 and 25.31 strokes to 25.6 and 26.3. Against 26 ± 0.58 strokes these are 0.7 and 0.5 standard uncertainties away. With or without the air, the count of 26 strokes agrees with a fall in the Earth's pull, and the comparison is limited by the length of the foot; the clock is good enough.

The proportion was what Riccioli wanted, and the proportion is what his drops establish beyond doubt: the distances fallen in equal times from rest grow as the odd numbers. He had begun "full of this suspicion" against Galileo, and in his own words "I have in fact discovered to be true that which Galileo asserted".[@graney2012doubting, 16]

## The odd numbers as a difference table {#sec:differences}

The folio's gains and Riccioli's form one pattern. Write a list of numbers, then beneath it the list of their differences, then the differences of those:

| | | | | | | | |
|---|---|---|---|---|---|---|---|
| distances | 10 | 40 | 90 | 160 | 250 | | |
| first differences | 10 | 30 | 50 | 70 | 90 | | |
| second differences | | 20 | 20 | 20 | 20 | | |

That is Riccioli's first experiment, in feet. For the folio, in punti:

| | | | | | | | | |
|---|---|---|---|---|---|---|---|---|
| distances | 33 | 130 | 298 | 526 | 824 | 1192 | 1620 | 2104 |
| first differences | 33 | 97 | 168 | 228 | 298 | 368 | 428 | 484 |
| second differences | | 64 | 71 | 60 | 70 | 70 | 60 | 56 |

The first differences of a list that grows as the squares are the odd numbers, by equation {{num:eq:odd}}, and the differences of the odd numbers are all 2. A uniformly accelerated motion, sampled at equal times, is a list whose second differences are constant. Riccioli's are exactly constant because his heights were found to fit the counts. The folio's scatter about their mean, 451/7 = 64.4 punti, by up to 8 punti either way: each second difference combines three measured distances, and so three of their errors.

That the odd numbers sum to the squares, $1 + 3 + 5 + … + (2n − 1) = n²$, can be seen in a figure ({{ref:fig:gnomon}}).

::: proof The first n odd numbers sum to n²
A square of $n$ by $n$ dots is a square of $n − 1$ by $n − 1$ dots with an L-shaped border added, and the border has $2n − 1$ dots.

1. A square of 1 dot is the first odd number, 1.
2. A square of $n − 1$ by $n − 1$ dots is enlarged to $n$ by $n$ by adding a row of $n$ dots along one side and a column of $n − 1$ more along the other: $n + (n − 1) = 2n − 1$ dots. The L-shaped border is a *gnomon*, Euclid's name for what is left of a square when a smaller square is taken from its corner.[@euclid1908elements, II Def. 2]
3. Each square is the one before with the next odd number added, so the square of side $n$ holds $1 + 3 + … + (2n − 1)$ dots, and it holds $n²$.
:::

::: figure gnomon
{{svg:ch05.gnomon}}
A square of 7 by 7 dots built from L-shaped gnomons of 1, 3, 5, 7, 9, 11 and 13 dots. Each gnomon has two more than the last, and each finished square holds the sum of the odd numbers so far: 49 = 7².
:::

Read the other way, the table is a recipe. A body that starts from rest and gains speed uniformly can be followed through the beats by addition alone, without squaring anything:

1. start with the speed 0 and the distance 0;
2. in each beat, add one unit to the speed;
3. add to the distance the mean of the speed at the beat's start and the speed at its end, which is Theorem I applied to one beat, and go to the next beat.

With one unit of speed gained per beat, the gains are ½, 3/2, 5/2, 7/2, … and the distances ½, 2, 9/2, 8, 25/2, …, half the squares, exactly. Nothing in the recipe was a square; the squares came from the additions. The recipe works because the speed grows by the same amount in every beat. A motion whose speed gains a different amount in different beats can be followed the same way, by additions with a different gain each beat, but then the step of Theorem I, which takes the mean of the speeds at the ends of a beat, is no longer exact inside the beat, and the record of the steps carries an error that a finer division of the time makes smaller. A machine that adds is such a recipe, and how it adds is a matter of its own.

::: sim
`ch05.odd_steps` in `tools/book_figures/part1_fall.py` follows the recipe in exact fractions and returns the distances ½, 2, 9/2, 8, 25/2, 18, 49/2 and 32 for the first eight beats, half the squares with no rounding. The worlds of this chapter are stepped by the integrators of the language's compiler, which add in the same way in small steps of time; Interlude A shows what changes when the additions are made in a machine's numbers.
:::

Galileo's odd numbers give the law of a body falling along one straight line. Yet as soon as those additions are performed on a finite computer rather than in exact fractions, every sum drops a trailing tail of bits. Before turning sideways to thrown stones and two-dimensional space in Chapter 6, Interlude A pauses to ask how a machine holds a real number, how it bounds what every rounding loses, and why a stepped fall still encloses the truth.

## Problems

::: problem folio-signs conceptual
Galileo marked 130 and 1192 with a minus and 298 and 526 with a plus. Compare each with the first distance times the square of its count, using first 33 and then 32.94, the mean of the quotients. Which reading of the first distance makes all four signs consistent with one comparison, if any?
:::

::: problem folio-differences computational
Find the first and second differences of the folio's distances with the first distance read as 32. What do the first two second differences become, and why do they change while the others do not?
::: shows
First differences 32, 98, 168, …; second differences 66, 70, 60, 70, 70, 60, 56. Only the first distance changed, and it enters only the first two second differences.
:::

::: problem quarter-time derivation
Use Corollary II to find the time to roll two-thirds and three-quarters of the channel of 1638, in fractions of the time for the whole channel. Construct the mean proportional of 2 and 3 with straightedge and compass, and check your construction by measuring.
::: shows
√(2/3) = 0.8165 and √(3/4) = 0.8660 of the whole time.
:::

::: problem plane-1638 estimate
The board of 1638 was 12 cubits long and raised 1 cubit. Take a cubit as 0.58 m and the pull as 9.8 m/s². Find the time for a ball to slide the board's length without friction, and the time for a solid ball to roll it, using the rolling ball's 5/7. Compare each with "one-tenth of a pulse-beat".
::: shows
Fall of 1 cubit: √(2 × 0.58/9.8) = 0.344 s; sliding the board takes 12 times as long, 4.13 s; rolling, √(7/5) times that, 4.89 s. A tenth of a pulse-beat, about 0.1 s, is 2 % of the rolling time.
:::

::: problem riccioli-tower computational
Riccioli's Asinelli tower is 312 Roman feet high, and a modern survey gives 97.38 m. Find the foot in metres and Riccioli's acceleration of 29.8 Roman feet per second squared in metres per second squared. How many strokes should a ball take to fall 280 feet in a vacuum at 9.806 m/s², with this foot?
::: shows
0.3121 m; 9.30 m/s²; t = √(2 × 87.39/9.806) = 4.222 s = 25.3 strokes.
:::

::: problem chord-time conceptual
A bead slides from rest down a chord from the top of a vertical circle to a point on it, and a second bead down a chord from a point on the circle to its lowest point. Use Theorem VI and the symmetry of the circle to show that the second bead also takes the time of a fall through the diameter.
:::

::: problem rival-rule derivation
Under Sagredo's rule, a speed in proportion to the distance fallen, compare a body's motion over the first 2 feet with its motion over the first 4, point by point. Show that the second 2 feet take no time, and explain why the argument, repeated, shows that the body cannot leave rest.
:::

## Further reading

- Galileo Galilei, *Dialogues Concerning Two New Sciences*, translated by Henry Crew and Alfonso de Salvio (1914), the Third Day, pp. 160–243.
- Stillman Drake, *Galileo: Pioneer Scientist* (1990), chapter 1, for the reading of folio 107v.
- Christopher M. Graney, "Doubting, Testing, and Confirming Galileo" (2012), Riccioli's chapter on falling bodies translated in full.
- Marshall Clagett, *Nicole Oresme and the Medieval Geometry of Qualities and Motions* (1968), for the configuration doctrine.
