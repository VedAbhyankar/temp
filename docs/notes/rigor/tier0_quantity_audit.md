# Tier 0's Quantity, audited line by line

Written 2026-10-13 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 1). The audit reads
`mathematics/quantity.py` (675 lines) in full, the exponential in `rate_law.py`, the quadratic in
`closed_form.py` and the registry in `assumptions.py`, all on `main` at 7fe270d2. It changes no engine code. Every
counterexample below was run in a scratch Python 3.14.7 session against that commit, with exact rationals
(`fractions.Fraction`) as the reference; the commands are given so a reviewer can repeat them.

Notation: u = 2^-53, the unit roundoff; fl(y) is y rounded to nearest, ties to even; a range is value ± radius, and
A0.8 claims the exact value lies in [value − radius, value + radius] as real numbers.

## 1. Findings

Verdicts: holds (the claim is proven, or the proof is written below and checks); defect (a counterexample or a
missing case breaks the claim, or a rule of `rigor_sweep.md` section 1 is broken); gap (the claim holds, and the
real line lacks something the sweep needs).

### 1.1 Soundness and refusals of the arithmetic

| id | line | claim | verdict | evidence |
|---|---|---|---|---|
| Q1 | quantity.py 377-396 | the quotient's range holds a/b for every a and b in their ranges (A0.8) | defect, the most severe | The spread term `_product_up(abs(a), other.radius)` rounds a subnormal product to nearest (1.25 × 2^-1074 becomes 2^-1074, 20 % low) and then divides it by `abs(b) * (abs(b) - rb)`, here 2^-898, which multiplies that absolute error by 2^898; the margin of `_up` (8u relative, 2^-1072 absolute) covers neither. `Quantity(1.25) / Quantity(2.0**-449, radius=5e-324)` gives radius 1.0440e-53 where the exact spread is 1.3051e-53 (ratio 0.80). The midpoint's own ulp masks it in `.upper`, and the next exact operation exposes it: `q - Quantity(q.value)` gives 0 ± 1.0440e-53, whose range excludes the exact 1.3051e-53. |
| Q2 | quantity.py 395 | a divisor whose range excludes zero gives a finite range | defect | The denominator `abs(b) * _down(abs(b) - rb)` underflows to 0.0 and Python raises a bare ZeroDivisionError: `Quantity(1.0) / Quantity(1e-200, radius=0.5e-200)` fails, although the exact range [1/1.5e-200, 1/0.5e-200] = [6.7e199, 2e200] is finite. |
| Q3 | quantity.py 394 | the same | defect | The intermediate `abs(a) * other.radius` overflows to inf and `_make` raises OverflowError citing A0.2 for a finite result: `Quantity(1e300) / Quantity(1e20, radius=1e10)` has the exact range 1e280 ± 1.0e270. |
| Q4 | quantity.py 247-250 | `_product_up`: `first * second`, "both nonnegative", rounded up | defect | It rounds to nearest; the name and docstring say up. Only a product that underflows to zero is moved up (to 2^-1074). The callers are sound in `__mul__`, where every term feeds a sum (Q8), and unsound in `__truediv__` (Q1). |
| Q5 | quantity.py 193-197 | TwoSum gives s + e = a + b exactly | holds | Knuth's TwoSum is error-free for all finite binary64 operands under gradual underflow; an overflowing s is inf and `_make` refuses it (A0.2). |
| Q6 | quantity.py 200-216 | TwoProduct gives p + e = ab exactly for operands in (2^-450, 2^450) | holds | Splitting 2^27·a stays below 2^477; a_low and b_low are multiples of 2^-502, so every partial product is zero or a multiple of 2^-1004, a normal number, and none underflows. Outside the window e is None and half an ulp is used (line 221). `math.fma` (Python 3.13 and later) gives e = fma(a, b, −p) for every operand pair without the window, a later simplification. |
| Q7 | quantity.py 224-230 | half an ulp, floored at 2^-1074, bounds the rounding of a correctly rounded result | holds | For a subnormal or zero result the rounding error is at most 2^-1075 < 2^-1074; for a result that underflowed to 0 the exact value is below 2^-1075. |
| Q8 | quantity.py 233-239 | `_up` bounds the exact value of a radius formula of up to seven operations | holds, with the proof unwritten | The proof is written out in sprint F10 below. In the normal range it holds for k ≤ 7 roundings of nonnegative terms, and k = 8 fails, since (1+u)^8 > 1 + 2^-50; the margin is exact at seven. Below the normal range it holds while the subnormal rounding errors (each at most 2^-1075, at most seven of them) feed sums only; a later division by a small number breaks it (Q1). `tier0.md` states the rule and gives no proof. |
| Q9 | quantity.py 242-244 | `_down` gives a lower bound of a positive result rounded once or twice | holds | For w = fl(y) in the normal range, fl(w·(1 − 8u)) ≤ w(1 − 8u)(1 + u), and the step toward zero removes at least u times the number stepped from, so the result is at most y(1 + u)^3(1 − 8u)(1 − u) < y for an argument rounded up to twice. For a subnormal y the step down is 2^-1074, and y = 2^-1074 gives 0.0, the cause of Q2's crash in a second form. |
| Q10 | quantity.py 271-286 | the constructor takes a finite value and radius, as given | defect, small | An int radius above 2^53 is converted by `float()` to nearest and may shrink: `Quantity(0.0, radius=2**53 + 1).radius` is 2^53, below the radius given. An int value above 2^53 is refused even where binary64 holds it exactly (`Quantity(2**60)` raises ValueError). Neither refusal names an assumption id in its message. |
| Q11 | quantity.py 302-312 | `lower` and `upper` bound the range outward | holds | s + e is the exact end; a step of one ulp in the direction of e covers |e| ≤ half an ulp (half the lower gap at a power of two). An end that overflows gives ±inf, a valid bound (`Quantity(1.7e308, radius=1.7e308).upper` is inf). |
| Q12 | quantity.py 314-323 | `widened_by` grows the radius by the bound's upper end; a bound surely below zero is refused (A0.16) | holds, with a refusal defect | The rounding of radius + bound.upper is covered by `_up`. The refusal's message omits A0.16 (the id is in the docstring only). A plain float as the bound raises AttributeError. |
| Q13 | quantity.py 327-336 | the sum's range holds a + b for every operand pair | holds | |a' + b' − s| ≤ |e| + ra + rb with e exact; two roundings, under `_up`'s seven. |
| Q14 | quantity.py 338-350 | a quantity less itself is exactly zero (A0.20) | holds | A Quantity object denotes one fixed real, so x − x = 0 for that real. The rule rests on object identity: `x + (-x)` gives 0 ± 2r, sound and wider. |
| Q15 | quantity.py 352-356 | negation and absolute value | holds, loose | abs of 0.1 ± 1 is 0.1 ± 1, whose lower end −0.9 lies below every possible |x|. Sound; a hull from zero is tighter (gap G2). |
| Q16 | quantity.py 358-375 | the product's range holds a'·b' for every pair (A0.8) | holds | |(a + da)(b + db) − ab| ≤ |a| rb + |b| ra + ra rb; six roundings (three products, three sums), the first term exact or half an ulp. Subnormal products feed sums only, which keeps the absolute floor valid. |
| Q17 | quantity.py 384-387 | exact zero raises ZeroDivisionError; a divisor with |b| ≤ rb raises IndeterminateError (A0.11) | holds, with a refusal defect | Comparing floats |b| ≤ rb is exact, and −0.0 is caught by `b == 0.0`. The ZeroDivisionError names no assumption; the IndeterminateError's message omits A0.11 (the comment carries it). |
| Q18 | quantity.py 404-412 | integer powers | holds, loose; convention unregistered | Repeated multiplication treats each factor as independent: `(0 ± 1)**2` gives 0 ± 1.0000000000000022, whose range reaches −1, so `sqrt(x * x)` and `sqrt(x**2)` are refused for x = 0 ± 1. `x**0` is exactly 1 for any x, 0 ± 1 included: the convention 0^0 = 1 is unregistered. An exponent of 10^9 runs 10^9 multiplications. |
| Q19 | quantity.py 416-436 | `<`, `<=`, `>`, `>=` give "the sign of the nominal difference" | defect, needs the owner (O1) | The comparison ignores both radii and returns a bool: `Quantity(1.0, radius=1.0) < Quantity(1.5)` is True although the exact first value may be 2. `min`, `max` and `sorted` inherit it (`closed_form.py` 116 sorts two root ranges by midpoint). No assumption id covers it at this level; the simulation registers nominal event detection as A0.27. A0.11, "No guessing", is broken by a bool decided on midpoints. |
| Q20 | quantity.py 434 | a comparison with a non-number is refused | defect, trivial | The message prints the coerced value: `Quantity(1.0) < "a"` says "cannot compare a Quantity with None". |
| Q21 | quantity.py 438-448 | == and truth value are refused (A0.9) | holds, with a refusal defect | `__eq__` cites A0.9 in a comment; neither message names an id; `__bool__` cites none. |
| Q22 | quantity.py 450-455 | `float()` of a dimensionless quantity is its value | defect | A ranged number leaves the API as a bare float with its radius dropped, and every `math` function accepts it through `__float__`: `math.sin(Quantity(0.5, radius=0.1))` returns 0.479425538604203 with no range. Rule 1 of the sweep forbids it. 113 `float(` calls in `engine/` outside quantity.py are candidates for the audit tool. |
| Q23 | quantity.py 459-481 | the written text stands for the range ("written_range") | defect | The midpoint is written to six significant digits (or to the caller's spec) and the radius beside it counts no rounding of the midpoint: `str(Quantity(1.23456789, radius=1e-9))` is "1.23457 ± 1e-09", which excludes 1.23456789; `format(Quantity(1.23456, radius=1e-5), ".3f")` is "1.235 ± 1e-05". Explainers and lessons quote such text read from runs. |
| Q24 | quantity.py 478 | the |x| ≤ r form holds the range | defect, small | The bound is computed in floats rounded to nearest: `written_range(2.0**-60, 1.5)` writes "|x| ≤ 1.5" for a range reaching 1.5 + 2^-60. |
| Q25 | quantity.py 484-494 | `rounded_up`: the decimal read back is at least the width | defect, small | The loop compares the float of the decimal with the width; the decimal itself may lie below: `rounded_up(0.1)` writes "0.1" for a width of 0.1000000000000000055511151231257827. |
| Q26 | quantity.py 504-512 | `_make` refuses an infinite or undefined result (A0.2) | holds | Every NaN the arithmetic can produce comes from an inf, and both are refused; the constructor refuses them on input. |
| Q27 | quantity.py 515-521 | a plain number joins as itself, exact and dimensionless (A0.10) | holds, as a convention | `0.1 * q` takes the binary number 0.1000000000000000055511151231257827 exactly; a decimal meant as 0.1 must enter through `decimal()`. The audit tool should list engine literals that read as decimals. |
| Q28 | quantity.py 524-538 | dimensions agree for +, −, comparison; `require` checks a role (A0.5) | holds, with a refusal defect | The checks are exact (integer exponents). Neither DimensionError message names A0.5. |
| Q29 | quantity.py 544-562 | the square root's range holds √v' for every v' in range | holds | When lower ≥ 0, r ≤ v, so r/√v ≤ √v and the bound |√v' − √v| ≤ |v' − v|/(√v' + √v) ≤ r/√v stays finite; `_down(s)` corrects the rounding of s; v = 0 uses √r rounded up. The two refusals (ValueError for a negative range, IndeterminateError for a range reaching below zero) name no id in their messages. `sqrt(4.0)` raises AttributeError. |
| Q30 | quantity.py 565-569 | `agrees`: the ranges overlap (A0.9) | holds, conservative toward agreement | The difference's range is widened by its own rounding, so two ranges disjoint by less than about one ulp agree. A plain number as an argument raises AttributeError. Agreement of hard ranges is a different test from DATA.md's 3σ and 5σ (gap G8). |
| Q31 | quantity.py 572-580 | `between` gives the hull of two ranges (A0.21) | holds | The radius is measured from the computed middle, so the middle's own rounding costs nothing; overflow is refused. |
| Q32 | quantity.py 586-599 | `decimal()` gives one quantity per decimal, with the gap to binary as radius (A0.10, A0.20) | defect, small | (a) "1e400" raises "cannot convert Infinity to integer ratio" from `as_integer_ratio`, before the A0.2 check. (b) "-0" returns +0.0 when "0" was cached first, and −0.0 in the other order: the result depends on call history. (c) "1e-3000000" takes 1.5 s computing 10^3000000, and "1e-999999999" runs out of memory; the exact comparison needs no power of ten when the binary value is 0. |
| Q33 | quantity.py 602-630 | `quoted()`: half a unit of the last digit, outward; 10^place correctly rounded | holds | Python's int-to-float and int/int true division round correctly; the step up covers that rounding; place < −400 gives 0 and the half unit becomes 2^-1074. The OverflowError messages name no id. |
| Q34 | quantity.py 641-675 | the parser refuses text that is no decimal figure; the gap is 0 exactly when binary holds the decimal | holds | "1e", "+-1", ".", "nan", "inf", "1e5e5", "0x1p3", non-ASCII digits are refused; the exact test multiplies integers. |
| Q35 | quantity.py 38-46 | the load check proves binary64, rounding to nearest, ties to even (A0.7) | defect | It tests rounding at 1.0 and 53 bits; gradual underflow goes untested. A C extension that sets flush-to-zero or denormals-are-zero (the x86 MXCSR bits) makes TwoSum's error, `_half_ulp`'s floor and Q8's absolute margin false while the check passes. Its message omits A0.7. |
| Q36 | quantity.py 67-187 | dimensions: products of integer powers of five base dimensions, interned, immutable (A0.5, A0.6, A0.41, A0.42) | holds; gap | The algebra is exact integer arithmetic. Gaps: no rational exponents (a noise density in m/√Hz), two SI base units absent (mole, candela), `METRE / q` raises TypeError, `+q` raises TypeError. |
| Q44 | quantity.py 261-286 (the representation) | a midpoint and a radius hold every range the engine needs | gap, needs the owner (O7) | A range [L, U] with 0 < L and L below about u·U has no midpoint-radius form whose lower end stays above zero: the midpoint (L + U)/2 and the radius (U − L)/2 are each rounded, the radius upward, and m − r then falls below L by up to an ulp of U. exp(0 ± 50) = [1.9e-22, 5.2e21] becomes 2.6e21 ± 2.6e21 with its lower end at or below zero (an ulp of 2.6e21 is 2.6e5). Positivity is lost after one such step, and with it every one-signed domain: `sqrt` refuses, a later log refuses, and an even power's range reaches below zero. The parallel functions audit (`wip/rigor-functions`) meets the same failure in exp and cosh. |
| Q45 | quantity.py 704-722 (`sqrt`) | the square root's range lies at or above zero and holds √v' for every v' in range | defect, found in the Tier 1 sweep (2026-10-15), fixed by F12d | Since F12b a range may be lopsided about its nominal value, and the radius is the larger side, so r ≤ v (Q29's step) no longer holds: the range is still sound, √v ± r/√v holds [√lower, √upper], but its lower end falls below zero. On `main` at 78fe318c, `sqrt` of [0, 9] m² with nominal 4 gives [−0.50, 4.50] m, and of [1, 9] m² with nominal 1 gives [−7.00, 9.00] m against the exact [1, 3]. A root below zero then breaks every one-signed domain after it. F12d takes the root from the ends, t ↦ √t rising on t ≥ 0: [√lower rounded down, √upper rounded up]. Until then `Vector.magnitude` (Tier 1 re-opening 16) intersects this range with the root of each end, both proven, so its own result holds. |
| P1a | closed_form.py 24-28 | x(t) = x0 + v0 t + a t²/2 holds its exact value for every input box (A0.8) | holds | Sprint P1 (2026-10-19): 300 boxes, each with its corners, centre and 20 random rational points: 11,100 checks, no failure (`tests/test_tier0_soundness.py`, slow). |
| P1b | closed_form.py 31-36 | v(t) = v0 + a t holds its exact value for every input box (A0.8) | holds | Sprint P1: 8,700 checks over the same boxes, no failure. |
| P1c | particle.py 57-75 | one Euler step holds x + v dt + a dt²/2 and v + a dt, the declared ½|a|dt² (A0.16) | holds | Sprint P1: 11,100 checks, no failure; the mutation without the declared widening fails every box, so the run can see the defect. |
| P1d | rate_law.py 98-120 | one step holds x e^(k dt), the declared |x|u²/(2(1−u)) (A0.45) | holds | Sprint P1: 8,700 checks against 80-digit decimal references, no failure. |

### 1.2 Tier 0's exponential and the quadratic

| id | line | claim | verdict | evidence |
|---|---|---|---|---|
| Q37 | rate_law.py 32-33 | e^u beyond binary64's range is refused | defect | The literal 700 is an underived tolerance (rule 8). It refuses e^−701 = 9.86e-305, a normal number, with the false message "lies beyond binary64's range"; e^u is normal down to u = −708.39 and positive to u = −745.13. The message names no id. |
| Q38 | rate_law.py 36-38 | an exponent radius of 0.5 or more is refused | defect | e^ρ − 1 ≤ ρ/(1 − ρ) needs ρ < 1; the refusal at 0.5 has no derivation, and exp is monotone, so [e^lower, e^upper] encloses the image for any radius: `exp(Quantity(0.0, radius=0.5))` raises ValueError where [e^−0.5, e^0.5] is the answer. |
| Q39 | rate_law.py 49 | the Taylor tail is at most 2|r|^10/10! | holds as mathematics; defect as computation | The bound holds for |r| ≤ 5.5, wider than the 2^-6 the halvings give, so an off-by-one in `ceil(log2)` is harmless. The bound is evaluated in floats with the platform's pow, which IEEE 754 leaves uncorrectly rounded (the module records pow's error on Linux), and rides on `_up`'s margin without a written count. It belongs in Quantity arithmetic. |
| Q40 | rate_law.py 41-52 | the squaring loop keeps the range | holds | x·x through `__mul__` gives 2|v|r + r² + rounding, the exact spread of a square. |
| Q41 | closed_form.py 103-110 | "a tangency within the ranges gives one root" | defect, needs the owner (O4) | When the discriminant's range holds zero and reaches below it, the body may never reach x, and the calculator returns a root: x0 = 0, v0 = 1 ± 0.01 m/s, a = −1 m/s², x = 0.5 m gives [1 ± 0.15 s], although for v0 = 0.99 m/s the top is 0.490 m. A0.11 lists this class of decision as refused. |
| Q42 | closed_form.py 116 | roots in ascending order | holds as a set; the order is nominal | `sorted` orders by midpoints (Q19). |
| Q43 | closed_form.py 58-60, 99-102 | an acceleration or velocity that may be zero is refused (A0.11) | holds, with a refusal defect | The comments carry A0.11; the messages omit it. |

### 1.3 The refusals as a whole

The three modules hold 34 `raise` statements. Two messages name their assumption (A0.2 in `__init__` and `_make`),
one in `rate_law.RateParticle1D.step` names A0.45. Some carry an id in a comment on the raise or `if` line only
(A0.11 in the division and the quadratic, A0.9 at `__eq__`, A0.10 at the power of ten, A0.17 in the rate law).
The rest carry none: the load check (A0.7), the DimensionErrors (A0.5), `widened_by` (A0.16), the ZeroDivisionError
and the square root of a negative range (no id exists for a function's domain), `__bool__`, the parser and the power
of ten (A0.10), and the exponential's two refusals. Rule 6 of the sweep asks for the id in the exception.

## 2. What the real line lacks as a mathematical type

The sweep (rule 4) asks for sets and intervals, limits, the elementary functions with proven enclosures and series
with remainder bounds. Tier 0 holds a midpoint-radius number with +, −, ×, ÷, integer powers, a square root, the
hull of two ranges and an overlap test. Missing, in the order to build them, each step resting on the ones before:

1. The proofs of the rounding helpers, written (sprint F10): `_up`, `_down`, the floor, the operation counts of each
   radius formula. Everything later cites them.
2. The ends stored with the value (Q44, O7, sprint F12): a Quantity holds its nominal value and a proven lower and
   upper end, so a wide one-signed range keeps its sign and its lower end. Steps 3 to 6 rest on it: an even power,
   a log or a square root of a wide positive range needs the lower end itself.
3. Dependency-aware forms where one variable enters twice: `square(x)` and even powers with a lower end of zero
   or more, `abs` as a hull from zero. Today `sqrt(x*x)` is refused for x = 0 ± 1 (Q18).
4. The interval as a set: an inf-sup `Interval` (closed, possibly half-infinite, possibly empty) with hull,
   intersection, membership, subset and width, and the proven conversions between it and a Quantity's midpoint and
   radius. Division by a range that holds zero then has an answer as a union of two half-lines, where today it is
   refused (A0.11 stays the refusal for a Quantity). The certain comparisons of O1 are defined on it: a < b is true
   when every member of a lies below every member of b, false when every member lies at or above, and undecided
   otherwise.
5. Series with remainder bounds: a `Series` type holding its terms, its partial sum as a Quantity and a proven tail
   bound (Lagrange's remainder for a Taylor series, the first omitted term for an alternating series with decreasing
   terms, a geometric majorant). Tier 0's exponential is its first user.
6. The elementary functions with proven enclosures, on the Series of step 5 and the monotonicity of each function
   on its intervals: exp, log, sqrt (moved), sin, cos, atan, sinh, cosh, and after them tan, atan2, tanh and the
   real power. Each is a named function on a Quantity, refusing outside its domain with a registered id (A0.52 in
   F7). The nine tiers' copies are the other auditor's (branch `wip/rigor-functions`). The unified set belongs in
   Tier 0, in `physics/kinematics/real_functions.py`, a logged re-opening: Tier 1 calls cos and sin,
   and a tier imports no later tier, so the lowest consumer's package holds them until Phase R moves them, with
   `Quantity` and `Vector`, into the mathematics engine (`mathematics_advanced.md`, section 3). Tier 0's `exp` moves
   there from `rate_law.py`, and `sqrt` from `quantity.py` with a re-export.
7. Limits and root-finding: a sequence with a proven modulus of convergence; bisection and the interval Newton
   operator, each returning an enclosure and refusing when existence is undecided (the tangency of Q41 is the first
   case). This opens the calculus stage of the sweep.
8. Dimensions: rational exponents, the mole and the candela, `Dimension / Quantity`, a unary plus.
9. The standard uncertainty, a separate type: a measured value with its σ and the convention of that σ (DATA.md),
   beside the hard radius of a Quantity; agreement at 3σ and disagreement at 5σ as named functions. `quoted()`'s
   half unit is a hard bound of a rounded figure, and its σ under a uniform distribution, half the unit over √3
   (GUM, JCGM 100:2008, 4.3.7), is a convention the owner chooses (O6).

## 3. The fix sprints, in order

Each sprint is one change for a Haiku worker, 5 to 10 minutes, with its failing test written first, then reviewed by
Opus with the proof checked line by line. Ids A0.46 and A0.47 are taken (`simulation/scene.py`); the next free id
is A0.51 (A0.48 is the float refusal, A0.49 the one check on one thread, A0.50 the mode of creative mode). The worker confirms the free id with `grep -rhoE "A0\.[0-9]+" engine simulation docs | sort -u` before
registering one.

### F1. The quotient's spread, rounded outward through the division (Q1, Q2, Q3, Q4)

Change, in `Quantity.__truediv__`: compute the spread as N / D with

    Q = _up(abs(q) + h)                 # h = 0 when q is exact, else _half_ulp(q); Q ≥ |a/b|
    N = _up(ra + _product_up(Q, rb))    # N ≥ ra + |a/b|·rb
    d = abs(b) - rb                     # positive, since |b| > rb was checked
    D = d if d < 2.0**-1021 else _down(d)   # D ≤ |b| − rb and D > 0
    radius = _up(h + N / D)

and rename `_product_up` to `_product_floored` with a docstring that says it rounds to nearest with a floor of
2^-1074 for an underflowed nonzero product.

Test that fails first (`tests/test_tier0_units_and_margins.py`): for each pair below, the quotient's range, read as
value ± radius in Fractions, holds a/b at the four corners of the operand ranges, and no exception is raised:
`(1.25, 0) / (2.0**-449, 5e-324)` (fails today, radius 0.80 of the exact spread), `(1.0, 0) / (1e-200, 0.5e-200)`
(ZeroDivisionError today), `(1e300, 0) / (1e20, 1e10)` (OverflowError today), `(2.0**-60, 0) / (2.0**-1073,
2.0**-1074)`. The existing seeded test of 3000 operations still passes.

Assumption: A0.8, cited on the line of `radius = ...`.

Proof the worker follows, and the reviewer checks:

1. For a in [a0 − ra, a0 + ra] and b in [b0 − rb, b0 + rb] with |b0| > rb:
   a/b − a0/b0 = (b0(a − a0) − a0(b − b0)) / (b·b0) = ((a − a0) − (a0/b0)(b − b0)) / b,
   so |a/b − a0/b0| ≤ (ra + |a0/b0|·rb) / |b| ≤ (ra + |a0/b0|·rb) / (|b0| − rb), since |b| ≥ |b0| − rb > 0.
2. The midpoint q = fl(a0/b0) satisfies |a0/b0 − q| ≤ h (exactly zero when q·b0 = a0 by TwoProduct, else half an
   ulp, Q7). So |a/b − q| ≤ h + (ra + |a0/b0| rb)/(|b0| − rb), and |a0/b0| ≤ |q| + h.
3. Q = _up(|q| + h) ≥ |q| + h ≥ |a0/b0| (one rounding, under seven: Q8).
4. N = _up(ra + fl₀(Q·rb)) where fl₀ rounds to nearest with an underflowed product moved to 2^-1074: two roundings,
   both under the seven of Q8, and the subnormal error of the product feeds a sum: N ≥ ra + Q·rb.
5. d = fl(|b0| − rb). If the exact difference is below 2^-1021, the subtraction is exact. Every binary64 number is a
   whole multiple of 2^-1074, so |b0| − rb is k·2^-1074 for a whole k, and k < 2^53 when the difference is below
   2^-1021. Every such multiple is a binary64 number: subnormal for k < 2^52, and in the binade [2^-1022, 2^-1021),
   whose spacing is 2^-1074, for 2^52 ≤ k < 2^53. This needs gradual underflow (A0.7), the hypothesis of Hauser's
   lemma (Hauser 1996, ACM TOPLAS 18(2), section 3; Muller et al., Handbook of Floating-Point Arithmetic, 2nd ed.
   2018, section 4.2, exact operations). Rounding is monotone and 2^-1021 is a binary64 number, so the computed d
   is below 2^-1021 exactly when the exact difference is, and the code may test d. The difference is
   positive because |b0| > rb. Otherwise d ≥ 2^-1021 is normal and D = _down(d) ≤ |b0| − rb by Q9. _down multiplies by 1 − 8u, rounds
   (at least a factor 1 − u) and steps one ulp toward zero (at least a factor 1 − 2u), so D ≥ d(1 − 8u)(1 − u)(1 − 2u)
   ≥ 2^-1021(1 − 11u) > 0; at d = 2^-1021 the computed D is 2^-1021(1 − 9u).
6. N/D ≥ (ra + |a0/b0| rb)/(|b0| − rb) before rounding. fl(N/D) is below N/D by at most u relative when normal and by
   2^-1075 absolute when subnormal; the sum h + fl(N/D) adds one rounding; `_up` covers two roundings and two
   subnormal errors (Q8). Hence radius ≥ h + (ra + |a0/b0| rb)/(|b0| − rb) ≥ |a/b − q|.
7. Overflow: Q·rb < Q·|b0| ≤ |a0|(1 + 9u), so the product overflows only when |a0| lies within nine ulps of the
   largest binary64 number; there an OverflowError (A0.2) is a refusal, and a refusal never states a false range.
   N/D overflows when the exact spread is near or beyond the largest number, the same refusal.

The review checks: steps 1 and 6 as algebra; that every subnormal error in the new code feeds a sum or is divided by
a number at least 2^-1021·(1 − 11u) after `_up` has bounded it; the lemma's citation; that `_product_floored`'s other
caller (`__mul__`) keeps its meaning.

### F2. The written range holds the computed range (Q23, Q24, Q25)

Change: `rounded_up` compares exact rationals, `Fraction(f"{steps}e{exponent}") >= Fraction(width)`, and returns the
decimal text with its float; `written_range` writes the midpoint m' as today, computes δ = |Fraction(m') −
Fraction(value)| and writes the radius as the smallest two-digit decimal r' with Fraction(r') ≥ Fraction(radius) + δ;
the |x| ≤ form takes its bound as max(|Fraction(v) − Fraction(r)|, |Fraction(v) + Fraction(r)|) in Fractions. Text
only; no arithmetic changes.

Test that fails first (`tests/test_tier0_units_and_margins.py`): for `Quantity(1.23456789, radius=1e-9)`,
`Quantity(1.23456, radius=1e-5)` with spec ".3f", `written_range(2.0**-60, 1.5)` and `rounded_up(0.1)`, the parsed
written range, in Fractions, holds [value − radius, value + radius] in Fractions.

Assumption: A0.8 (the written figure is a range like any other), cited on the line of the comparison.

Proof: the text "m' ± r'" stands for the rationals in [m' − r', m' + r']. For x in [v − r, v + r],
|x − m'| ≤ |x − v| + |v − m'| ≤ r + δ ≤ r', so x lies in the written range. For the |x| ≤ B form, every x in
[v − r, v + r] has |x| ≤ max(|v − r|, |v + r|) by convexity of |·|, and B is at least that maximum in exact
rationals. The rounding up to two digits terminates: the loop's first candidate lies within one step of the target.

The review checks: every comparison is in Fractions; the midpoint digits are unchanged (the owner's digits
convention, O5, is a later sprint); a lesson that quotes a figure from a run still builds (`tools/` page build).

### F3. A discriminant that may be negative is refused (Q41); after the owner's answer to O4

Change: in `closed_form._real_roots`, a discriminant whose `lower` is below zero and whose `upper` is at or above
zero raises IndeterminateError naming A0.11; `lower == 0.0` keeps today's one root covering both; the exact zero
(value and radius 0) gives the vertex. `simulation/scene.py` calls `times_at_position`; the worker greps its
callers and runs `tests/test_tier0_*.py` and the scene tests that name it.

Test that fails first: x0 = 0 m, v0 = 1 ± 0.01 m/s, a = −1 m/s², x = 0.5 m raises IndeterminateError.

Assumption: A0.11, its statement extended by "a discriminant that may be negative".

Proof: the real roots of p t² + q t + r with p ≠ 0 exist exactly when D = q² − 4pr ≥ 0. D's range holds the exact
discriminant (A0.8). When D.lower < 0 ≤ D.upper, both D < 0 (no root) and D ≥ 0 (a root) are consistent with the
range, so the calculator cannot decide whether the body reaches x. When D.lower = 0.0 the exact D is at least zero,
roots exist, and every root lies within √D.upper/(2|p|.lower) of the vertex range −q/(2p).

The review checks: the three branches; that no preset or lesson relied on the old tangency root (the explainers
that use a tangency need a new sentence).

### F4. A number leaves a quantity only when exact (Q22)

First, a scout step (no commit): make `__float__` raise for a nonzero radius in a scratch copy, run the full suite,
and list each failing call site with file and line. Then the change: `__float__` returns the value when the radius
is 0.0 and raises TypeError naming A0.48 otherwise; each listed caller reads the value it needs through a named
property, `.value` labelled as the midpoint, or through `lower` and `upper`. Callers beyond Tier 0 become their own
sprints, one per tier.

Test that fails first: `float(Quantity(0.5, radius=0.1))` and `math.sin(Quantity(0.5, radius=0.1))` raise
TypeError naming A0.48; `float(Quantity(0.5))` is 0.5.

Assumption: register A0.48, "A bare number leaves a quantity only when exact: a quantity of radius 0 converts to
its value; a ranged quantity has no single number, and `float()` of it is refused", enforced by
`Quantity.__float__`, checked by the new test.

Proof: radius 0 means the exact value is the binary64 value (A0.8), so the float is the number itself. With a
radius r > 0, the exact value is any member of an interval of positive width, and a single float states one of them
without proof.

The review checks: the registry entry, its test, the citation on the raising line, and that no caller swapped
`float(q)` for `q.value` where a proven bound is needed.

### F5. Comparisons decided by the ranges (Q19, Q20, Q42); after the owner's answer to O1

The proposal: `<`, `<=`, `>`, `>=` return True when every member of the first range stands in the relation to every
member of the second (a < b when a.upper < b.lower), False when no member does (a < b is False when
a.lower ≥ b.upper), and raise IndeterminateError naming A0.11 otherwise; a named function `nominally_below(a, b)`
keeps today's midpoint comparison as a labelled estimate, cited A0.27 where the simulation detects events with it.
The scout step lists every comparison site by running the suite with the strict rule. The message of Q20 keeps the
original operand.

Test that fails first: `Quantity(1.0, radius=1.0) < Quantity(1.5)` raises IndeterminateError;
`Quantity(1.0, radius=0.1) < Quantity(1.5)` is True; `Quantity(1.0) < "a"` names "a".

Assumption: A0.11 extended to comparisons; A0.27 for the nominal one.

Proof: lower ≤ every member ≤ upper (Q11). If a.upper < b.lower, then for all a' ≤ a.upper < b.lower ≤ b', a' < b'.
If a.lower ≥ b.upper, then for all a' ≥ a.lower ≥ b.upper ≥ b', a' < b' fails. Otherwise members exist on either
side, up to the outward rounding of the ends, so the range cannot decide.

The review checks: the two implications, the scout's list, and that each nominal site carries A0.27 with its
reason.

### F6. The load check proves gradual underflow (Q35)

Change: add to the check at quantity.py 38 the clauses `2.0**-1022 * 0.5 == 2.0**-1023` (flush-to-zero gives 0),
`2.0**-1023 * 2.0 == 2.0**-1022` (denormals-are-zero reads the operand as 0 and gives 0) and
`math.ulp(0.0) == 2.0**-1074`; the message names A0.7. Move the predicate into a named function
`_arithmetic_is_binary64()` and call it at import.

Test that fails first: `_arithmetic_is_binary64` exists and returns True, and its source holds the three new
clauses (an `inspect.getsource` check), since a pure Python test cannot set the MXCSR bits.

Assumption: A0.7, its statement extended by "with gradual underflow".

Proof: under IEEE 754 with gradual underflow, 2^-1023 is a subnormal number, representable, so the product 2^-1022 ×
0.5 is exact, and its double is exact. Flush-to-zero replaces a subnormal result by zero, which fails the first clause;
denormals-are-zero replaces a subnormal operand by zero, which fails the second.

The review checks: each clause fails under the mode it names; the note that the check runs once, at import, and a
C extension loaded later (Phase R's numpy and its kin) may set the bits, so Phase R repeats the check after its
imports.

### F7. Every refusal names its assumption (section 1.3)

Change: each of the 34 `raise` statements in quantity.py, rate_law.py and closed_form.py names its id in the message,
"(A0.n)", and carries `# A0.n` on the raise line or on its `if` line. Register A0.52, "A real function is applied
within its domain: no division by an exact zero, no square root of a range below zero", enforced by
`Quantity.__truediv__` and `sqrt`. The map: load check A0.7; type and value refusals in the constructor A0.10 and
A0.2; negative radius A0.8; DimensionError A0.5; `widened_by` A0.16; ZeroDivisionError and the negative square root
A0.52; IndeterminateError A0.11; `__eq__`, `__ne__`, `__bool__` A0.9; parser and power of ten A0.10; overflow
A0.2.

Test that fails first: an AST scan of the three modules finds, for every `ast.Raise`, a string in its message holding
"(A0." and a comment "# A0." on the raise line or the governing `if` line.

Assumption: A0.52 registered with its enforcing code and test; the scan's docstring cites rule 6 of the sweep.

Proof: none beyond the map; the review checks each id fits its refusal.

### F8. Inputs mean what they say, at the edges (Q10, Q32)

Change: (a) `decimal` and `quoted` refuse a non-finite `float(text)` with OverflowError naming A0.2 before computing
the gap; (b) `_representation_gap` returns `_half_ulp(0.0)` without a power of ten when value is 0.0 and the
significand is nonzero;
(c) `decimal` writes every zero as +0.0; (d) the constructor converts an int radius outward (`float(r)`, and the next
float up when `Fraction(float(r)) < r`), and takes an int value above 2^53 when `int(float(v)) == v`.

Test that fails first: `decimal("1e400", METRE)` raises OverflowError naming A0.2; `decimal("1e-999999999", METRE)`
returns within one second; `decimal("-0", METRE).value` and `decimal("0", METRE).value` are both +0.0 in either order
of first call (two fresh interpreters, or the cache cleared); `Quantity(0.0, radius=2**53 + 1).radius >= 2**53 + 1`;
`Quantity(2**60).value == 2**60`.

Assumption: A0.10, A0.20 (the zero of "-0" and "0" is one number), A0.2.

Proof: (b) a nonzero decimal s·10^p is a nonzero real, and binary 0 equals it only when s = 0. Python's `float()`
rounds correctly, so a parse to 0.0 proves |s·10^p| ≤ 2^-1075, and the gap is at most 2^-1074, `_half_ulp(0.0)`,
with no power of ten computed. (c) "−0" and "0" denote the real number 0; +0.0 is exact for it. (d) int to
float rounds to nearest; when the float lies below the int, the int lies between it and the next float up, so the
next float up bounds it.

The review checks: (b)'s digit bound; the order-independence test runs in two processes.

### F9. Arguments of the wrong kind are refused by name (Q12, Q29, Q30, Q36)

Change: `sqrt`, `agrees`, `between` and `widened_by` call `require`-style type checks raising TypeError naming A0.10
for a non-Quantity; `Quantity.__pos__` returns self; `Dimension.__truediv__` with a Quantity returns
`(1 / q) * dimension`.

Test that fails first: `sqrt(4.0)` raises TypeError (AttributeError today); `METRE / Quantity(2.0)` is 0.5 m/1.

Assumption: A0.10, A0.5.

Proof: none; the review checks the messages and that `1 / q` carries q's refusals.

### F10. The proof of the rounding helpers, written (Q8, Q9)

Change: a subsection "Why the radius formulas round upward" in `docs/notes/tier_notes/tier0.md` under "Error ranges", with
the proof below and a table of each operation's count of roundings (sum 2, product 6, quotient after F1: 2 under the
last `_up`, square root 2, `between` 1, `widened_by` 1). The book session receives the same proof for its appendix.

Test: none; `python3 tools/style.py scan` gives 0 hits.

Proof (normal range). Let R ≥ 0 be the exact value of a formula of nonnegative floats built from + and ×, and x its
value computed with k roundings to nearest, no result below 2^-1022. Rounding to nearest gives y ≤ fl(y)(1 + u)
(Higham 2002, Accuracy and Stability of Numerical Algorithms, 2nd ed., eq. 2.5). By induction over the formula,
R ≤ x(1 + u)^k: a sum or product of terms each at most its computed value times (1 + u)^i is at most the rounded
result times (1 + u) to the total count. Now `_up(x) = nextafter(fl(fl(x·G) + T), +inf)`, G = 1 + 8u, T = 2^-1072.
Let z = fl(x·G) ≥ x·G/(1 + u). When T is below half an ulp of z, fl(z + T) = z, and the step up adds ulp(z) ≥ u·z, so
`_up(x)` ≥ z(1 + u) ≥ x·G. Since (1 + u)^7 ≤ 1 + 7u + 22u² < 1 + 8u = G, `_up(x)` ≥ x(1 + u)^7 ≥ R for k ≤ 7. For
k = 8, (1 + u)^8 = 1 + 8u + 28u² + ... > G, and the inequality fails; seven is the count this proof gives.

Proof (below the normal range). A sum or difference whose result is subnormal is exact; a product whose result is
subnormal or zero has an absolute error at most 2^-1075. With m such products whose errors feed sums only,
R ≤ x(1 + u)^k + m·2^-1075·(1 + u)^k. When T is at least half an ulp of z, z < 2^-1018, and
`_up(x)` ≥ fl(z + T) + ulp ≥ z + T ≥ x·G − ulp(z)/2 + T. The slack x(G − (1 + u)^7) ≥ x·u(1 − 22u) together with
T − ulp(z)/2 is at least 8·2^-1075·(1 − 22u) at each binade from the subnormals to [2^-1019, 2^-1018) (checked binade by binade: in
[2^-1019, 2^-1018) the first term gives it, at subnormal z the second), which covers m ≤ 7 errors of 2^-1075 each with their
(1 + u)^7 factor. For z at or above 2^-1018, x·u(1 − 22u) ≥ 8·2^-1075(1 − 22u) alone covers them. A subnormal error
that is later divided by a number below 1 is outside this proof (Q1, fixed by F1).

The review checks each inequality, the binade-by-binade step with numbers, and the two citations.

### F10b. The written form of a point (item 104; found in the F12d review)

Change: in `written_range` (and `writtenRange` in `docs/lab/guide/quantity.js`), a range of one point whose value the
format's digits write exactly keeps those digits ("2", "0.5"); any other point is written as `repr(value)`, the
shortest decimal that rounds back to it, with the least two-digit radius, rounded up, at or above |m′ − value| in
integer ratios (F2's rule, item 77's digits). Today a point is written in the format's digits whether or not they
are its value: the float nearest 1/3 prints "0.333333", and `Quantity(9.8, METRE)` prints "9.8 m" for
9.800000000000000710542735760100185871124267578125 m.

Test that fails first (`tests/test_tier0_units_and_margins.py`): for 2000 random one-point quantities, subnormal to
near 1.7e308, with the specs "", ".3f" and ".2e", the written text read back in Fractions holds the value;
`str(Quantity(1 / 3))` is "0.3333333333333333 ± 1.5e-17" (|m′ − v| = 1.483e-17 exactly; item 104's example
gives 1.9e-17, which holds the point but is not the least two-digit radius) and `str(Quantity(0.5, METRE))` is "0.5 m".

Assumption: A0.8 (the written figure is a range like any other), cited on the line of the comparison.

Proof: a text "m′" with no radius stands for the one rational m′, so it holds the point v only when m′ = v exactly,
which the integer ratios decide. Otherwise "m′ ± r′" holds v when r′ ≥ |m′ − v|, the comparison F2 already makes;
`repr` gives the shortest m′ that rounds back to v, so |m′ − v| is at most half a step of v's grid.

The review checks: every lesson, explainer and guide page that quotes an exact figure from a run is rebuilt (the
text of each changed figure listed); `tests/test_viz_range_text.py` and `tests/test_guide.py` pass.

### F11. The exponential: any radius, its true domain, its tail in Quantity arithmetic (Q37, Q38, Q39)

This sprint lands in the unified module of section 2, step 6, with the branch `wip/rigor-functions`; the
coordinator orders it after that branch's module exists.

Change: exp of a Quantity is the hull of `_exp_point(lower).lower` and `_exp_point(upper).upper`; the domain is
upper ≤ 709.78 (derived: ln of the largest binary64 number is 709.782712893384, and the cutoff is the largest float
whose `_exp_point` range stays finite, found by the worker and written with its derivation); for upper < −745.14,
e^u < 2^-1075 and the result is 2^-1074 ± 2^-1074 (holding every value from 0 to 2^-1073); the tail
2|r|^10/10! is computed as Quantity arithmetic, `2 * abs(r)**10 / 3628800`, and its `upper` widens the sum.

Test that fails first: `exp(Quantity(0.0, radius=0.5))` holds e^−0.5 and e^0.5; `exp(Quantity(-701.0))` holds
e^−701 = 9.86e-305 (checked against `Fraction` bounds from a 40-term series); `exp(Quantity(-800.0))` holds e^−800 and its
upper end is at most 2^-1073.

Assumption: A0.52 (the domain), A0.8.

Proof: exp is increasing on the reals, so for u in [lo, hi], e^lo ≤ e^u ≤ e^hi, and the range from
`_exp_point(lo).lower` to `_exp_point(hi).upper` holds the image. The Taylor tail Σ_{k≥10} |r|^k/k! ≤
(|r|^10/10!)·Σ_{j≥0}(|r|/11)^j = (|r|^10/10!)/(1 − |r|/11) ≤ 2|r|^10/10! for |r| ≤ 5.5. Squaring s times a range
holding e^r gives a range holding e^(2^s r) by Q40.

The review checks the cutoff's derivation, the tail inequality and the hull.

### F12. The ends stored with the value (Q44); after the owner's answer to O7, in stages

The representations compared, with their cost and the callers they reach (counts from `grep` on `main` at 7fe270d2:
`.value` read 462 times in `engine/`, 1065 in `simulation/`, 19 in `viz/`; `.radius` 247, 102 and 19; `.lower` and
`.upper` 623, 233 and 6; `Quantity(` built 469 times in `engine/` and 363 in `simulation/`):

- Midpoint and radius, as today. Loses the lower end of every one-signed range whose lower end lies below about
  u times its upper end (Q44). No cost.
- A sign flag beside the radius: a proven "at least zero" or "above zero" carried by the operations that keep it
  (exp, square, abs, sqrt, the product of two positives). One slot and a rule per operation. It saves positivity and
  `sqrt`, and loses the lower end itself: log(exp(0 ± 50)) needs e^−50, which a flag lacks.
- Inf-sup ends in place of the midpoint. Holds every range; the nominal value, which the simulation steps and
  detects events with (A0.27) and every explainer prints, becomes a rounded midpoint of the ends and drifts from
  today's numbers in every preset.
- The proposal: three slots, the nominal value computed as today and a proven lower and upper end with
  value ∈ [lower, upper]; `radius` becomes a derived property, an upward-rounded max(value − lower, upper − value).
  Every `.value` reader stays bit for bit the same (A0.4); every `.radius` reader keeps a valid bound; `.lower` and
  `.upper` become the stored ends, at least as tight as today's; the constructor keeps its signature, with a second
  one from two ends. The cost: one slot, a product from four corner products, about 1.5 times today's arithmetic time,
  and the tests that pin a radius to its last digit (listed by the scout).

Stages, each a 5 to 10 minute sprint: F12a, a scout lists the tests that pin radius digits; F12b, the three-slot
`Quantity` with + and − and the derived radius, behind the unchanged API; F12c, × and ÷ from corner products; F12d,
`sqrt`, `between`, `widened_by` and the text from the ends; F12e, the exponential and the other monotone functions
of the unified module read the ends. F12d's test that fails first (Q45): `sqrt(Quantity.from_ends(1.0, 1.0, 9.0))` has its lower end within an ulp below 1 and its upper end within an ulp above 3; on `main` it is [−7, 9].

Test that fails first (F12b): `exp(Quantity(0.0, radius=50.0)).lower > 0` and `sqrt(exp(Quantity(0.0,
radius=50.0)))` returns a range; today the first is false and the second raises.

Assumption: A0.8 restated, "the exact value lies in [lower, upper]; the nominal value lies in the same range and is
the number the simulation steps"; A0.27 unchanged.

Proof the worker follows. The invariant: lower ≤ x ≤ upper for the exact x, and lower ≤ value ≤ upper. Sum: for x in
[la, ua] and y in [lb, ub], x + y lies in [la + lb, ua + ub]; TwoSum gives s + e exactly, and the lower end is s
when e ≥ 0 and the next float below s when e < 0 (|e| is at most half the gap below s), the upper end the mirror.
Product: xy is bilinear, so on the box its extremes lie at the four corners; each corner product is rounded outward
by TwoProduct's error sign, or by one step outward where the error is unavailable (outside 2^-450 to 2^450, the
error is at most half an ulp, under one step). Quotient: for 0 outside [lb, ub], 1/y on that interval is monotone,
so x/y lies in the hull of the four corner quotients, each rounded outward one step unless exact by TwoProduct.
The derived radius: value − lower and upper − value are each one rounding, and `_up` covers it (Q8). The nominal
value lies in [lower, upper]: it is fl of the operation on the nominal operands, which lie in their boxes, and the
outward-rounded ends hold the rounded result, since rounding is monotone.

The review checks the corner rule, the outward rounding in each branch, the nominal value's membership and the
scout's list of pinned numbers.

F12a, the scout's list (2026-10-14, on `main` at 757af9c2). Tests that pin a range's numbers: 26 assertions of
`.radius == 0.0` on exact operations (Tier 0's units and margins, 1's vectors, 2's presets, 4's momentum, 5's calculus
and fields, 9's string, 0's history, the environment, the viz handling), which hold under F12, since an exact value
keeps lower = value = upper; `.lower` and `.upper` compared with `pytest.approx` in `tests/test_tier7_restitution_law.py`
(lines 71, 72, 85, 92, 142, 143, tolerances 1e-15 to 0.03) and exactly at lines 91 and 134; `.upper == 0.0` in
`tests/test_simulation_charges.py:160` and `tests/test_tier11b_wiggle_and_wait.py:26`; radii compared approximately in
`test_simulation_paths.py:35`, `test_saved_runs.py:53`, `test_tier12_transport.py:86`, `test_tier13a_presets.py:43-44`
and `test_universes_presets.py:127`; written ranges compared as text in `test_tier0_range_text.py` (lines 23, 24, 29,
43) and `test_viz_range_text.py` (16, 17, 21). The lessons quote ranges read from runs (Tier 0, 1 and 10 notes among
them); a stage that moves a printed digit regenerates the notes' Measured tables with `tools/run_preset.py`.

## 4. Decisions for the owner

- O1, comparisons (F5). Today `<` decides on midpoints. The proposal: decide by the ranges and raise where they
  cannot decide, with a named nominal comparison for event detection (A0.27). It changes behaviour across the
  simulation, so the owner chooses before F5.
- O2, `x**0` = 1 for a range holding zero: the polynomial convention 0^0 = 1. Register it, or refuse `0**0`.
- O3, `float()` of an exact quantity (F4): allowed by the proposal, since a radius of 0 is a proof.
- O4, the tangency (F3): refuse, as A0.11 states, or return the root's range with a flag "may be absent". Presets and
  explainers that reach a tangency change either way.
- O5, the digits written: the GUM convention (JCGM 100:2008, 7.2.6), the uncertainty to at most two significant
  digits and the midpoint to the same decimal place, in place of the six digits of "g" today. F2 makes the text
  sound under either choice.
- O6, the σ of a quoted figure: half a unit is a hard bound; as a standard uncertainty it is half a unit over √3 under a
  uniform distribution (GUM 4.3.7). The choice enters with the σ type of section 2, step 9.

- O7, the representation (Q44, F12): a range's lower end is lost when it lies below about u times its upper end.
  The proposal stores the nominal value and both ends, with the radius derived; the alternatives are a sign flag
  (cheaper, and it loses the lower end itself) or inf-sup ends alone (they change every printed nominal value). It
  reaches every tier, so it waits for the owner, and steps 3 to 6 of section 2 wait for it.

Taken by the coordinating session (2026-10-13), as the sweep's standard applied; the owner may overrule any:

- O2: x**0 = 1 for every x, a range holding zero included, by the empty product (the convention of algebra and of
  Python), registered as an assumption and cited on the line that returns it.
- O3: as proposed (F4).
- O4: refused, as A0.11 already states (F3). The explainers that reach a tangency say why the run stops there.
- O6: DATA.md decides it. A figure whose source states that its digits are its precision gives half a unit as a
  stated maximum, σ = (half a unit)/√3 (JCGM 100:2008, 4.3.7); a figure printed with no such statement has an unknown
  σ, as DATA.md says.

Put to the owner: O1, O5 and O7. Decided by the owner on 2026-10-13 (`docs/project/plans/owner_notes_2026-10-11.md`,
items 75 to 77): O7 the value with both ends stored, O1 comparisons by the ranges, O5 the GUM's digits.

## 5. Repeating the counterexamples

From the repository root, in Python 3.13 or later:

    from fractions import Fraction as F
    import math
    from mathematics.quantity import *
    from physics.kinematics import rate_law, line_closed_form as cf
    q = Quantity(1.25) / Quantity(2.0**-449, radius=5e-324)                     # Q1
    d = q - Quantity(q.value)
    F(d.upper) >= F(1.25) / (F(2.0**-449) - F(5e-324)) - F(q.value)           # False
    Quantity(1.0) / Quantity(1e-200, radius=0.5e-200)                           # Q2: ZeroDivisionError
    Quantity(1e300) / Quantity(1e20, radius=1e10)                               # Q3: OverflowError
    str(Quantity(1.23456789, radius=1e-9))                                      # Q23: '1.23457 ± 1e-09'
    math.sin(Quantity(0.5, radius=0.1))                                         # Q22: a bare float
    Quantity(1.0, radius=1.0) < Quantity(1.5)                                   # Q19: True
    cf.times_at_position(Quantity(0.0, METRE), Quantity(1.0, METRE_PER_SECOND, radius=0.01),
                         Quantity(-1.0, METRE_PER_SECOND_SQUARED), Quantity(0.5, METRE))  # Q41: one root
    rate_law.exp(Quantity(-701.0))                                              # Q37: OverflowError

## Pass 1 (2026-10-15)

The window's pass over Tier 0 (`docs/project/plans/archive/window.md`, item 100), against the owner's notes of 2026-10-07 to
2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`.
It read `physics/kinematics/` (seven modules), `simulation/presets/tier0.py`, `tier0_history.py` and
`tier0_thought.py` (22 presets), `docs/notes/tier_notes/tier0.md`, `docs/lab/walkthrough/tier0.md`, `docs/lab/guide/correctness.html`
and this audit, on `main` at 4ec57e21. Checks run: `tools/run_preset.py BALL_DROP` (the notes' first Measured row
holds: noticed at 2.021 s, window 2.020 to 2.022 s); a count of the literal −9.8 m/s² (15 lines in `tier0.py`, no
`set_planet`); a search of `viz/` for each Tier 0 Scene call; `UNIVERSES.md`'s bend table (no Tier 0 row).

What this audit did not cover and the standard asks for:

- The audit read `quantity.py`, the exponential and the quadratic. The calculator's x(t) and v(t) (`closed_form.py`),
  `Particle1D.step` (`particle.py:60-75`), the register (`register.py`) and the rate law's step (`rate_law.py:100-115`)
  have no soundness run.
- Tier 0's refusals outside `quantity.py` (F7's scope) are routed by no sprint: `particle.py:67` (A0.17),
  `closed_form.py:56, 95, 98` (A0.11), `rate_law.py:106` (A0.17) and 17 lines in `simulation/*.py` citing A0.22 to
  A0.47.
- No Tier 0 fall names its uniform field as an idealisation with its model error (item 72; CLAUDE.md, "there is no
  uniform gravity"): 15 lines of `tier0.py` give a = −9.8 m/s², and `docs/notes/tier_notes/tier0.md` has no passage on a
  model error.
- A0.2's statement ("the one discreteness is the time step") names the passage with no criterion and no model error
  (`discrete_to_continuous.md`, section 1); the register (A0.44) and Zeno's sum are passages of their own.
- Tier 0 has no alternate universe: no bend is registered at Tier 0, and no preset runs in creative mode; A0.17 is
  liftable on the proof of `creative_mode.md` section 3.
- The fall's family lacks its breakdown (a uniform field over a height comparable to the planet's radius) and its
  coupled effect shown failing (the air).
- The guide's propagation applet (`docs/lab/guide/quantity.js`, `correctness.html`) states the radius form that F12b and
  F12c replaced (`book_relay.md`, row 1).
- `set_clock_register` (A0.46) and `add_rate_object` (A0.47) have no sandbox control (no hit in `viz/`).
- The notes' cost line (`tier0.md:419`, "a particle step about 11 µs") predates F12, whose cost the owner accepted at
  about 1.5 times (item 75).

### Sprint P1: the kinematics' soundness run (closed_form, particle, register, rate law)

The worker runs this audit's method (section 1: exact boxes as value ± radius in `fractions.Fraction`, corners,
centre and 20 random rational points, radii from 1e-8 to 1e-1, 300 boxes each) on `closed_form.position`,
`closed_form.velocity`, `Particle1D.step` (x and v after one step with its declared ½|a|dt², A0.16) and the rate
law's step (A0.45), and adds four rows to the table of section 1.1 with the failures found. The checkable result:
the script in `tests/test_tier0_soundness.py`, marked slow, and the four rows. A failure found is written up as a
defect with its counterexample and gets its own sprint. Ids: A0.8, A0.16, A0.45. The review re-runs the script on
one function and checks the exact reference reads the boxes exactly.

### Sprint P2: Tier 0's other refusals through `enforce` (A0.11, A0.17, A0.22 to A0.47), after C1 and C2

The worker lists in this section every refusal citing a Tier 0 id outside `quantity.py` (`grep -nE "A0\.[0-9]+"` over
`physics/kinematics/` and `simulation/*.py`, the lines that raise), each with its kind by
`creative_mode.md` section 2, and converts them in groups of at most eight lines per commit, in the form of
`rigor_sweep.md` section 4. `closed_form.py:94`, `return []  # A0.19`, is an outcome (a body at rest never arrives)
and stays one. The test: for each converted id, a failing input raises with `failure.assumption_ids` holding the id;
`tools/rigor_audit.py`'s R4 rows for these lines close. The review checks every kind against the criterion and that
the A0.17 lines are `INPUT` on section 3's proof.

### Sprint P3: Tier 0's classification (C14), after P2 and F7

The worker sets each A0 id's `liftable` slot with its reason in the statement: `HELD` for A0.5, A0.8, A0.11 and every
id whose lines are all `HELD`; liftable for A0.17 on `creative_mode.md` section 3's proof. The test: Tier 0's
registry test of C14 (every id named by a `HELD` line alone has `liftable` False). The review reads each reason.

### Sprint P4: the uniform field's model error, a named function (A0.14, A0.15; item 72)

A fall near the ground at a constant a is the leading term of the planet's pull, g(r) = g_R (R/r)²; over a height
span Δh the first omitted term is 2 g_R Δh / R. The worker adds `uniform_field_model_error(span, planet)` in
`simulation/` (it reads the planet's R and its surface pull from the planet record `set_planet` uses) and makes
`BALL_DROP` carry it beside the calculator: the run prints "model error of the uniform field" for the 20 m drop,
2 × 9.82 × 20 / 6 371 008.8 ≈ 6.2e-5 m/s², and its effect on the landing time. The given −9.8 m/s² is replaced by
the planet's surface pull, read from the record (Tier 3's notes give 9.820223 m/s² for the Earth's sphere). The
test: `BALL_DROP`'s readings hold a labelled model-error row of that size. Ids: A0.14, A0.15, A0.40. The review
derives 2Δh/R from the inverse square and checks the calculator's range is unchanged, the model error sitting beside
it.

### Sprint P5: every Tier 0 fall on the Earth carries P4's model error

The worker applies P4 to the other falls in `tier0.py` (`THROWN_UP`, `LEDGE_THROW`, `DROPPED_AND_THROWN`, `ROCKET`,
`TIMES_SQUARED`, `ODD_NUMBERS`, `ADDED_ACCELERATION` and every other use of −9.8 m/s²), at most eight presets per
commit, and updates each explainer's moments with the run's model-error row. A preset whose world holds no planet (a
car, a train) keeps its given acceleration, and its explainer calls it a given acceleration. The test: no
`decimal("-9.8"` remains in `tier0.py` for a fall on the Earth. The review spot-runs two presets against their
explainers.

### Sprint P6: A0.2 and the discrete passages of Tier 0 (item 86)

The worker rewrites A0.2's statement in the form of `discrete_to_continuous.md` section 1 for the time step (the
criterion dt against the motion's shortest time scale; the model error A0.16's declared ½|a|dt², exact for a constant
a, and A0.45's bound for the rate law), states the register's passage in A0.44 (the real tick cut to 23 binary
places, error 0.1 × 2⁻²⁰ s per tick, carried) and adds to the notes' reference a table "Passages from the discrete to
the continuous" with these two rows, the float's row (zero by outward rounding) and Zeno's sum (the remainder
T₀rⁿ/(1 − r) after n steps, the notes' {#eq:geometric}). The test: A0.2's enforcing list names `Particle1D.step` and
the rate law's step, and `tests/test_tier0_assumptions.py` passes. The review checks each criterion is a
dimensionless number of the run.

### Sprint P7: the fall's breakdown, a uniform field from orbit height (worlds.md section 6)

A preset `FALL_FROM_400_KM`: a Tier 0 body at a constant surface pull and a body under the planet's pull
(`set_planet("earth")`, the tiers it draws on named, item 26), both let go from 400 km. The run prints both landing
times and P4's model error growing with the height. The uniform field's expansion g_R (1 + h/R)⁻² in h/R breaks down
where its terms stop decreasing (h near R), and a check citing A0.14 refuses the uniform model there (item 72). The
test: at 400 km the model error is about 12 % of g, and the two runs agree within it combined with the computed second
term. The review derives the series and its refusal point.

### Sprint P8: the fall's coupled effect, the air (worlds.md section 6)

A preset `DROP_IN_AIR`: the 20 m drop of `BALL_DROP` beside the same ball with the air's drag (`set_air_drag`, a
later tier's call, named), the air's density and viscosity from a dataset record with source and uncertainty. The
run shows the Tier 0 calculator's landing time failing against the drag body's beyond the model errors for a
ping-pong ball, and agreeing for a steel ball. The test: the ping-pong ball's landing lies outside the calculator's
range widened by P4's model error; the steel ball's inside. The review checks the drag record's provenance.

### Sprint P9: the alternate universe, time run backward (A0.17 lifted; creative mode, after C1 to C6)

A preset `DROP_RUN_BACKWARD` in creative mode: the ball of `BALL_DROP` from its landing state, stepped at dt =
−1 ms back to 20 m, beside `BALL_DROP` in our universe, where A0.17 refuses the negative step. The explainer reads
the lifted row (A0.17, kind input, its first moment and count) from `tools/run_preset.py` and states Euler's bound
for h < 0 (`creative_mode.md` section 3). The test: the backward run returns to x = 20 m within its range, and the
same scene in our universe raises naming A0.17. The review checks the explainer's numbers against the run.

### Sprint P10: the families of Tier 0 in the notes (item 69)

The worker adds to `docs/notes/tier_notes/tier0.md`, Reference, a table "Every topic and its family": the fall, relative
motion, the step and its error, the rate law, the register; for each the six slots of `worlds.md` section 6 (base
case, historical apparatus, sweep, coupled effect, breakdown, alternate universe), each a preset key or the word
"missing" with the sprint that builds it. The checkable result: every key in the table loads under
`tools/run_preset.py`. The review checks the slots against the preset list.

### Sprint P11: the guide's propagation applet on ends (F12b, F12c)

The worker updates `docs/lab/guide/quantity.js` and the propagation section of `correctness.html` (through
`tools/build_guide.py`) to the representation by ends: a product's range from the four corners, each rounded
outward, the radius derived; a worked example where the old radius lost a lower end (`book_relay.md`, row 1). The
checkable result: the applet's product of [1, 3] m and [−2, 4] s gives [−6, 12] m s; the page rebuilds. The review
checks the JavaScript rounds each end outward and runs the style scan on the page.

### Sprint P12: sandbox controls for the register and the rate law (A0.46, A0.47)

The worker adds to the sandbox a control for `Scene.set_clock_register` (the register's binary places and the tick)
and one for `Scene.add_rate_object` (k and the start), each with a tooltip in the style of `docs/guides/project-style.md`, "The
sandbox's words". The test: a `viz` test drives each control and reads the scene's register and the rate body back.
The review loads `PATRIOT_CLOCK` and `SPEED_PROPORTIONAL_TO_DISTANCE` and changes each value live.

### Sprint P13: the notes' Measured rows and cost after F12 (item 75)

After F12d and F12e land, the worker re-runs every preset named in `tier0.md`'s "Measured and logged" table and the
cost line, and rewrites each figure from the run. The checkable result: each row's figure appears in the
`tools/run_preset.py` output of its preset. The review re-runs two rows.

### Sprint P14: the explainers read from their runs

The worker runs each of the 22 Tier 0 presets with `tools/run_preset.py` and checks every figure in its explainer's
moments ("At t = …") against the output, eleven presets per commit (two commits), fixing each figure that differs and
listing the fixes in the commit body. The checkable result: a list of the 22 keys, each marked checked with the count
of figures read. The review re-runs three presets.

### Sprint P15: `compare` combines a model error (A0.40; DATA.md, "A model's own error"), before P4

Added by the pass over Tier 5 (`docs/notes/rigor/tier5_pass.md`), which found that `simulation.data.compare(theory,
prediction, measurement)` (`data.py:160`) takes no model error. The worker adds an optional `model_error`, a labelled
standard uncertainty in the prediction's dimension with its basis ("first omitted term", "sourced estimate" or "fit
residual"), combined with the measurement's σ in quadrature, σ_c = √(σ² + m²), and the `Comparison` row shows σ, m and
σ_c. The test: a prediction 4σ from a measurement with a model error equal to σ reads 2.83σ and "agrees"; with none it
reads 4σ and "in tension". The review checks the combination and that every present call keeps its verdict.

### Sprint P16: a reading for model errors, after P15

The worker adds `Scene.carry_model_error(label, size, basis, source)` and `readings.model_errors(scene)`, plain rows
{"label", "size", "basis", "source"}, and `tools/run_preset.py` prints them after the run, so an explainer reads its
model errors from the run's output. Tier 12's `transport_readings.py` row moves onto it. The test: a scene that carries
one model error prints one row. The review checks the row's figures reach the evidence rows through P15.
