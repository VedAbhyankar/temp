# Space and projectiles

A few leaves after folio 107v in the same bound manuscript, folio 116v{{index:Galilei, Galileo!folio 116v}} carries a drawing and a column of numbers. A ball rolled down an inclined plane from a chosen height, was turned to the horizontal at its foot, ran off the edge of a table and fell to the floor. The drawing shows five such flights as curves leaving one edge, and beside each Galileo wrote the height of release and the distance from the foot of the table at which the ball landed, in punti.[@galileo-ms72, fol. 116v; @dickey1995galileo, Table 1b] The heights are 300, 600, 800, 828 and 1000. The distances are 800, 1172, 1328, 1340 and 1500.

A ball let go from twice the height did not land twice as far. From 300 to 600 the distance grew from 800 to 1172, by less than half again. Galileo tested a rule on the page itself. If the speed at the foot of the plane goes as the square root of the height, and the time of the fall from the table is the same for every flight, the distance goes as the square root of the height:

d₂ : d₁ = √h₂ : √h₁. {#eq:root-law}

Galileo did not divide square roots. He squared the known distance, scaled it by the ratio of the heights, and took one root at the end. For the throw from 600 punti the margin reads, in modern form:

::: forms Folio 116v, the margin calculation for the throw from 600 punti
1600 × 800, root 1131
::: modern
d(600) = √(800² × 600/300) = √(800 × 1600) = √1 280 000 = 1131.37 punti, of which Galileo wrote the integer part.[@galileo-ms72, fol. 116v, C01] The predicted distance is the mean proportional of 800 and 1600, the construction of Corollary II of the Third Day.
:::

The same arithmetic stands beside three more throws:[@galileo-ms72, fol. 116v, C01, C06–C08]

| height, punti | square, 800 × (800 h/300) | exact root | root written | landing | landing − root |
|---|---|---|---|---|---|
| 600 | 800 × 1600 | 1131.37 | 1131 | 1172 | 41 |
| 800 | 800 × 2133⅓ | 1306.39 | 1306 | 1328 | 22 |
| 828 | 800 × 2208 | 1329.06 | 1329 | 1340 | 11 |
| 1000 | 800 × 2667 | 1460.68 | 1460 | 1500 | 40 |

For the throw from 1000 punti the folio has 2667 × 800; 800 × 1000/300 is 2666⅔, and Galileo carried the multiplier up to the next whole number. Each written root is the whole number below the exact root, so it stands for a value between it and the next integer.

Every landing lies beyond its prediction, by 0.8 % to 3.6 %. The folio states no uncertainty, and the scatter of the five landings about one curve is the only measure the page allows. Fitted in logarithms, $d$ = 46.99 √h punti, and the five landings scatter about it by 1.41 %, which is 11 punti at a landing of 800 and 21 at 1500 ({{ref:fig:folio116}}). The rule that the distance grows in proportion to the height would put the throw from 1000 at 2667 punti, against 1500. The first throw lies low against the fitted curve, by 14 punti, and Galileo's predictions inherit the shortfall, since all four were scaled from it.

::: figure folio116
{{svg:ch06.folio_116v_figure}}
Folio 116v. Dots: the five landings against the heights of release. Rings: the roots Galileo wrote, each scaled from the first throw by the square root of the ratio of the heights. The solid curve is 46.99 √h fitted to all five; the dashed curve is the closed form for a solid ball rolling down the plane and leaving a table 828 punti high, √(20 hH/7), which needs neither the punto nor the pull of the Earth.
:::

The page says nothing about the table's height. The figure of 828 punti is Drake's{{index:Drake, Stillman}} reading of the folio as it is quoted in the secondary accounts; it is not checked here against his edition of the notes, and it carries no uncertainty.[@drake1975parabolic; @hill1988dissecting] Drake and Hill{{index:Hill, David K.}} also read the apparatus differently, in particular what the short level shelf at the foot of the plane did to the ball. If the table stood at 828 punti, a solid ball that rolled without slipping and lost nothing at the bend would land at the distances of the dashed curve: 842, 1191, 1376, 1400 and 1538 punti. The five landings fall short of these by 1.6 % to 5.0 %. A ball that slid would land √(7/5) times as far as one that rolled, 18 % farther, and 20 % to 25 % beyond the landings. Whatever the bend took, the landings follow the square root of the height to their own scatter.

The table of 116v holds two motions at once, a run along the floor and a fall to it, and the rest of this chapter is about how two motions make one. Galileo argued in the *Dialogue* of 1632 that a motion shared by everything in a cabin cannot be felt; he proved in the *Two New Sciences* of 1638 that a uniform motion across and an accelerated motion down make a parabola; Descartes, in 1637, gave every point of a plane curve two numbers; and the step from a place to a vector came with a rule for adding two steps that Stevin had already found for weights.

## Galileo's ship {#sec:ship}

The argument against the Earth's motion that Galileo{{index:Galilei, Galileo!ship}} set out to answer turns on a stone and a ship. In the Second Day of the *Dialogue Concerning the Two Chief World Systems* the Aristotelian Simplicio puts it forward. A stone dropped from the top of a ship's mast falls at the foot of the mast when the ship stands still and some way behind it when the ship sails. If the Earth turned, a stone dropped from a tower would fall behind the tower's foot; it falls at the foot; so the Earth stands still. Salviati asks whether Simplicio has made the experiment of the ship. He has not, and Salviati answers that "anyone who does will find that the experiment shows exactly the opposite of what is written; that is, it will show that the stone always falls in the same place on the ship, whether the ship is standing still or moving with any speed you please." Pressed on whether he has made it himself, he replies: "Without experiment, I am sure that the effect will happen as I tell you, because it must happen that way".[@galileo2001dialogue, 167–169]

The certainty rests on two premises, which Sagredo states in the first edition: "Quando sia vero, che l'impeto, col quale si muoue la naue, resti impresso indelebilmente nella pietra, dopo che s'è separata dall'albero, e sia in oltre vero, che questo moto non arrechi impedimento, ò ritardamento al moto retto all'ingiù, naturale alla pietra, è forza, che ne segua vn'effetto merauiglioso in natura." If the impetus with which the ship moves stays impressed in the stone, indelibly, after it has left the mast, and if this motion brings no hindrance or slowing to the straight downward motion natural to the stone, a marvellous effect in nature must follow.[@galileo1632dialogo, 148] Sagredo moves the ship ashore. A gun on a tower, levelled and fired parallel to the horizon with more or less powder, sends its ball now a thousand braccia away, now four thousand, six thousand, ten thousand; all these shots take equal times, each equal to the time the ball would take to fall from the mouth of the gun to the ground if let go with no push at all.[@galileo1632dialogo, 148] A shot that carries ten times as far stays in the air no longer. Folio 116v is the same claim at the scale of a table: five flights from one edge, five distances, one time of fall.

Later in the Second Day Salviati turns the ship into a room. "Shut yourself up with some friend in the main cabin below decks on some large ship, and have with you there some flies, butterflies, and other small flying animals. Have a large bowl of water with some fish in it; hang up a bottle that empties drop by drop into a narrow-mouthed vessel beneath it." With the ship standing still, the flies go "with equal speed to all sides of the cabin", the fish swim "indifferently in all directions", the drops fall into the vessel beneath, and a thing thrown to the friend needs no stronger throw one way than another, "the distances being equal".[@galileo2001dialogue, 216–217] Then: "have the ship proceed with any speed you like, so long as the motion is uniform and not fluctuating this way and that. You will discover not the least change in all the effects named, nor could you tell from any of them whether the ship was moving or standing still."[@galileo2001dialogue, 217] The cause, in Salviati's words: "the ship's motion is common to all the things contained in it, and to the air also".[@galileo2001dialogue, 217–218]

::: forms Dialogue, Second Day, the condition on the ship's motion
"fate muouer la naue con quanta si voglia velocità: che (pur che il moto sia vniforme, e non fluttuante in quà, e in là) voi non riconoscerete vna minima mutazione in tutti li nominati effetti"[@galileo1632dialogo, 181]
::: modern
Two observers whose frames move at a constant velocity relative to each other find the same laws of motion: no experiment made inside one frame tells its uniform motion from rest. A frame that speeds up, slows down or turns is excluded by the parenthesis, "uniform and not fluctuating this way and that".
:::

The cabin is below decks for a stated reason. On deck, in the open air, "which would not follow the course of the ship", the smoke of incense would fall behind, and so would flies that strayed far; "But the difference would be small as regards the falling drops, and as to the jumping and the throwing it would be quite imperceptible."[@galileo2001dialogue, 218] Salviati ranks the effects by how strongly the air acts on them: a fly is all air resistance, a jumper almost none.

As printed, the cabin is a prediction with no record attached. No ship, no speed, no height of the bottle and no count of trials is named. The stone from the mast was dropped at sea ten years later. Pierre Gassendi{{index:Gassendi, Pierre}}, in a letter printed at Paris with the date 1642, reports that a stone let fall from the top of the mast of a moving galley "apparebat quidem lapis ad perpendiculum cadere tam ipsi, quam omnibus nobis, qui vehebamur eadem triremi", appeared to fall plumb, to the man who dropped it and to all of us carried in the same galley; seen from another galley standing still, it "apparuisset describere expositae curvae dimidium", would have appeared to describe half of the curve set out.[@gassendi1642motu, 16] The plumb fall was seen; the half-curve from the still galley is inferred, in the conditional. The letter gives no height, no speed and no measure of where the stone struck.

::: sim
`worlds/book/GALILEO_SHIP_MAST.scene` sails a ship at a steady 3 m/s. The sea holds the hull at the waterline and the wind keeps its speed, so the program prescribes the ship's place for all times, `place = (3 m/s * t, 0 m)`, a row the language labels as prescribed. Two stones start 10 m above the deck in the Earth's pull computed from the planet's mass at each stone's place. The first starts with the ship's velocity: the run begins at the instant the stone leaves the sailor's hand, in the middle of the ship's motion. The second starts at rest, as Simplicio's argument supposes. Nothing else is stated; the compiler forms the stones' motions from their masses and the planet's field. The run reports:

- both stones reach the deck at 1.427 101 567 s, equal to twelve figures;
- the first stone passes the mark 1 m along the shore at 0.333 333 343 s, the foot of the mast at 0.333 333 333 s;
- it passes the mark 4 m along at 1.333 333 942 s, the foot of the mast at 1.333 333 333 s.

The second stone strikes 4.281 m astern. The first stays over the foot of the mast to 6 × 10⁻⁷ s, and the lag it has is real: the planet pulls each stone toward its centre, and a stone 4 m along the shore is pulled back toward the vertical through the centre by $g x/R$. The lag this gives after 4/3 s, $g u t³/(6R)$, is 1.8 micrometres, 6.1 × 10⁻⁷ s at 3 m/s, as the run has it. The ship of the program sails a straight line, and the sea is round.
:::

## Composition of motions and the semi-parabola {#sec:parabola}

The Fourth Day of the *Two New Sciences* opens on the motion of projectiles. Salviati reads the Author's Latin: a particle projected along a frictionless horizontal plane moves along it with a motion "uniform and perpetual, provided the plane has no limits"; if the plane ends, the particle, passing over the edge, acquires "in addition to its previous uniform and perpetual motion, a downward propensity due to its own weight", so that the resulting motion "is compounded of one which is uniform and horizontal and of another which is vertical and naturally accelerated".[@galileo1914twonew, 244]

::: forms Fourth Day, Theorem I, Proposition I
A projectile which is carried by a uniform horizontal motion compounded with a naturally accelerated vertical motion describes a path which is a semi-parabola.[@galileo1914twonew, 245]
::: modern
x = u t, y = h − ½ g t², hence h − y = (g/2u²) x²: the drop below the start goes as the square of the distance across.
:::

Galileo proves it with two facts about the parabola, which Salviati proves first, since Sagredo has "not gone very far" in Apollonius and Simplicio does not understand "even the elementary terms".[@galileo1914twonew, 245] The first fact is the only one the theorem needs.

A parabola is the section of a right cone by a plane parallel to one of its sides. In that plane ({{ref:fig:cone}}) let $a$ be the vertex, $ad$ the axis, $bd$ the base at right angles to it, and $fe$ any other line from the curve to the axis parallel to the base. Then

bd² : fe² = ad : ae. {#eq:parabola-property}

::: proof The first property of the parabola, after Salviati's proof
Each ordinate of the parabola is the half-chord of a circle cut from the cone, and its square is a rectangle of which one side does not change.

1. Through $d$ the cone's base is a circle with diameter $ik$, and $bd$ is at right angles to $ik$. In a circle the square of a half-chord at right angles to a diameter equals the rectangle of the two pieces of the diameter (*Elements* III.35): $bd² = id · dk$.
2. Through $e$ pass a plane parallel to the base. It cuts the cone in a circle with diameter $gh$, and in the same way $fe² = ge · eh$.
3. The line $ed$ lies in the cutting plane and is parallel to the cone's side $hk$, so $eh = dk$. Hence $bd² : fe² = id · dk : ge · eh = id : ge$.
4. The points $g$ and $i$ lie on the cone's side through the vertex $a$ of the parabola, and $ge$ is parallel to $id$, so the triangles $aeg$ and $adi$ are similar: $id : ge = da : ae$.
5. So $bd² : fe² = ad : ae$.[@galileo1914twonew, 246–247]
:::

::: figure cone
{{svg:ch06.cone_lemma}}
The first property of the parabola in the plane of the section: $a$ the vertex, $ad$ the axis, $bd$ the base and $fe$ another ordinate parallel to it. The squares of the ordinates are as the lengths of the axis they cut off from the vertex.
:::

Galileo's proof of Theorem I lays the two motions on one figure ({{ref:fig:semi}}). A body moves with uniform speed along the raised horizontal $ab$, which ends at $b$. Along the line continued from $b$ the equal lengths $bc$, $cd$, $de$ stand for equal intervals of time. At $c$, $d$, $e$ drop lines parallel to the vertical $bn$, and on them lay off a fall $ci$, a fall $df$ four times as long, and a fall $eh$ nine times as long, "in proportion to the squares of cb, db, eb".[@galileo1914twonew, 249] At the end of each interval the body is at $i$, $f$, $h$. Now draw $io$, $fg$, $hl$ back to the vertical through $b$. The lines $hl$, $fg$, $io$ equal $eb$, $db$, $cb$, and $bl$, $bg$, $bo$ equal the falls $eh$, $df$, $ci$. So $hl² : fg² = eb² : db² = eh : df = lb : bg$, the ratio of equation {{num:eq:parabola-property}}, and in the same way for $fg$ and $io$: "therefore the points i, f, h, lie on one and the same parabola".[@galileo1914twonew, 249]

::: figure semi
{{svg:ch06.semi_parabola}}
The Fourth Day's figure of Theorem I. Equal times $bc$, $cd$, $de$ along the horizontal; the falls $ci$, $df$, $eh$ as 1, 4 and 9; the points $i$, $f$, $h$ on one semi-parabola with its vertex at $b$. The lines back to the vertical through $b$ meet it at $o$, $g$ and $l$.
:::

The proof shows that four points lie on a parabola, for any equal intervals. Salviati adds the converse that makes it a curve: a point off the parabola through $b$ and $h$ would make its line to the axis longer or shorter than the parabola's, and the ratio of the squares would fail.[@galileo1914twonew, 250]

Sagredo names what the argument rests on: "that the horizontal motion remains uniform, that the vertical motion continues to be accelerated downwards in proportion to the square of the time, and that such motions and velocities as these combine without altering, disturbing, or hindering each other".[@galileo1914twonew, 250] Then he objects. The vertical along which the body falls ends at the centre of the Earth, and a parabola leaves its axis farther and farther; and Simplicio adds that a horizontal straight line is not level, since its ends lie farther from the centre than its middle, so a body moving along it is "constantly going uphill".[@galileo1914twonew, 250–251] Salviati grants every objection. The conclusions "proved in the abstract will be different when applied in the concrete": neither the horizontal motion uniform, nor the acceleration in the ratio assumed, nor the path a parabola. Archimedes made the same assumption, taking the beam of a balance for a straight line every point of which is equidistant from the centre, and the cords that hang from it for parallels; at the size of instruments "we may consider a minute of arc on a great circle as a straight line". The largest of the distances in question is the range of artillery, which "will never exceed four of those miles of which as many thousand separate us from the center of the earth".[@galileo1914twonew, 251–252]

The ship's run measured Sagredo's objection: 1.8 micrometres in 4 m. In modern form the vertical drawn at each place along the floor turns through the angle x/R, and the semi-parabola is the leading term of the path in the ratio of the size of the apparatus to the radius of the Earth.

::: sim
The flights of folio 116v as a world: `worlds/tier1/GALILEOS_FOLIO_116V_FLIGHTS.scene` starts ten balls at the table's edge, 828 punti above the floor with the punto at 0.94 mm, in the Earth's pull computed from the planet's mass at each ball's place. Each starts in the middle of its motion, moving horizontally at the speed its descent of the plane gave it, $√(10 g h/7)$ for a ball that rolled from height $h$ and $√(2 g h)$ for one that slid; the descent itself is not in this world. The run proves that every ball reaches the floor between 0.3980 and 0.3985 s, whatever its speed, against the closed form $√(2H/g)$ = 0.398 14 s. The landing distance is the launch speed times that time; for the rolling balls it is $√(20 hH/7)$ of the dashed curve of {{ref:fig:folio116}}, beside which Galileo's five landings fall short by 1.6 % to 5.0 %, and the sliding balls overshoot them by 20 % to 25 %.
:::

## Descartes' coordinates {#sec:coordinates}

Galileo's proof keeps the two motions as two families of lines in one figure, and the parabola is recognized by a proportion between them. In 1637, the year before the *Two New Sciences*, René Descartes{{index:Descartes, René}} published *La Géométrie* as an appendix to his *Discours de la méthode*, and with it a way to make any such proportion into an equation. In the Second Book he proposes to class curves by an equation: all the points of the curves "which we may call 'geometric'" must bear "a definite relation to all points of a straight line, and that this relation must be expressed by means of a single equation". If the equation contains no term of higher degree than the rectangle of two unknowns or the square of one, the curve belongs to the first and simplest class, "which contains only the circle, the parabola, the hyperbola, and the ellipse".[@descartes1925geometry, 48]

His procedure is worked on a curve traced by a hinged ruler ({{ref:fig:descartes}}):

::: forms La Géométrie, Book II: the choice of a line and of the unknowns
"I choose a straight line, as AB, to which to refer all its points, and in AB I choose a point A at which to begin the investigation. I say 'choose this and that,' because we are free to choose what we will" … "Then I take on the curve an arbitrary point, as C … Then I draw through C the line CB parallel to GA. Since CB and BA are unknown and indeterminate quantities, I shall call one of them y and the other x."[@descartes1925geometry, 50–51]
::: modern
An origin $A$, an axis $AB$ and a fixed direction for the second line give each point $C$ of the plane two numbers, $x$ = $AB$ and $y$ = $BC$. A curve is the set of points whose two numbers satisfy one equation in $x$ and $y$.
:::

::: figure descartes
{{svg:ch06.descartes_axis}}
Descartes' coordinates: a line $AB$ to which every point is referred, the start $A$, and for a point $C$ of the curve the line $CB$ drawn in a fixed direction. The two lengths $AB$ and $CB$ are the unknowns $x$ and $y$. Descartes draws the lines $CB$ parallel to one another and draws no second axis.
:::

Descartes adds that the choice of line does not change the class of the curve, "a fact easily demonstrated".[@descartes1925geometry, 50] His lines $CB$ need not be at right angles to $AB$, and he draws no second axis.

Galileo's Theorem I becomes one line. Take $A$ at the edge of the table, the line $AB$ along the horizontal and the lines $CB$ vertical. At time $t$ the body is $x$ = $ut$ across and $h − y$ = ½ $g t²$ down. Eliminating the time,

h − y = (g/2u²) x², {#eq:semi-parabola}

an equation with no term above the square of one unknown: a parabola, of Descartes' first class. Galileo's equation {{num:eq:parabola-property}} is the statement that $h − y$ goes as $x²$, with the drop $h − y$ measured along the axis from the vertex.

The equation of the path has lost the time. The same throw can be drawn in three ways, and they are different curves ({{ref:fig:clock}}). The distance across against the time is a straight line, the uniform motion. The height against the time is a parabola, the fall of the Third Day. The height against the distance across is the path, the semi-parabola a strobe photograph would show. The first two are graphs against a clock and hold the whole motion: from them the place at any instant can be read. The third is a curve in space, and a point on it says where the body passed; the time is gone from it. Equation {{num:eq:semi-parabola}} is the path; the pair $x$ = $ut$, $y$ = $h$ − ½ $g t²$ is the motion. Galileo's figure carries both, since its horizontal line $bc$, $cd$, $de$ is at once a distance and a clock.

::: proof Envelope of safety and maximum range on an inclined plane
Launch a projectile from the origin with fixed speed v₀ at elevation angle α above the horizontal under uniform gravity g. Eliminating t = x/(v₀ cos α) from y = (v₀ sin α) t − ½ g t² using sec² α = 1 + tan² α yields a quadratic equation in u = tan α:

(g x²/(2 v₀²)) u² − x u + (y + g x²/(2 v₀²)) = 0.

1. *Parabola of safety.* A point (x, y) is reachable at speed v₀ if and only if this quadratic admits a real root u = tan α, which requires its discriminant to be non-negative:

   x² − 4 (g x²/(2 v₀²))(y + g x²/(2 v₀²)) ≥ 0   ⇔   y ≤ v₀²/(2 g) − g x²/(2 v₀²).

   The boundary equality y_env(x) = v₀²/(2 g) − g x²/(2 v₀²) is Torricelli's *parabola of safety*: its focus lies at the launch origin, its apex stands at the vertical throw height H = v₀²/(2 g), and every trajectory of speed v₀ touches it tangentially at a single point.
2. *Maximum range on a slope of inclination β.* Intersecting the envelope y_env(x) with the inclined ray y = x tan β gives the furthest reachable point along the slope, with unique root x_max = (v₀²/g) cos β / (1 + sin β), so the slant range is

   R_max(β) = x_max/cos β = v₀² / (g (1 + sin β)).

   At this tangent point the quadratic has a double root u* = tan α* = v₀²/(g x_max) = (1 + sin β)/cos β = tan(π/4 + β/2), proving that maximum range on any slope bisects the angle between the slope and the vertical: α* = π/4 + β/2 (reducing to α* = 45° on level ground β = 0).
:::

::: example projectile-envelope-numbers
*Ballistic reach up a slope and twin launch angles.* Let v₀ = 20.0 m/s and g = 9.81 m/s² (vertical apex H = v₀²/(2 g) = 20.39 m, maximum level range R_max(0) = v₀²/g = 40.77 m).
- *Up a 20° slope (β = 20°):* Optimal launch elevation is α* = 45° + 10° = 55°, achieving maximum slant range R_max(20°) = 40.77 / (1 + sin 20°) = 30.38 m (landing at x = 28.55 m, y = 10.39 m).
- *Two trajectories to an interior target:* A target at (x, y) = (25.0 m, 5.0 m) lies safely inside the envelope y_env(25.0) = 20.39 − 7.66 = 12.73 m > 5.0 m. Solving 7.66 u² − 25.0 u + 12.66 = 0 yields u_± = (25.0 ± 15.40)/15.32 = 2.637 and 0.627, giving two distinct firing elevations: a high mortar arc α_+ = 69.2° (flight time 3.52 s) and a flat direct shot α_− = 32.1° (flight time 1.48 s).
:::

::: figure clock
{{svg:ch06.path_and_clock}}
One horizontal throw at 3 m/s from 10 m, drawn three ways. Left: the distance across against the time, a straight line. Middle: the height against the time, a parabola with its vertex at the start. Right: the height against the distance across, the path. The dots mark the same four instants on all three; on the path they are equally spaced across and fall as 1, 4, 9 and 16 down.
:::

## Position as a vector {#sec:vectors}

A place in the plane needs two numbers once an origin and two directions are chosen, and different choices give different numbers for the same place. What does not change with the choice is the step from one place to another: its length, its direction and the way two steps combine. A step with these properties is a displacement, and the step from the origin to a body is its position vector $𝐫$. Two steps made one after the other, $𝐚$ then $𝐛$, end where $𝐛$ then $𝐚$ end, at the far corner of the parallelogram on the two ({{ref:fig:steps}}); this sum, $𝐚 + 𝐛$, is the diagonal from the common start. In components along two fixed directions the components add separately: (4, 1) m + (1, 3) m = (5, 4) m.

::: proof The two orders of two steps end at one place
Two equal and parallel sides make a parallelogram.

1. Walk $𝐚$ from the start $S$ to $P$, then $𝐛$ from $P$ to $Q$. Walk $𝐛$ from $S$ to $P′$.
2. The segments $SP′$ and $PQ$ are both the step $𝐛$: equal and parallel. A quadrilateral with one pair of opposite sides equal and parallel has its other pair equal and parallel (*Elements* I.33), so $P′Q$ is equal and parallel to $SP$, which is $𝐚$.
3. So $𝐚$ walked from $P′$ ends at $Q$: $𝐛 + 𝐚$ = $𝐚 + 𝐛$.
:::

The rule of the parallelogram was found for weights before it was written for steps. Simon Stevin{{index:Stevin, Simon}}, in the *Beghinselen der Weeghconst* of 1586, proved the law of the inclined plane with a figure: a triangle with its base horizontal and its sides in the ratio 2 : 1, and around it a closed string of fourteen equal balls, four lying on the long side, two on the short, eight hanging below ({{ref:fig:wreath}}). In the Latin of 1605 the proof is short. If the four balls on the long side did not balance the two on the short, the heavier side would go down, and the string would come to a place exactly like the first, with the same excess, and go on: "ipsique globi ex sese continuum & aeternum motum efficient, quod est falsum", the balls would of themselves make a continuous and everlasting motion, which is false.[@stevin1605statica, 35] The eight below balance among themselves, and taking equals from equals, the four on the long side balance the two on the short. Weights on two planes of one height balance when they are as the lengths of the planes.

::: figure wreath
{{svg:ch06.wreath}}
Stevin's wreath: fourteen equal balls on a closed string around a triangle with a horizontal base and sides $AB$ : $BC$ = 2 : 1. The eight below hang symmetrically and balance among themselves, so the four on $AB$ balance the two on $BC$.
:::

From the wreath Stevin went on, in the corollaries, to a body held by cords in different directions. In the fifth he draws a triangle $LDI$ with two sides parallel to the sides of the triangle of the planes, similar to it, and finds the weights that hold the body in the ratio of its sides: "ut igitur LD ad DI; ita M ad E".[@stevin1605statica, 36] Three pulls that hold a body at rest can be drawn head to tail as the sides of a triangle, or, what is the same, two of them as the sides of a parallelogram whose diagonal balances the third. The rule Galileo used for the motions of a projectile and the rule Stevin found for weights are one rule, and a quantity that combines by it is a vector.

The length of a step is a further choice. By Pythagoras the step (x, y) has the length √(x² + y²), and a step turned in any direction keeps its length. A city of square blocks measures differently: a taxi that must keep to the streets covers |x| + |y|, and the points at one block from a corner form a square standing on its corner ({{ref:fig:steps}}).[@krause1986taxicab] Both rules give every step a length that is zero only for no step, grows in proportion when the step is stretched, and is at most the sum of the lengths of two steps that make it. Only the first keeps a length when the step is turned. Adding steps does not use the length at all, and composition of motions holds under either; what changes is every law that speaks of distance, the pull of a planet among them.

::: example galilean-boost-norm
*Frame invariance of vector addition versus rotational symmetry of the norm.* A ship sails east at 𝐮 = (3, 0) m/s while a passenger tosses a ball with velocity 𝐯′ = (4, 5) m/s relative to the deck. By vector addition, the shore observer measures initial velocity 𝐯 = 𝐮 + 𝐯′ = (7, 5) m/s and position 𝐫(t) = 𝐮 t + 𝐫′(t). Because 𝐮 is constant, both observers agree identically on the vertical flight time T = 2 v_y/g = 1.019 s, the apex height v_y²/(2 g) = 1.274 m, and the downward acceleration 𝐚 = 𝐚′ = (0, −g), while disagreeing on horizontal range (4.08 m on deck versus 7.13 m from shore) and launch speed (√(4² + 5²) = 6.40 m/s versus √(7² + 5²) = 8.60 m/s). Under a 45° rotation of the coordinate axes, the Euclidean norm of 𝐯′ remains invariant (√(4² + 5²) = 6.403 m/s), whereas the taxicab norm |v_x′| + |v_y′| jumps from 9.00 m/s to |9/√2| + |1/√2| = 7.07 m/s—showing why only an inner-product norm preserves physical isotropy of space.
:::

::: figure steps
{{svg:ch06.steps_and_balls}}
Left: two steps $𝐚$ = (4, 1) m and $𝐛$ = (1, 3) m from one start, the parallelogram on them, and their sum $𝐚 + 𝐛$ = (5, 4) m. Right: the points at length 1 from a centre, by Pythagoras (a circle) and by the taxicab rule (a square on its corner).
:::

::: sim
`worlds/tier1/TWO_NORMS_AT_ONCE.scene` bends the measure of length to the taxicab rule with one line, `bend A1.26 manhattan`, and moves two bodies 50 m apart, one at 6 m/s along $x$ and one at 8 m/s along $y$. The run proves that both reach (30, 0) m at 5.000 s, as they do under Pythagoras: the motions add by components, and the length does not enter them. The readings that do consult it change: the gap between the bodies at the start is 70 m by the taxicab rule against 50 m, and their relative speed reads 14 m/s against 10 m/s.
:::

Component-by-component motion closes the geometry of a single isolated body moving in empty space. Every real experiment, however, ends when one body strikes another—balls colliding along a groove, pendulums meeting at their lowest point, ships trading blows. Chapter 7 asks what survives the instant of impact when two velocities change abruptly together.

## Problems

::: problem predict-828 computational
From Galileo's first throw, 800 punti from a height of 300, predict the landing from 828 punti by equation {{num:eq:root-law}}, working as he did: find the number whose square root is the prediction, then the root to the nearest whole punto below. Compare with the landing he recorded.
::: shows
800 × 800 × 828/300 = 800 × 2208 = 1 766 400; the root is 1329.06, written 1329; the landing, 1340, is 11 punti or 0.8 % beyond it.
:::

::: problem table-time estimate
Take the table on folio 116v as 828 punti high and the punto as 0.94 mm. How long does each ball take to fall to the floor, with the pull at 9.82 m/s²? With what speed did the ball from 1000 punti leave the table, if it landed 1500 punti away?
::: shows
0.778 m; √(2 × 0.778/9.82) = 0.398 s for every ball; 1500 × 0.94 mm = 1.41 m in 0.398 s is 3.54 m/s.
:::

::: problem fourth-interval derivation
In Galileo's figure of Theorem I, show from equation {{num:eq:parabola-property}} that the point reached after four equal intervals lies on the same parabola as $i$, $f$ and $h$, and find its fall in units of $ci$.
:::

::: problem cabin-throw conceptual
A passenger in Salviati's cabin throws a ball to a friend toward the bow while the ship moves at 3 m/s. Describe the ball's path as the passenger sees it and as someone on the shore sees it, and say which features of the motion the two agree on.
::: shows
The passenger sees a parabola that would be the same with the ship at rest; the shore sees a parabola stretched along the ship's motion by 3 m/s times the time. They agree on the times, on the vertical motion, and on the acceleration.
:::

::: problem descartes-throw computational
Write the path of a ball thrown horizontally at 5 m/s from a height of 20 m, with the pull at 9.82 m/s², as Descartes would, with $A$ at the point of release. At what distance across does it reach the ground, and at what time?
::: shows
20 − y = (9.82/50) x² = 0.1964 x²; it reaches y = 0 at x = √(20/0.1964) = 10.09 m, at t = 2.018 s.
:::

::: problem two-lengths conceptual
Two steps, (3, 0) m and (0, 4) m, are made one after the other. Find the length of their sum by Pythagoras and by the taxicab rule, and the length of each step. Which rule makes the length of the sum less than the sum of the lengths?
::: shows
Pythagoras: 5 m against 3 m + 4 m; taxicab: 7 m against 7 m. Both obey the triangle inequality; only Pythagoras makes it strict for steps in different directions.
:::

## Further reading

- Galileo Galilei, *Dialogues Concerning Two New Sciences*, translated by Henry Crew and Alfonso de Salvio (1914), the Fourth Day, pp. 244–252.
- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems*, translated by Stillman Drake (2001), the Second Day, pp. 167–218.
- René Descartes, *The Geometry*, translated by David Eugene Smith and Marcia L. Latham (1925), Book II, with the French of 1637 facing.
- Stillman Drake and James MacLachlan, "Galileo's Discovery of the Parabolic Trajectory" (1975), for the reading of folio 116v.
