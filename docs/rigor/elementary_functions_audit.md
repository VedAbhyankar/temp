# The elementary functions on proven ranges: an audit

Written 2026-10-13 for the rigour sweep (`docs/plans/rigor_sweep.md`, section 3, item 1, after `Quantity`). It audits
every copy of the real line's elementary functions on `main` at 7fe270d2 and lists the copies on the open branches
`wip/tier14a` to `wip/tier19`. No engine code changes here. `Quantity`'s own arithmetic is audited on
`wip/rigor-tier0`; this audit reads `quantity.py` for its `sqrt` alone.

Every counterexample below was run against `main` in a scratch Python session and compared with an evaluation in
`decimal` at 80 digits (π from Machin's formula, sin and atan from their series in `decimal`). A range "holds" when
`Decimal(q.lower) <= true value <= Decimal(q.upper)`.

## 1. Summary

Twelve modules on `main` define elementary functions of a `Quantity`, with five separate exponentials, four
logarithms, four sine and cosine entry points over one series, three arctangents, four arcsines and three sets of
hyperbolic functions. At the hard points tried (near 0, at subnormals, at multiples of π/2, at 355 and 103993, at
1e10 and 1e15, at ±700, ±709, -745 and -1000, at ranges straddling a branch cut or a domain edge) every point
evaluation held its exact value. The defects lie at the edges.

| # | Severity | Defect | Where | Counterexample |
|---|---|---|---|---|
| D1 | unsound | atan2 returns a range on one side of the negative x axis when y's range reaches both sides | `engine/tier11a_charge/functions.py:141-143` | `atan2(-1e-12 ± 1e-10, -1)` gives [-3.1415926536888, -3.1415926534888]; at y = +5e-11 the angle is +3.14159265353979, outside the range |
| D2 | dimension check bypassed | Tier 5's cache of sines keys on (name, value, radius) and drops the dimension | `engine/tier5_gravitation/calculus.py:170-179` | `calculus.sin(0.5 m)` refuses when fresh; after `calculus.sin(0.5)` it returns [0.479425538604203, 0.479425538604203] of dimension 1 |
| D3 | no termination | the bracket loop of Tier 11c's asin walks past π/2, where the sine falls again | `engine/tier11c_fields_that_move/dispersion.py:44-47` | `dispersion.asin(1 - 2^-53)`, inside its stated domain [0, 1), runs past a 5 s alarm |
| D4 | crash | `power` calls `int()` on a whole-valued `Quantity` exponent | `engine/tier10_analytical/numbers.py:276-280` | `numbers.power(2, 2 ± 0.1)` raises `TypeError: int() argument must be ... not 'Quantity'`; had it run, the exponent's radius would be dropped |
| D5 | proof rests on libm | spreads bounded with `math.expm1` and `math.exp`, whose accuracy IEEE 754 leaves to the platform | `engine/tier9_oscillation/functions.py:44`; `engine/tier13b_relativity/functions.py:89,94` | none found; the bound is unproven, so a platform with a poor libm may break it |
| D6 | refusals that the result does not need | e^709 = 8.2e307 and e^-709 = 1.2e-308 are binary64 numbers; asinh and acosh of 1e200 overflow in x² | `rate_law.py:31`, `tier9 functions.py:31`, `tier11d functions.py:53`, `tier12 exponential.py:153`, `tier13b functions.py:86,203`, `tier12 exponential.py:112` | `exp(709)` refused by six copies, computed by Tier 11a; `exp(-709)` refused by four; `asinh(1e200)` and `acosh(1e200)` raise `OverflowError` (true value 461.21) |
| D7 | refusal with no id on its line | rule 6 of the sweep | listed in section 3 | `sqrt(-1)` raises `ValueError` with no id |
| D8 | domain edges treated two ways | Tier 11d's asin cuts a range that reaches past ±1; Tier 11a's refuses | `tier11d functions.py:159-175`; `tier11a functions.py:151-155` | `asin(1 ± 0.1)`: Tier 11d gives [1.1198, 1.5708]; Tier 11a raises `IndeterminateError` |
| D9 | width: angle reduction | 2π is held to 53 bits, so the reduced angle's radius grows as k ulp(π) | `angles.py:16,35`; `calculus.py:173-179`; `tier11d functions.py:98-99` | `sin(1e15)` gives [0.756, 0.945] around 0.858; `sin(1e10)` has a relative width 6.5e-6 |
| D10 | width: unreduced series | Tier 1 sums its series up to 8 rad, where the rounding grows as e^abs(x) | `engine/tier1_vectors/angles.py:55` | `angles.cos(7.9)` has width 1.0e-12; reduced first (Tier 11a) it is 1.0e-15; `sin(π)` has width 1.8e-15 around 1.2e-16 |
| D11 | width: absolute margins | Tier 11d's inverse functions open their bracket by 2e-15 whatever the size of y | `engine/tier11d_optics/functions.py:130` | `atan(1e-300)` and `asin(1e-300)` give [-2.0e-15, 2.0e-15] |
| D12 | width: cancellation and dependence | sinh as (e^x - e^-x)/2 near 0; tanh across 0; a sine widened by its argument's radius past 1 | `tier11d functions.py:80`; `tier12 exponential.py:92,107`; `angles.py:67` | `sinh(1e-10)` relative width 1.7e-7 (11d) and 7.2e-7 (12); `tier12 tanh(0 ± 0.1)` gives [-0.122, 0.102]; `angles.sin(1 ± 0.5)` gives an upper end 1.34 |
| D13 | proof unwritten | margins that hold by the slack of `_up` or by one extra ulp, with no line of proof | section 3 | none found |
| D14 | bare float results | Tier 10's float run and the branches' libm calls return plain floats (rule 1) | `engine/tier10_analytical/numbers.py:193-245`; branches, section 4 | `numbers.exp(1.0)` returns 2.718281828459045 with no range |
| D15 | duplicate, stops without a derivation | five arithmetic-geometric means, four stopping rules: Tier 6's `agm` stops at its narrowest span (Tier 6 audit sprint 5, proof in its section 4.4); Tier 8's orders its inputs by value, compares a first width a.upper - b.lower that understates the span of overlapping boxes, and returns the step past the narrowest; Tier 9's stops at a bare 4e-16 of the top, with 12 steps and the comment's six-step claim unchecked; Tier 11a's `_agm` stops when c < 1e-12, the AGM inside its own K and E with the sum of c_n²; Tier 12's `mean_of_means` stops when the radius stops halving, at most 64 steps | `engine/tier6_rotation/closed_form_space.py:19`; `engine/tier8_constraints/elliptic.py:15`; `engine/tier9_oscillation/elliptic.py:15,18-26`; `engine/tier11a_charge/elliptic.py:30,51`; `engine/tier12_thermodynamics/exponential.py:120` | none found unsound; the same M(1, 0.5) comes out of five codes at different widths (review of Tier 6 sprints 1, 4, 5, 2026-10-14) |

One finding belongs to the `Quantity` audit and is passed to it: a midpoint-radius range cannot hold a wide positive
interval without reaching below zero. `tier12.exp(0 ± 50)` gives [-2.6e6, 5.2e21] and `tier9.exp(0 ± 0.9)` gives
[-0.46, 2.46]; a logarithm of either result then refuses.


### Correction (2026-10-15): atan in Tier 11a did not hold

The row for Tier 11a's atan in section 2 rules it "holds". It did not: D2 of `docs/rigor/tier11a_audit.md` found that
`_atan_series` formed each term as `power_ * (sign / n)`, which multiplies by the float nearest 1/n as if it were exact
(fl(1/3) = 1/3 − 1/(3 · 2⁵⁴)). Before F12b, 59 of 4000 atan ranges and 26 of 2000 `boris_phase_error` ranges missed
the exact value, by up to 7 × 10⁻²¹ of it. Since F12b rounds each end outward, the ranges carry about 2 × 10⁻¹⁶ of
slack and 0 of 5000 miss, but the coefficient's rounding stayed uncounted. Tier 11a's sprint 1 forms the term in
`_atan_term` as `power_ / float(n)`, negated where the sign is −1, so that Tier 0's division counts the rounding.
S16 copies this corrected series, `_atan_term` with it, into `inverse_circular.py`; the form
`power_ * (sign / n)` is not copied.

## 2. The copies on `main`

The verdict column reads "holds" where the method's bound is proven and every hard point held, "gap" where the
bound holds by a margin whose proof is unwritten or rests on the platform's libm, and "defect" where a
counterexample breaks the claim of the docstring.

### Tier 0: `rate_law.py` and `quantity.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| exp | `engine/tier0_kinematics_scalar/rate_law.py:24` | halve s times to abs(r) <= 2^-6, ten Taylor terms in interval arithmetic, tail 2 abs(r)^10/10!, square s times; a radius rho < 1/2 adds e^v (e^rho - 1) <= e^v rho/(1 - rho) | holds, gap | the tail at line 51 is a float rounded to nearest; `math.log2` sets s and may leave abs(r) one ulp above 2^-6 (the tail bound still holds for abs(r) <= 1); refusals at lines 31-32 and 37-38 carry no id; refuses e^709 and e^-709; the radius limit 1/2 refuses `exp(0 ± 0.6)` |
| sqrt | `engine/tier0_kinematics_scalar/quantity.py:544` | `math.sqrt` (correctly rounded by IEEE 754), exactness by Dekker's product, radius r/sqrt(v) from abs(sqrt v' - sqrt v) = abs(v' - v)/(sqrt v' + sqrt v) | holds | the refusals at lines 551-554 name A0.11 in the docstring and on neither raising line |

### Tier 1: `angles.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| sin, cos | `engine/tier1_vectors/angles.py:39,44` | Taylor series at the exact midpoint, stopped at the first term below 1e-20; that term bounds the remainder by Lagrange (abs of every derivative <= 1); widened by the radius (Lipschitz 1) | holds | sound at every point tried; width D10 (series to 8 rad) and D12 (upper end above 1); refusal at line 55 cites A1.9 |
| reduced | `engine/tier1_vectors/angles.py:27` | θ - 2πk with π's range counted k times | holds | width D9: 2π to 53 bits |

### Tier 5: `calculus.py`, `oblate.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| sqrt, sin, cos of a dual | `engine/tier5_gravitation/calculus.py:130,141,151` | the chain rule on Tier 0's sqrt and Tier 1's series after reduction by turns | defect | D2: the cache at lines 170-179 returns a sine for an argument in metres; `sin(1e22)` refuses with "has no exact binary64 value" and no id |
| asin | `engine/tier5_gravitation/oblate.py:66` | series s (1 + s²/6 + 3s⁴/40 + ...), ratio below s², tail <= t/(1 - s²) | gap | the coefficient `(2k+1)**2/((2k+2)(2k+3))` is a float rounded to nearest, covered by the extra `math.ulp(total)` at the last line with no line of proof; the refusal carries no id; the stop at 1e-18 is a bare literal |

### Tier 9: `functions.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| exp | `engine/tier9_oscillation/functions.py:24` | x = n ln 2 + r, series at r's midpoint, tail t/(1 - abs(r)), r's radius spread by e^r (e^rho - 1) with `math.expm1`, scaled by 2^n with subnormals counted | gap | D5 at line 44; D6 at line 31 (700 is a bare limit, refuses e^-709 as an overflow); LN2's radius ulp(ln 2) holds ln 2 |
| log | `engine/tier9_oscillation/functions.py:49` | x = m 2^e, 2 atanh((m - 1)/(m + 1)), tail t/(1 - s²), s's radius by slope 2/(1 - s²), x's radius by r/x.lower | holds, gap | the slope at line 73 uses the midpoint's square; over s's range it is (abs(s) + radius)²; the difference is near 1e-33 and the margin of `_up` covers it unwritten |

### Tier 10: `numbers.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| sin, cos, sqrt, exp, log | `engine/tier10_analytical/numbers.py:193-245` | dispatch: a `Quantity` to Tier 5 or Tier 9, a float or a `Jet` to `math` | holds for quantities; D14 for floats | the float path refuses `log(-1.0)` with libm's message and no id; the docstrings of exp and log still read "Floats alone until Tier 9's proven exp lands" |
| power | `engine/tier10_analytical/numbers.py:276` | `x ** int(a)` for a whole a, else exp(a ln x) | defect | D4 |

### Tier 11a: `functions.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| exp | `engine/tier11a_charge/functions.py:41` | halve to abs(r) <= 1/2, series with relative stop 1e-18, tail <= 2t, square back; radius by e^x d/(1 - d) | holds | the one copy that returns e^709 and a tight e^-745; refuses a radius >= 1/2 |
| log | `engine/tier11a_charge/functions.py:85` | m 2^e, 2 atanh(u) in interval arithmetic, tail t/(1 - u²), radius by d/(x - d) | holds | LN2 = 2 atanh(1/3) carries its own range |
| power | `engine/tier11a_charge/functions.py:102` | exp(p ln x) | holds | `power(2, 2 ± 0.1)` gives [3.702, 4.298] around [3.732, 4.287] |
| atan | `engine/tier11a_charge/functions.py:126` | alternating series on abs(y) <= tan(π/8), reduced by π/4 + atan((y - 1)/(y + 1)) and π/2 - atan(1/y); radius by Lipschitz 1 | holds | `_TAN_PI_8 = 0.41421356237309503` is labelled "rounded up" and lies 1.43e-17 below tan(π/8); the series converges on either side of the threshold, so the label is wrong and the range is sound |
| atan2 | `engine/tier11a_charge/functions.py:137` | atan(y/x) by quadrant, ±π chosen by the sign of y's midpoint | defect | D1; the refusal at line 148 carries no id |
| asin | `engine/tier11a_charge/functions.py:151` | atan(s/sqrt(1 - s²)) | holds | refuses a range touching ±1 through sqrt (D8) |
| sin, cos | `engine/tier11a_charge/functions.py:158,165` | Tier 1's series after Tier 1's reduction | holds | D9 |

### Tier 11d: `functions.py`, `complex_numbers.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| exp | `engine/tier11d_optics/functions.py:46` | halve to abs(r) <= 1/2, series, tail <= 2t, square back, radius by r/(1 - r) | holds | the refusal at lines 71-72 carries no id; D6 at line 53 |
| sinh, cosh | `engine/tier11d_optics/functions.py:78,83` | (e^x ∓ e^-x)/2 | holds | D12 near 0 |
| reduced, sin, cos, tan | `engine/tier11d_optics/functions.py:91-114` | as Tier 1, the turn count from `math.pi`, 2π's range counted k times | holds | D9; tan refuses through A0.11 in the divisor |
| asin, acos, atan | `engine/tier11d_optics/functions.py:147,178,183` | a float guess bracketed until the proven forward function crosses y; asin beyond 1/2 by π/2 - 2 asin(sqrt((1 - y)/2)) | holds | D11 near 0; D8 at the ends |
| atan2 | `engine/tier11d_optics/functions.py:206` | quadrants by y's sign where x may be negative; refuses a range across the negative x axis | holds | the one atan2 whose refusal covers the cut; its dimension check raises `TypeError` with no id |
| exp, sin, cos, sqrt of a complex number | `engine/tier11d_optics/complex_numbers.py:143-185` | built on the real functions above | holds as far as they hold | sqrt refuses across the negative real axis (A11.58) |

### Tier 11c: `dispersion.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| asin | `engine/tier11c_fields_that_move/dispersion.py:39` | `math.asin` guess moved outward by 4 ulp steps until Tier 5's sine brackets x | defect | D3; the refusal carries no id |
| exp_negative_upper | `engine/tier11c_fields_that_move/dispersion.py:76` | a float upper bound of e^-y from a downward-rounded partial sum of e^y | holds | a float result labelled as an upper bound; `return 1e-300` for y > 700 is a bare literal with its reason in the docstring |

### Tier 12: `exponential.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| exp | `engine/tier12_thermodynamics/exponential.py:33` | a = k ln 2 + t in interval arithmetic, series, tail <= 2t, scaled by two exact powers of two; a range by its two ends, e^x rising | holds | the tightest ranged copy (width ratio 1.000 on 1 ± 0.4); below -700 returns [0, e^-700], so e^-709 comes back 8100 times wider than its value |
| log | `engine/tier12_thermodynamics/exponential.py:48` | m 2^e, 2 atanh(s), tail <= 2t; a range by its two ends | holds | the ValueError at lines 56-57 carries no id |
| power | `engine/tier12_thermodynamics/exponential.py:65` | exp(y ln b) | holds | `power(2, 2 ± 0.1)` gives [3.73213, 4.28709], tight |
| log_of_whole | `engine/tier12_thermodynamics/exponential.py:74` | the top 53 bits of n, ln n between ln(top) and ln(top + 1) plus shift ln 2 | holds | the refusal carries no id |
| sinh, cosh, tanh | `engine/tier12_thermodynamics/exponential.py:89-107` | from exp | holds | D12 |
| acosh, atanh | `engine/tier12_thermodynamics/exponential.py:110,115` | ln(x + sqrt(x² - 1)), ln((1 + x)/(1 - x))/2 | holds | D6 for acosh(1e200); atanh near 0 loses all relative width |

### Tier 13b: `functions.py`

| Function | file:line | Method | Verdict | Evidence |
|---|---|---|---|---|
| exp | `engine/tier13b_relativity/functions.py:79` | x = k ln 2 + r, series at r's midpoint, tail <= 2t, r's radius by slope `math.exp(abs(r) + rho + 1e-12)` 2^k, x's radius by e^(x.upper) from its own exp | gap | D5: the slope and the floor `0.5 math.exp(-700)(1 + 2^-40)` rest on libm, the margin 1e-12 is bare |
| log | `engine/tier13b_relativity/functions.py:103` | m 2^e, atanh series, slope 2/(1 - 0.18²), x's radius by 1/x.lower | holds | the ValueError carries no id |
| sinh, cosh, tanh, asinh, atanh | `engine/tier13b_relativity/functions.py:125-235` | series for abs(x) <= 1/2, exp or log beyond; spread by a proven slope bound over the range | holds | the best near 0 (sinh(1e-10) tight); asinh(1e200) overflows in x² (D6); a reach above 700 makes the radius infinite and the result refuses through A0.2 |

## 3. The refusals and margins without an id or a proof

A refusal names its assumption on the line of its check (sweep rule 6). These raise with no id on the line:
`quantity.py:551-554` (sqrt), `rate_law.py:31-32` and `:37-38`, `calculus.py` (the turn count of 1e22),
`oblate.py` (asin's reach), `dispersion.py:41-42`, `tier11a functions.py:148`, `tier11d functions.py:71-72` and
`:211-212`, `tier12 exponential.py:56-57` and `:79-80`, `tier13b functions.py` (log's ValueError), and
`numbers.py`'s float paths, which raise libm's `ValueError`.

These margins hold by slack whose proof is unwritten (sweep rule 8): `rate_law.py:51` (a float tail, absorbed by
`_up`'s 2^-50), `tier9 functions.py:43,73,77` (float tails and slopes rounded to nearest), `oblate.py` (one ulp of
the total for the rounded coefficients), `tier13b functions.py:94` (1e-12 over libm), `tier11d functions.py:130`
(2e-15, a search step whose result is checked, so soundness does not rest on it). The limits 700 in five copies are
bare: ln(DBL_MAX) = 709.78, and the squarings of the halving copies need a derivation of their own.

## 4. The open branches

No branch from `wip/tier14a` to `wip/tier19` defines an elementary function of a `Quantity`, and none imports a
proven copy. `git grep` on the later tiers' packages of the eighteen branch heads counts calls into `math`:
`sqrt` 75, `exp` 19, `sin` 18, `cos` 16, `hypot` 6, `log` 5, `log1p` 3, `expm1` 3, `asin` 2, `sinh`, `cosh` and
`log10` 1 each (counted over all heads, a file shared by two heads counted twice). Each is a bare float (D14), to be
switched to the unified modules in the sweep's second phase, tier by tier. The functions these tiers reach for,
beyond the present set, are `hypot`, `log1p`, `expm1` and `log10`.

## 5. The plan of unification

One module per family, in the lowest tier that first needs it, each a logged re-opening of that tier (CLAUDE.md
rule 5). The proven core of each family is kept from the copy whose proof is cleanest and whose ranges are
tightest; the other copies become imports of it, then are deleted once their callers switch.

| Family | Module | First need | Proof kept | Copies retired | Callers to switch |
|---|---|---|---|---|---|
| exp, log, power with a range exponent, log_of_whole, expm1, log1p | `engine/tier0_kinematics_scalar/exponential.py` | Tier 0, the rate law x0 e^(kt) | Tier 12's `_exp_at` and `_log_at` (interval reduction by ln 2, tails <= 2t, a range by its two ends), Tier 11a's handling of the underflow edge | `rate_law.exp`, Tier 9, Tier 10's `_proven`, Tier 11a exp/log/power, Tier 11d exp, Tier 12 exp/log/power/log_of_whole, Tier 13b exp/log | `rate_law.py`; `air_drag.py`, `closed_form.py` (Tier 9); `numbers.py`; Tier 11a and 11b (`lorentz`, `closed_form`, `electrostatics`, `coulomb`, `eddy`, `motional`, `flux`, `circuit`, `ring`); Tier 11d's ten modules; `counting.py`, `ising_exact.py`, `cycles.py`; Tier 13b `lorentz.py`, `closed_form.py`; `simulation/rockets.py`, `simulation/induction.py`, `simulation/optics.py` |
| sin, cos, tan, the reduction by turns and quarter turns | `engine/tier1_vectors/angles.py` | Tier 1 | Tier 1's series and Lagrange bound; a new reduction by π held to 1200 bits as a Python integer | Tier 5's `_series`, Tier 11a sin/cos, Tier 11d reduced/sin/cos/tan | the 45 modules that call `angles.sin`/`cos`, the 21 that call Tier 5's, Tier 11d's |
| atan, atan2, asin, acos | `engine/tier5_gravitation/inverse_circular.py` | Tier 5, `oblate.asin` | Tier 11a's atan series and reductions; Tier 11d's atan2 refusal across the cut; asin through atan for abs(s) <= 1/2 and Tier 11d's half angle beyond | `oblate.asin`, `dispersion.asin`, Tier 11a atan/atan2/asin, Tier 11d asin/acos/atan/atan2 | `oblate.py`, `dispersion.py`, Tier 11a, 11b, 11d |
| sinh, cosh, tanh, asinh, acosh, atanh | `engine/tier11d_optics/hyperbolic.py` | Tier 11d, the evanescent wave | Tier 13b's (series near 0, slope-bounded spreads), acosh added | Tier 11d sinh/cosh, Tier 12 sinh/cosh/tanh/acosh/atanh, Tier 13b's | `complex_numbers.py`, Tier 12, Tier 13b `lorentz.py` |
| a function of a dual number | `engine/tier5_gravitation/calculus.py`, one `lifted(f, derivative)` | Tier 5 | the chain rule as Tier 5 states it (A5.18) | the Dual branches of every module above | every family module |
| sqrt | `engine/tier0_kinematics_scalar/quantity.py` | Tier 0 | as it stands | none | none |
| erf, erfc, the gamma function, cbrt | the lowest tier the inventory (`tools/rigor_audit.py`) shows using `math.erf`, `math.gamma`, `math.lgamma` or a cube root; Tier 12 (the Maxwell distribution, the Stirling count) on present evidence | to confirm | new proofs, sprints S22 to S24 | none | the libm calls the inventory lists |

The owner's decisions this plan needs:

1. The domain edge (D8). A range of a sine that reaches past ±1 is either refused (Tier 11a, matching sqrt and log,
   A0.11) or cut to the domain (Tier 11d). The plan assumes refusal, the engine's rule elsewhere; the cut is a
   Scene switch if the owner wants it.
2. Tier 10's float run (D14). Its float path computes the run with `math`; the sweep's rule 1 asks for a labelled
   estimate. The plan labels each float result an estimate whose size is the libm's error, and keeps the run in
   floats.
3. libm (D5). The plan removes every use of `math.exp`, `math.expm1` and `math.log` from a proof. `math.sqrt` stays:
   IEEE 754 requires it correctly rounded.

Decided by the coordinating session (2026-10-13), each the sweep's standard as applied, none a deviation from it; the
owner may overrule any of them:

1. The domain edge. asin and acos refuse a range that reaches past ±1 (A0.11), in every tier. A caller that holds a
   theorem placing the true value inside [−1, 1] (|a · b| ≤ |a| |b|, a cosine computed from a unit vector)
   intersects the range with [−1, 1] itself, on a line that cites the assumption stating the theorem, before it
   calls the function; the intersection then encloses the true value, and the refusal stays the function's rule.
   The cut is mathematics and no Scene switch.
2. Tier 10's float run. A float result is a labelled estimate, and its label states its size: the gap to the
   enclosed run of the same scene where that run exists. Where no enclosed run exists, the float result is shown
   only as a labelled estimate of unknown size and enters no comparison. The libm's per-call error alone does not
   size a run's accumulated rounding.
3. `math.sqrt` stays: a correctly rounded root lies within half an ulp of the exact one, and `quantity.py`'s `sqrt`
   carries that half ulp in its radius (none where the root squares back exactly).

## 6. The fix sprints

Each sprint is one change of 5 to 10 minutes for a Haiku worker, landed with a test that fails before it, reviewed
by Opus line by line against the proof written here. Sprints S1 to S8 fix defects in place, so the callers stay
correct while the unification proceeds; S9 onward build the family modules and retire the copies. Merge order: S1
to S8 in any order; S9 before S10 to S13; S14 before S15; S16 before S17; S18 before S19; S20 after S9, S14 and S16.

The test of a range uses one helper, written in S1 and imported by every later test: `holds(q, exact)` compares
`Decimal(q.lower)` and `Decimal(q.upper)` with a `Decimal` at 60 digits.

### S1. atan2 refuses a range across the negative x axis (Tier 11a, D1)

| Item | Content |
|---|---|
| Change | In `engine/tier11a_charge/functions.py`, the branch `x.upper < 0.0`: return `atan(y/x) + PI` when `y.lower >= 0.0`, `atan(y/x) - PI` when `y.upper < 0.0`, and raise `IndeterminateError` citing A11.10 on the line of the check otherwise; add A11.10 to the refusal at line 148. |
| Failing test | `tests/test_tier11a_functions.py::test_atan2_refuses_across_the_cut`: `atan2(Quantity(-1e-12, radius=1e-10), Quantity(-1.0))` raises `IndeterminateError`; on `main` it returns a range missing +3.14159265353979. A second test: `atan2(Quantity(0.0), Quantity(-1.0))` holds π. |
| Assumption ids | A11.10 (functions with proven ranges); A0.11 (no guessing). |
| Review | that y exactly zero with x < 0 returns π (the half-open range (-π, π]); that `y.lower >= 0` admits y = 0 at the lower end only. |

The proof. For x < 0, atan2(y, x) = atan(y/x) + π when y >= 0 and atan(y/x) - π when y < 0. The map is continuous
on {x < 0, y >= 0} and on {x < 0, y < 0}, and jumps by 2π across y = 0. A box with y.lower >= 0 lies in the first
set, where one formula holds for every point, so the interval evaluation of that formula encloses the image. A box
with y.upper < 0 lies in the second. A box with y.lower < 0 <= y.upper meets both, and its image lies near +π and
near -π: no range in (-π, π] of width below 2π holds it, so it is refused.

### S2. Tier 5's cache checks the dimension (D2)

| Item | Content |
|---|---|
| Change | In `engine/tier5_gravitation/calculus.py`, `_series`: call `require(angle, DIMENSIONLESS, "an angle")` with a comment citing A1.9 before the cache lookup. |
| Failing test | `tests/test_tier5_calculus.py::test_cached_sine_still_checks_dimension`: `calculus.sin(Quantity(0.5))`, then `calculus.sin(Quantity(0.5, METRE))` raises `DimensionError`. |
| Assumption ids | A1.9 (angles are plain numbers, in radians); A5.18. |
| Review | that the check precedes the lookup; that no other cache in `engine/` keys a `Quantity` without its dimension (`grep -rn "key = (" engine`). |

The proof. The cache maps (name, value, radius) to a result. Two arguments with one value and radius and two
dimensions share a key, so the first one's check is the only one made. With the check before the lookup, every
call is checked; a cached result is reached only by a dimensionless argument, whose key then fixes the result.

### S3. Tier 11c's asin stops (D3)

| Item | Content |
|---|---|
| Change | In `engine/tier11c_fields_that_move/dispersion.py`, `asin`: cap `high` at `HALF_PI.upper` (Tier 11d's `PI * 0.5`, or `angles.PI * 0.5` to stay in lower tiers) and stop the upward loop there; cap `low` at 0.0; refuse x outside [0, 1) citing A11.38 on the line. |
| Failing test | `tests/test_tier11c_dispersion.py::test_asin_near_one_stops`: under a 2 s `signal.alarm`, `asin(Quantity(1.0 - 2.0**-53))` returns a range that holds asin(1 - 2^-53) = 1.5707963118937354 within 1e-15 of π/2. |
| Assumption ids | A11.38. |
| Review | that the cap is an upper bound of π/2 (`HALF_PI.upper`), so a bracket ending there holds asin(x) <= π/2 for every x <= 1. |

The proof. For x in [0, 1), asin(x) lies in [0, π/2). The loop raises `high` until sin(high) >= x.upper is proven.
For high <= π/2 the sine rises, so sin(high) >= x.upper gives high >= asin(x.upper). Past π/2 the sine falls and the
check may fail at every step, which is the hang. Any number H >= π/2 is an upper bound of asin on [0, 1], so ending
the loop at H = `HALF_PI.upper` gives a valid upper end; the loop takes at most log4(π/2 / 4 ulp) < 30 steps.

### S4. Tier 10's power takes a range exponent (D4)

| Item | Content |
|---|---|
| Change | In `engine/tier10_analytical/numbers.py`, `power`: when `exponent` is a `Quantity`, return `exp(exponent * log(x))`; the whole-number path `x ** int(exponent)` stays for a plain int or float. Update the stale docstrings of `exp` and `log`. |
| Failing test | `tests/test_tier10_numbers.py::test_power_with_a_range_exponent`: `power(Quantity(2.0), Quantity(2.0, radius=0.1))` holds 2^1.9 = 3.7321319661472296 and 2^2.1 = 4.2870938501451725. |
| Assumption ids | A10.2; A9.5 for exp and log. |
| Review | that a `Quantity` exponent of radius zero and whole value also goes through exp(a ln x) or through `x ** int(exponent.value)` (both are proven); that a dimensioned exponent refuses through exp's check. |

The proof. x^a = e^(a ln x) for x > 0. log returns a range holding ln x' for every x' in x's range (A9.5), the
product a ln x a range holding a' ln x' for every pair (inclusion of interval multiplication), and exp a range holding
e^v for every v in it. The composition holds x'^a' for every pair.

### S5. Tier 9's exp proves its spread without libm (D5)

| Item | Content |
|---|---|
| Change | In `engine/tier9_oscillation/functions.py:44`, replace `math.expm1(r.radius)` by `r.radius * exp(Quantity(r.radius)).upper` computed by the module's own exp at the exact point `r.radius` (a radius zero argument, so the recursion ends); comment the line with A9.5 and the inequality. |
| Failing test | `tests/test_tier9_functions.py::test_exp_spread_uses_no_libm`: patch `math.expm1` to raise, then `exp(Quantity(0.3, radius=0.2))` holds e^0.1 and e^0.5. |
| Assumption ids | A9.5. |
| Review | the inequality and its rounding: the product `r.radius * upper` is rounded to nearest and enters `widened_by`, whose `_up` covers one rounding (2^-50 > 2^-53). |

The proof. For rho >= 0, e^rho - 1 = rho e^ξ for some ξ in [0, rho] (mean value theorem), so e^rho - 1 <= rho e^rho.
With U an upper bound of e^rho, e^rho - 1 <= rho U. The spread of e^r over r's range is at most e^(r_mid) (e^rho - 1)
<= total.upper rho U.

### S6. Tier 13b's exp proves its slope and floor without libm (D5)

| Item | Content |
|---|---|
| Change | In `engine/tier13b_relativity/functions.py`: the slope at line 94 becomes `exp_upper(abs(r.value) + r.radius) * 2.0**k` with the sum rounded up by `math.nextafter`; the floor at line 89 becomes `exp_upper(-LARGEST_EXPONENT)`; the 1e-12 goes. |
| Failing test | `tests/test_tier13b_functions.py::test_exp_uses_no_libm`: patch `math.exp` to raise; `exp(Quantity(3.0, radius=0.1))` and `exp(Quantity(-800.0))` return ranges holding e^2.9, e^3.1 and e^-800. |
| Assumption ids | A13.5, A0.2. |
| Review | that `exp_upper` at an exact point does not reach the slope branch again (its argument has radius zero); that e^ξ over r's range is at most e^(abs(r) + rho). |

The proof. Over r's range [r_mid - rho, r_mid + rho], the slope of 2^k e^r is 2^k e^ξ <= 2^k e^(abs(r_mid) + rho). An
upper bound of e at the exact float `nextafter(abs(r_mid) + rho, inf)` is an upper bound at abs(r_mid) + rho, since e
rises. Below -700, every e^x lies in [0, e^-700], and `exp_upper(-700)` is a proven upper end of e^-700.

### S7. Tier 0 and Tier 1 refusals cite their ids, through `enforce` (D7)

Waits for `docs/plans/creative_mode.md` C1 and C2 (`enforce`, `decide`), and, since it touches `quantity.py`, for F12
(`rigor_sweep.md`, "Parallel work"). Each refusal becomes one call `enforce(id, holds, message, error, lift=kind)` in
the form of `creative_mode.md` section 5; every line here is `HELD`, since each protects a range's proof or a
computation with no meaning past it.

| Item | Content |
|---|---|
| Change | `quantity.sqrt`'s two lines become one call, `enforce("A0.11", decide(q, ">=", zero), f"{q!r} has no real square root", ValueError)`, `zero` the exact zero of q's own dimension (so `decide`'s dimension check under A0.5 passes): True goes on, `UNDECIDED` raises `IndeterminateError` naming A0.11 inside `enforce`, False raises `ValueError`; `HELD`, since the root of a range surely below zero has no meaning (the `wip/rigor-tier0` auditor is told, so the lines do not conflict). `rate_law.py:31-32` becomes `enforce("A0.2", abs(q.value) + q.radius <= 700.0, ..., OverflowError)`, `HELD` (overflow leaves no range; the 700 is derived in S9); `:37-38` becomes `enforce("A0.48", q.radius < 0.5, ..., ValueError)`, `HELD` (the bound e^ρ − 1 ≤ ρ / (1 − ρ) of the exponential's range uses it), A0.48 the id of a new entry "exp's argument radius is below 1/2", registered in `docs/ASSUMPTIONS.md` as the next free Tier 0 id (A0.48 at the time of writing). |
| Failing test | `tests/test_architecture.py` gains `test_every_refusal_goes_through_enforce` in the form of `creative_mode.md` section 5: every `raise` of `ValueError`, `OverflowError`, `IndeterminateError`, `DimensionError` or a subclass in the functions it lists lies inside `enforcement.py`, and every `enforce` call's first argument is a string literal naming a registered id. Its list holds `quantity.sqrt` and `rate_law.py` (the rest of `quantity.py` joins with sprint C15). It fails on `main` for the lines of section 3. Sprint C10 adds its fixture checks. |
| Assumption ids | A0.2, A0.11, A0.48 (new). The `liftable` slot of each is False, by `creative_mode.md` section 2's table; Tier 0's classification sprint (C14) confirms it. |
| Review | that the new id is in the registry with its check and its test; that each kind is `HELD` by the criterion of `creative_mode.md` section 2; that the architecture test reads the `raise` lines of the listed functions and the first argument of each `enforce`. |

The proof. None beyond `decide`'s (`creative_mode.md` section 1) and the bounds the lines already guard; the test is
the enforcement of sweep rule 6.

### S8. The other tiers' refusals cite their ids, through `enforce` (D7)

Waits for `docs/plans/creative_mode.md` C1 and C2, and for S7. Each line listed in section 3 outside Tier 0 becomes
one call `enforce(id, holds, message, error, lift=kind)` in the form of `creative_mode.md` section 5, `holds` from
`decide` where a range decides the condition. Every line here is `HELD`: each guards a series' reach or tail bound
(asin's reach, the Bessel series to |x| ≤ 25, the 13b exponential's reduced argument to 0.36), binary64's range
(A0.2's overflow), or a function's domain where the computation has no meaning past it (a logarithm of a range at or
below zero, an arcsine outside [−1, 1], an angle at the origin, a count of arrangements below 1). An angle on atan2's
cut and a range of log reaching zero give `UNDECIDED`, which `enforce` raises naming A0.11.

| Item | Content |
|---|---|
| Change | The calls, with these ids: A5.x for `oblate.asin` (the tier's entry for its series reach, or a new one), A11.38 in `dispersion.py`, A11.10 in Tier 11a, A11.67 in Tier 11d (and `DimensionError` as `error` in atan2, which raises `TypeError` today), A12.61 in Tier 12, A13.5 in Tier 13b; each `lift=HELD`. |
| Failing test | the S7 architecture test, its list extended to these files. |
| Assumption ids | as listed; each `liftable` slot is left to that tier's classification sprint (`creative_mode.md` C14), which the `HELD` lines alone set False. |
| Review | that each id names the condition its line checks, and each kind is `HELD` by the criterion of `creative_mode.md` section 2. |

The proof. None beyond `decide`'s; a citation routed through `enforce`.

### S9. The Tier 0 exponential module (re-opening Tier 0)

| Item | Content |
|---|---|
| Change | Create `engine/tier0_kinematics_scalar/exponential.py` with `LN2`, `exp`, `log`, `power`, `log_of_whole`, moved from `engine/tier12_thermodynamics/exponential.py` with their proofs in the docstrings; the Dual branches wait for S20. Tier 12's module imports them. A new entry A0.49 "exp and log with proven ranges", the check lines citing it. Commit as `tier0:` with a Failure line naming the rate law's own exp. |
| Failing test | `tests/test_tier0_exponential.py`: `exp` holds e^x at 0, ±5e-324, ±0.5, 1, ±700 and on 1 ± 0.4 with a width at most 1.01 times the exact one; `log` at 5e-324, 1 ± 2^-52, DBL_MAX; `LN2` holds ln 2. |
| Assumption ids | A0.49 (new), A0.2, A0.11. |
| Review | every step of the proof below against the code. |

The proof of exp at a float a. Let k = round(a / fl(ln 2)) and t = a - k L, where L is the range [fl(ln 2) - 2^-55,
fl(ln 2) + 2^-55]; it holds ln 2, since abs(ln 2 - fl(ln 2)) = 2.3e-17 < 2^-55 = 2.78e-17. Interval arithmetic gives
a range T holding t = a - k ln 2, with abs(t) <= 0.35. For abs(t) < 1 and n >= 1, the terms left out after the first
left out, t^n/n!, satisfy t^(n+j)/(n+j)! <= (t^n/n!) (abs(t)/(n+1))^j <= (t^n/n!) 2^-j, so their sum is at most 2
abs(t^n/n!). Each partial sum is an interval sum of interval terms, so it holds the exact partial sum for every t in
T. Then e^a = 2^k e^t, and multiplication by 2^(k//2) and 2^(k - k//2), each an exact power of two in range,
keeps the enclosure; where a factor lies outside 2^-450 to 2^450 the product's half ulp is added by `Quantity`'s
multiplication (A0.8). For a range x, e^x rises, so [e^(x.lower), e^(x.upper)] holds e^v for every v in x, and
`between` returns a range holding both ends' ranges.

The proof of log at a float a > 0. a = m 2^e exactly by `frexp`, with m moved into [1/√2, √2). Then ln a = e ln 2 +
2 atanh(s), s = (m - 1)/(m + 1), abs(s) < 0.1716. atanh s = Σ s^(2j+1)/(2j+1); the ratio of consecutive terms is
s²(2j+1)/(2j+3) < s² < 0.03, so the terms left out sum to at most t/(1 - s²) < 2t. The range for x is the range
between the ends, ln rising.

### S10. Tier 0's exp edges, derived (D6)

| Item | Content |
|---|---|
| Change | In the new module: refuse a > 709.78 by comparing with an upper bound of ln(DBL_MAX) proven by the module's own log at DBL_MAX; for a < -745.14 return [0, 2^-1074]; between, compute with the subnormal product's rounding counted. The literal 700 goes; the derivation sits on the line. |
| Failing test | `exp(709.0)` holds 8.218407461554972e307; `exp(-709.0)` holds 1.2167807506234229e-308 with a width below 1e-320; `exp(-745.0)` holds 4.94e-324; `exp(710.0)` refuses citing A0.2. |
| Assumption ids | A0.2, A0.49. |
| Review | that the squared or scaled result never overflows below the limit: 2^k e^t with k <= 1024 and e^t <= e^0.35, checked against DBL_MAX in the test at a = the limit. |

The proof. DBL_MAX = (2 - 2^-52) 2^1023 and ln(DBL_MAX) = 709.782712893384. For a <= ln(DBL_MAX), e^a <= DBL_MAX;
its range's upper end may round one ulp past it, which `Quantity` refuses through A0.2 at the edge. For a < ln(2^-1074)
- ln 2 = -745.13, e^a < 2^-1075, so [0, 2^-1074] holds it. Between, 2^k e^t is subnormal for k < -1022, and the
multiplication's rounding is bounded by 2^-1074, which `Quantity` adds.

### S11. Tier 9, Tier 10 and `rate_law` call Tier 0's exp and log

| Item | Content |
|---|---|
| Change | `rate_law.exp` and `_exp_point` go, the module importing `exponential.exp`; Tier 9's `functions.py` keeps its names as imports from Tier 0 (`exp`, `log`, `LN2`); Tier 10's `_proven` imports Tier 0's. |
| Failing test | the existing tests of Tier 0's rate law and Tier 9's functions pass; a new test asserts `functions.exp is exponential.exp`. |
| Assumption ids | A9.5 retired into A0.49 in the registry, its rows pointing there. |
| Review | that no caller relied on Tier 9's acceptance of a wide radius (`grep -rn "functions.exp" engine simulation`); Tier 0's exp takes any radius by its two ends. |

The proof. None new: the callers receive ranges from the S9 proof.

### S12. Tier 11a and Tier 11d call Tier 0's exp, log and power

| Item | Content |
|---|---|
| Change | In `engine/tier11a_charge/functions.py`, exp, log, power and LN2 become imports; in `engine/tier11d_optics/functions.py`, exp. |
| Failing test | Tier 11a's and 11d's function tests pass; `functions.exp is exponential.exp` for each. |
| Assumption ids | A11.10's exp and log rows point to A0.49. |
| Review | that Tier 11a's refusal of a radius >= 1/2 is gone without a caller depending on it. |

The proof. None new.

### S13. Tier 12 and Tier 13b call Tier 0's exp and log

| Item | Content |
|---|---|
| Change | Tier 12's `exponential.py` keeps `mean_of_means`, `elliptic_k`, `derivative` and imports the rest; Tier 13b's `functions.py` imports exp, log, LN2, exp_upper (an upper end of Tier 0's exp). |
| Failing test | Tier 12's and 13b's tests pass; identity tests as S11. |
| Assumption ids | A12.61 and A13.5 rows for exp and log point to A0.49. |
| Review | `exp_upper`'s behaviour above the limit (math.inf) kept or refused by the caller. |

The proof. None new.

### S14. Tier 1 reduces by π held to 1200 bits (D9)

| Item | Content |
|---|---|
| Change | In `engine/tier1_vectors/angles.py`, `reduced(angle)`: hold π as `PI_SCALED = floor(π 2^1200)`, an integer written out in the module and checked by the test, so π lies in [P/2^1200, (P + 1)/2^1200]. For a float x = M 2^E (exact by `math.frexp` and integers), k = round(x / 2π); the remainder x - 2πk is bounded below and above by integer arithmetic, then rounded outward to floats. The angle's radius is added. |
| Failing test | `sin(1e15)` holds 0.858272793170235859 with width below 1e-15; `sin(1e22)` holds -0.8522008497671888 with width below 1e-15; `sin(355.0)` holds -3.0144353359488450e-05 with relative width below 1e-9. |
| Assumption ids | A1.9; a new A1.x "π held to 1200 bits" (next free Tier 1 id). |
| Review | the integer bounds below; the outward rounding of each end; that the test checks `PI_SCALED` against Machin's formula in `decimal` at 400 digits. |

The proof. With P <= π 2^1200 < P + 1 and x = M 2^E, for a whole k the remainder r = x - 2πk satisfies
(M 2^(E+1200) - 2k(P + 1)) / 2^1200 < r <= (M 2^(E+1200) - 2kP) / 2^1200 when k >= 0, and the two ends swap for
k < 0. Both ends are exact rationals with a power of two below, computed in Python integers. Each end is rounded
outward to a float by integer division with a remainder test. The width of the result is 2 abs(k) / 2^1200 plus two
roundings; for abs(x) <= DBL_MAX, abs(k) < 2^1022, so the width is at most 2^-177 plus two half ulps of r.

### S15. Tier 5, Tier 11a and Tier 11d reduce through Tier 1

| Item | Content |
|---|---|
| Change | `calculus._series`, Tier 11a's sin and cos, Tier 11d's `reduced`, sin, cos call `angles.reduced`; Tier 11d's `reduced` becomes an import. |
| Failing test | the sin(1e15) test of S14 run through each entry point. |
| Assumption ids | A1.9. |
| Review | that `calculus._series`'s cache stays keyed with the dimension (S2). |

The proof. None new.

### S16. The inverse circular module in Tier 5 (re-opening Tier 5)

| Item | Content |
|---|---|
| Change | Create `engine/tier5_gravitation/inverse_circular.py` with Tier 11a's corrected `_atan_term`, `_atan_series` and `atan` (D2 of the Tier 11a audit, section 2's correction) (its label "rounded up" on `_TAN_PI_8` corrected), S1's `atan2`, and asin and acos: asin(s) = atan(s / sqrt(1 - s²)) for abs(s) <= 1/2, asin(s) = π/2 - 2 asin(sqrt((1 - s)/2)) for s > 1/2, odd for s < -1/2; refusal of a range reaching past ±1 (decision 1). A new A5.x entry. |
| Failing test | `atan(1e-300)` holds 1e-300 with relative width below 1e-15; `atan(1e300)`, `asin(0.9999999999999999)` hold their values with relative width below 1e-14; `asin(1 ± 0.1)` refuses; `atan2` as S1. |
| Assumption ids | A5.x (new), A0.11. |
| Review | the half-angle identity and the alternating bound below. |

The proof. For abs(y) <= tan(π/8) < 1, atan y = Σ (-1)^j y^(2j+1)/(2j+1) with terms falling in size, so the sum
after the first term left out lies between 0 and that term. For y in (tan(π/8), 1], atan y = π/4 + atan((y - 1)/(y
+ 1)) by the addition formula, and abs((y - 1)/(y + 1)) <= tan(π/8). For y > 1, atan y = π/2 - atan(1/y). A range's
radius widens the result by itself, since abs(atan') <= 1. For asin: with c = sqrt(1 - s²) > 0, tan(asin s) = s/c,
and asin s lies in (-π/2, π/2), where tan is one to one, so asin s = atan(s/c). For s in [1/2, 1], let θ = asin s and
φ = π/2 - θ in [0, π/3]; then 1 - s = 1 - cos φ = 2 sin²(φ/2), so φ = 2 asin(sqrt((1 - s)/2)), with sqrt((1 - s)/2)
<= 1/2.

### S17. Callers switch to the inverse circular module

| Item | Content |
|---|---|
| Change | `oblate.asin` and `dispersion.asin` go, both modules importing Tier 5's; Tier 11a's atan, atan2, asin and Tier 11d's asin, acos, atan, atan2 become imports. |
| Failing test | the existing tests of `oblate`, `dispersion`, Tier 11a and 11d pass; identity tests. |
| Assumption ids | A11.67's rows point to A5.x. |
| Review | that no caller of Tier 11d's asin depended on the cut at ±1 (`grep -rn "asin(" engine simulation`); each such caller is listed in the commit for the owner's decision 1. |

The proof. None new.

### S18. The hyperbolic module in Tier 11d (re-opening Tier 11d)

| Item | Content |
|---|---|
| Change | Create `engine/tier11d_optics/hyperbolic.py` with Tier 13b's sinh, cosh, tanh, asinh, atanh (calling Tier 0's exp and log) and acosh; asinh and acosh for abs(x) > 2^26 by ln 2 + ln abs(x) + a bound, so no x² is formed. |
| Failing test | `asinh(1e200)` and `acosh(1e200)` hold 461.2101657793691; `sinh(1e-10)` holds its value with relative width below 1e-15; `tanh(0 ± 0.1)` lies within [-0.1000000000000002, 0.1000000000000002]. |
| Assumption ids | A13.5 moved to an A11.x entry of Tier 11d, or a new one. |
| Review | the large-argument bound below. |

The proof. For x > 0, asinh x = ln(x + sqrt(x² + 1)) = ln 2x + ln((1 + sqrt(1 + x^-2))/2). With u = x^-2, 1 <=
sqrt(1 + u) <= 1 + u/2, so the second term lies in [0, ln(1 + u/4)] ⊂ [0, u/4]. For x > 2^26, u/4 < 2^-54, and asinh x
lies in [ln 2x, ln 2x + u/4]. For acosh, ln(x + sqrt(x² - 1)) = ln 2x + ln((1 + sqrt(1 - u))/2), and sqrt(1 - u) >= 1 - u
for u <= 1, so the second term lies in [ln(1 - u/2), 0] ⊂ [-u, 0] for u <= 1/2.

### S19. Callers switch to the hyperbolic module

| Item | Content |
|---|---|
| Change | Tier 11d's sinh and cosh, Tier 12's sinh, cosh, tanh, acosh, atanh, Tier 13b's five become imports; `complex_numbers.py` imports the new module. |
| Failing test | existing tests of Tier 11d, 12, 13b pass; identity tests. |
| Assumption ids | A12.61's and A13.5's hyperbolic rows point to the new entry. |
| Review | Tier 13b's `cosh_upper` and `exp_upper` kept as helpers in the new module. |

The proof. None new.

### S20. One lifting of a function to a dual number (Tier 5)

| Item | Content |
|---|---|
| Change | In `engine/tier5_gravitation/calculus.py`, `lifted(f, derivative)` returns a function that, on a `Dual`, gives `Dual.of(f(base), derivative(base) * slope, tag)` at every level and calls `f` otherwise. Each family module wraps its functions with it; the per-module Dual branches go. |
| Failing test | `calculus.derivative` of exp, log, sin, atan, sinh at 0.7 hold the exact derivatives; a nested dual gives the second derivative of sin at 0.7, -sin 0.7. |
| Assumption ids | A5.18. |
| Review | that a dual's tag order is kept (a later seed is the outer one); that the derivative functions are themselves the proven ones. |

The proof. For a dual a + b ε with ε² = 0, f(a + b ε) = f(a) + f'(a) b ε by Taylor's theorem with the ε² terms zero.
With a and b ranges, f(a) and f'(a) proven ranges, the product f'(a) b holds every product, so the dual's two ranges
hold the value and the slope.

### S21. Tier 1's sine and cosine of a wide range (D10, D12)

| Item | Content |
|---|---|
| Change | In `angles.py`, after reduction to [-π, π], take the quarter turn j = round(r / (π/2)) and r' = r - j π/2 with S14's integer π, then sin or cos of r' by the series (abs(r') <= π/4 + radius); a range whose reduced span lies within one monotone quarter is evaluated at its two ends; one that holds a peak includes ±1 at that end; every result is cut to [-1, 1] by the fact that abs(sin) <= 1 (a property of the function, so no assumption). |
| Failing test | `cos(7.9)` has width below 2e-15; `sin(π)` has width below 3e-16; `sin(1 ± 0.5)` lies within [0.4794255386042029, 1.0]. |
| Assumption ids | A1.8. |
| Review | the quarter-turn identities (sin(r' + jπ/2) is sin r', cos r', -sin r', -cos r' for j mod 4 = 0, 1, 2, 3) and the monotone pieces. |

The proof. On [-π/2, π/2] sin rises and on [0, π] cos falls, so on a range inside such a piece the images of the
two ends bound the image. A range holding π/2 + 2πm has 1 in its image and the larger end's value below it. abs(r')
<= π/4 + ρ makes the series' terms fall from the second on, and the Lagrange bound of Tier 1 stands.

### S22 to S24. The missing functions

| Sprint | Function | Method and its proof |
|---|---|---|
| S22 | erf, erfc | For abs(x) <= 2: erf x = (2/√π) Σ (-1)^j x^(2j+1)/(j!(2j+1)); the terms fall in size from j > x², so the tail after that point lies within the first term left out. For x > 2: erfc x = e^(-x²)/(x√π) (1 - 1/(2x²) + R), with abs(R) <= 3/(4x⁴) (the first omitted term of the asymptotic series bounds the remainder, Abramowitz and Stegun 7.1.24). √π from Tier 1's π by Tier 0's sqrt. |
| S23 | the gamma function and its logarithm, x > 0 | Raise x by the recurrence Γ(x + 1) = x Γ(x) until x >= 10, then Stirling: ln Γ(x) = (x - 1/2) ln x - x + ln √(2π) + 1/(12x) - θ/(360x³), 0 < θ < 1 (Binet's remainder; Whittaker and Watson, 12.33). |
| S24 | cbrt and the n-th root of a range | x^(1/n) as exp(ln x / n) for x > 0 through Tier 0's power, with the exact case where `round(c)**n == x` given radius zero; a negative x with odd n by symmetry. |

Each takes the first-need tier from the inventory (`tools/rigor_audit.py`, section 2 of the sweep), its test at the
hard points (0, the change of method, the largest argument before underflow), and its assumption entry.

### S25. One named arithmetic-geometric mean (D15)

One `arithmetic_geometric_mean(a, b)` in Tier 6, the lowest tier that needs it (the polhode's period, A6.20), with
Tier 6's proof: for any a₀, b₀ > 0, M lies between them, from n = 1 on b_n <= M <= a_n for every pair in the input
boxes (the arithmetic mean not below the geometric), and the loop stops at the first step whose span, the width of
`between(b_n, a_n)`, is not narrower than the step before, returning that step's span. Tier 8's, Tier 9's and Tier 12's
copies become calls to it; Tier 11a's `_agm` keeps its own loop for the sum of c_n² and takes its bracket on M from the
same stopping rule; Tier 6's `agm` takes the name. One sprint per tier, after S9 to S20 (the unification's order), each landed with a test that the
caller's figure at M(1, 0.5) and at k' = 1e-12 holds a 60-digit reference and is no wider than before. Until then,
the copies stay as they are.

## 7. Counts

Twenty-five sprints: eight fixes in place (S1 to S8), twelve that build the four family modules and the dual lifting
and switch the callers (S9 to S20), one that narrows the sines (S21), three for the missing functions (S22 to
S24), and one named arithmetic-geometric mean (S25, four callers). The branches' 150 libm calls switch in the sweep's second phase, tier by tier, once S9 to S20 are on `main`.
