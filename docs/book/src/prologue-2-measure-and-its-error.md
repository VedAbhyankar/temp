# Measure and its error

At Syene, on the Nile far to the south of Alexandria, an upright pointer cast no shadow at noon on the day of the summer solstice. At the same hour in Alexandria the pointer of a bowl-shaped sundial did cast one, and its tip fell on the bowl one fiftieth of a whole circle away from the bottom. Eratosthenes of Cyrene, who kept the library at Alexandria in the third century BCE, took the two cities to lie on one meridian, 5000 stadia apart, and the Sun's rays at the two places to be parallel. The distance between them is then one fiftieth of the way around the Earth, and the circumference is 50 × 5000 = 250 000 stadia.[@heath1913aristarchus, 339] The account comes to us from Cleomedes, a later writer whose date is uncertain; Strabo gives 252 000, the figure most quoted in antiquity, and Heath judges it Eratosthenes' own correction of the first, perhaps made to give 700 stadia to a degree.[@heath1913aristarchus, 339]

It is hard to say how far 250 000 stadia may be from the truth. Nobody knows for certain how long Eratosthenes' stadion was, and the angle and the distance are round numbers whose rounding the source does not give.

::: figure eratosthenes
{{svg:pro2.eratosthenes}}
Eratosthenes' measurement, every angle drawn at its true 7.2°. Left, the Earth to scale: the Sun's rays reach Syene and Alexandria parallel, and the radii to the two places meet at the centre at 7.2°, one fiftieth of a circle. Right, the ground between the two places magnified, the gnomons not to scale: the gnomon at Syene, upright to its ground, casts no shadow; the ray past the tip of the gnomon at Alexandria makes 7.2° with it and ends its shadow. The two angles are equal, since the ray and the line through Syene are parallel and the line through Alexandria crosses both (Euclid I.29).
:::

::: sim
The numbers of this chapter are worked by `tools/book_figures/pro2.py` as the book is built: exact fractions where the sources' figures allow, binary64 where a root or a sine enters.

{{session}}
>>> from fractions import Fraction
>>> from book_figures import pro2
{{/session}}
:::

## A quantity is a number and a unit {#sec:quantity}

A *quantity* is a property of a body or a process that has a size: a length, a duration, the weight of a stone. The *International Vocabulary of Metrology*, which the measurement laboratories of the world agree on, defines it as a "property of a phenomenon, body, or substance, where the property has a magnitude that can be expressed as a number and a reference".[@jcgm2012vim, 1.1] The reference is usually a *unit*, a quantity of the same kind "defined and adopted by convention, with which any other quantity of the same kind can be compared to express the ratio of the two quantities as a number".[@jcgm2012vim, 1.9]

This is Eudoxus' ratio of {{ref:sec:P1/proportion}} put to work. A length is not a number; the ratio of a length to the unit is. Measuring is finding that ratio, and the result is written as the number times the unit:

C = 250 000 stadia.

The number alone says nothing about the Earth until the unit is named.

A change of unit multiplies by one. If one stadion is k metres, then k metres divided by one stadion is a quotient of equal quantities, and multiplying by it changes only how the length is written:

C = 250 000 stadia × (k metres)/(1 stadion) = 250 000 k metres.

The stadion makes this harder than it looks, because k is not known: the length of the stadion Eratosthenes used is in question. Heath works one value from Pliny's statement that Eratosthenes made 40 stadia equal to the Egyptian schoinos, with the schoinos taken as 12 000 royal cubits of 0.525 m:[@heath1913aristarchus, 339]

::: proof The stadion from Pliny's schoinos
- 1 schoinos = 12 000 × 0.525 m = 6300 m
- 1 stadion = 6300 m / 40 = 157.5 m
- C = 250 000 × 157.5 m = 39 375 km
:::

The computation assumes Pliny's ratio, the royal cubit of 0.525 m, and that Eratosthenes' stadion is the one Pliny meant. Heath himself writes that "there is some question" about it. Here the factor of the conversion is less certain than either the angle or the distance.

The units of physics are now defined so that no such question can arise. Since 2019 the second has been defined by fixing the frequency of a transition of the caesium-133 atom at exactly 9 192 631 770 per second, and the metre by fixing the speed of light in vacuum at exactly 299 792 458 metres per second.[@bipm2019si, 2.3.1] A laboratory that can count the oscillations of caesium and time a beam of light holds the same metre as every other.

### Dimensions

A length and a duration are quantities of different kinds, and no factor turns one into the other. The kind is the quantity's *dimension*: for mechanics, a product of powers of length L, time T and mass M,

[q] = Lᵃ Tᵇ Mᶜ,  {#eq:dimension}

where [q] is read "the dimension of q". A speed has dimension L T⁻¹, an area L². An angle, the ratio of an arc to its radius, has dimension 1, and so has every ratio of two quantities of one kind.

The dimension says how a quantity's number changes with the units. If the unit of length is made λ times larger, a quantity of dimension Lᵃ has its number divided by λᵃ: a length by λ, an area by λ².

A law of nature cannot depend on the units people choose, and it follows that a law may add, subtract or equate only quantities of the same dimension. Try to add a length x to a duration y. If the sum were a quantity, it would have a dimension, and a change of the unit of length would multiply its number by a single factor. But the change acts on the length and leaves the duration alone, and no single factor does both.

::: proof Proof
Suppose x + y were a quantity of some dimension Lᵃ Tᵇ. Make the unit of length λ times larger, λ = 3, say. The number of x + y in the new units is x/3 + y, since the length changes and the duration does not; it must also be (x + y)/3ᵃ, for every length x and every duration y.

1. Take y = 0. Then x/3 = x/3ᵃ, so 3ᵃ = 3.
2. Take x = 0. Then y = y/3ᵃ, so 3ᵃ = 1.

Both cannot hold. The sum has no dimension, and is no quantity.
:::

Eratosthenes' rule passes the test. With θ the angle at the centre as a fraction of a whole turn and d the distance along the meridian,

C = d/θ,  {#eq:eratosthenes}

a length divided by a number of dimension 1, which is a length.

::: sim
The engine holds every quantity as a number in the SI unit of its dimension, with the dimension's exponents beside it (`Dimension` in `mathematics/core/quantity.py`). Adding or comparing two quantities of different dimensions raises `DimensionError` on the line of the check, and the argument of a sine, a logarithm or an exponential must have dimension 1. A world written in the language states every number with its unit (`mass 3 kg`, `place (2 m, 0 m)`), and the compiler refuses a program whose terms do not agree: a place written `(1 m, 2 s)` stops it with error E403, "the components of this vector differ in type".
:::

## The least count {#sec:least-count}

Lay a rule marked in millimetres along the edge of a card. The end of the edge falls between two marks, and the eye can do little better than pick the nearer one. A card 3.3 mm wide and a card 3.4 mm wide are both read as 3 mm. The spacing of the finest marks on a scale is called its {{define:least count}}. The name is the instrument makers'; the *International Vocabulary* calls the same thing the resolution of a displaying device, the "smallest difference between displayed indications that can be meaningfully distinguished".[@jcgm2012vim, 4.15]

How far can a reading be from the length it reads? To answer we need the distance between two numbers. The *absolute value* |x| of a number x is its distance from 0, so |x| = x if x ≥ 0 and |x| = −x if x < 0, and the distance between x and v is |x − v|. A bound on that distance marks out an interval, the same kind of enclosure that held the circle in {{ref:sec:P1/circle}}. An interval [a, b] has its *midpoint* at (a + b)/2 and its *radius*, the half-width, (b − a)/2, and for any x and v and any r ≥ 0,

|x − v| ≤ r exactly when v − r ≤ x ≤ v + r.  {#eq:abs-interval}

::: proof Proof
Write y = x − v; adding v to every part of −r ≤ y ≤ r gives the right side, so it is enough to show that |y| ≤ r exactly when −r ≤ y ≤ r.

- If y ≥ 0, then |y| = y, and |y| ≤ r says y ≤ r; the other half, −r ≤ y, holds anyway, since −r ≤ 0 ≤ y.
- If y < 0, then |y| = −y, and |y| ≤ r says y ≥ −r; the other half, y ≤ r, holds anyway, since y < 0 ≤ r.
:::

Let the marks of a scale stand at the multiples of the least count c. A true value x lies between two neighbouring marks, kc ≤ x ≤ (k + 1)c. Its distances to the two marks add up to c, so the nearer mark is at most c/2 away. A reading R that takes the nearer mark therefore satisfies

|x − R| ≤ c/2,  {#eq:reading}

and by equation {{num:eq:abs-interval}} the true value lies in [R − c/2, R + c/2], an interval one least count wide with the reading at its middle.

The bound covers the error of reading the scale and no other. If the marks were ruled in the wrong places, the reading carries their error as well, and the least count does not show it. The same is true of an instrument that has drifted since it was made, or of an observer who took the reading at the wrong moment.

In June 1710, when Newton and Francis Hauksbee dropped six mercury-filled glass globes 220 English feet (67.056 m) inside St Paul's Cathedral timed by a seconds pendulum read to quarters of a second (least count c = 0.25 s), every heavy globe was logged at "4", "4 −", or "4 +" seconds, whereas Galileo's free-fall law predicted 3.70 s.[@newton1726principia, bk. 2, prop. 40, schol., exper. 13] Propagating the reading interval t ∈ [4 − 0.125, 4 + 0.125] = [3.875, 4.125] s through g = 2 h / t² traps the inferred acceleration inside [7.88, 8.93] m/s²—far below London's 9.812 m/s² ({{ref:fig:least-count-enclosure}}). Because the true value sits outside the least-count enclosure, reading precision alone cannot blame the gap: the enclosure forces the physicist to look for a systematic error in the apparatus itself, which Newton traced to the hinged wooden trapdoor lagging behind the iron release wire.

::: figure least-count-enclosure
{{svg:pro2.least_count_enclosure}}
Exact interval bounds on inferred g = 2 h / t² for Newton's 1710 St Paul's drop (h = 67.056 m, t = 4 s) as a function of timing least count c. At the cathedral's quarter-second least count (c = 0.25 s), the entire interval [7.88, 8.93] m/s² sits cleanly below London gravity 9.812 m/s² (dotted), proving that a systematic apparatus lag—not scale rounding—caused the 0.3 s excess.
:::

A printed figure has a least count of its own, one unit of its last digit. In 1818 Henry Kater printed the length of his seconds pendulum, found in twelve runs, to the hundred-thousandth of an inch: 39.13857 inches in the first run, 39.13822 in the second, and so on.[@kater1818pendulum] If each figure was rounded to its last digit, it stands for an enclosure of radius 0.000 005 inch. The runs differ from their mean by as much as 0.000 28 inch, more than fifty times that radius, so the rounding of the print hardly matters beside the scatter of the runs. The scatter is taken up in {{ref:sec:propagation}}.

Eratosthenes' figures have no last digit to read a least count from. His angle is a whole fraction of a circle and his distance a round number of stadia; Heath calls the 5000 stadia "doubtless taken as a round figure".[@heath1913aristarchus, 339] Since the source does not say how either was rounded, an enclosure built on them has to rest on an assumption about the rounding, stated with it.

## The Earth, the Moon and the Sun {#sec:sizes}

Eratosthenes was not the only Greek astronomer to measure the world with a few angles and Euclid's geometry. Aristarchus of Samos, a generation before him, tried to find how much farther away the Sun is than the Moon, and Hipparchus, a century after him, found the Moon's distance in radii of the Earth. Their arguments survive in enough detail to be checked line by line. In each the geometry holds and the trouble lies in what was fed into it.

### Eratosthenes

The geometry of {{ref:fig:eratosthenes}} is two parallel lines crossed by a third. The ray at Syene runs along the line to the Earth's centre; the ray at Alexandria is parallel to it; so the angle the shadow makes at Alexandria equals the angle at the centre between the two places (Euclid I.29). The arc from Syene to Alexandria is then the same fraction of the whole meridian, and equation {{num:eq:eratosthenes}} gives the circumference.

The argument rests on four assumptions, and an error in any of them passes into the result unseen:

1. The Sun is so far away that its rays at Syene and Alexandria are parallel.
2. Syene and Alexandria lie on one meridian.
3. The Earth is a sphere.
4. The Sun stood exactly overhead at Syene.

### Aristarchus

Aristarchus' book *On the Sizes and Distances of the Sun and Moon* states its hypotheses first; the fourth is "That, when the moon appears to us halved, its distance from the sun is then less than a quadrant by one-thirtieth of a quadrant", that is, 87°.[@heath1913aristarchus, Hypothesis 4, 353] At half moon the angle at the Moon between the Earth and the Sun is a right angle, so the Earth, the Moon and the Sun make a right triangle with 87° at the Earth ({{ref:fig:half-moon}}).

::: figure half-moon
{{svg:pro2.half_moon}}
Aristarchus' triangle at half moon: above, to scale; below, its corner at the Earth and the Moon magnified six times, where the angles can be seen. The Moon $C$ is half lit, so the angle at $C$ between the Earth $B$ and the Sun $A$ is right; Aristarchus took the angle at $B$ as 87°. The Sun is then 1/cos 87° = 19.1 times as far as the Moon. The true angle, from the mean distances, is 89.85°, and the true ratio 389.
:::

In modern terms the ratio of the Sun's distance to the Moon's is 1/cos 87° = 19.107. Aristarchus had no table of cosines, and his Proposition 7 encloses the ratio instead:

> The distance of the sun from the earth is greater than eighteen times, but less than twenty times, the distance of the moon from the earth.[@heath1913aristarchus, Prop. 7, 377]

His proof uses two inequalities between angles and lines that Greek geometry could prove, both true for acute angles β < α: the ratio of the tangents exceeds the ratio of the angles, and the ratio of the chords falls short of the ratio of the arcs.

::: proof Aristarchus' two bounds, worked
The lower bound. Measure angles in sixtieths of a right angle, so that 22½° is 15 parts and the 3° by which the angle falls short of a right angle is 2 parts.

1. The tangents exceed the angles in ratio: tan 22½° : tan 3° > 15 : 2.
2. tan 22½° = √2 − 1, and Aristarchus bounds √2 from below by 7/5, the side and diagonal number of {{ref:sec:P1/incommensurable}}: "49 is less than double of 25", so the square of the diagonal is to the square of the side as more than 49 to 25. Then 1/tan 22½° = √2 + 1 > 12/5 = 36/15.
3. Multiplying, 1/tan 3° > (36/15) × (15/2) = 18.
4. The Sun's distance to the Moon's is 1/cos 87° = 1/sin 3°, and 1/sin 3° > 1/tan 3° > 18.

The upper bound. Inscribe in a circle the side of a hexagon, which cuts off one sixth of the circle, and a chord cutting off one sixtieth.

1. The first arc is ten times the second, and the chords fall short of the arcs in ratio: the hexagon's side is less than ten times the small chord.
2. The hexagon's side is the radius, half the diameter, so the diameter is less than twenty times the small chord.
3. The small chord stands on an arc of 6° and the diameter is to it as 1 : sin 3°, so 1/sin 3° < 20.

Together, 18 < 1/sin 3° < 20.[@heath1913aristarchus, 377–381] The true value, 19.107, lies inside.
:::

The proof is valid, and its enclosure holds 1/cos 87°. It does not hold the ratio of the distances, because the hypothesis was wrong. With the Moon's mean distance, 384 400 km,[@williams-moonfacts] and the astronomical unit, 149 597 870 700 m exactly,[@iau2012b2] the ratio is 389.2 and the angle at half moon is arccos(1/389.2) = 89.85°. An error of 3° in the angle became a factor of twenty in the result, and the curve shows why ({{ref:fig:ratio-curve}}): near 90° the ratio 1/cos θ climbs so steeply that a tenth of a degree changes it by a large fraction of itself. The input, 87°, carried no enclosure of its own.

::: figure ratio-curve
{{svg:pro2.ratio_curve}}
The Sun's distance over the Moon's, 1/cos θ, against the angle θ at half moon, on a logarithmic axis. At Aristarchus' 87° it is 19.1, inside his bounds 18 and 20, the bar. At the true angle, 89.85°, it is 389. Near 90° the curve is nearly upright: the result is as uncertain as the last fraction of a degree of the angle.
:::

### Hipparchus

Hipparchus put the Moon's distance in units of the Earth's radius, from an eclipse of the Sun that was total near the Hellespont while about four fifths of the Sun's diameter was covered at Alexandria. His work is lost; Pappus, commenting on Ptolemy, reports its results. In his first book Hipparchus found the Moon's distance to run from 71 Earth radii at the least to 83 at the greatest, 77 on the mean; in his second, from 62 to 72⅔, with the mean 67⅓.[@heath1913aristarchus, 341–342] He wrote at the end of the first book, as Pappus quotes him: "Do not, however, suppose that the theory of the distance of the moon has ever yet been worked out accurately in every respect; for even in this question there is an investigation remaining to be carried out, in the course of which the distance of the moon will be proved to be less than the figure just calculated."[@heath1913aristarchus, 342]

That is a statement of model error: the result is known to be too large, by an amount not yet found. The modern mean distance is 384 400 km, and the Earth's mean radius, from the GRS80 ellipsoid's semi-axes a = 6 378 137 m and b = 6 356 752.3141 m as (2a + b)/3,[@moritz2000grs80] is 6371.009 km. The Moon's mean distance is therefore 60.34 Earth radii, and Hipparchus' second figure, 67⅓, is 12 % too large, in the direction he foresaw.

## Carrying an error through a computation {#sec:propagation}

A computation takes numbers in and gives a number out. If the inputs are known only within bounds, or with an uncertainty, so is the output. There are two ways to carry the error through: by bounds, which give an enclosure that is certain if the inputs' bounds are, and by standard uncertainties, which give the spread to expect.

### By bounds

The rule each operation must keep is the *inclusion property*: if each input lies in its interval, the output lies in the output's interval. For x in [a, b] and y in [c, d]:

| Operation | Enclosure of the result |
|---|---|
| x + y | [a + c, b + d] |
| x − y | [a − d, b − c] |
| x y | [min P, max P], P the four products ac, ad, bc, bd |
| x/y, for 0 < c | [min Q, max Q], Q the four quotients a/c, a/d, b/c, b/d |
| f(x), f rising | [f(a), f(b)] |
| f(x), f falling | [f(b), f(a)] |

::: proof Why each enclosure holds
- Sum. Adding a ≤ x ≤ b to c ≤ y ≤ d term by term gives a + c ≤ x + y ≤ b + d.
- Difference. Multiplying c ≤ y ≤ d by −1 reverses it, −d ≤ −y ≤ −c, and the sum rule does the rest.
- Product. For fixed y, x ↦ x y is a straight line in x, so its extremes over [a, b] are at a or b; likewise in y. The extremes over the rectangle are at its corners.
- Quotient. With y > 0 throughout, x/y = x × (1/y), and 1/y runs over [1/d, 1/c].
- A rising function keeps the order of its arguments: a ≤ x ≤ b gives f(a) ≤ f(x) ≤ f(b). A falling one reverses it.
:::

::: sim
Every number the engine computes is an enclosure carried by these rules (`Quantity` in `mathematics/core/quantity.py`), with one change the next interlude explains: each computed end is a machine number, rounded away from the value it bounds, so that the rounding of the arithmetic is inside the enclosure too. A run's figure is printed as its enclosure, as the lever's 2.261 514 7 s was in {{ref:sec:P1/lever}}.
:::

These rules are tight: each end of each result is reached by some choice of the inputs. They give Eratosthenes' circumference an enclosure once his rounding is stated. Suppose, for the sake of the computation, that the angle was read to the nearest whole fraction of a circle, so that the number of such angles in a circle lay in [49.5, 50.5], and the distance to the nearest thousand stadia, so that d lay in [4500, 5500]. Both are positive, and the product rule gives

C ∈ [49.5 × 4500, 50.5 × 5500] stadia = [222 750, 277 750] stadia,

an enclosure 22 % wide on its midpoint. The inputs were 2 % and 20 % wide, and to first order the relative widths of a product add. Other roundings would give other enclosures, and the source supports none of them in particular.

For a function that only rises, or only falls, the ends of the interval are all that matter. The function θ ↦ 1/cos θ rises on [0°, 90°). An angle known to lie in [86.5°, 87.5°] gives Aristarchus' ratio in [1/cos 86.5°, 1/cos 87.5°] = [16.38, 22.93]. An angle known equally well, to within half a degree, but near the true value, in [89.35°, 90.35°], gives a ratio with no upper bound at all, since 1/cos θ grows without limit at 90°.

### By standard uncertainties

Bounds are certain and often pessimistic: the ends of an enclosure are reached only if every input is at its worst at once. When the errors of the inputs are independent, they rarely all fall the same way, and a second measure of error describes what to expect. The *standard uncertainty* is the "uncertainty of the result of a measurement expressed as a standard deviation".[@jcgm2008gum, 2.3.1] It is written after the value with ±, so that 9.80 ± 0.02 m/s² means a value 9.80 m/s² with standard uncertainty 0.02 m/s². An enclosure is written in brackets, [9.78, 9.82] m/s², and means something else: that the value lies between the two ends.

There are two ways to evaluate a standard uncertainty.

- Type A, from repeated readings. From n readings q₁, …, qₙ of one quantity, the best estimate is their mean q̄ = (q₁ + … + qₙ)/n; their spread is the experimental standard deviation s = √(Σ (q_j − q̄)²/(n − 1)); and the standard uncertainty of the mean is s/√n.[@jcgm2008gum, 4.2.1–4.2.3]
- Type B, from other knowledge. If a quantity is known only to lie within ±a of a value, with every place in between as likely as any other, its standard uncertainty is a/√3.[@jcgm2008gum, 4.3.7] A reading to a least count c has a = c/2, so its standard uncertainty is c/√12 = 0.29 c.[@jcgm2008gum, F.2.2.1]

::: example kater-mean Kater's twelve runs
The twelve runs of Kater's seconds pendulum, in inches by Shuckburgh's scale, are 39.13857, 39.13822, 39.13804, 39.13803, 39.13837, 39.13842, 39.13831, 39.13840, 39.13834, 39.13825, 39.13819 and 39.13829.[@kater1818pendulum]

The mean is their sum over 12. Exactly, it is 46 965 943/1 200 000 = 39.138 285 8 inches; Kater printed 39.13829.

The standard deviation of the runs comes from the squared departures from the mean, summed and divided by 11: s = {{eval:pro2.sci(pro2.kater()[1])}} inch.

The standard uncertainty of the mean is s/√12 = {{eval:pro2.sci(pro2.kater()[2])}} inch. The printed digits add a Type B uncertainty of 0.000 01/√12 = 2.9 × 10⁻⁶ inch to each run, fifteen times smaller than the scatter of the mean and negligible beside it.

So the length is 39.138 286 ± 0.000 045 inch by Shuckburgh's scale: the scatter of twelve runs, read as independent draws about one value, and nothing else.
:::

::: figure kater
{{svg:pro2.kater_runs}}
Kater's twelve runs, inches by Shuckburgh's scale. The dashed lines are the mean plus and minus the standard deviation of the runs, s; the shaded band is the mean plus and minus its standard uncertainty, s/√12, narrower by √12. The least count of the printed figures, 0.000 01 inch, is smaller than the dots.
:::

The standard uncertainty of a computed result follows from those of its inputs. For independent inputs, the rule for a sum is that variances, the squares of standard uncertainties, add:

u(x + y)² = u(x)² + u(y)².  {#eq:sum-variance}

For a product, to first order in the errors, the relative uncertainties add in the same way:

(u(xy)/xy)² = (u(x)/x)² + (u(y)/y)².  {#eq:product-variance}

::: proof Where the two rules come from, and what the product's leaves out
Write x = x₀(1 + ε) and y = y₀(1 + η), with ε and η independent errors of mean zero and standard deviations u(x)/x₀ and u(y)/y₀.

- Sum. x + y − (x₀ + y₀) = x₀ε + y₀η. The variance of a sum of independent terms is the sum of their variances, a fact of probability proved later, with the law of errors; so u(x + y)² = x₀² u(ε)² + y₀² u(η)².
- Product. xy = x₀y₀(1 + ε + η + εη). The first-order part ε + η has variance u(ε)² + u(η)². The omitted term εη is of the order of the product of the two relative uncertainties: for 1 % each, it is 10⁻⁴, a hundredth of each.
:::

### Bounds and uncertainties compared

| | Enclosure by bounds | Standard uncertainty |
|---|---|---|
| States | the true value lies in [a, b] | the value's expected spread |
| Holds when | every input's bounds hold | the inputs' errors are independent and their σ right |
| Width through a sum | widths add | variances add |
| Misses | nothing it was given | errors shared by all the readings |

A standard uncertainty from scatter measures only what varies from reading to reading. An error that is the same in every reading, a misplaced scale or a wrong hypothesis, does not scatter, and the standard uncertainty cannot see it.

## The verdict {#sec:verdict}

A measurement is compared with a prediction, or with another measurement, by the size of their difference in units of their combined standard uncertainty:

z = |x − y| / √(u(x)² + u(y)²).  {#eq:verdict}

In this book two results agree when z ≤ 3 and disagree when z ≥ 5; between 3 and 5 the evidence does not decide. The thresholds are a convention. They rest on the law of errors, which comes later. For errors distributed in that law, a difference beyond 3 standard uncertainties in either direction happens by chance 0.27 % of the time, and beyond 5 only 5.7 × 10⁻⁷ of the time.

::: figure verdict
{{svg:pro2.verdict}}
The verdict scale, in standard uncertainties of the difference: agreement to 3, disagreement from 5, undecided between. Kater's two halves, runs A to F against runs G to M, differ by {{eval:f"{pro2.kater_halves()[2]:.2f}"}}. His figures by two scales differ by 32 times the standard uncertainty of his mean, a standard uncertainty that does not contain the scales' disagreement.
:::

Kater's twelve runs can be tested against themselves. Split them into the first six and the last six, and give each half the mean and the standard uncertainty of its own scatter. The halves are independent. The first gives 39.138 275 ± 0.000 089 inch and the second 39.138 297 ± 0.000 030 inch. Their difference is 0.000 022 inch, and by equation {{num:eq:verdict}} that is z = {{eval:f"{pro2.kater_halves()[2]:.2f}"}}. They agree: the runs behave as twelve draws about one value.

Kater also measured his pendulum against three different standard scales. Reduced to the level of the sea, the same experiment gave 39.13860 inches by Shuckburgh's scale, 39.13842 by Bird's and 39.13717 by Roy's.[@kater1818pendulum] Shuckburgh's and Roy's figures differ by 0.001 43 inch, which is 32 times the standard uncertainty of the mean. Equation {{num:eq:verdict}} cannot be applied to them: the two figures come from the same twelve runs, so their scatter is shared, and it cancels in the difference. What remains is the difference between two standard scales, an error present in every run and invisible in their scatter. A difference of 32 standard uncertainties between two readings of one length does not show that the length has two values. It shows that the standard uncertainty left something out.

::: sim
`compare(theory, prediction, measurement)` in `simulation/epistemic/data.py` reads a prediction against a measurement by equation {{num:eq:verdict}}, with the thresholds 3 and 5 as `SIGMAS` and `DISCOVERY`; a truncated theory's model error enters the combined uncertainty beside the measured one. Kater's figures are the record `KATER` in `simulation/datasets/seconds_pendulum.py`: the twelve runs as printed, their mean with the standard uncertainty of {{ref:ex:kater-mean}}, and the three scales' figures as statements without one.
:::

The ancient results meet the same test by enclosures. Aristarchus' enclosure [18, 20] does not contain the true ratio 389, so his hypothesis is refuted, however sound his geometry. Eratosthenes' circumference cannot be judged so cleanly. In Heath's stadion of 157.5 m his 250 000 stadia are 39 375 km; the meridian of the GRS80 ellipsoid, four times its quadrant, is {{eval:f"{4 * pro2.meridian_quadrant() / 1000:,.1f}".replace(",", " ")}} km,[@moritz2000grs80] and the difference is 1.6 %. But the stadion's length is uncertain by an amount no source states, and the roundings of the angle and the distance, if they were as supposed in {{ref:sec:propagation}}, would allow seven times as much. The figure is consistent with the Earth's size, but with so wide an allowance it could hardly have failed.

::: example aristarchus-condition-number
*Sensitivity and condition number near a pole.* Let R(θ) = 1/cos θ be the Sun-to-Moon distance ratio inferred from the half-moon elongation angle θ. The relative change in R induced by a small angular error δθ is governed by the dimensionless *condition number*

κ(θ) = |θ R′(θ)/R(θ)| = θ tan θ.

At Aristarchus's assumed angle θ = 87° = 1.518 rad, tan 87° = 19.08, giving κ(87°) ≈ 29.0: a 1 % error in θ (0.87°) shifts R by nearly 30 %. At the true mean angle θ = 89.85° = 1.568 rad, tan 89.85° ≈ 382, giving κ(89.85°) ≈ 599. To determine the Sun's distance to 10 % by Aristarchus's triangle alone requires timing quadrature to δθ ≈ 0.015° ≈ 0.9′, which corresponds to discerning the exact lunar terminator to within 20 seconds of time—impossible for the naked eye because lunar mountains cast jagged shadows across the terminator.
:::

That discipline completes the prologue. Every physical number from this point forward carries a unit, a least count or standard uncertainty, a rule for pushing that uncertainty through every formula, and a clear verdict rule: agreement within 3σ, disagreement beyond 5σ, and honest suspension in between. Armed with exact proportion and bounded measurement, Part I turns upward to the oldest dataset in science—the wandering positions of the planets against the stars.

## Problems

::: problem dependency-problem derivation
(★) Evaluate the quadratic polynomial f(x) = x − x² over the interval X = [0, 1] using naive interval arithmetic in three algebraically equivalent forms: (a) X − X², (b) X(1 − X), and (c) ¼ − (X − ½)². Compare all three enclosures with the true image f([0, 1]) = [0, ¼], and explain why only form (c) is sharp.
::: shows
(a) [0, 1] − [0, 1] = [−1, 1] (width 2); (b) [0, 1] × [0, 1] = [0, 1] (width 1); (c) ¼ − [−½, ½]² = ¼ − [0, ¼] = [0, ¼] (exact!). Form (c) is sharp because the variable X appears only once, eliminating the interval dependency overestimation that occurs when two occurrences of X are treated as independent variables.
:::

::: problem eratosthenes-enclosure computational
(★) In Eratosthenes's formula C = (2π/α) s, suppose the arc s = 5000 stadia carries a ±5 % pacing uncertainty and the shadow angle α = (1/50) turn carries a ±0.25° gnomon-reading uncertainty (about ±3.5 %). Compute both (a) the strict worst-case interval enclosure for C in stadia and (b) the first-order quadrature relative standard uncertainty u(C)/C assuming independent errors.
::: shows
Nominal C = 250 000 stadia. Worst-case endpoints: 5000(0.95) / (1/50 × 1.0347) = 229 500 and 5000(1.05) / (1/50 × 0.9653) = 271 900 stadia (±8.5 %). Quadrature: √(0.05² + 0.0347²) = 6.09 % (250 000 ± 15 200 stadia).
:::

::: problem bessel-correction derivation
(★★) Let X₁, …, X_n be independent random draws from a distribution with finite mean μ and variance σ², and let X̄ = (1/n) Σ X_i be the sample mean. Prove directly that E[(X̄ − μ)²] = σ²/n and that the sample variance s² = (1/(n − 1)) Σ (X_i − X̄)² is unbiased: E[s²] = σ². Why would dividing by n instead of n − 1 systematically underestimate σ²?
::: shows
Expanding Σ (X_i − μ)² = Σ (X_i − X̄)² + n(X̄ − μ)² and taking expectations yields n σ² = E[Σ (X_i − X̄)²] + n(σ²/n) = E[Σ (X_i − X̄)²] + σ², so E[Σ (X_i − X̄)²] = (n − 1) σ². Replacing the unknown μ by X̄ absorbs one degree of freedom and minimizes the sum of squares, biasing (1/n) Σ (X_i − X̄)² downward by the factor (n − 1)/n.
:::

::: problem correlated-difference derivation
(★★) Suppose two quantities A and B are measured with the same apparatus so that A = A_true + ε_stat,A + ε_sys and B = B_true + ε_stat,B + ε_sys, where ε_stat,A, ε_stat,B are independent zero-mean statistical errors of standard deviation σ_stat and ε_sys is a shared scale offset of standard deviation σ_sys. Compute Var(A + B) and Var(A − B), and show how Kater's comparison of Shuckburgh's and Roy's scales illustrates the cancellation of shared scatter in a difference.
::: shows
Var(A + B) = 2 σ_stat² + 4 σ_sys² (shared bias doubles in a sum), whereas Var(A − B) = 2 σ_stat² (shared bias cancels identically in a difference!). In Kater's scales, the twelve runs' random scatter was shared by both reductions and cancelled completely in their difference, isolating the pure scale offset between Shuckburgh's and Roy's brass standards.
:::

::: problem quadrature-systematic estimate
(★★) A theory predicts a physical constant as y_th = 100.00 ± 0.02 (model truncation error), while an experiment reports y_exp = 100.15 ± 0.03 (statistical) ± 0.04 (systematic). Combine the three independent error sources in quadrature, compute the verdict score z of equation {{num:eq:verdict}}, and determine whether the discrepancy crosses the 3σ agreement bound or the 5σ discovery bound.
::: shows
Combined uncertainty u = √(0.02² + 0.03² + 0.04²) = √(0.0029) = 0.053 85; z = |100.15 − 100.00|/0.053 85 = 2.79 ≤ 3: the prediction and measurement agree within 3σ once the systematic and model errors are included (ignoring the systematic error would have given z = 4.16, a false tension).
:::

## Notes and references

- T. L. Heath, *Aristarchus of Samos, the Ancient Copernicus* (1913) [@heath1913aristarchus].
- Henry Kater, "An Account of Experiments for Determining the Length of the Pendulum Vibrating Seconds in the Latitude of London," *Phil. Trans. R. Soc.* 108 (1818), 33–102 [@kater1818pendulum].
- H. Moritz, "Geodetic Reference System 1980," *J. Geodesy* 74 (2000), 128–133 [@moritz2000grs80].
- Joint Committee for Guides in Metrology (JCGM 100:2008), *Evaluation of Measurement Data — Guide to the Expression of Uncertainty in Measurement (GUM)*.
