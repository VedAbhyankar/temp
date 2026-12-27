# Number and ratio

There is a small round clay tablet in the Yale Babylonian Collection, catalogued as YBC 7289. A student in a scribal school wrote it in the Old Babylonian period, nearly four thousand years ago. On it is a square, tipped onto one corner, with both diagonals drawn in ({{ref:fig:tablet}}). Beside the lines the student wrote three numbers: 30 along one side, 1 24 51 10 along a diagonal, and 42 25 35 just below that.[@neugebauer1945mct, 42]

Written in our digits the numbers look meaningless. The scribes counted in sixties, as we still do with minutes and seconds, and once the numbers are read that way they make sense. The first long one is the diagonal of a square whose side is 1, wrong by less than a millionth. The second is the diagonal of the square on the tablet, whose side is 30.

::: figure tablet
{{svg:pro1.tablet}}
YBC 7289 drawn as lines: a square on its corner, its two diagonals, and the three numbers the tablet carries, in modern digits. The tablet writes each place of a number as a group of wedges and marks no whole part; the left column reads the numbers with one whole place, in Neugebauer's notation ({{ref:sec:sixties}}), and gives their values.
:::

::: sim
The numbers of this chapter are worked in exact fractions by `tools/book_figures/pro1.py` as the book is built; the text reads them from there.

{{session}}
>>> from fractions import Fraction
>>> from book_figures import pro1
{{/session}}
:::

## Counting in sixties {#sec:sixties}

A Babylonian numeral is a row of digits, and each digit is a small cluster of wedges pressed into the clay. A vertical wedge stands for one and a corner wedge for ten, so 24 is written as two corner wedges followed by four vertical ones. The largest digit is 59, because sixty begins a new place, just as ten does for us, and a digit one place further left is worth sixty times as much.

Two things we take for granted are missing. The scribes of this period had no sign for an empty place: where we would write a zero, they left a gap, or nothing at all. Nor did they mark where the whole part of a number ends and the fraction begins. The row 1 24 51 10 is the same row whether its first digit counts ones, sixtieths or sixties, and the reader was expected to know from the problem which was meant.

When Otto Neugebauer and Abraham Sachs published the tablet in 1945, they supplied the missing marks: commas between the places, and a semicolon after the ones.[@neugebauer1945mct] Taking the first digit as ones, the tablet's number is

1;24,51,10 = 1 + 24/60 + 51/60² + 10/60³.  {#eq:ybc}

Over the common denominator 60³ = 216 000 it becomes 30 547/21 600, which is 1.414 212 96… in decimals.

::: proof The value of 1;24,51,10
- 1 × 216 000 = 216 000
- 24 × 3 600 = 86 400
- 51 × 60 = 3 060
- 10 × 1 = 10

The sum is 305 470, so

1;24,51,10 = 305 470/216 000 = 30 547/21 600 = 1.414 212 962 962…

In base ten the digits 296 repeat for ever, because 21 600 = 2⁵ × 3³ × 5² and the factor 3³ is no factor of any power of ten. In base sixty the same number ends after three places.
:::

The square root of 2 is 1.414 213 562 37…, so the tablet's number is low by

√2 − 1;24,51,10 = 6.0 × 10⁻⁷,

less than one unit in the sixth decimal place. Squared, it falls short of 2 by 791/466 560 000, which is 1.7 × 10⁻⁶.

The number below it is the diagonal of the square with side 30. Multiplication in base sixty works place by place from the right, as in base ten, with a carry of the whole sixties:

| Place | Product | With the carry | Written | Carried |
|---|---|---|---|---|
| 60⁻³ | 30 × 10 = 300 | 300 | 0 | 5 |
| 60⁻² | 30 × 51 = 1 530 | 1 535 | 35 | 25 |
| 60⁻¹ | 30 × 24 = 720 | 745 | 25 | 12 |
| 1 | 30 × 1 = 30 | 42 | 42 | — |

So 30 × 1;24,51,10 = 42;25,35, with nothing left in the last place: the product is exact. Read with the scale shifted, the same rows say something else. If the side is 0;30, which is one half, the diagonal is 0;42,25,35, which is √2/2, and √2/2 is 1/√2. The digits are the same, and the tablet does not say which scale the scribe meant.

### Reciprocals

The scribes divided by multiplying by a reciprocal, read from a table. A standard table lists the numbers from 2 to 81 whose reciprocal ends after a few places, with the reciprocal beside each:

| n | 1/n | n | 1/n | n | 1/n |
|---|---|---|---|---|---|
| 2 | 0;30 | 16 | 0;3,45 | 40 | 0;1,30 |
| 3 | 0;20 | 18 | 0;3,20 | 45 | 0;1,20 |
| 4 | 0;15 | 20 | 0;3 | 48 | 0;1,15 |
| 5 | 0;12 | 24 | 0;2,30 | 50 | 0;1,12 |
| 6 | 0;10 | 25 | 0;2,24 | 54 | 0;1,6,40 |
| 8 | 0;7,30 | 27 | 0;2,13,20 | 60 | 0;1 |
| 9 | 0;6,40 | 30 | 0;2 | 64 | 0;0,56,15 |
| 10 | 0;6 | 32 | 0;1,52,30 | 72 | 0;0,50 |
| 12 | 0;5 | 36 | 0;1,40 | 75 | 0;0,48 |
| 15 | 0;4 | — | — | 80, 81 | 0;0,45 and 0;0,44,26,40 |

Seven is missing, and so are 11, 13 and 14. The gaps follow a rule. A fraction that ends after k places in base sixty is a whole number divided by 60ᵏ, and the only primes in 60 = 2² × 3 × 5 are 2, 3 and 5. A whole number n therefore has a reciprocal that ends after finitely many places exactly when 2, 3 and 5 are its only prime factors, and those are the numbers in the table.

::: proof Proof
Suppose 1/n = a/60ᵏ for whole numbers a and k. Then $n a = 60^k = 2^{2k} 3^k 5^k$, so every prime that divides n divides 60ᵏ, and is 2, 3 or 5.

Conversely, suppose $n = 2^p 3^q 5^r$. Choose a whole number k at least as large as p/2, q and r. Then

60ᵏ/n = 2^{2k−p} 3^{k−q} 5^{k−r}

is a whole number a, and 1/n = a/60ᵏ has k places.
:::

Seven has no such reciprocal. Its places repeat for ever: 1/7 = 0;8,34,17,8,34,17,… A table of reciprocals in base sixty covers more divisors than one in base ten, where only 2 and 5 are allowed, and this is one reason a base with many factors served arithmetic well.

### Where the tablet's number might come from

The tablet does not say how the number was found. One route that leads to exactly these digits is to guess and average. If a guess x is too large for √2, then 2/x is too small, and the mean of the two is a better guess than either. Starting from 3/2:

| x | x in base sixty | x² − 2 |
|---|---|---|
| 3/2 | 1;30 | 1/4 |
| 17/12 | 1;25 | 1/144 |
| 577/408 | 1;24,51,10,35,17,… | 1/166 464 |

The first four places of 577/408 are the tablet's 1;24,51,10. Cut after four places it is the tablet's number exactly. Whether the scribe found it this way the tablet cannot tell us, and other routes give the same digits.

## The incommensurable {#sec:incommensurable}

The tablet's number is not √2, and no number written with finitely many places could be. Such a number, in base sixty or in base ten, is a whole number divided by a power of the base, and so it is a ratio of two whole numbers. The Greek geometers discovered that √2 is no such ratio, and they stated the discovery as a fact about lengths.

Two lengths are {{define:commensurable}} if some third length, a *common measure*, fits a whole number of times into each. If a length u fits p times into a and q times into b, then a and b stand in the ratio of the whole numbers p to q. Lengths with no common measure are *incommensurable*.

The diagonal and the side of a square are incommensurable. The best-known proof works with whole numbers. If the two lengths had a common measure, the diagonal would be p of it and the side q, and the theorem of Pythagoras would require p² = 2q². That equation has no solution in whole numbers.

::: proof Proof by even and odd
Suppose the diagonal is to the side as p to q, whole numbers with no common factor. The square on the diagonal is twice the square on the side (Euclid I.47, the theorem of Pythagoras, for the right triangle cut off by the diagonal), so p² = 2q².

1. p² is even, so p is even, since the square of an odd number is odd. Write p = 2r.
2. Then 4r² = 2q², so q² = 2r², and q is even for the same reason.
3. Both p and q are even, against their having no common factor.

No such p and q exist.
:::

Heath gives this proof from the appendix to Euclid's Book X, where it stood in the older texts as X.117; he notes that it is an interpolation, and that Aristotle refers to the argument (*Prior Analytics* I.23, 41a26–27) as the proof "that the same number is both odd and even" if the diagonal were commensurable.[@euclid1908elements3, 2]

A second proof is made with a drawing, and it shows more than the first ({{ref:fig:side-diagonal}}). Lay the side $AB$ along the diagonal $AC$ from $A$, to $E$. What is left, $EC$, is d − s, where d is the diagonal and s the side. The perpendicular to $AC$ at $E$ meets $BC$ at $F$. The angle at $C$ is half a right angle, so the right triangle $CEF$ has two equal sides, EC = EF; and the right triangles $AEF$ and $ABF$ share the side $AF$ and have AE = AB, so EF = FB. So $FC$, the rest of the side, is s − (d − s) = 2s − d. The square on $EC$ has side d − s and diagonal FC = 2s − d: it is the first figure again, smaller. The same step applies to it, and to the next, without end.

::: figure side-diagonal
{{svg:pro1.side_and_diagonal}}
The side laid along the diagonal leaves a smaller square of the same shape. $AE$ is the side s of the square $ABCD$; the remainder EC = d − s is the side of the square on $EC$, whose diagonal $FC$ is 2s − d. The step repeats on the smaller square: the blue square is the third, on the remainder of $FC$. It goes on without end, so the side and the diagonal have no common measure.
:::

Euclid's Book X opens with the principle that turns this picture into a proof (X.2): if the less of two magnitudes is subtracted from the greater in turn, again and again, and the remainder never measures the magnitude before it, the two are incommensurable.[@euclid1908elements3, X.2, 17] A common measure u of the side and the diagonal would measure every remainder, since each is a difference of earlier ones; but the remainders shrink below any length, and u cannot fit a whole number of times into a remainder smaller than itself.

Run the other way, upward from small whole numbers, the same step gives fractions that come closer and closer to the ratio. If s and d are a side and a diagonal, then s + d and 2s + d are the next pair:

| s | 1 | 2 | 5 | 12 | 29 | 70 | 169 | 408 |
|---|---|---|---|---|---|---|---|---|
| d | 1 | 3 | 7 | 17 | 41 | 99 | 239 | 577 |
| d² − 2s² | −1 | 1 | −1 | 1 | −1 | 1 | −1 | 1 |

Theon of Smyrna sets out these "side and diagonal numbers", and Heath judges them Pythagorean.[@euclid1908elements3, 2] Each fraction d/s misses √2, and each squared misses 2 by exactly 1/s², alternately low and high; the pair 577 and 408 is the fraction of the averaging table above. The numbers close in on the ratio from both sides; none reaches it.

## Eudoxus' proportion {#sec:proportion}

If the diagonal and the side have no ratio of whole numbers, what does it mean to say that two such ratios are equal, the diagonal to the side of one square and of another? Book V of the *Elements* answers with a definition that a scholium, perhaps by Proclus, attributes to Eudoxus, "the teacher of Plato".[@euclid1908elements, 112] In Heath's translation, Definition 5:

::: forms Book V, Definition 5
> Magnitudes are said to be in the same ratio, the first to the second and the third to the fourth, when, if any equimultiples whatever be taken of the first and third, and any equimultiples whatever of the second and fourth, the former equimultiples alike exceed, are alike equal to, or alike fall short of, the latter equimultiples respectively taken in corresponding order.[@euclid1908elements, V Def. 5, 114]
::: modern
For magnitudes a, b of one kind and c, d of one kind, a : b = c : d when, for all whole numbers m, n ≥ 1,

m a > n b exactly when m c > n d, and likewise with = and with <.  {#eq:eudoxus}

Read with a/b and c/d as numbers, m a > n b says a/b > n/m: two ratios are equal when every fraction n/m lies on the same side of both.
:::

The definition never divides one magnitude by another. It compares multiples, and a comparison of multiples can always be made. For the diagonal d and the side s, take m = 5 and n = 7: (5d)² = 25d² = 50s² and (7s)² = 49s², so 5d > 7s, and the ratio d : s exceeds 7/5. With n = 8, (8s)² = 64s², so 5d < 8s, and the ratio is below 8/5. Every pair m, n is settled the same way, by comparing n² with 2m², in whole numbers ({{ref:fig:cut}}). The ratio of the diagonal to the side is fixed by the answer to every such comparison, and Definition 5 says that any two ratios fixed by the same answers are the same.

::: figure cut
{{svg:pro1.cut}}
Each fraction n/m in lowest terms with m up to 30 lies below √2, where n² < 2m², or above it, where n² > 2m²; none lies on it. The fractions with m up to 12 are named, and 41/29, the next of the side and diagonal numbers. The ratio of the diagonal to the side is fixed by which fractions fall on which side, and the two classes leave no gap that any fraction fills.
:::

The definition serves for magnitudes of every kind, lengths, areas, times and weights, commensurable or not. Its modern form keeps the idea and changes what it is applied to. Richard Dedekind, in 1872, took the classes of {{ref:fig:cut}} themselves as the number. Heath, setting the two side by side, finds "an exact correspondence, almost coincidence".[@euclid1908elements, 124]

::: proof Dedekind's cut, the modern form
A *cut* is a division of the rational numbers into two classes A₁ and A₂, every member of A₁ less than every member of A₂.[@dedekind1901essays, 12–13] A rational number r produces a cut, with r the largest member of A₁ or the smallest of A₂. Some cuts are produced by no rational number. Put into A₂ every positive rational whose square exceeds 2, and into A₁ every other rational.

- No rational has square 2, by the proof by even and odd.
- A₁ has no largest member. For positive x in A₁, so x² < 2, set y = x(x² + 6)/(3x² + 2). Then y − x = 2x(2 − x²)/(3x² + 2) > 0, and multiplying out gives 2 − y² = (2 − x²)³/(3x² + 2)², which is positive, so y is a larger member of A₁. With x = 7/5 it gives y = 1393/985, whose square falls short of 2 by 1.03 × 10⁻⁶.[@dedekind1901essays, 13–15]
- A₂ has no smallest member, by the same formula applied from above.

Dedekind's step is a definition: "Whenever, then, we have to do with a cut (A₁, A₂) produced by no rational number, we create a new, an irrational number α, which we regard as completely defined by this cut."[@dedekind1901essays, 15] The real number √2 is this cut. Eudoxus' Definition 5 says the same of ratios: two ratios are equal when they make the same cut.
:::

What the modern form adds is arithmetic. Euclid nowhere calls a ratio a number or adds two ratios; a cut can be added to a cut and multiplied by one, and the real numbers so made fill the line without gaps.

## Archimedes' circle {#sec:circle}

A cut fixes a number by the fractions that lie on either side of it, and the same idea gives a way to compute a number no fraction equals. Find one fraction that is certainly below it and one that is certainly above, and the number is caught between them. Archimedes of Syracuse did this for the circle in the third century BCE, in Proposition 3 of his *Measurement of a Circle*:

> The ratio of the circumference of any circle to its diameter is less than 3 1/7 but greater than 3 10/71.[@archimedes-circle, Prop. 3, 93]

We call an interval known to hold the number it stands for an {{define:enclosure}} of that number. The closed interval [a, b], for a ≤ b, is the set of numbers x with a ≤ x ≤ b. Archimedes' proposition is the enclosure [3 10/71, 3 1/7] of the number we write π.

The method is to squeeze the circle between polygons ({{ref:fig:polygons}}). The perimeter of a regular polygon inscribed in the circle is less than the circumference, since each side is a chord, shorter than its arc; the perimeter of one circumscribed is greater. For the hexagons the ratio of perimeter to diameter is 3 inside and 2√3 outside. Archimedes doubles the number of sides four times, to 96, and at each doubling bounds the new ratio from the old.

::: figure polygons
{{svg:pro1.polygons}}
A circle between the regular hexagons and dodecagons drawn inside and outside it, the first two of Archimedes' five stages. $O$ is the centre, $A$ the midpoint of a side of the outer hexagon and $C$ the end of that side: the triangle of the first step, with the angle $AOC$ of 30°. The table gives, for each stage, the ratio of perimeter to diameter that follows from Archimedes' own figures, the inner polygon's below π and the outer one's above.
:::

Each doubling uses one theorem of Euclid (VI.3): the bisector of an angle of a triangle divides the opposite side in the ratio of the two sides about the angle. Let $O$ be the centre, $OA$ a radius to the midpoint $A$ of a side of the outer hexagon, and $C$ the end of that side, so that the angle $AOC$ is 30°. Then OA : AC = √3 : 1 and OC : CA = 2 : 1. Archimedes starts from

265/153 < √3 < 1351/780,

with no word of how he found these fractions.[@archimedes-circle, 93]

::: proof One doubling, outside, as Archimedes works it
Bisect the angle $AOC$ by $OD$, $D$ on $AC$. The bisector theorem gives CO : OA = CD : DA, and from it (CO + OA) : OA = CA : DA, that is,

OA : AD = (CO + OA) : CA.

With OA : AC > 265 : 153 and OC : CA = 306 : 153 (twice 153), the right side is more than 571 : 153. So

OA : AD > 571 : 153.

$OD$ is the hypotenuse of the right triangle $OAD$, so OD² : AD² = (OA² + AD²) : AD² > (571² + 153²) : 153² = 349 450 : 23 409. Archimedes takes the square root on the safe side,

OD : AD > 591⅛ : 153,

which holds because (591⅛)² = 349 428.8 is less than 349 450. AD is half a side of the outer 12-gon, so the 12-gon's perimeter is to the diameter less than 12 × 153 : 571. The next doubling starts from 571 + 591⅛ = 1162⅛ in place of 265 + 306.
:::

Every square root in the computation is replaced by a fraction on the side that keeps the bound true. The seven roots Archimedes needs are listed in Heath's introduction, and each lies on the side Archimedes claims; for instance 3013¾ is more than √9 082 321 = 3013.689 and 2339¼ is less than √5 472 132 1/16 = 2339.259.[@archimedes-circle, lxxxiv] Carried through the five stages, his figures give these enclosures of π:

| Sides | Inner perimeter ÷ diameter, more than | Outer perimeter ÷ diameter, less than | Width |
|---|---|---|---|
| 6 | 3 | 918 : 265 = 3.464 151 | 0.464 |
| 12 | 9360 : 3013¾ = 3.105 765 | 1836 : 571 = 3.215 412 | 0.110 |
| 24 | 5760 : 1838 9/11 = 3.132 447 | 3672 : 1162⅛ = 3.159 729 | 0.027 |
| 48 | 3168 : 1009⅙ = 3.139 224 | 7344 : 2334¼ = 3.146 193 | 0.007 0 |
| 96 | 6336 : 2017¼ = 3.140 910 | 14 688 : 4673½ = 3.142 827 | 0.001 9 |

From the last row Archimedes rounds outward once more, to fractions easy to state: 6336 : 2017¼ is more than 3 10/71 = 3.140 845, and 14 688 : 4673½ is less than 3 1/7 = 3.142 857. The proposition's enclosure has width 1/497 = 0.002 01 and holds π = 3.141 593.

::: figure narrowing
{{svg:pro1.narrowing}}
The width of the enclosure at each stage, on logarithmic axes: from Archimedes' figures, and from the exact perimeters n sin(π/n) and n tan(π/n). Both lines fall by a factor near 4 at each doubling, since the width shrinks as 1/n²; Archimedes' roundings, all outward, keep his line just above the exact one.
:::

The enclosure narrows by about a factor of 4 at each doubling ({{ref:fig:narrowing}}). Twice the sides, a quarter of the width: the error of a polygon falls as the square of the number of its sides. The rounding of each root costs almost nothing beside that, because Archimedes kept each root to within a small fraction of a unit while the numbers themselves ran to thousands.

::: sim
The engine holds every computed number as an enclosure in the same way, an interval with ends that are machine numbers, each end rounded away from the value it bounds (`mathematics/quantity.py`). `pro1.archimedes_rows()` works Archimedes' five stages in exact fractions and `pro1.roots_hold()` checks his seven roots; it returns {{eval:pro1.roots_hold()}}. How a machine rounds an end outward is the subject of the interlude on numbers in a machine.
:::

## The lever {#sec:lever}

Archimedes applied the same geometry to weights. *On the Equilibrium of Planes* begins from postulates about balance, as Euclid begins from postulates about lines. The first three, in Heath's translation:

> 1. Equal weights at equal distances are in equilibrium, and equal weights at unequal distances are not in equilibrium but incline towards the weight which is at the greater distance.
> 2. If, when weights at certain distances are in equilibrium, something be added to one of the weights, they are not in equilibrium but incline towards that weight to which the addition was made.
> 3. Similarly, if anything be taken away from one of the weights, they are not in equilibrium but incline towards the weight from which nothing was taken.[@archimedes-planes, 189]

Each is a statement of symmetry: nothing distinguishes one side of a balance from the other except the weights and their distances. From them, with the postulates on centres of gravity, Archimedes proves the law of the lever (Propositions 6 and 7):

> Two magnitudes, whether commensurable [Prop. 6] or incommensurable [Prop. 7], balance at distances reciprocally proportional to the magnitudes.[@archimedes-planes, 192]

::: forms Propositions 6 and 7
Weights $A$ and $B$ balance about $C$, $A$ hung at $E$ and $B$ at $D$, when

A : B = DC : CE.
::: modern
Weights W_A and W_B at distances a and b from the pivot balance when

W_A a = W_B b,  {#eq:lever}

each product a weight times its arm, the quantity later called the moment of the weight about the pivot.
:::

The proof for commensurable weights rebuilds the two weights as a row of equal ones ({{ref:fig:lever}}). Take weights 3 and 2, with DC : CE = 3 : 2, so that a common measure $N$ fits 3 times into $DC$ and 2 times into $CE$.

1. Mark $H$ and $K$ with DH = DK = CE, and $L$ beyond $E$ with EL = CD. Then $HL$ is bisected at $E$ and $KH$ at $D$.
2. Cut $A$ into as many equal parts as $N$ fits into $HL$, six, and spread them evenly over $HL$, one at the middle of each length $N$. Equal weights at equal distances have their centre of gravity at their middle (Proposition 5, Corollary 2), so these act as $A$ at $E$, the middle of $HL$.
3. Cut $B$ into four equal parts over $KH$; they act as $B$ at $D$.
4. Each part of $A$ is A/6 = 1/2 and each part of $B$ is B/4 = 1/2: all ten parts are equal and evenly spaced along $KL$. By the same corollary they act as their whole weight at the middle of $KL$, which is $C$, since LC = CK: $A$ at $E$ and $B$ at $D$ balance about $C$.[@archimedes-planes, 192–193]

::: figure lever
{{svg:pro1.lever}}
Proposition 6 for weights 3 and 2. Above, A = 3 hangs at $E$ and B = 2 at $D$, with DC : CE = 3 : 2. Below, the same weights cut into ten equal parts spread evenly over $KL$: the four parts of $B$ over $KH$, whose middle is $D$, and the six of $A$ over $HL$, whose middle is $E$. The ten parts balance about the middle of $KL$, which is $C$.
:::

For incommensurable weights there is no common measure, and Proposition 7 argues by contradiction, as Book V does.[@archimedes-planes, 193–194] Let the weights be A + a and $B$, divided at $C$ in the reciprocal ratio, and suppose that A + a is too heavy to balance $B$. Take from it a part $a$ too small to bring the beam level, but chosen so that what remains, $A$, is commensurable with $B$. Then $E$ still sinks. Yet A : B is less than DC : CE, and by Proposition 6 it is $D$ that sinks. The same argument shows that $B$ is not too heavy, so the two balance. The law holds for every pair of weights because it holds for every commensurable pair and a commensurable pair can be found as near as one likes to any other, the pattern of Eudoxus' definition and of Archimedes' polygons.

The argument is Eudoxus's, carried from lengths to weights. Archimedes never needs the exact ratio of two incommensurable weights, any more than Eudoxus needed a fraction equal to the diagonal over the side. It is enough that commensurable weights can be found on either side of the true ones, as close as anyone pleases, and that the beam must tip whenever the inequality runs one way or the other.

A real balance is less delicate than the proof. Hang 3 units at an arm of 2 and 2 units at an arm of 3, and the beam rests level, because 3 × 2 = 2 × 3. Add a hundredth to the 3 and the products become 6.06 and 6, so by the second postulate the beam inclines. Whether anyone could see it incline depends on how freely the beam turns on its pivot and on how small a tilt the eye can make out, and the postulates say nothing about either. Every measurement in this book has a limit of that kind.

::: sim
The world of this passage is `worlds/book/ARCHIMEDES_LEVER.scene`, written from its laws: a rigid weightless beam turning on a pivot, 3 kg at 2 m and 2 kg at 3 m, in the Earth's pull computed from the planet's mass at each body's place. The program names one coordinate, the beam's angle θ, and the places of the two bodies as functions of it; the compiler forms the Lagrangian from the places and the field, derives θ's equation itself, and steps it at 0.001 s. Nothing in the program states the law of the lever. Run with `python tools/world.py run worlds/book/ARCHIMEDES_LEVER.scene`, the beam is still level after 4 s: its heavier end never falls 1 mm.

`worlds/book/ARCHIMEDES_LEVER_TIPPED.scene` makes the 3 kg 3.03 kg. The beam turns toward it, and the heavier end has fallen 0.1 m at 2.261 514 7 s. The check printed beside the run is the closed form for a uniform pull: with the moment 0.06 kg m × g unbalanced, the moment of inertia 30.12 kg m² and g = 9.820 22 m/s², the beam's energy gives the time to turn through arcsin 0.05 as 2.261 517 0 s. The two agree to one part in a million; the run alone does not say how much of the 2 μs between them is the pull's change with height and how much the step.
:::
