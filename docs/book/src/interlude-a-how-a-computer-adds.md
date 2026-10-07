# How a computer adds

Add 1 to 10¹⁶ in binary64 and subtract 10¹⁶ again. The answer printed is 0. The sum 10¹⁶ + 1 lies exactly halfway between two binary64 numbers, 10¹⁶ and 10¹⁶ + 2, and the tie goes to the one whose last bit is even, 10¹⁶; the 1 is gone before the subtraction begins. Yet three further operations, each of them rounded, recover the lost 1 exactly. This interlude explains how a machine that rounds every result can know exactly what a sum lost, and it proves the four facts about the hardware on which every range in this book rests: the bound on one rounding that {{ref:ch:1}} called the standard model, the exact error of a sum, the exact error of a product, and the upward rounding of every radius. The proofs are short, and each is worked on numbers. The interlude closes with the summing of many numbers, where the facts combine, and with the history of interval arithmetic, the idea the engine's ranges belong to.

## The numbers, and one rounding {#sec:rounding}

A binary64 number other than zero is ± m × 2^{e−52}, with an integer significand m and an exponent e. The normal numbers have 2⁵² ≤ m < 2⁵³, so the leading bit of m is always 1, and the format stores the other 52; the leading bit is implied, and the significand has 53 bits for the price of 52. David Goldberg's{{index:Goldberg, David}} survey records that the idea was first published in 1967 and that Knuth{{index:Knuth, Donald E.}} attributes it to Konrad Zuse{{index:Zuse, Konrad}}, whose Z1 of 1938, built of mechanical parts, and Z3 of 1941, built of relays, already worked in binary floating point, the Z1 without storing the leading bit of its normalized mantissas.[@goldberg1991; @rojas2014z1, 2–3, 5]

Between 2^k and 2^{k+1} the numbers are evenly spaced, 2^{k−52} apart: this spacing is ulp(x), the *unit in the last place*, for every x in that stretch. {{ref:fig:spacing}} draws it. The spacing doubles at each power of two, and relative to x it lies between 2⁻⁵³ and 2⁻⁵², so the binary64 numbers are equally dense on a logarithmic scale.

::: figure spacing
{{svg:ch01.ia_spacing}}
The spacing of the binary64 numbers doubles at every power of two, and relative to the numbers it stays between u and 2u. The staircase is ulp(x) for x from 1/8 to 8, from Python's `math.ulp`; the dashed and dotted lines are 2u|x| and u|x|, with u = 2⁻⁵³. At 1 the spacing is 2⁻⁵² = 2.2 × 10⁻¹⁶.
:::

The hardware forms the exact sum, difference, product, quotient or square root of two binary64 numbers and rounds it to the nearest binary64 number, a tie going to the number whose last bit is even.[@ieee754-2019] The bound on that rounding follows in two lines. Let x be the exact result, positive and normal, with 2^k ≤ x < 2^{k+1}. Its nearest binary64 number lies within half a spacing:

|fl(x) − x| ≤ ½ ulp(x) = 2^{k−53} ≤ 2⁻⁵³ x.  {#eq:one-rounding}

Writing δ = (fl(x) − x)/x, we have

fl(x) = x (1 + δ),  |δ| ≤ u = 2⁻⁵³ ≈ 1.11 × 10⁻¹⁶,  {#eq:standard-model}

which is the standard model of {{ref:ch:1}}.[@higham2002accuracy, chap. 2] Below 2⁻¹⁰²² the numbers are *subnormal*: the significand may start with zeros, the spacing stays at 2⁻¹⁰⁷⁴, and the relative bound fails while the absolute one, half of 2⁻¹⁰⁷⁴, holds. Half of 2⁻¹⁰⁷⁴ is no binary64 number, and the engine bounds such a rounding by 2⁻¹⁰⁷⁴ itself, the smallest positive number (A0.8). Tier 0's first re-opening was this case: a product that underflowed had been given a radius of zero.

## When a subtraction is exact {#sec:sterbenz}

One operation never rounds. If x and y are binary64 numbers with y/2 ≤ x ≤ 2y, then x − y is a binary64 number, and the hardware returns it exactly. This is Sterbenz's{{index:Sterbenz, Pat H.}} lemma.[@sterbenz1974floating; @goldberg1991, Theorem 11] The proof is a count of spacings. Take 0 < y ≤ x ≤ 2y, and let 2^k ≤ y < 2^{k+1}. Both x and y are whole multiples of 2^{k−52}, the spacing at y, since x is at least y and its own spacing is no finer; so x − y is a whole multiple of 2^{k−52}. And 0 ≤ x − y ≤ y < 2^{k+1}, so x − y needs at most 53 bits at that spacing. A whole multiple of 2^{k−52} below 2^{k+1} is a binary64 number, and the subtraction has nothing to round. The case x ≤ y follows by symmetry.

The lemma is why the next section's algorithms work: each of their subtractions is arranged to take two numbers within a factor of two of each other.

## What a sum lost {#sec:two-sum}

Let a and b be binary64 numbers with |a| ≥ |b|, and s = fl(a + b). The rounding error e = (a + b) − s is itself a binary64 number, and two more operations find it:

z = fl(s − a),  e = fl(b − z).  {#eq:fast-two-sum}

This is Dekker's{{index:Dekker, T. J.}} *FastTwoSum*{{chronology:dekker1971}}{{index:TwoSum}}.[@dekker1971; @goldberg1991, after Theorem 14] We sketch why both operations are exact for a and b of the same sign, the case that carries the idea. Then s lies between a and 2a, since b is no larger than a, so a ≤ s ≤ 2a and Sterbenz's{{index:Sterbenz, Pat H.}} lemma makes s − a exact: z is the part of b that the sum kept. The remainder b − z is the part it dropped, a number smaller than half a spacing of s, and it is a multiple of the spacing of b, which bounds its bits; it too is a binary64 number, so the second subtraction is exact. Then e = b − z = b − (s − a) = (a + b) − s, the whole rounding error, recovered exactly. The case of opposite signs is proved along the same lines, with Sterbenz's lemma applied where a and b nearly cancel.

The engine cannot afford the comparison of |a| with |b|, a branch at every addition, and uses the branch-free form that Knuth{{index:Knuth, Donald E.}} proved in his *Seminumerical Algorithms*, after Møller{{index:Møller, Ole}}:{{chronology:knuth1969}}{{chronology:moller1965}}[@knuth1997, §4.2.2, Theorem B; @moller1965]

s = fl(a + b),  t = fl(s − a),  e = fl((a − fl(s − t)) + fl(b − t)).  {#eq:two-sum}

Its proof runs through the cases of {{ref:eq:fast-two-sum}} with the roles of a and b exchanged where needed; the algorithm has since been shown to return a close estimate of the error under the directed roundings as well, and to be almost immune to overflow where the addition itself does not overflow.[@boldo2017robustness] The engine's `_two_sum` is equation {{ref:eq:two-sum}} line for line, and {{ref:ch:1}}'s radius of a sum, |e| + r_a + r_b, uses the exact e it returns.

The opening example works out as follows. With a = 10¹⁶ and b = 1, s = 10¹⁶, t = s − a = 0, s − t = 10¹⁶, a − (s − t) = 0 and b − t = 1, so e = 1: the 1 the sum dropped. For 0.1 + 0.2, s = 0.30000000000000004 and e = −2.78 × 10⁻¹⁷, and s + e is the exact sum of the two stored numbers. {{ref:fig:two-sum}} does the same for any two numbers and checks the identity s + e = a + b in exact rationals.

::: figure two-sum
{{applet:ch01.twosum}}
TwoSum recovers exactly what a sum lost, and Dekker's product exactly what a product lost; type two numbers and compare. The readout gives the rounded sum s and TwoSum's e, checks s + e = a + b in exact rationals, sets beside them the naive (a + b) − a − b, and does the same for the product p and its error f, which the engine finds only for operands between 2⁻⁴⁵⁰ and 2⁴⁵⁰.
:::

## What a product lost {#sec:two-product}

The exact product of two 53-bit significands has up to 106 bits, so its rounding error p − ab is also a binary64 number, and it too can be found exactly. Dekker's{{index:Dekker, T. J.}} method{{index:TwoProduct}} splits each operand into two halves of 26 bits or fewer, whose products are exact.[@dekker1971; @goldberg1991, Theorem 6] The split is the one Dekker publishes, naming no one for it, and Goldberg{{index:Goldberg, David}} gives it to him; Dekker writes that G. W. Veltkamp{{index:Veltkamp, G. W.}} had developed a similar technique in 1968, with a slightly modified algorithm for the product.[@dekker1971, 225, 234; @goldberg1991, Theorem 6] The split uses the constant C = 2²⁷ + 1:

c = fl(C a),  a_high = fl(c − fl(c − a)),  a_low = fl(a − a_high).  {#eq:split}

The high part keeps the leading 26 bits of a and the low part the rest, and a_high + a_low = a exactly. Each of the four products a_high b_high, a_high b_low, a_low b_high and a_low b_low has at most 52 bits and is exact, and the error of p = fl(ab) is

e = ((a_high b_high − p) + a_high b_low + a_low b_high) + a_low b_low,  {#eq:two-product}

each of whose operations, in this order, is exact. The engine's `_two_product` is equation {{ref:eq:two-product}}. The split multiplies a by 2²⁷ + 1 and could overflow for a beyond about 2⁹⁹⁶, and the error's smallest parts could underflow for operands near 2⁻¹⁰²²; the engine applies Dekker's{{index:Dekker, T. J.}} product only for operands between 2⁻⁴⁵⁰ and 2⁴⁵⁰, and outside that band it bounds the product's rounding by half an ulp, the bound of equation {{ref:eq:one-rounding}}. For 0.1 × 0.1, p = 0.010000000000000002 and e = −8.3 × 10⁻¹⁹.

A quotient and a square root have no such short exact error in general. The engine tests whether either is exact, the quotient times the divisor, or the root squared, giving back the operand exactly by Dekker's{{index:Dekker, T. J.}} product, and otherwise bounds the rounding by half an ulp of the result (A0.8). For 3 ÷ 7 the result 0.42857142857142855 is not exact, and its radius, 2.78 × 10⁻¹⁷, is half its ulp.

## Rounding every radius up {#sec:radius-up}

The radius formulas of {{ref:ch:1}}, such as |e| + |v_a| r_b + |v_b| r_a + r_a r_b for a product, are themselves evaluated in binary64, and each of their operations rounds. The computed radius can then fall below the exact value of the formula, and a range built on it could miss the truth. The engine covers this in three moves, written in `_up`: it multiplies the computed radius by 1 + 2⁻⁵⁰, adds 2⁻¹⁰⁷², and moves the result to the next binary64 number up.

The proof takes the three moves in turn. A radius formula of the engine has at most seven operations on nonnegative terms, and by equation {{ref:eq:standard-model}} each multiplies its exact result by a factor 1 + δ with |δ| ≤ u. The computed radius r̂ is therefore at least r (1 − u)⁷, where r is the formula's exact value, and

r ≤ r̂ (1 − u)⁻⁷ < r̂ (1 + 8u) = r̂ (1 + 2⁻⁵⁰),  {#eq:growth}

since (1 − u)⁻⁷ = 1 + 7u + O(u²), and 8u = 2⁻⁵⁰ leaves a margin of u for the higher terms. That covers relative rounding. A term below 2⁻¹⁰²² rounds absolutely, by up to 2⁻¹⁰⁷⁵ in each of seven operations, less than 2⁻¹⁰⁷², which the second move adds. The multiplication and the addition of the first two moves round once more each, downward at worst by half an ulp of the result; moving the result one binary64 number up adds a whole ulp and covers both. Zero is kept as zero, since a radius formula of nonnegative terms is exactly zero only when every term is.

The margin costs little. A radius of 1 m becomes 1.0000000000000011 m, wider by 1.1 × 10⁻¹⁵ of itself, and the price is paid once per operation, so a range that runs through a million operations widens by about 10⁻⁹ of itself on this account.

## Summing many numbers {#sec:summation}

A long sum is where the facts combine. A running total t ← t + x rounds once per addition, and each rounding is at most u times the total so far, so n additions of a number x can drift by up to about u n² x/2, the bound of {{ref:ch:1}}'s clock. William Kahan{{index:Kahan, William}} proposed in 1965 to carry each addition's error forward and subtract it from the next term:[@kahan1965remarks; @goldberg1991, Theorem 8]

y = x − c,  t′ = t + y,  c = (t′ − t) − y,  t = t′.  {#eq:kahan}

The correction c is FastTwoSum's error, with the sign reversed, computed whenever the running total is larger than the term. Goldberg{{index:Goldberg, David}} proves that the compensated sum of n numbers x_j has an error of at most (2u + O(n u²)) Σ |x_j|, a bound that does not grow with n until n u is of order 1.[@goldberg1991, Theorem 8]

The engine takes a third course. It sums as the hardware does, so its value is the plain running total, and it counts each addition's exact error into the radius by TwoSum. {{ref:fig:summation}} sets the three side by side for 0.1 added n times. The plain sum drifts, to 1.9 × 10⁻⁸ after 10⁵ additions. Kahan's{{index:Kahan, William}} sum lands on the binary64 number nearest n/10 at every checkpoint. The engine's value drifts with the plain sum, and its radius, 2.4 × 10⁻⁸ after 10⁵ additions, holds the exact n/10 at every checkpoint: the engine reports the drift and does not remove it. The scene's clock, which computes the time as the product n × dt (A0.22), avoids the long sum altogether.

::: figure summation
{{svg:ch01.ia_summation}}
A plain running sum drifts, a compensated sum does not, and the engine's range holds the exact total while drifting with the plain sum. The errors of adding 0.1 to a running total n times, against the exact n/10, worked in exact fractions: plain binary64 (pink), reaching 1.9 × 10⁻⁸ at n = 10⁵, and Kahan's compensated sum (amber), whose error is zero at every checkpoint and is marked along the floor. The blue line is the engine's radius for `decimal("0.1")` added n times, 2.4 × 10⁻⁸ at 10⁵, above the plain sum's error at every n; its range holds n/10 at every checkpoint.
:::

## Ranges: a short history {#sec:history}

The idea of computing with intervals that are proven to hold the true result has two independent beginnings. Teruo Sunaga{{index:Sunaga, Teruo}} set out an algebra of intervals in 1958, and Ramon Moore{{index:Moore, Ramon E.}} developed interval arithmetic and its analysis in the 1960s, culminating in his book *Interval Analysis* of 1966.[@sunaga1958theory; @moore1966interval] Their intervals carry two endpoints, a lower and an upper, rounded outward. The engine's ranges carry a value and a radius instead, the midpoint-radius form whose speed and accuracy Siegfried Rump{{index:Rump, Siegfried M.}} analysed in 1999.[@rump1999fast] Both forms satisfy the property on which everything rests, the *inclusion property*: if each operand's interval holds its exact value, the result's interval holds the exact result.

The midpoint-radius form suits the engine for two reasons. Its value is the number the hardware computes, so a simulation run with ranges follows the same arithmetic as one run without, bit for bit (A0.4). And the error-free transformations of this interlude let the radius count the actual rounding error of each operation, |e|, where a bound of half an ulp would have been safe. A sum whose rounding error is zero adds nothing to the radius; 20 m + 2 m keeps a radius of zero, and so does 2 s × 0.5. Together with the rule that a quantity less itself is exactly zero (A0.20), this keeps the ranges as tight as an arithmetic that works one operation at a time can keep them. The dependency problem of {{ref:sec:1/dependency}} remains, the price of that one-operation-at-a-time design.

## What the arithmetic rests on {#sec:interlude-conclusion}

Four facts carry every range in the book: a single rounding is at most u of the result, or 2⁻¹⁰⁷⁴ below the normal range; a sum's rounding error is a binary64 number, found exactly by TwoSum; a product's is too, found by Dekker's{{index:Dekker, T. J.}} product within a wide band of exponents; and a radius formula rounded upward by 1 + 2⁻⁵⁰, 2⁻¹⁰⁷² and one step covers its own rounding. Each was proved here, and each is checked as the engine loads (A0.7) and by its tests against exact rationals.

What the four facts bound is rounding. The larger error in the book's ranges, from {{ref:ch:2}} onward, is the truncation an integrator declares, ½ |a| dt² a step for forward Euler, and its proof concerns the method and the motion, the subject of {{ref:ch:IB}}.

## Problems

::: problem tie conceptual
Explain why 10¹⁶ + 1 rounds to 10¹⁶ in binary64, while 10¹⁶ + 3 rounds to 10¹⁶ + 4.
::: shows
That the spacing between 2⁵³ and 2⁵⁴ is 2, so 10¹⁶ + 1 lies halfway between 10¹⁶ and 10¹⁶ + 2 and the tie goes to the even significand, 10¹⁶; and that 10¹⁶ + 3 lies halfway between 10¹⁶ + 2 and 10¹⁶ + 4, and the even one is 10¹⁶ + 4.
:::

::: problem sterbenz-fail conceptual
Give two binary64 numbers x and y with x > 2y whose difference is not a binary64 number, and say which step of the proof of Sterbenz's lemma fails.
::: shows
For example x = 1 and y = 2⁻⁶⁰, whose difference, sixty ones after the binary point, needs 60 bits; the step that fails is the bound x − y < 2^{k+1} at the spacing of y.
:::

::: problem fast-two-sum derivation
Carry the proof of equation {{ref:eq:fast-two-sum}} through for a = 1 and b = 2⁻⁶⁰, listing s, z and e, and verify s + e = a + b.
::: shows
s = 1, z = 0, e = 2⁻⁶⁰; the sum dropped the whole of b, and TwoSum recovers it.
:::

::: problem split derivation
Show that the split of equation {{ref:eq:split}} with C = 2²⁷ + 1 gives a_high + a_low = a exactly for a = 0.1, and count the bits of each part.
::: shows
The three operations of equation {{ref:eq:split}} worked on the significand of 0.1, a high part of at most 26 bits and a low part of at most 26 bits (with its sign), and their exact sum.
:::

::: problem growth-margin derivation
Show that (1 − u)⁻⁷ < 1 + 8u for u = 2⁻⁵³, and find the largest number of operations a radius formula could have for the margin 1 + 2⁻⁵⁰ to cover it.
::: shows
The expansion 1 + 7u + 28u² + …, below 1 + 8u since 28u² is far below u; and that (1 − u)⁻ⁿ < 1 + 8u holds for n up to 7, with the margin left for the higher terms.
:::

::: problem kahan-estimate estimate
Estimate after how many additions of 0.1 a plain running sum's drift could reach 1 μs if each addition is a step of a clock in seconds, and compare with the engine's product clock.
::: shows
u n²/20 = 10⁻⁶ s gives n of order 4 × 10⁵, about eleven hours of tenths; the product n × dt rounds once, whatever n.
:::

::: problem twosum-run computational
In Python, with `from engine.tier0_kinematics_scalar.quantity import _two_sum, _two_product`, find the errors of 1e16 + 1, 0.1 + 0.2 and 0.1 × 0.1, and check each identity with `fractions.Fraction`.
::: shows
e = 1, −2.78 × 10⁻¹⁷ and −8.3 × 10⁻¹⁹, and Fraction(s) + Fraction(e) equal to Fraction(a) + Fraction(b), or Fraction(a) × Fraction(b), exactly.
:::

::: problem summation-run computational
Sum `decimal("0.1", SECOND)` 10⁵ times in the engine and 0.1 in plain floats, and compare both with 10⁴ s in exact fractions. Then implement equation {{ref:eq:kahan}} and compare again.
::: shows
The plain float's error, 1.9 × 10⁻⁸ s; the engine's value equal to the plain float, with a radius of 2.4 × 10⁻⁸ s that holds 10⁴ s; and Kahan's sum exactly on 10⁴ s.
:::

## Further reading

- David Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic", *ACM Computing Surveys* 23, no. 1 (1991), 5–48: rounding, Sterbenz's lemma (Theorem 11), the exact product (Theorem 6) and Kahan's summation (Theorem 8), with proofs.
- Nicholas J. Higham, *Accuracy and Stability of Numerical Algorithms* (2nd ed., SIAM, 2002), chaps. 2 and 4: the standard model and summation.
- Donald E. Knuth, *The Art of Computer Programming*, vol. 2, *Seminumerical Algorithms* (3rd ed., 1997), §4.2.2: the accuracy of floating-point arithmetic and the exact error of a sum.
- T. J. Dekker, "A floating-point technique for extending the available precision", *Numerische Mathematik* 18 (1971), 224–242: FastTwoSum and the exact product.
- Ramon E. Moore, *Interval Analysis* (Prentice-Hall, 1966), and Siegfried M. Rump, "Fast and parallel interval arithmetic", *BIT* 39 (1999): intervals by endpoints and by midpoint and radius.
- The engine's own account: `engine/tier0_kinematics_scalar/quantity.py`, `_two_sum`, `_two_product`, `_half_ulp` and `_up`, and Tier 0's notes on error ranges.
