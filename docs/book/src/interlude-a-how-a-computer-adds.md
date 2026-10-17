# How a computer adds

Add 1 to 10¹⁶ in binary64 and subtract 10¹⁶ again. The answer printed is 0. The sum 10¹⁶ + 1 lies halfway between two binary64 numbers, 10¹⁶ and 10¹⁶ + 2, and the tie goes to 10¹⁶; the 1 is gone before the subtraction begins. Yet three further operations, each of them rounded, recover the lost 1 exactly.

{{ref:ch:1}} drew the binary64 numbers on a line, named the spacing between neighbours ulp(x) and the rounding to the nearer of them fl(x), gave the reasons for that format, and built an arithmetic of ranges on two facts it used without the full proof: that a computer can tell which way a sum or a product was rounded, and that the ends of a range, rounded outward with that knowledge, hold every exact result. This interlude proves both from the bits up. It takes how an addition and a multiplication are carried out, what one rounding can cost, and how a few more operations find exactly what a sum or a product lost, each proof resting on the ones before it and each algorithm worked on a number.

::: sim
The interlude's computed numbers are read as the book is built from `tools/book_figures/inta.py` and `tools/book_figures/ch01.py`, on the arithmetic of `engine/tier0_kinematics_scalar/quantity.py`.

{{session}}
>>> from book_figures import inta, ch01
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## A number and its fields {#sec:fields}

The decimal 0.1 written on a page names the exact fraction 1/10. In base 2 that fraction has no end: 1/10 = 0.0 0011 0011 0011 …₂, the block 0011 repeating forever, since 10 has the factor 5, which no power of 2 contains. A binary64 number keeps 53 bits of such an expansion and an exponent. {{ref:fig:fields}} carries the tenth through the four forms: the decimal written, the binary expansion, the 64 bits stored, and the exact value those bits stand for.

::: figure fields
{{svg:inta.float_fields}}
The tenth in four representations. The decimal 0.1 is the exact fraction 1/10; its binary expansion repeats 0011 without end; the binary64 number nearest it is stored as a sign bit, 11 bits of exponent and 52 of fraction; and those bits stand for 0.10000 00000 00000 00555 11151 23125 78270 21181 58340 45410 15625 exactly, 5.55 × 10⁻¹⁸ above 1/10.
:::

A nonzero binary64 number x is

x = (−1)^σ × 1.f₁f₂…f₅₂ × 2^E  {#eq:normal}

for a *normal* number, −1022 ≤ E ≤ 1023, with the sign bit σ, the 52 bits of the fraction f, and the exponent E stored as E + 1023 in 11 bits. The leading 1 of the significand is implied and not stored, so the significand has p = 53 bits for the price of 52. David Goldberg's{{index:Goldberg, David}} survey records that the idea was first published in 1967 and that Knuth{{index:Knuth, Donald E.}} attributes it to Konrad Zuse{{index:Zuse, Konrad}}, whose Z1 of 1938, built of mechanical parts, and Z3 of 1941, built of relays, already worked in binary floating point, the Z1 without storing the leading bit of its normalized mantissas.[@goldberg1991; @rojas2014z1, 2–3, 5] For the tenth, the stored exponent field is 01111111011₂ = 1019, so E = −4, and the significand is 1.1001 1001 … 1001 1010₂: the repeating block, cut after 53 bits and rounded up in its last place, which is why the stored number lies above 1/10.

Between 2^E and 2^{E+1} the numbers are evenly spaced, 2^{E−52} apart; this spacing is ulp(x) for every x in that stretch, and every binary64 number there is a whole multiple of it. Below 2⁻¹⁰²² the exponent field holds 0, the leading bit is 0, and the numbers are *subnormal*: whole multiples of 2⁻¹⁰⁷⁴, the smallest positive number, spaced 2⁻¹⁰⁷⁴ apart down to zero. Every binary64 number x is thus a whole multiple of its *quantum*, 2^{max(E, −1022) − 52}, and the quantum never decreases as |x| grows. {{ref:fig:spacing}} draws the spacing from 1/8 to 8.

::: figure spacing
{{svg:inta.spacing}}
The spacing of the binary64 numbers doubles at every power of two, and relative to the numbers it stays between u and 2u. The staircase is ulp(x) for x from 1/8 to 8, from Python's `math.ulp`; the dashed and dotted lines are 2u|x| and u|x|, with u = 2⁻⁵³. At 1 the spacing is 2⁻⁵² = 2.2 × 10⁻¹⁶.
:::

The IEEE 754 standard fixes what the operations return: the exact result of a sum, difference, product, quotient or square root of two binary64 numbers, rounded to the nearest binary64 number, a tie going to the neighbour whose last significand bit is 0.[@ieee754-2019] We write fl(x) for that rounding of an exact real x. Two of its properties carry every proof below. It leaves a binary64 number where it is: fl(y) = y. And it keeps order: if x ≤ x′ then fl(x) ≤ fl(x′), since a nearest neighbour of the larger number cannot lie below a nearest neighbour of the smaller.

## Addition, bit by bit {#sec:addition}

An addition of two binary64 numbers proceeds in four moves. The operand with the smaller exponent has its significand shifted right until the exponents match; the significands are added exactly; the sum is shifted to bring its leading 1 to the front, adjusting the exponent; and the result is rounded to p bits. {{ref:fig:toy-add}} does this in a toy format of p = 4 bits, small enough to hold every bit in view.

::: figure toy-add
{{svg:inta.toy_addition}}
3.25 + 0.6875 in a format whose significands have four bits. The columns are the places 2² to 2⁻⁴. The operand 0.6875 = 1.011₂ × 2⁻¹ is shifted two places to the exponent of 3.25 = 1.101₂ × 2¹; the exact sum, 3.9375 = 1.11111₂ × 2¹, has six bits; kept to four it rounds up to 4 = 1.000₂ × 2², the carry moving it into the next power of two. The error s − (a + b) is 2⁻⁴ = 0.0625.
:::

In the toy format the two neighbours of 3.9375 are 3.75 = 1.111₂ × 2¹ and 4; the exact sum lies 0.1875 above the first and 0.0625 below the second, so fl(3.25 + 0.6875) = 4. The 0.0625 the sum lost is 1.000₂ × 2⁻⁴, itself a number of the toy format. Sections IA.5 and IA.6 prove that this is no accident.

{{ref:fig:b64-add}} repeats the four moves in binary64, on the sum that every programmer meets, 0.1 + 0.2.

::: figure b64-add
{{svg:inta.b64_addition}}
0.1 + 0.2 in binary64, bit by bit. The columns are the places 2⁻² to 2⁻⁵⁷. The tenth, with exponent −4, is shifted one place to the exponent of 0.2; the exact sum carries into the place 2⁻², and its bits past the 53 that s may keep (shaded) are 1 0 0, exactly half a place. The tie goes to the even neighbour, which is the one above: s = 0.30000000000000004, and s − (0.1 + 0.2) = 2⁻⁵⁵ = 2.78 × 10⁻¹⁷.
:::

The worked sum shows why the answer is 0.30000000000000004. The stored 0.1 and 0.2 both lie above 1/10 and 2/10; their exact sum, 0.30000 00000 00000 01665 33453 69377 34810 63544 75021 36230 46875, is a tie between two binary64 numbers; and ties to even sends it up, to 0.30000 00000 00000 04440 89209 85006 26161 69452 66723 63281 25. The stored 0.3 is the neighbour below, 0.29999 99999 99999 98889 77697 53748 43459 57636 83319 09179 6875. Each of the three is the exact value of 64 bits; the decimals printed for them, 0.30000000000000004 and 0.3, are the shortest decimals that read back to the same bits.

## Multiplication, bit by bit {#sec:multiplication}

A multiplication multiplies the significands as whole numbers, adds the exponents, brings the leading 1 to the front, and rounds. Two significands of p bits have a product of 2p − 1 or 2p bits, so the rounding discards up to p bits. {{ref:fig:toy-mul}} shows it in the toy format.

::: figure toy-mul
{{svg:inta.toy_product}}
1.625 × 1.375 in a format of four significand bits. The significands 1.101₂ and 1.011₂ multiply to 10.001111₂ = 2.234375, eight bits; kept to four bits the product is 10.01₂ = 2.25, and the error ab − p = −2⁻⁶ is a single bit, a number of the format.
:::

In binary64 the tenth squared works the same way. The significand of the stored 0.1, as a whole number, is m = 7 205 759 403 792 794, so 0.1 = m × 2⁻⁵⁶; then m² = 51 922 968 585 348 282 049 912 486 326 436 has 106 bits, and the product 0.1 × 0.1 = m² × 2⁻¹¹² keeps the leading 53 of them. The result printed is 0.010000000000000002, and the exact product of the two stored tenths lies 8.33 × 10⁻¹⁹ below it, 0.48 of its ulp.

## The bound on one rounding {#sec:standard-model}

Let x be a real number, the exact result of an operation, with 2^E ≤ |x| < 2^{E+1} and E ≥ −1022, so that x lies in the normal range. Its two binary64 neighbours are ulp(x) = 2^{E−52} apart, and the nearer is at most half that away:

|fl(x) − x| ≤ ½ ulp(x) = 2^{E−53} ≤ 2⁻⁵³ |x|.  {#eq:one-rounding}

Writing δ = (fl(x) − x)/x turns the bound into the *standard model* of floating-point arithmetic:

fl(a ∘ b) = (a ∘ b)(1 + δ),  |δ| ≤ u = 2⁻⁵³,  {#eq:standard-model}

for ∘ any of +, −, × and ÷, where u ≈ 1.11 × 10⁻¹⁶ is the *unit roundoff*.{{index:unit roundoff}}[@higham2002accuracy, chap. 2] The proof is the two lines above; the hypotheses are that the exact result lies in the normal range and that no overflow occurs. For 0.1 + 0.2 the exact sum x of the stored operands gives δ = (s − x)/x = 2⁻⁵⁵/x = 9.25 × 10⁻¹⁷, below u = 1.11 × 10⁻¹⁶. For 0.1 × 0.1, δ = −8.33 × 10⁻¹⁹/0.01 = −8.3 × 10⁻¹⁷.

Below 2⁻¹⁰²² the relative bound fails: the spacing stays at 2⁻¹⁰⁷⁴ however small x is, so a result near 2⁻¹⁰⁷⁴ can be wrong by half of itself. The absolute bound of {{ref:eq:one-rounding}} still holds, as |fl(x) − x| ≤ 2⁻¹⁰⁷⁵. A sum or difference never rounds in that range: the operands are whole multiples of 2⁻¹⁰⁷⁴, so is their exact sum, and every multiple of 2⁻¹⁰⁷⁴ below 2⁻¹⁰²² is a binary64 number.

::: sim
The engine's arithmetic depends on these properties, and `engine/tier0_kinematics_scalar/quantity.py` checks them as it loads (A0.7): 1 + 2⁻⁵³ must round to 1 (a tie, to even), (1 + 2⁻⁵²) + 2⁻⁵³ to 1 + 2⁻⁵¹ (a tie, to even, upward), 2⁵³ + 1 to 2⁵³, and 2⁵² + 1 must be exact. A machine that fails any of the four raises `ArithmeticError` before a range is computed. A rounding below the normal range is bounded by `_half_ulp`, max(ulp(x)/2, 2⁻¹⁰⁷⁴) (A0.8): half of 2⁻¹⁰⁷⁴ is no binary64 number, and the smallest positive number bounds it from above.
:::

## Three lemmas {#sec:lemmas}

Every error-free transformation below rests on three facts. In each, a and b are binary64 numbers and no operation overflows.

The first is Pat Sterbenz's{{index:Sterbenz, Pat H.}} lemma: if b/2 ≤ a ≤ 2b, then a − b is a binary64 number, so the subtraction is exact.[@sterbenz1974floating, 138; @goldberg1991, Theorem 11] The proof is a count of quanta. Take 0 < b ≤ a ≤ 2b (the case a < b exchanges the roles and the sign). Both a and b are whole multiples of the quantum of b, since a is at least b and its quantum is no finer. So a − b is a whole multiple of the quantum of b, and 0 ≤ a − b ≤ b. A whole multiple of the quantum of b that lies between 0 and b needs no more bits than b has, so it is a binary64 number. Sterbenz states the lemma for a format with a guard digit, the extra digit an adder keeps during the alignment; IEEE arithmetic returns the exactly rounded result, which for an exact difference is the difference itself.

The second: the rounding error of a sum is a binary64 number. Let |a| ≥ |b|, s = fl(a + b), and r = (a + b) − s. Since a is itself a binary64 number and s is the nearest one to a + b,

|r| = |a + b − s| ≤ |a + b − a| = |b|.  {#eq:error-small}

If a and b have opposite signs and |b| ≥ |a|/2, Sterbenz's lemma makes a + b exact and r = 0. Otherwise |a + b| ≥ |b| (for the same signs |a + b| ≥ |a|; for opposite signs with |b| < |a|/2, |a + b| > |a|/2 > |b|), so |s| ≥ |b| by monotonicity, and the quanta of a and of s are at least the quantum of b. All three of a, b and s are then whole multiples of the quantum of b, and so is r. A whole multiple of the quantum of b no larger than |b| is a binary64 number, which proves the claim.

The third: the rounding error of a product is a binary64 number, if no underflow occurs. Let a = M_a 2^{k_a} and b = M_b 2^{k_b} with integer significands below 2⁵³. Then ab = M_a M_b 2^{k_a + k_b} is a whole multiple of 2^{k_a + k_b}, and so is p = fl(ab), whose quantum is at least 2⁵² × 2^{k_a + k_b}, since ab is at least 2¹⁰⁴ × 2^{k_a + k_b} for significands of 53 bits. The error ab − p is a whole multiple of 2^{k_a + k_b} no larger than ½ ulp(p) ≤ 2⁵³ × 2^{k_a + k_b} in size, at most 2⁵³ quanta: a binary64 number, if its exponent lies in the normal range. For tiny operands it can fall below 2⁻¹⁰⁷⁴ and be lost.

## Fast2Sum: what a sum lost, given order {#sec:fast-two-sum}

Let |a| ≥ |b| and s = fl(a + b). Two more operations find the rounding error exactly:

z = fl(s − a),  e = fl(b − z),  {#eq:fast-two-sum}

and then s + e = a + b exactly. T. J. Dekker{{index:Dekker, T. J.}} published the algorithm in 1971 as formula (4.3) with his Theorem (4.7),{{chronology:dekker1971}} and Goldberg{{index:Goldberg, David}} gives it to him and to Knuth's Theorem C.[@dekker1971, 225–230; @goldberg1991] Dekker writes that Ole Møller{{index:Møller, Ole}} (1965), William Kahan{{index:Kahan, William}} (1965), Babuška (1968) and Knuth (1969) had used similar formulas to reduce the error of a sum.[@dekker1971, 224–225] It has come to be called Fast2Sum{{index:TwoSum}}.

The proof shows that both subtractions are exact; then z = s − a, e = b − z = (a + b) − s, and e is the whole rounding error. By the symmetry of rounding under a change of sign we may take a > 0.

If b ≥ 0, then a ≤ a + b ≤ 2a, and since a and 2a are binary64 numbers, monotonicity gives a ≤ s ≤ 2a. Sterbenz's lemma makes s − a exact. If b < 0 and |b| ≥ a/2, Sterbenz's lemma makes a + b exact, so s = a + b, z = b and e = 0. If b < 0 and |b| < a/2, then a/2 < a + b < a and a/2 ≤ s ≤ a, and Sterbenz's lemma again makes s − a exact. In every case z = s − a, and b − z = r, the rounding error of the sum, which the second lemma proves is a binary64 number; the last subtraction is exact as well.

{{ref:fig:two-sum-bits}} shows what the algorithm returns for 0.1 + 0.2, taken as a = 0.2, b = 0.1. The sum is s = 0.30000000000000004; z = s − 0.2 = 0.10000000000000003 exactly, the part of b the sum kept; and e = 0.1 − z = −2⁻⁵⁵ = −2.78 × 10⁻¹⁷, the part it dropped. The single bit of e sits one place past the last place of s.

::: figure two-sum-bits
{{svg:inta.two_sum_bits}}
The sum and its exact error, bit by bit on one axis of places. For 0.1 + 0.2, s = 0.30000000000000004 and e = −2⁻⁵⁵, one bit past s's last place; for 10¹⁶ + 1, s = 10¹⁶ and e = +1, again one place past s's last bit, 2¹. In both, s + e is the exact sum of the stored operands, checked in exact fractions.
:::

The precondition matters. Take a = 1 and b = 10¹⁶, the wrong order. Then s = fl(10¹⁶ + 1) = 10¹⁶, z = fl(10¹⁶ − 1) = 10¹⁶ (another tie, to the even neighbour), and e = fl(10¹⁶ − 10¹⁶) = 0. The rounding error was 1, and Fast2Sum reports none: the step z = s − a was inexact, since s and a are far from the factor of two Sterbenz's lemma asks for. With the order |a| ≥ |b| restored, a = 10¹⁶ and b = 1 give z = 0 and e = 1.

## TwoSum: what a sum lost, in any order {#sec:two-sum}

Comparing |a| with |b| before every addition costs a branch, and a branch hinders the compiler's optimization of a loop.[@ogita2005accurate, §1] Six operations without a branch find the error for any a and b:

s = fl(a + b),  t = fl(s − a),  {#eq:two-sum}

a′ = fl(s − t),  δ_a = fl(a − a′),

δ_b = fl(b − t),  e = fl(δ_a + δ_b).  {#eq:two-sum-error}

This is TwoSum. Dekker reports it as given by Møller in 1965 and by Knuth in 1969 and calls the theorem that it returns the exact error the "Theorem of Møller-Knuth";{{chronology:moller1965}}{{chronology:knuth1969}} Møller's own result is weaker, under weaker assumptions on the addition, and Knuth's, Theorem B of his *Seminumerical Algorithms*, assumes rounding to nearest and excludes overflow and underflow.[@dekker1971, 230; @moller1965; @knuth1997, §4.2.2] Ogita, Rump and Oishi credit the branch-free algorithm of 6 operations to Knuth's book of 1969, and measure Dekker's algorithm with its comparison as up to 50 % slower on the machines of 2005.[@ogita2005accurate, §1]

We prove it in two cases.

If |a| ≥ |b|, the first two lines are Fast2Sum's: t = s − a exactly. Then s − t = a, a binary64 number, so a′ = a and δ_a = 0; δ_b = b − t is Fast2Sum's exact e; and e = fl(0 + δ_b) = δ_b.

If |b| > |a|, take b > 0 by symmetry. We show that every operation after the first is exact. Suppose a ≥ 0. Then a + b ≥ 2a and a + b ≥ b, so s ≥ 2a and s ≥ b by monotonicity; and a + b ≤ 2b gives s ≤ 2b. The exact s − a lies between s/2 and s, both binary64 numbers, so t lies there too, and Sterbenz's lemma makes s − t exact: a′ = s − t. Also b/2 ≤ s/2 ≤ t ≤ s ≤ 2b, so b − t is exact. Suppose instead a < 0, with |a| < b. If |a| ≥ b/2, Sterbenz's lemma gives s = a + b, then t = fl(b) = b, a′ = a, and δ_a = δ_b = e = 0, the sum having been exact. If |a| < b/2, then b/2 < a + b < b, so b/2 ≤ s ≤ b, and |a| < a + b gives |a| ≤ s; the exact s − a = s + |a| lies between s and 2s, so t does too, and s − t is exact; and b/2 ≤ s ≤ t ≤ 2s ≤ 2b makes b − t exact.

In each sub-case δ_a = a − (s − t) = t − (s − a), which is the rounding error of the sum fl(s + (−a)) = t with its sign reversed; by the second lemma it is a binary64 number, so its subtraction is exact. Finally δ_a + δ_b = a + b − s, the rounding error of the first sum, again a binary64 number, so the last addition is exact and e = (a + b) − s.

For a = 10¹⁶, b = 1 the steps are s = 10¹⁶, t = 0, a′ = 10¹⁶, δ_a = 0, δ_b = 1 and e = 1: the 1 the sum dropped. For the wrong order a = 1, b = 10¹⁶, where Fast2Sum failed, TwoSum gives s = 10¹⁶, t = fl(10¹⁶ − 1) = 10¹⁶, a′ = 0, δ_a = 1, δ_b = 0, and e = 1 again. Sylvie Boldo, Stef Graillat and Jean-Michel Muller have since proved that both algorithms return a faithful approximation of the error under the directed roundings as well, and that TwoSum is almost immune to overflow when the first addition does not overflow.[@boldo2017robustness]

::: figure two-sum
{{applet:inta.twosum}}
TwoSum finds exactly what a sum lost, and Dekker's product exactly what a product lost; type two numbers and compare. The readout gives the rounded sum s and TwoSum's e, checks s + e = a + b in exact rationals, sets beside them the naive (a + b) − a − b, and does the same for the product p and its error f, for operands between 2⁻⁴⁵⁰ and 2⁴⁵⁰. Try 0.1 and 0.2, 1e16 and 1, then 1 and 1e16.
:::

::: sim
`_two_sum` in `engine/tier0_kinematics_scalar/quantity.py` is {{ref:eq:two-sum}} and {{ref:eq:two-sum-error}} in three lines, `s = a + b`, `t = s - a`, `(a - (s - t)) + (b - t)`, chosen for its lack of a branch. A sum's ends use the sign of the exact e it returns (A0.8), so a sum that rounds nothing, 20 m + 2 m, keeps its ends where they fall, [22, 22] m.
:::

## TwoProduct: what a product lost {#sec:two-product}

By the third lemma, the error of p = fl(ab) is a binary64 number. Two ways find it.

### By a fused multiply-add

A *fused multiply-add* computes fl(ab + c), the exact ab + c rounded once. With c = −p,

p = fl(ab),  e = fl(ab − p),  {#eq:two-product-fma}

and since ab − p is a binary64 number, its rounding leaves it alone: e = ab − p exactly. Ogita, Rump and Oishi give it as their Algorithm 3.5, TwoProductFMA, two operations, for processors with the instruction, "as in the Intel Itanium and many other processors".[@ogita2005accurate, §3] The hypothesis is the third lemma's, no underflow, and |ab| ≥ 2⁻⁹⁶⁹ suffices: ab lies below 2¹⁰⁶ × 2^{k_a + k_b}, so the error's quantum 2^{k_a + k_b} exceeds 2⁻¹⁰⁷⁵ and is at least 2⁻¹⁰⁷⁴. For 0.1 × 0.1, Python's `math.fma(0.1, 0.1, -p)` returns e = −8.326672684688674 × 10⁻¹⁹.

### By splitting

Without the instruction, each factor is split into two halves whose products are exact. With C = 2²⁷ + 1,

c = fl(C a),  a_hi = fl(c − fl(c − a)),  {#eq:split}

a_lo = fl(a − a_hi).  {#eq:split-low}

The split is the one Dekker publishes, as formula (6.1), naming no one for it, and Goldberg{{index:Goldberg, David}} gives it to him; Dekker writes that G. W. Veltkamp{{index:Veltkamp, G. W.}} had developed a similar technique in 1968, with a slightly modified algorithm for the product.[@dekker1971, 225, 234; @goldberg1991, Theorem 6]

The claim is that a_hi is a whole multiple of 2^{E−25} with |a − a_hi| ≤ 2^{E−26}, where 2^E ≤ |a| < 2^{E+1}; that a_lo = a − a_hi exactly; and so that a_hi has at most 26 significant bits and a_lo at most 26 with its sign. Scaling by a power of two changes nothing in the absence of overflow and underflow, so take a an integer, 2⁵² ≤ a < 2⁵³, where the claim reads: a_hi is a multiple of 2²⁷ within 2²⁶ of a.

Then C a = 2²⁷ a + a lies between 2⁷⁹ and 2⁸⁰ + 2⁵³. Suppose first that C a < 2⁸⁰. The binary64 numbers there are the multiples of 2²⁷, and 2²⁷ a is one of them, so c = 2²⁷ a + ā, with ā a multiple of 2²⁷ nearest a, |ā − a| ≤ 2²⁶. Next, c − a = 2²⁷ a + (ā − a) lies within half a spacing of 2²⁷ a, so fl(c − a) = 2²⁷ a, or, at a tie |ā − a| = 2²⁶, possibly 2²⁷ a ± 2²⁷. Then c − fl(c − a) is ā, or ā ∓ 2²⁷ = a ∓ 2²⁶ at the tie: in every case a multiple of 2²⁷ within 2²⁶ of a, of at most 27 bits and so exact. That is a_hi. Suppose instead that C a ≥ 2⁸⁰, which happens for a ≥ 2⁵³ − 2²⁶ + 1; the spacing above 2⁸⁰ is 2²⁸, so c = 2⁸⁰; then c − a = 2⁸⁰ − a lies above 2⁸⁰ − 2⁵³ by less than 2²⁶, half the spacing 2²⁷ there, so fl(c − a) = 2⁸⁰ − 2⁵³ and a_hi = 2⁵³, again a multiple of 2²⁷ within 2²⁶ of a. Finally a − a_hi is an integer of size at most 2²⁶, exact. A multiple of 2²⁷ up to 2⁵³ is k × 2²⁷ with k ≤ 2²⁶, so a_hi has at most 26 significant bits, and |a_lo| ≤ 2²⁶ has at most 26.

For the tenth, c = fl((2²⁷ + 1) × 0.1) prints as 13421772.9 and fl(c − 0.1) as 13421772.8, and the split gives a_hi = 0.09999999962747097, whose significand is the first 26 bits of the tenth's, 1.1001 1001 1001 1001 1001 1001 1₂, and a_lo = 3.7252903539730653 × 10⁻¹⁰, 1.1001 1001 1001 1001 1001 101₂ × 2⁻³²; their sum is the stored 0.1, exactly.

The products of the halves have at most 26 + 26 = 52 bits and are exact. The error of p is then accumulated in an order that keeps every partial sum exact:

e = ((a_hi b_hi − p) + a_hi b_lo + a_lo b_hi) + a_lo b_lo,  {#eq:two-product}

the sums taken from left to right. Dekker gives this order in his §5 as the algorithm for exact multiplication due to Veltkamp (1968), one multiplication more and one addition fewer than his own.[@dekker1971, 234] The proof, in the scaled form with a and b integers between 2⁵² and 2⁵³, follows the quanta. The product ab lies below 2¹⁰⁶, p is a multiple of 2⁵², and |ab − p| ≤ 2⁵³; the halves satisfy |a_hi| ≤ 2⁵³ and |a_lo| ≤ 2²⁶, and likewise for b. The first partial sum, a_hi b_hi − p, is a multiple of 2⁵² (a_hi b_hi is a multiple of 2⁵⁴), and it equals (ab − p) − (a_hi b_lo + a_lo b_hi + a_lo b_lo), at most 2⁵³ + 2⁸⁰ + 2⁵² in size: fewer than 2²⁹ quanta, exact. Adding a_hi b_lo, a multiple of 2²⁷, leaves (ab − p) − (a_lo b_hi + a_lo b_lo), a multiple of 2²⁷ at most 2⁵³ + 2⁷⁹ + 2⁵² in size: fewer than 2⁵³ quanta, exact. Adding a_lo b_hi leaves (ab − p) − a_lo b_lo = (a_hi b_hi + a_hi b_lo + a_lo b_hi) − p, again a multiple of 2²⁷, at most 2⁵³ + 2⁵² in size: exact. Adding a_lo b_lo leaves ab − p, a binary64 number by the third lemma. Every operation of {{ref:eq:two-product}} is exact, and e = ab − p.

For 0.1 × 0.1 the four partial sums are −7.45 × 10⁻¹¹, −3.73 × 10⁻¹¹, −9.71 × 10⁻¹⁹ and −8.326672684688674 × 10⁻¹⁹: the last equals the fused multiply-add's e, bit for bit. The split pays for its 17 operations with two hypotheses: C a must not overflow, which |a| < 2⁹⁹⁶ ensures, and the low products must not underflow.

::: sim
`_two_product` in `quantity.py` is {{ref:eq:split}}, {{ref:eq:split-low}} and {{ref:eq:two-product}}, with `_SPLITTER = 134217729.0` (2²⁷ + 1). It applies them only to operands between 2⁻⁴⁵⁰ and 2⁴⁵⁰ (`_SAFE_LOW`, `_SAFE_HIGH`), where neither hypothesis can fail; outside that band it returns no error, and the product's rounding is bounded by half an ulp, the bound of {{ref:eq:one-rounding}} (A0.8). The split is used in place of `math.fma` so that the JavaScript port in `docs/guide/quantity.js`, where no fused multiply-add exists, gives the same bits. A quotient or a square root has no short exact error in general; the engine tests whether the quotient times the divisor, or the root squared, gives back the operand exactly by `_two_product`, and otherwise moves each end one step outward (A0.8). For 3 ÷ 7 the result 0.42857142857142855 is inexact, and its range is {{eval:ch01.ends(inta.three_sevenths())}}, the two floats either side of it.
:::

## Long sums {#sec:summation}

A running total t ← fl(t + x) rounds once per addition, each time by at most u times the total so far, so n additions of the same x can drift by up to about u n² x/2. William Kahan{{index:Kahan, William}} proposed in 1965 to carry each addition's error forward and take it from the next term:[@kahan1965remarks; @goldberg1991, Theorem 8]

y = x − c,  t′ = t + y,  {#eq:kahan}

c = (t′ − t) − y,  t = t′.  {#eq:kahan-carry}

The correction c is Fast2Sum's error with its sign reversed, exact whenever the running total is larger than the term. Goldberg proves that the compensated sum of n numbers x_j has an error of at most (2u + O(n u²)) Σ |x_j|, a bound that does not grow with n until n u is of order 1.[@goldberg1991, Theorem 8]

A third course keeps the plain running total as a value and carries a range by its two ends, each end summed and rounded outward by the sign of TwoSum's error. {{ref:fig:summation}} sets the three side by side for 0.1 added n times. The plain sum drifts, to {{eval:number(inta.summation_rows()[-1][1], 2)}} after 10⁵ additions. Kahan's sum lands on the binary64 number nearest n/10 at every checkpoint. The range's value drifts with the plain sum, and its ends, {{eval:number(inta.summation_rows()[-1][3], 2)}} from the value after 10⁵ additions, hold the exact n/10 at every checkpoint: the range reports the drift and leaves it in place. A clock that computes the time as the product n × dt rounds once, whatever n, and avoids the long sum.

::: figure summation
{{svg:inta.summation}}
A plain running sum drifts, a compensated sum does not, and a range holds the exact total while drifting with the plain sum. The errors of adding 0.1 to a running total n times, against the exact n/10, worked in exact fractions: plain binary64, the line with dots, reaching {{eval:number(inta.summation_rows()[-1][1], 2)}} at n = 10⁵, and Kahan's compensated sum, whose error is zero at every checkpoint and whose dots sit along the floor. The plain line is the reach of the range of the decimal 0.1 added n times, the larger distance from its value to an end, {{eval:number(inta.summation_rows()[-1][3], 2)}} at 10⁵, above the plain sum's error at every n. The key names the three.
:::

::: sim
The scene's clock is the product n × dt (A0.22), and a `Quantity` sum adds the lower ends and the upper ends, each rounded outward by the sign of TwoSum's error (A0.8), beside the plain running total as its value; the blue line of {{ref:fig:summation}} is `decimal("0.1")` added n times.
:::

## Intervals, rounded outward {#sec:intervals}

An *interval* [x_lo, x_hi] stands for an unknown real known to lie between its endpoints; {{ref:ch:1}} tells its history from Archimedes's bounds to Teruo Sunaga's{{index:Sunaga, Teruo}} algebra of 1958 and Ramon Moore's{{index:Moore, Ramon E.}} *Interval Analysis* of 1966.[@sunaga1958theory; @moore1966interval] The exact operations on intervals are

[a_lo, a_hi] + [b_lo, b_hi] = [a_lo + b_lo, a_hi + b_hi],  {#eq:interval-ops}

[a_lo, a_hi] × [b_lo, b_hi] = [min P, max P],  {#eq:interval-product}

with P the four products a_lo b_lo, a_lo b_hi, a_hi b_lo and a_hi b_hi. Computed in binary64, the endpoints round. The *inclusion property*, that the computed interval holds every result the operands allow, needs each lower endpoint rounded down and each upper one rounded up. We write ∇(x) for the largest binary64 number at most x and Δ(x) for the smallest at least x.

The proof for the sum is two lines. If α ∈ [a_lo, a_hi] and β ∈ [b_lo, b_hi], then a_lo + b_lo ≤ α + β ≤ a_hi + b_hi, and ∇(a_lo + b_lo) ≤ a_lo + b_lo, a_hi + b_hi ≤ Δ(a_hi + b_hi) by definition, so α + β ∈ [∇(a_lo + b_lo), Δ(a_hi + b_hi)]. For the product, αβ lies between the least and the greatest of the four corner products, since the product is linear in each factor separately and so takes its extremes at the corners; rounding the least down and the greatest up keeps it inside.

Rounding to nearest at the endpoints fails the property. Add [1, 1] and [2⁻⁶⁰, 2⁻⁶⁰]: both endpoints of the sum are fl(1 + 2⁻⁶⁰) = 1, the interval [1, 1] is returned, and the exact sum 1 + 2⁻⁶⁰ lies outside it. Rounding upward returns [1, 1 + 2⁻⁵²], which holds it.

### Directed rounding from an error-free transformation

The IEEE standard also defines the roundings toward −∞ and +∞ and toward zero;[@boldo2017robustness, §2] Python's floats and JavaScript's numbers offer no way to select them, and round every operation to nearest. TwoSum supplies the directed roundings of a sum from rounding to nearest:

Δ(a + b) = s for e ≤ 0,  s⁺ for e > 0;  {#eq:directed}

∇(a + b) = s for e ≥ 0,  s⁻ for e < 0,  {#eq:directed-down}

with s⁺ and s⁻ the binary64 numbers just above and just below s, and s and e from {{ref:eq:two-sum}} and {{ref:eq:two-sum-error}}. The proof: s + e = a + b exactly. If e ≤ 0, then s ≥ a + b, and a binary64 number y with a + b ≤ y < s would lie nearer to a + b than s does, against the choice of s; so s is the least binary64 number at or above a + b. If e > 0, then s < a + b, and s⁺ lies above a + b, since otherwise s⁺ would lie between s and a + b and be nearer; no binary64 number lies between s and s⁺, so s⁺ is the least at or above a + b. The case of ∇ is the mirror image. The same holds for a product with e from {{ref:eq:two-product}}.

A cheaper rule moves every endpoint one step outward, whatever the operation did. It encloses, and it widens intervals that needed no widening: 20 + 2 with that rule is [22 − 3.6 × 10⁻¹⁵, 22 + 3.6 × 10⁻¹⁵], where {{ref:eq:directed}}, seeing e = 0, returns [22, 22]. Through a long computation in which many operations are exact (sums of small integers, products by powers of two), the one-step rule widens at every step and the error-free rule only where something was lost.

### The value inside, and a radius written

A quantity carries, besides its two ends, one value inside them: the plain floating-point result of the same operations on the values, so that a computation with ranges follows, step for step, the arithmetic a computation without them would do. A product's value is fl($v_a v_b$), which lies in the box of the two ranges and so between the least and the greatest corner. Its ends are found from the corners alone. Each corner product p is computed with its exact error e by TwoProduct, {{ref:eq:two-product}}; p is a lower bound on the exact corner when e ≥ 0 and the float below p is one when e < 0, and the upper end is the mirror, by the argument of {{ref:eq:directed}}. The least lower bound of the four corners is the product's lower end, the greatest upper bound its upper end. A quotient's corners are found the same way, the corner q = fl(x/y) kept as it is where TwoProduct shows that q y equals x exactly and moved one step outward otherwise, which encloses since rounding to nearest moves q by less than a step. A square root's ends are the roots of the argument's ends, each treated the same way.

A radius, the half-width of the range, is read from the ends: the larger of v − l and u − v, each difference rounded up by the sign of its TwoSum error. It is a derived number and enters no operation. A range can also be carried as a midpoint and a radius, the form whose speed and accuracy Siegfried Rump{{index:Rump, Siegfried M.}} analysed in 1999, showing that it overestimates the endpoint form by a factor of at most 1.5 in radius.[@rump1999fast] Its rules give the radius of a sum as |e| + $r_a$ + $r_b$ and of a product as |e| + $|v_a|$ $r_b$ + $|v_b|$ $r_a$ + $r_a$ $r_b$, and they keep a range even about its midpoint where the exact one is uneven: (3 ± 0.4) × (2 ± 0.3) by those rules is 6 ± 1.82, the stretch [4.18, 7.82], while the corners give [4.42, 7.82] ({{ref:ch:1}}, {{ref:fig:1/rectangle}}).

Where a radius is computed from a formula, its own rounding must be covered. Such formulas remain where a bound is added to a range: a method's declared error, half a unit of the last digit of a quoted figure. Every such radius is rounded up in three moves: multiplied by 1 + 2⁻⁵⁰, increased by 2⁻¹⁰⁷², and moved to the next binary64 number above. The proof takes the moves in turn. A formula of at most seven operations on nonnegative terms has, by {{ref:eq:standard-model}}, each operation's exact result multiplied by a factor 1 + δ with |δ| ≤ u, so the computed radius r̂ is at least r (1 − u)⁷, with r the formula's exact value, and

r ≤ r̂ (1 − u)⁻⁷ < r̂ (1 + 8u) = r̂ (1 + 2⁻⁵⁰),  {#eq:growth}

since (1 − u)⁻⁷ = 1 + 7u + 28u² + …, and the margin u left by 8u exceeds the higher terms by a factor of about 2⁵⁰/28. A term below 2⁻¹⁰²² rounds absolutely, by at most 2⁻¹⁰⁷⁵ in each of seven operations, a total below 2⁻¹⁰⁷², the second move. The multiplication and the addition of the first two moves round once more each, downward by at most half an ulp of the result; the step to the next number up adds a whole ulp and covers both. A radius of zero stays zero, since a formula of nonnegative terms is exactly zero only when every term is. Without the moves a formula can fall short: with a = 0 ± 1 and b = 0 ± 2⁻⁶⁰, the sum's radius 1 + 2⁻⁶⁰ rounds to 1, and the stretch [−1, 1] misses a possible exact sum.

{{ref:fig:chain}} carries one range through four operations, each operand a decimal meant exactly, and draws each result about the exact value: 0.1, then + 0.2, × 3, − 0.9. The last result shows what ranges cannot avoid. The exact answer is 0; the value held is {{eval:number(inta.chain_rows()[-1][3], 2)}}, and the range, written {{eval:ch01.written(inta.chain_rows()[-1][1])}}, reaches farther from zero than the value does. The subtraction cancelled the leading digits, and the ends, carried from the earlier steps, now bound a number smaller than their own width.

::: figure chain
{{svg:inta.interval_chain}}
One range carried through four operations, drawn about the exact result. Each bar runs from the range's lower end to its upper end, less the exact value, in units of 10⁻¹⁶; the dot on it is the value held; the dashed line is the exact result. The decimal 0.1 enters as {{eval:ch01.written(inta.chain_rows()[0][1])}}; + 0.2 gives {{eval:ch01.written(inta.chain_rows()[1][1])}}; × 3 gives {{eval:ch01.written(inta.chain_rows()[2][1])}}; − 0.9 gives {{eval:ch01.written(inta.chain_rows()[3][1])}}, whose exact value is 0. Every range holds its exact result, checked in exact fractions.
:::

::: sim
A `Quantity` in `engine/tier0_kinematics_scalar/quantity.py` holds `value`, `lower` and `upper`; its arithmetic computes the ends as above, `_sum_up`, `_corner_low` and `_corner_high` applying {{ref:eq:directed}} and its product form, and the value is the plain float result, so a run with ranges follows the same floating-point arithmetic as a run without (A0.4). `radius` reads the half-width from the ends. `_up` is the three moves, with `_GROWTH = 1 + 2⁻⁵⁰` and `_TINY = 2⁻¹⁰⁷²`, used where a radius comes from a formula, as in `quoted`; `_down` is the lower bound of a positive result, multiplied by 1 − 2⁻⁵⁰ and stepped down (A0.8). A quantity less itself is exactly zero (A0.20). The four ranges of {{ref:fig:chain}} are `decimal("0.1")`, `+ decimal("0.2")`, `* decimal("3")` and `- decimal("0.9")`, all dimensionless.
:::

What these facts bound is rounding. The larger error in the book's ranges, from {{ref:ch:2}} onward, is the truncation of a numerical method, ½ |a| dt² a step for forward Euler, whose proof concerns the method and the motion, the subject of {{ref:ch:IB}}.

## Problems

::: problem tie conceptual
Explain why 10¹⁶ + 1 rounds to 10¹⁶ in binary64, while 10¹⁶ + 3 rounds to 10¹⁶ + 4.
::: shows
That the spacing between 2⁵³ and 2⁵⁴ is 2, so 10¹⁶ + 1 lies halfway between 10¹⁶ and 10¹⁶ + 2 and the tie goes to the even significand, 10¹⁶ (whose significand, 5 × 10¹⁵, is even); and that 10¹⁶ + 3 lies halfway between 10¹⁶ + 2 and 10¹⁶ + 4, and the even one is 10¹⁶ + 4.
:::

::: problem toy-sum computational
In the format of four significand bits of {{ref:fig:toy-add}}, add 1.5 = 1.100₂ × 2⁰ and 0.09375 = 1.100₂ × 2⁻⁴ bit by bit, round, and find the error. Is the error a number of the format?
::: shows
The alignment by four places, the exact sum 1.10011₂ = 1.59375, its neighbours 1.5 and 1.625 (the cut bits 011 lie past the place 2⁻³), the rounding to the nearer, 1.625, which lies 0.03125 away against 0.09375, and the error 1.625 − 1.59375 = 2⁻⁵, one bit, a number of the format.
:::

::: problem sterbenz-fail conceptual
Give two binary64 numbers x and y with x > 2y whose difference is not a binary64 number, and say which step of the proof of Sterbenz's lemma fails.
::: shows
For example x = 1 and y = 2⁻⁶⁰, whose difference, sixty ones after the binary point, needs 60 bits; the step that fails is the bound x − y ≤ y, which kept the difference within the bits of y at the quantum of y.
:::

::: problem fast-two-sum derivation
Carry the proof of {{ref:eq:fast-two-sum}} through for a = 1 and b = 2⁻⁶⁰, naming the case of the proof, and list s, z and e. Then run it with the operands exchanged and say which step is inexact.
::: shows
The case b ≥ 0: s = 1, z = 0 exactly, e = 2⁻⁶⁰, and s + e = a + b. Exchanged, s = 1, z = fl(1 − 2⁻⁶⁰) = 1 (inexact), e = 0: the error is lost.
:::

::: problem two-sum-case derivation
Follow the proof of {{ref:eq:two-sum}} and {{ref:eq:two-sum-error}} for a = −0.3 and b = 1, naming each sub-case and checking each claimed exactness in exact fractions.
::: shows
The case |b| > |a| with a < 0 and |a| < b/2; s = 0.7 (as stored), t, a′, δ_a and δ_b each computed and shown exact, and e = (a + b) − s with s + e checked against a + b with `fractions.Fraction`.
:::

::: problem split derivation
Work the split {{ref:eq:split}} and {{ref:eq:split-low}} on a = 1/3 (as stored): give c, fl(c − a), a_hi and a_lo, count the significant bits of each part, and check a_hi + a_lo = a exactly.
::: shows
The three operations with their values in hexadecimal, a_hi with at most 26 significant bits and a_lo with at most 26 (with its sign, which may be negative), and their exact sum.
:::

::: problem directed-rounding derivation
Prove {{ref:eq:directed-down}}, and apply both rules to 0.1 + 0.2 to give the tightest interval with binary64 endpoints that holds the exact sum of the stored operands.
::: shows
The argument mirrored: e ≥ 0 means s ≤ a + b and no binary64 number lies in (s, a + b]; for 0.1 + 0.2, e = −2⁻⁵⁵ < 0, so Δ = s = 0.30000000000000004 and ∇ is its predecessor, s − 2⁻⁵⁴, which is the stored 0.3; the interval is [0.3, 0.30000000000000004], two neighbouring binary64 numbers.
:::

::: problem growth-margin derivation
Show that (1 − u)⁻⁷ < 1 + 8u for u = 2⁻⁵³, and find the largest number of operations n for which (1 − u)⁻ⁿ < 1 + 8u still holds.
::: shows
The expansion 1 + 7u + 28u² + …, below 1 + 8u since 28u² is far below u; and that (1 − u)⁻ⁿ ≈ 1 + nu + n(n + 1)u²/2 stays below 1 + 8u for n up to 7 and fails at n = 8, since 8u + 36u² > 8u.
:::

::: problem kahan-estimate estimate
Estimate after how many additions of 0.1 a plain running sum's drift could reach 1 μs if each addition is a step of a clock in seconds, and compare with a clock that computes n × dt.
::: shows
u n²/20 = 10⁻⁶ s gives n of order 4 × 10⁵, about eleven hours of tenths; the product n × dt rounds once, whatever n, so its error stays at u n dt.
:::

::: problem twosum-run computational
In Python, with `from engine.tier0_kinematics_scalar.quantity import _two_sum, _two_product`, find the errors of 1e16 + 1, 0.1 + 0.2 and 0.1 × 0.1, compare the last with `math.fma(0.1, 0.1, -0.1 * 0.1)`, and check each identity with `fractions.Fraction`.
::: shows
e = 1, −2.78 × 10⁻¹⁷ and −8.33 × 10⁻¹⁹, the fused multiply-add's error equal to the split's bit for bit, and Fraction(s) + Fraction(e) equal to Fraction(a) + Fraction(b), or Fraction(a) × Fraction(b), exactly.
:::

::: problem summation-run computational
Sum `decimal("0.1", SECOND)` 10⁵ times as a range and 0.1 in plain floats, and compare both with 10⁴ s in exact fractions. Then implement {{ref:eq:kahan}} and {{ref:eq:kahan-carry}} and compare again.
::: shows
The plain float's error, {{eval:number(inta.summation_rows()[-1][1], 2)}} s; the range's value equal to the plain float, with ends {{eval:number(inta.summation_rows()[-1][3], 2)}} s from it that hold 10⁴ s; and Kahan's sum exactly on the binary64 number nearest 10⁴ s.
:::

## Further reading

- David Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic", *ACM Computing Surveys* 23, no. 1 (1991), 5–48: rounding, Sterbenz's lemma (Theorem 11), the exact product (Theorem 6) and Kahan's summation (Theorem 8), with proofs.
- T. J. Dekker, "A floating-point technique for extending the available precision", *Numerische Mathematik* 18 (1971), 224–242: Fast2Sum, the split, Veltkamp's product, and the theorem of Møller and Knuth.
- Takeshi Ogita, Siegfried M. Rump and Shin'ichi Oishi, "Accurate Sum and Dot Product", *SIAM Journal on Scientific Computing* 26, no. 6 (2005), 1955–1988: TwoSum, the split and TwoProduct as error-free transformations, the fused multiply-add form, and their use in sums and dot products of twice the working precision.
- Sylvie Boldo, Stef Graillat and Jean-Michel Muller, "On the Robustness of the 2Sum and Fast2Sum Algorithms", *ACM Transactions on Mathematical Software* 44, no. 1 (2017): the two algorithms under directed rounding and near overflow.
- Donald E. Knuth, *The Art of Computer Programming*, vol. 2, *Seminumerical Algorithms* (3rd ed., 1997), §4.2.2: the accuracy of floating-point arithmetic and the exact error of a sum.
- Nicholas J. Higham, *Accuracy and Stability of Numerical Algorithms* (2nd ed., SIAM, 2002), chaps. 2 and 4: the standard model and summation.
- Ramon E. Moore, *Interval Analysis* (Prentice-Hall, 1966), and Siegfried M. Rump, "Fast and parallel interval arithmetic", *BIT* 39 (1999): intervals by endpoints and by midpoint and radius.
- Appendix A gives the rules of the ranges in brief, with sessions run in Python; the guide's pages on Tier 0 give the implementation line by line.
