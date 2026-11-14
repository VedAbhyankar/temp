# The rigour audit

<!-- Written by tools/rigor_audit.py scan. Do not edit by hand; run the script again. -->

Source: the working tree. Files scanned: 412. Findings: 3599.

The rules are those of docs/plans/rigor_sweep.md, section 2. Each rule's text is under The rules. A finding is a place for the reviewer to decide on; it is not a defect by itself.

## Counts

### By rule

| Rule | Name | Findings |
| --- | --- | ---: |
| R1 | bare floats | 990 |
| R2 | tolerances | 87 |
| R3 | data | 289 |
| R4 | assumptions | 2019 |
| R5 | duplicates | 159 |
| R6 | units | 55 |

### By package

| Package | R1 | R2 | R3 | R4 | R5 | R6 | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `engine` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `engine/tier0_kinematics_scalar` | 10 | 2 | 7 | 53 | 4 | 1 | 77 |
| `engine/tier10_analytical` | 42 | 4 | 3 | 35 | 13 | 0 | 97 |
| `engine/tier11a_charge` | 32 | 7 | 14 | 40 | 13 | 0 | 106 |
| `engine/tier11b_induction` | 30 | 1 | 7 | 37 | 2 | 0 | 77 |
| `engine/tier11c_fields_that_move` | 70 | 5 | 6 | 37 | 7 | 2 | 127 |
| `engine/tier11d_optics` | 58 | 16 | 33 | 45 | 18 | 2 | 172 |
| `engine/tier12_thermodynamics` | 176 | 13 | 15 | 127 | 15 | 5 | 351 |
| `engine/tier13a_continuum` | 14 | 1 | 2 | 54 | 7 | 3 | 81 |
| `engine/tier13b_relativity` | 14 | 6 | 3 | 42 | 13 | 0 | 78 |
| `engine/tier1_vectors` | 7 | 0 | 2 | 43 | 3 | 1 | 56 |
| `engine/tier2_dynamics` | 1 | 0 | 0 | 26 | 0 | 1 | 28 |
| `engine/tier3_energy` | 2 | 0 | 0 | 13 | 0 | 0 | 15 |
| `engine/tier4_momentum` | 5 | 0 | 0 | 21 | 1 | 0 | 27 |
| `engine/tier5_gravitation` | 34 | 1 | 23 | 132 | 12 | 1 | 203 |
| `engine/tier6_rotation` | 21 | 0 | 5 | 41 | 9 | 0 | 76 |
| `engine/tier7_collision` | 15 | 1 | 2 | 55 | 2 | 1 | 76 |
| `engine/tier8_constraints` | 33 | 3 | 4 | 107 | 5 | 0 | 152 |
| `engine/tier9_oscillation` | 31 | 1 | 8 | 59 | 9 | 4 | 112 |
| `simulation` | 217 | 23 | 0 | 992 | 8 | 33 | 1273 |
| `simulation/datasets` | 113 | 0 | 0 | 5 | 4 | 0 | 122 |
| `simulation/presets` | 65 | 3 | 155 | 55 | 14 | 1 | 293 |

The three packages with most findings: `simulation` (1273); `engine/tier12_thermodynamics` (351); `simulation/presets` (293).

## The rules

### R1, bare floats

```text
R1, bare floats.

Flags, in engine/ and simulation/: each use of the builtin name complex, and each complex literal such as 1j;
each call to a math function (math.sin, math.sqrt and the rest of MATH_FUNCTIONS, also when imported from
math under any name) outside the enclosure modules (ENCLOSURE_MODULES); inside an enclosure module, each such
call whose result no outward rounding takes (math.nextafter, or a call whose name holds down, up, out, widen
or enclos, around the math call).
Flags, in engine/ and simulation/, in each function: a return of a float literal; of a call to float(...);
of an arithmetic expression that holds an attribute such as .value, .mid, .lower or .upper; of a name the
function bound to one of these or to a math call; and the same expressions as members of a returned tuple.
Leaves alone: cmath, numpy, the constants of math such as math.pi, a return of any other name or call. The
reviewer decides on each flag.
```

### R2, tolerances

```text
R2, tolerances.

A literal tolerance is a nonzero float or int literal smaller than 1 in size, a literal written as 1 times a
power of ten (1e-9, 1.0e-12, 1e6), or a power such as 2.0**-40 or 10**-12 with a negative exponent.
Flags each literal tolerance that is: an operand of an ordering comparison (<, <=, >, >=, so also inside
abs(...) < 0.01); part of the value assigned to a name such as tol, TOL, eps, rtol, threshold, margin or
cutoff (TOLERANCE_NAME); part of a keyword argument or a parameter's default of such a name; or an argument
of math.isclose; when the literal's line carries no comment that names a derivation: derived from,
derivation, ulp, unit roundoff, rounding, truncation, remainder, model error, theorem, lemma, eq., equation,
section, a docs/ or .md path, or an assumption id such as A4.13. A comment that says only bound or estimate
names no derivation (docs/plans/rigor_sweep.md, section 1, rule 8).
Leaves alone: equality tests (==, !=, is); literals of size 1 or more not written as a power of ten; literals
elsewhere; any literal whose line names a derivation. The reviewer decides on each flag.
```

### R3, data

```text
R3, data.

Flags, in engine/ and in simulation/presets/ (not simulation/datasets/): each int literal with 3 or more
significant digits; each float literal with 2 or more (9.8, 6.7e-11), except an exact multiple of 1/8 with 2
digits (1.5, 0.25, 0.75), which is a coefficient; each literal written with an exponent over a mantissa other
than 1 (3e8, 2e30). The digits are counted in the literal as written: the digits of its mantissa, from
the first non-zero digit, with trailing zeros counted only after a decimal point (100 has 1, 9.81 has 3,
100.0 has 4, 1.602e-19 has 4).
Leaves alone: the values 0, 1 and 2 (as ints or floats); an int that is the exponent of **, a subscript index,
or an argument of range, len, enumerate, combinations or permutations, since these are counts and indices;
any literal with 2 or fewer significant digits; the files of simulation/datasets/, where figures belong.
The reviewer decides on each flag.
```

### R4, assumptions

```text
R4, assumptions, per file.

Flags each comment that cites an assumption id (A<tier>.<n>, such as A3.12) when no raise, assert, or call
named require, check or refuse (or starting with one of them and an underscore) on its own line or the next
line names that id in the message of its failure: in the raised exception's strings, the assert's message,
the call's string arguments, or the raises of the module's function of that name. An exception that does not
name the assumption it enforces does not count (docs/plans/rigor_sweep.md, section 1, rule 6).
Leaves alone: a citation whose line or next line holds such a node naming the id; a citation in a docstring
or a string (only comments are read). The reviewer decides on each flag.
```

### R5, duplicates

```text
R5, duplicates, across the files.

Flags each top-level function of engine/ or simulation/ whose name holds one of DUPLICATE_WORDS (the
operations the theory uses: dft, fft, fourier, gradient, divergence, laplacian, curl, simpson, trapezoid,
quadrature, integrate, newton, bisect, rk4, leapfrog, verlet, derivative, differentiate, difference,
richardson, romberg, gauss, legendre, secant, brent, matmul, determinant, eigen, eigenvalues, cholesky, dot,
cross, and the elementary functions exp, log, sqrt, cbrt, sin, cos, tan, sinh, cosh, tanh, asin, acos,
atan, atan2, asinh, acosh, atanh, erf, gamma), as a whole word of its underscore-separated name, when
functions holding the same word are defined in more than one module, under the same name or not
(exp and exp_upper, central_difference and difference_quotient). Each definition is one row; its reason
names the word and every module that defines a function holding it.
Also flags functions whose body implements one of the operation_shapes (central_difference, simpson_weights,
newton_update, richardson_extrap, complex_multiply, matrix_product) when the same shape is found in multiple
modules, independent of the function name.
Leaves alone: a word in one module only; a word that contains one of the words (newtonian, dfts); methods
and functions nested in others. The word forms in WORD_FORMS count as their stems. The same operation
under a name with none of the words is not seen. The reviewer decides on each flag.
```

### R6, units

```text
R6, units.

For each public function of engine/ and simulation/ (a top-level function, or a method of a top-level class,
whose name does not start with an underscore):
flags each parameter whose name holds a physical word (PHYSICAL_WORDS: mass, length, time, speed, energy,
charge, temperature, position, velocity, force, distance, radius, angle, frequency, pressure, density,
field, potential, wavelength, period and others, or a plural) and that is annotated float or int, or has a
numeric default, or, when the body never names Quantity, that the docstring gives as float or int;
flags each parameter whose name holds a physical word when the body passes it as an argument to a math.
call or accesses its .value attribute;
flags the function when its name holds a physical word and its return is annotated float or int, or, when
the body never names Quantity, its docstring says in a line about the return that it is a float or an int.
Leaves alone: a parameter without a physical word; a private function; an unannotated parameter with no
numeric default whose docstring gives no plain type. The body's use of a parameter is not read.
The reviewer decides on each flag.
```

## Findings

### R1, bare floats

#### `engine/tier0_kinematics_scalar` (10)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier0_kinematics_scalar/closed_form.py` | 28 | `return x0 + v0 * t + 0.5 * a * t * t` | returns arithmetic on a bare float |
| R1 | `engine/tier0_kinematics_scalar/quantity.py` | 209 | `return p, 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier0_kinematics_scalar/quantity.py` | 240 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier0_kinematics_scalar/quantity.py` | 493 | `return 1.0 / (self**-exponent)` | returns arithmetic on a bare float |
| R1 | `engine/tier0_kinematics_scalar/quantity.py` | 521 | `return (self.value > other.value) - (self.value < other.value)` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `engine/tier0_kinematics_scalar/quantity.py` | 620 | `exponent = math.floor(math.log10(width)) - digits + 1` | math.log10 in an enclosure module, its result not rounded outward |
| R1 | `engine/tier0_kinematics_scalar/quantity.py` | 626 | `return float(f"{steps}e{exponent}")` | returns float(...), a number with no enclosure |
| R1 | `engine/tier0_kinematics_scalar/quantity.py` | 716 | `s = math.sqrt(v)` | math.sqrt in an enclosure module, its result not rounded outward |
| R1 | `engine/tier0_kinematics_scalar/quantity.py` | 786 | `return 0.0  # below half the least subnormal: rounds to zero` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier0_kinematics_scalar/rate_law.py` | 45 | `halvings = max(0, math.ceil(math.log2(abs(u))) + 6) if u != 0.0 else 0` | math.log2 returns a bare float |

#### `engine/tier10_analytical` (42)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier10_analytical/action.py` | 41 | `return fine, abs(fine - coarse) / 15.0  # A10.10: Richardson's estimate` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/action.py` | 53 | `q[coordinate] += size * math.sin(phase)` | math.sin returns a bare float |
| R1 | `engine/tier10_analytical/action.py` | 54 | `q_dot[coordinate] += size * math.pi / span * math.cos(phase)` | math.cos returns a bare float |
| R1 | `engine/tier10_analytical/action.py` | 62 | `return h / 3.0 * (values[0] + inner + values[-1])` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/bands.py` | 17 | `return p * p / (2.0 * mass) + 0.5 * stiffness * squeeze * q * q` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/bands.py` | 27 | `return x2 / (4.0 - x2)` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/catalog.py` | 130 | `return 0.5 * params.stiffness * stretch * stretch + pull(q, t, params)` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/central.py` | 64 | `return -(pull * scale) * power(r / scale, 1.0 - n) / (n - 1.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/central.py` | 71 | `return 2.0 * math.pi * (1.0 / math.sqrt(3.0 - self.exponent) - 1.0)` | math.sqrt returns a bare float |
| R1 | `engine/tier10_analytical/central.py` | 71 | `return 2.0 * math.pi * (1.0 / math.sqrt(3.0 - self.exponent) - 1.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/chaos.py` | 45 | `self.spread = math.sqrt(spread)  # the windows' standard deviation` | math.sqrt returns a bare float |
| R1 | `engine/tier10_analytical/chaos.py` | 60 | `return math.sqrt(sum(((x - y) / s) ** 2 for x, y, s in zip(za, zb, scales)))` | math.sqrt returns a bare float |
| R1 | `engine/tier10_analytical/chaos.py` | 93 | `logs.append(math.log(d / delta0))` | math.log returns a bare float |
| R1 | `engine/tier10_analytical/chaos.py` | 120 | `return math.log(size / delta0) / lam` | math.log returns a bare float |
| R1 | `engine/tier10_analytical/cloud.py` | 49 | `q[coordinate] += spread_q * math.cos(angle)` | math.cos returns a bare float |
| R1 | `engine/tier10_analytical/cloud.py` | 50 | `p[coordinate] += spread_p * math.sin(angle)` | math.sin returns a bare float |
| R1 | `engine/tier10_analytical/cloud.py` | 71 | `return -total  # counterclockwise in (q, p) is positive` | returns total, a name bound to a bare float |
| R1 | `engine/tier10_analytical/cloud.py` | 76 | `return whole, abs(whole - half) / 3.0` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/cloud.py` | 84 | `gap = math.sqrt(sum((x - y) ** 2 for x, y in zip(a.flat(), b.flat())))` | math.sqrt returns a bare float |
| R1 | `engine/tier10_analytical/cloud.py` | 86 | `return worst` | returns worst, a name bound to a bare float |
| R1 | `engine/tier10_analytical/linear.py` | 126 | `return 0.0, 1.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier10_analytical/modes.py` | 53 | `return 2.0 * math.pi / self.frequency` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 161 | `return total` | returns total, a name bound to a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 198 | `return math.sin(x)` | math.sin returns a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 201 | `return math.sin(x)` | math.sin returns a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 209 | `return math.cos(x)` | math.cos returns a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 212 | `return math.cos(x)` | math.cos returns a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 221 | `return math.sqrt(x)` | math.sqrt returns a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 224 | `return math.sqrt(x)` | math.sqrt returns a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 234 | `return math.exp(x)` | math.exp returns a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 243 | `return math.log(x)` | math.log returns a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 292 | `return x ** int(exponent.value)` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `engine/tier10_analytical/numbers.py` | 338 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier10_analytical/numbers.py` | 344 | `return 0.0 * (value.dimension / (per or DIMENSIONLESS))` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/numbers.py` | 347 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier10_analytical/potentials.py` | 21 | `return gm * mass * rise / (radius * r * (r + radius))` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/potentials.py` | 30 | `return -strength * power(r, 1.0 - exponent) / (exponent - 1.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/section.py` | 112 | `return 0.5 * (lo + hi)` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/section.py` | 129 | `return (` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/section.py` | 143 | `return (` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/section.py` | 157 | `return 0.5 * ((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0))` | returns arithmetic on a bare float |
| R1 | `engine/tier10_analytical/section.py` | 168 | `return float(system.energy_function(list(q), rates, t))` | returns float(...), a number with no enclosure |

#### `engine/tier11a_charge` (32)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier11a_charge/closed_form.py` | 86 | `return speed / omega, omega, 2.0 * PI / omega` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/closed_form.py` | 106 | `return drift, height` | returns drift, a name bound to a bare float |
| R1 | `engine/tier11a_charge/closed_form.py` | 127 | `return 2.0 * functions.atan(ratio)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/closed_form.py` | 136 | `return 0.5 * head_on * (1.0 + 1.0 / functions.sin(0.5 * deflection))` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/closed_form.py` | 147 | `return MU0 * current1 * current2 * reach / (2.0 * PI * distance)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/coulomb.py` | 55 | `return self.sign * self.k * charge * (falloff / ((1.0 + self.delta) * distance))` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/electrostatics.py` | 61 | `return law.sign * law.k * self.charge / (big if gap.lower > 0.0 else r)` | returns arithmetic on .lower, a float with no enclosure of its own |
| R1 | `engine/tier11a_charge/electrostatics.py` | 67 | `return law.sign * law.k * self.charge * (spread / scale)  # k's range factored once` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/elliptic.py` | 75 | `return PI / (2.0 * limit)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/elliptic.py` | 86 | `return PI / (2.0 * limit) * (1.0 - total)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/elliptic.py` | 113 | `return PI / 2.0 * total.widened_by(tail)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/elliptic.py` | 121 | `return (e - (1.0 - m) * k) / (2.0 * m * (1.0 - m))` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/elliptic.py` | 128 | `return (e_integral(m) - k_integral(m)) / (2.0 * m)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/functions.py` | 66 | `return total` | returns total, a name bound to a bare float |
| R1 | `engine/tier11a_charge/functions.py` | 79 | `return 2.0 * total.widened_by(tail)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/functions.py` | 99 | `return found` | returns found, a name bound to a bare float |
| R1 | `engine/tier11a_charge/functions.py` | 144 | `return PI / 4.0 + _atan_series((y - 1.0) / (y + 1.0))` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/functions.py` | 171 | `return PI / 2.0 - atan(x / y)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/functions.py` | 173 | `return -PI / 2.0 - atan(x / y)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/lorentz.py` | 64 | `return after + kick` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/lorentz.py` | 86 | `return -2.0 * functions.atan(0.5 * turn)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/lorentz.py` | 91 | `return 2.0 * functions.atan(0.5 * omega_dt) - omega_dt` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/lorentz.py` | 121 | `return place, (turned if along is None else turned + along)` | returns place, a name bound to a bare float |
| R1 | `engine/tier11a_charge/lorentz.py` | 131 | `return along, across, unit.cross(across)` | returns along, a name bound to a bare float |
| R1 | `engine/tier11a_charge/magnetic.py` | 44 | `return (0.5 * self.field) * perpendicular(at)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/magnetic.py` | 45 | `return 0.5 * self.field.cross(at)` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/magnetic.py` | 115 | `return Quantity(0.0, METRE), offset, sqrt(offset.dot(offset))` | returns offset, a name bound to a bare float |
| R1 | `engine/tier11a_charge/magnetic.py` | 118 | `return height, across, sqrt(across.dot(across))` | returns across, a name bound to a bare float |
| R1 | `engine/tier11a_charge/magnetic.py` | 133 | `return along` | returns along, a name bound to a bare float |
| R1 | `engine/tier11a_charge/magnetic.py` | 136 | `return result  # on the axis B has no part across it` | returns result, a name bound to a bare float |
| R1 | `engine/tier11a_charge/magnetic.py` | 138 | `return result + outward * across` | returns arithmetic on a bare float |
| R1 | `engine/tier11a_charge/magnetic.py` | 166 | `return MU0_OVER_4PI * (` | returns arithmetic on a bare float |

#### `engine/tier11b_induction` (30)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier11b_induction/circuit.py` | 23 | `return 1.0 / sqrt(inductance * capacitance), resistance / (2.0 * inductance)` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/eddy.py` | 44 | `return 45.0 / 1024.0 * MU0 * MU0 * moment * moment * conductivity * spread / 3.0` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/eddy.py` | 51 | `return 45.0 / 1024.0 * MU0 * MU0 * moment * moment * conductivity * wall / a4` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/eddy.py` | 59 | `return 0.5 * MU0 * conductivity * wall * abs(speed)` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/eddy.py` | 119 | `return vt * (1.0 - exp(-(t * drag_coefficient / mass)))` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/field_energy.py` | 32 | `return squared / (2.0 * MU0)` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/field_energy.py` | 42 | `return (` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/flux.py` | 38 | `return MU0 * moment * radius * radius / (2.0 * squared * sqrt(squared))` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/flux.py` | 61 | `return n, e1, n.cross(e1)` | returns n, a name bound to a bare float |
| R1 | `engine/tier11b_induction/flux.py` | 73 | `return total * (2.0 * PI * radius / points)` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/flux.py` | 97 | `return 4.0 * radius_a * radius_b / (total * total + separation * separation)` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/flux.py` | 114 | `return MU0 * sqrt(radius_a * radius_b) * bracket` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/induced_field.py` | 109 | `return PI * self.radius * self.radius * (self.start_field + self.rate * time)` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier11b_induction/induced_field.py` | 120 | `return near` | returns near, a name bound to a bare float |
| R1 | `engine/tier11b_induction/induced_field.py` | 143 | `return size * _turned(_unit(axis), across)` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/induced_field.py` | 154 | `return -self.current_rate * ring_potential_per_ampere(` | returns arithmetic on .centre, a float with no enclosure of its own |
| R1 | `engine/tier11b_induction/induced_field.py` | 212 | `return acc * (2.0 * PI * radius / n)` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/magnet_and_ring.py` | 76 | `return 0.5 * self.mass * self.velocity * self.velocity` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 101 | `return self.terminal_speed * t + (self.speed - self.terminal_speed) * tau * (1.0 - fade)` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 120 | `return drag * (` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 131 | `return 0.5 * self.mass * v * v` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 138 | `return 0.5 * field * angular_speed * radius * radius` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 184 | `return 0.5 * self.resistance * self.current_amplitude * self.current_amplitude` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 194 | `return power / self.omega` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 222 | `return self.top_speed * (1.0 - exp(-(t / self.time_constant)))` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 233 | `return self.source * self.source / self.resistance * tau * (1.0 - exp(-(t / tau)))` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/motional.py` | 237 | `return 0.5 * self.inertia * omega * omega` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/network.py` | 129 | `return total` | returns total, a name bound to a bare float |
| R1 | `engine/tier11b_induction/quasi_static.py` | 41 | `return 1.0 / angular_frequency` | returns arithmetic on a bare float |
| R1 | `engine/tier11b_induction/ring.py` | 75 | `return 0.5 * self.inductance * self.current * self.current` | returns arithmetic on a bare float |

#### `engine/tier11c_fields_that_move` (70)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 35 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 51 | `low = high = math.asin(x.value)` | math.asin returns a bare float |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 85 | `return asin(S * sigma) / (S * PI / N) - 1.0` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 90 | `return (1.0 / math.sqrt(axes),) * axes` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 99 | `return 1e-300  # e^-700 is about 1e-304: this float lies above it` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 124 | `every = _up(1.0 + _up(math.sqrt(_up(math.pi * _UP / a_low))))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 146 | `scale = _up(abs(amplitude) * _up(width_cells * math.sqrt(2.0 * math.pi) * _UP) ** d)` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 164 | `x = _down(S * _down(math.sqrt(sigma2)))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/dispersion.py` | 165 | `lag = _up(_up(S * _up(math.sqrt(theta2))) - _down(x + _down(x * x * x / 6.0)))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 56 | `return 0.5 * eps0 * (_dot(E, E) + c * c * _dot(B, B))` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 90 | `x = math.cos(math.pi * (i - 0.25) / (n + 0.5))` | math.cos returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 121 | `d = math.sqrt(math.fsum(a * a for a in axis))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 125 | `size = math.sqrt(math.fsum(a * a for a in e1))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 134 | `st = math.sqrt(1.0 - ct * ct)` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 137 | `a, b = st * math.cos(phi), st * math.sin(phi)` | math.cos returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 137 | `a, b = st * math.cos(phi), st * math.sin(phi)` | math.sin returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 157 | `f = k * q * (1.0 - b2) / (R2 * math.sqrt(R2) * squash * math.sqrt(squash))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 157 | `f = k * q * (1.0 - b2) / (R2 * math.sqrt(R2) * squash * math.sqrt(squash))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 177 | `gap = math.sqrt(math.fsum((a - b) ** 2 for a, b in zip(r1, r2)))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 178 | `fastest = max(math.sqrt(math.fsum(u * u for u in v)) for v in (v1, v2))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 181 | `return (0.0, 0.0, 0.0), 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 198 | `estimate = math.sqrt(math.fsum((a - b) ** 2 for a, b in zip(found, rough)))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 199 | `return found, estimate` | returns estimate, a name bound to a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 233 | `r = _up(math.sqrt(grid.size * (len(e_axes) + len(b_axes))) * r)` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 246 | `norm_E = _up(math.sqrt(math.fsum(x * x for x in E)))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 247 | `norm_minus = _up(math.sqrt(math.fsum(x * x for x in minus)))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 248 | `norm_plus = _up(math.sqrt(math.fsum(x * x for x in plus)))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 253 | `own = _up(math.sqrt(len(plus)) * gamma(7) * _up((1.0 + 4.0 * grid.courant) * largest))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/field_momentum.py` | 273 | `self.kicks_norm = _up(self.kicks_norm + math.sqrt(math.fsum(k * k for k in kicks.values())))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/galilean.py` | 23 | `return faraday, ampere` | returns faraday, a name bound to a bare float |
| R1 | `engine/tier11c_fields_that_move/grid_rounding.py` | 50 | `root = math.nextafter(math.sqrt(square), math.inf)  # S sqrt(d), rounded up` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/grid_rounding.py` | 91 | `else _up((1.0 + root) / math.nextafter(math.sqrt(gap), 0.0))  # two roundings, up` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/grid_rounding.py` | 107 | `return found` | returns found, a name bound to a bare float |
| R1 | `engine/tier11c_fields_that_move/grid_rounding.py` | 123 | `norm = _up(math.sqrt(written) * each) if written or kicks else 0.0` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/grid_rounding.py` | 125 | `share = _up(self.kick_share * math.sqrt(math.fsum(k * k for k in kicks)))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/grid_rounding.py` | 133 | `self._count(_up(math.sqrt(values) * each), each, step=False)` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/layer_reflection.py` | 70 | `path = 2.0 * math.sqrt(axes) * (interior / 2.0 + layer) + 4.0 * width` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/layer_reflection.py` | 84 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/layer_reflection.py` | 85 | `return math.exp(-sum((x - centre) ** 2 for x in place) / (2.0 * width * width))` | math.exp returns a bare float |
| R1 | `engine/tier11c_fields_that_move/propagation.py` | 39 | `return beta * beta / (1.0 - beta * beta)` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/propagation.py` | 58 | `v = math.sqrt(0.5)  # v^2 / (1/2) = G m / 1^2` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/propagation.py` | 67 | `return ((sign * 0.5 * math.cos(angle), sign * 0.5 * math.sin(angle)),` | math.cos returns a bare float |
| R1 | `engine/tier11c_fields_that_move/propagation.py` | 67 | `return ((sign * 0.5 * math.cos(angle), sign * 0.5 * math.sin(angle)),` | math.sin returns a bare float |
| R1 | `engine/tier11c_fields_that_move/propagation.py` | 68 | `(-sign * v * math.sin(angle), sign * v * math.cos(angle)))  # fmt: skip` | math.cos returns a bare float |
| R1 | `engine/tier11c_fields_that_move/propagation.py` | 68 | `(-sign * v * math.sin(angle), sign * v * math.cos(angle)))  # fmt: skip` | math.sin returns a bare float |
| R1 | `engine/tier11c_fields_that_move/propagation.py` | 91 | `r3 = math.hypot(dx, dy) ** 3` | math.hypot returns a bare float |
| R1 | `engine/tier11c_fields_that_move/propagation.py` | 105 | `return math.dist(places[0], places[1]), math.hypot(*velocities[0])` | math.hypot returns a bare float |
| R1 | `engine/tier11c_fields_that_move/radiation.py` | 29 | `return q * q * a * a / (6.0 * PI * EPSILON0 * C * C * C)` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/radiation.py` | 36 | `return p0 * p0 * w2 * w2 / (12.0 * PI * EPSILON0 * C * C * C)` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/radiation.py` | 44 | `return MU0 * p0 * p0 * w2 * w2 * sin_theta * sin_theta / (32.0 * PI * PI * C * distance**2)` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/radiation.py` | 58 | `return q * q / (6.0 * PI * EPSILON0 * mass * C * C * C)` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/refinement.py` | 19 | `return abs(fine - coarse) * 2.0**order / (2.0**order - 1.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/refinement.py` | 28 | `return math.log2(first / second)` | math.log2 returns a bare float |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 105 | `return (0.0, 0.0, 0.0)` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 108 | `return (0.0, 0.0, 0.0)` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 116 | `self.fastest = math.sqrt(math.fsum(x * x for x in self.v)) * (1.0 + 2.0**-50)` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 125 | `return (0.0, 0.0, 0.0)` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 134 | `size = math.sqrt(math.fsum(x * x for x in self.amplitude))` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 154 | `self.fastest = math.sqrt(math.fsum(x * x for x in self.v)) * (1.0 + 2.0**-50)` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 175 | `return (0.0, 0.0, 0.0)` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 180 | `return (0.0, 0.0, 0.0)` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 189 | `self.fastest = math.sqrt(math.fsum(x * x for x in self.v)) * (1.0 + 2.0**-50)` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 207 | `return (0.0, 0.0, 0.0)` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 213 | `return (0.0, 0.0, 0.0)` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier11c_fields_that_move/retarded.py` | 233 | `low = t - math.sqrt(_dot(d0, d0)) / (c - path.fastest) - 1e-30  # g(low) >= 0` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/units.py` | 44 | `return speed, 1.0 / (MU0 * speed * speed), MU0` | returns arithmetic on a bare float |
| R1 | `engine/tier11c_fields_that_move/yee.py` | 53 | `s = 1.0 / math.sqrt(axes)` | math.sqrt returns a bare float |
| R1 | `engine/tier11c_fields_that_move/yee.py` | 58 | `return s` | returns s, a name bound to a bare float |
| R1 | `engine/tier11c_fields_that_move/yee.py` | 94 | `return value` | returns value, a name bound to a bare float |
| R1 | `engine/tier11c_fields_that_move/yee.py` | 572 | `return 0.5 * self.eps0 * self.plain_energy_sum() * self.cell**self.axes` | returns arithmetic on a bare float |

#### `engine/tier11d_optics` (58)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier11d_optics/deviation.py` | 32 | `return (incidence - r) * 2.0 + (PI - r * 2.0) * float(reflections)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/deviation.py` | 62 | `return 2.0 - 2.0 * float(reflections + 1) * functions.cos(incidence) / (n * functions.cos(r))` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/deviation.py` | 104 | `return functions.asin(_n(n) * functions.sin(apex * 0.5)) * 2.0 - apex` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 117 | `return ((c + 0.5) * (c + 0.5) + (s + 0.5) * (s + 0.5)) * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 130 | `return (dc * dc + ds * ds) * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 152 | `return ratio * ratio` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 204 | `width, total = (high - low) / count, 0j` | a complex literal: a complex number is a named type |
| R1 | `engine/tier11d_optics/diffraction.py` | 209 | `return total * 0.5 * width` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 219 | `return fine, abs(fine - coarse) + 1e-15 * (abs(fine) + 1.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 238 | `front = math.sqrt(k / (2.0 * math.pi)) * _turn(-0.25 * math.pi)` | math.sqrt returns a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 241 | `r = math.hypot(x - xp, z)` | math.hypot returns a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 242 | `return (z / r) * _turn(k * r) / math.sqrt(r)` | math.sqrt returns a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 242 | `return (z / r) * _turn(k * r) / math.sqrt(r)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 244 | `total, error = 0j, 0.0` | a complex literal: a complex number is a named type |
| R1 | `engine/tier11d_optics/diffraction.py` | 278 | `zone = math.sqrt(z * 2.0 * math.pi / k)  # a Fresnel zone's radius scale` | math.sqrt returns a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 280 | `field = 1.0 - (k / (1j * z)) * _turn(k * rho * rho / (2.0 * z)) * value` | a complex literal: a complex number is a named type |
| R1 | `engine/tier11d_optics/diffraction.py` | 308 | `return complex(math.cos(phase), math.sin(phase))` | math.cos returns a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 308 | `return complex(math.cos(phase), math.sin(phase))` | math.sin returns a bare float |
| R1 | `engine/tier11d_optics/diffraction.py` | 308 | `return complex(math.cos(phase), math.sin(phase))` | the builtin complex: a complex number is a named type |
| R1 | `engine/tier11d_optics/fresnel.py` | 118 | `return (found.r_s.norm() + found.r_p.norm()) * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/fresnel.py` | 131 | `return 1.0 - reflectance(n1, n2, theta1, polarization, mu1, mu2)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/fresnel.py` | 162 | `return 1.0 / (1.0 + ratio * ratio * stretch * stretch)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 75 | `return total` | returns total, a name bound to a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 80 | `return (exp(x) - exp(-x)) * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 85 | `return (exp(x) + exp(-x)) * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 119 | `return _plain(radians, "an angle") * 180.0 / PI` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 160 | `return HALF_PI - 2.0 * asin(_root_at_least_zero((1.0 - y) * 0.5))` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 165 | `a, _ = _bracket(math.asin(low), sin, low, low, *ends)` | math.asin returns a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 166 | `_, b = _bracket(math.asin(high), sin, high, high, *ends)` | math.asin returns a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 174 | `reach = math.sqrt(max(q.upper, 0.0))` | math.sqrt returns a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 193 | `a, _ = _bracket(math.atan(y.lower), _tangent, y.lower, y.lower, *ends)` | math.atan returns a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 194 | `_, b = _bracket(math.atan(y.upper), _tangent, y.upper, y.upper, *ends)` | math.atan returns a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 220 | `return PI + 0.0` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/functions.py` | 255 | `return total` | returns total, a name bound to a bare float |
| R1 | `engine/tier11d_optics/graded.py` | 57 | `return height + slope * x + square_slope * x * x / (invariant * invariant * 4.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/guides.py` | 73 | `return v * v * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/guides.py` | 91 | `return require(light_speed, METRE_PER_SECOND, "c") * float(order) / (a * 2.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/indices.py` | 82 | `return n1 - b / (l1 * l1), b` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/indices.py` | 87 | `return (n_d - 1.0) / (n_f - n_c)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/interference.py` | 107 | `return array` | returns array, a name bound to a bare float |
| R1 | `engine/tier11d_optics/interference.py` | 108 | `return array * single_slit(width, wavelength, theta)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/interference.py` | 163 | `return require(arm, METRE, "an arm") * 4.0 / wavelength * (along - across)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/interference.py` | 169 | `return require(displacement, METRE, "a displacement") * 2.0 / wavelength` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/layers.py` | 117 | `return (r12 + r23 * turn) / (r23 * r12 * turn + 1.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/layers.py` | 127 | `turn = math.cos(2.0 * phase)` | math.cos returns a bare float |
| R1 | `engine/tier11d_optics/layers.py` | 129 | `return (r12 * r12 + r23 * r23 + cross) / (1.0 + r12 * r12 * r23 * r23 + cross)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/layers.py` | 134 | `return require(wavelength, METRE, "a wavelength") / (4.0 * require(index, DIMENSIONLESS, "n"))` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/paraxial.py` | 32 | `return 1.0 / q` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/paraxial.py` | 42 | `return 1.0 / (1.0 / f - _reciprocal(s, "an object distance"))  # A11.72` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/paraxial.py` | 63 | `return 1.0 / ((ratio - 1.0) * power)` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/paraxial.py` | 69 | `return 1.0 / _length(radius, "a radius of curvature")` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/paraxial.py` | 74 | `return _length(radius, "a mirror's radius") * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/polarization.py` | 93 | `return (through(elements, x) + through(elements, y)) * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/rays.py` | 38 | `return (1.0 / size) * direction` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/rays.py` | 133 | `return (1.0 / self.radius) * (at - self.centre)` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier11d_optics/rays.py` | 301 | `return (r_s * r_s + r_p * r_p) * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/scattering.py` | 35 | `return pi * pi * pi * 24.0 / (lam * lam * lam * lam * density * density) * ratio * ratio * king` | returns arithmetic on a bare float |
| R1 | `engine/tier11d_optics/scattering.py` | 74 | `return (1.0 + c * c) * 0.5, s * s / (1.0 + c * c)` | returns arithmetic on a bare float |

#### `engine/tier12_thermodynamics` (176)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier12_thermodynamics/arithmetic.py` | 54 | `return total` | returns total, a name bound to a bare float |
| R1 | `engine/tier12_thermodynamics/arithmetic.py` | 155 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 40 | `return 6.0 * math.pi * viscosity * radius` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 72 | `return 2.0 * axes * diffusion * time` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 73 | `return 2.0 * axes * diffusion * (time - memory * -math.expm1(-time / memory))` | math.expm1 returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 73 | `return 2.0 * axes * diffusion * (time - memory * -math.expm1(-time / memory))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 79 | `return memory / time + 2.0 * math.sqrt(backflow / (math.pi * time))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 79 | `return memory / time + 2.0 * math.sqrt(backflow / (math.pi * time))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 99 | `size = math.sqrt(-2.0 * math.log(first))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 99 | `size = math.sqrt(-2.0 * math.log(first))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 101 | `return size * math.cos(turn), size * math.sin(turn)` | math.cos returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 101 | `return size * math.cos(turn), size * math.sin(turn)` | math.sin returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 101 | `return size * math.cos(turn), size * math.sin(turn)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 123 | `return 1.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 163 | `return found, degrees, 1.0 - distributions.lower_gamma(0.5 * degrees, 0.5 * found)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 168 | `return math.exp(math.lgamma(0.5 * (axes + power)) - math.lgamma(0.5 * axes))` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 168 | `return math.exp(math.lgamma(0.5 * (axes + power)) - math.lgamma(0.5 * axes))` | math.lgamma returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 168 | `return math.exp(math.lgamma(0.5 * (axes + power)) - math.lgamma(0.5 * axes))` | math.lgamma returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 174 | `return moment(axes, 1) / math.sqrt(moment(axes, 2))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 186 | `return mean_to_root_mean_square(axes) * math.sqrt(spread / count)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/brownian.py` | 194 | `return (` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/counting.py` | 58 | `return 1.0 / math.log((quanta + oscillators) / (quanta + 1))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/counting.py` | 58 | `return 1.0 / math.log((quanta + oscillators) / (quanta + 1))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/counting.py` | 126 | `return 0.5 * count + (start - 0.5 * count) * (1.0 - 2.0 / count) ** ticks` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/counting.py` | 162 | `return (1.0 - 2.0 * marked_share) ** ticks * start` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/cycles.py` | 252 | `return (hot - cold) * spread / (hot * spread + 0.5 * terms * (hot - cold))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/diagnostics.py` | 34 | `return total * 2.0 / (len(pairs) * axes * BOLTZMANN)  # A12.1` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/diagnostics.py` | 39 | `return kinetic_energy * 2.0 / (count * axes * BOLTZMANN)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/diagnostics.py` | 88 | `return (kinetic_part + virial_sum / (axes * duration)) / size` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 26 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 30 | `value, a = 1.0 - math.exp(-x), 1.0` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 32 | `value, a = math.erf(math.sqrt(x)), 0.5` | math.erf returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 32 | `value, a = math.erf(math.sqrt(x)), 0.5` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 34 | `value -= math.exp(a * math.log(x) - x - math.lgamma(a + 1.0))` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 34 | `value -= math.exp(a * math.log(x) - x - math.lgamma(a + 1.0))` | math.lgamma returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 34 | `value -= math.exp(a * math.log(x) - x - math.lgamma(a + 1.0))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 42 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 44 | `return 1.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 46 | `return 1.0 - incomplete_beta(b, a, 1.0 - u)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 47 | `front = math.exp(` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 48 | `math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(u)` | math.lgamma returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 48 | `math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(u)` | math.lgamma returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 48 | `math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(u)` | math.lgamma returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 48 | `math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(u)` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 49 | `+ b * math.log(1.0 - u)` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 67 | `return front * f` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 102 | `2.0 * math.exp(s * math.log(a) + (2.0 * s - 1.0) * math.log(speed) - a * speed * speed` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 102 | `2.0 * math.exp(s * math.log(a) + (2.0 * s - 1.0) * math.log(speed) - a * speed * speed` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 102 | `2.0 * math.exp(s * math.log(a) + (2.0 * s - 1.0) * math.log(speed) - a * speed * speed` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 103 | `- math.lgamma(s)) if speed > 0.0 else 0.0` | math.lgamma returns a bare float |
| R1 | `engine/tier12_thermodynamics/distributions.py` | 146 | `return math.sqrt((axes - 1 + extra) * boltzmann * temperature / mass)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/einstein.py` | 46 | `return slope([times[k] for k in picked], means) / (2.0 * axes)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/einstein.py` | 62 | `return math.sqrt((n - 1) / n * math.fsum((v - centre) ** 2 for v in values))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 27 | `return (1.0 + eta * eta / 8.0) / (1.0 - eta) ** 2` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 32 | `return (1.0 + eta + eta * eta - eta**3) / (1.0 - eta) ** 3` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 46 | `return 1.0 + (2.0 if axes == 2 else 4.0) * eta` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 52 | `return (z_of(axes, eta) - 1.0) / ((2.0 if axes == 2 else 4.0) * eta)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 68 | `return math.sqrt(boltzmann * temperature / mass * (slope + 2.0 * z * z / axes))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 101 | `return (1.0 - share) * z_of(axes, eta * (1.0 - share))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 121 | `return 9.0 / (8.0 * (1.0 - eta)) - 7.0 / 8.0 * math.log(1.0 - eta) - 9.0 / 8.0` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 121 | `return 9.0 / (8.0 * (1.0 - eta)) - 7.0 / 8.0 * math.log(1.0 - eta) - 9.0 / 8.0` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 123 | `return (4.0 * eta - 3.0 * eta * eta) / (1.0 - eta) ** 2` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 131 | `return temperature * math.exp(2.0 / axes * (math.log(eta1 / eta0) + gain))` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 131 | `return temperature * math.exp(2.0 / axes * (math.log(eta1 / eta0) + gain))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 141 | `start, total = math.log(sides[axis]), math.log(length)` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 141 | `start, total = math.log(sides[axis]), math.log(length)` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 146 | `box[axis] = math.exp(log_length)` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 156 | `found.append(temperature * math.exp(-2.0 / axes * integral))` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 163 | `return 0.5 * axes * count * math.log(t_found / t_adiabat)` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 163 | `return 0.5 * axes * count * math.log(t_found / t_adiabat)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 175 | `packed = eta * math.exp(sign * step)` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 179 | `return c + 0.5 * beta * piston_speed, beta` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 208 | `return p1 - n1 * boltzmann * t1 * z_of(axes, eta1), eta1, t1` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 213 | `low = math.sqrt(k_t / mass * slope / (2.0 * step))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/equations_of_state.py` | 228 | `return s, eta1, t1` | returns s, a name bound to a bare float |
| R1 | `engine/tier12_thermodynamics/exponential.py` | 92 | `return 0.5 * (up - 1.0 / up)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/exponential.py` | 98 | `return 0.5 * (up + 1.0 / up)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/exponential.py` | 107 | `return (1.0 - down) / (1.0 + down)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/exponential.py` | 117 | `return 0.5 * log((1.0 + x) / (1.0 - x))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/exponential.py` | 140 | `return PI / (2.0 * mean_of_means(_ONE, sqrt(1.0 - modulus * modulus)))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/exponential.py` | 169 | `return total * 2.0 ** (k // 2) * 2.0 ** (k - k // 2)  # each power of two exact` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/exponential.py` | 191 | `return 2.0 * total.widened_by(2.0 * abs(term)) + e * LN2` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/fluctuations.py` | 45 | `return 1.0 / slope` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/fluctuations.py` | 52 | `return count * share * (1.0 - share) * structure_factor(axes, eta)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/gas.py` | 594 | `return 2.0 * self.pair_events / len(self.discs)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/gas.py` | 713 | `return v1 - ((1.0 + e) * m2 / total) * share, v2 + ((1.0 + e) * m1 / total) * share` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/ising.py` | 101 | `row.append(1.0 if rise <= 0.0 else math.exp(-rise / temperature))` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/ising.py` | 138 | `joining = -math.expm1(-2.0 / temperature)  # A12.64: the bond's chance to join the cluster` | math.expm1 returns a bare float |
| R1 | `engine/tier12_thermodynamics/ising_exact.py` | 31 | `return 2.0 / ex.log(1.0 + SQRT2)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/ising_exact.py` | 70 | `return -(bracket / tanh2)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/ising_exact.py` | 101 | `return (` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/ising_exact.py` | 123 | `return -(slope / count), k * k * curvature / count` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/ising_exact.py` | 136 | `return float(count) * ex.log(larger) + ex.log(1.0 + _whole_power(share, count))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/ising_exact.py` | 154 | `return energy / float(count), moment / float(count)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/ising_exact.py` | 175 | `return -1.0 / ex.log(ex.tanh(1.0 / _reduced(temperature)))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 20 | `return 1.0 / (math.sqrt(2.0) * density * reach)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 20 | `return 1.0 / (math.sqrt(2.0) * density * reach)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 26 | `return math.sqrt(math.pi * boltzmann * temperature / (2.0 * mass))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 27 | `return math.sqrt(8.0 * boltzmann * temperature / (math.pi * mass))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 39 | `return 2.0 * mean_free_path(axes, density, diameter) / diameter` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 44 | `return math.log(diameter / start_error) / math.log(error_growth(axes, density, diameter))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 44 | `return math.log(diameter / start_error) / math.log(error_growth(axes, density, diameter))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 50 | `return density * size * math.sqrt(boltzmann * temperature / (2.0 * math.pi * mass))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 57 | `return math.sqrt(4.0 / (math.pi * rate * window))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 72 | `root = math.sqrt(mass * boltzmann * temperature)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 73 | `return 2.0 * math.sqrt(2.0 * math.pi) * density * reach * root` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 73 | `return 2.0 * math.sqrt(2.0 * math.pi) * density * reach * root` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 75 | `return 4.0 * math.pi / 3.0 * density * mass * speed * reach**2` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/kinetic.py` | 82 | `return ratio / 8.0 - ratio * ratio / 192.0` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/meeting.py` | 46 | `return 0.0  # touching, or overlapping by rounding, and closing: they meet now` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/meeting.py` | 48 | `return c / (d**0.5 - b)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/meeting.py` | 50 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/meeting.py` | 87 | `return float("inf"), 0` | returns float(...), a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/montecarlo.py` | 47 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/montecarlo.py` | 59 | `return 0.5` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/montecarlo.py` | 63 | `return 0.5` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/montecarlo.py` | 82 | `error = math.sqrt(2.0 * tau * variance(values, centre) / n)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/montecarlo.py` | 112 | `return Estimate(value, math.sqrt(spread), float("nan"), len(columns[0]))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/montecarlo.py` | 119 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/moving_wall.py` | 62 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier12_thermodynamics/moving_wall.py` | 140 | `return change, self.work(), bound + meetings * gas.pair_events` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/piston.py` | 48 | `return 0.5 * self.mass * math.fsum(v * v + a for v, a in zip(self.v, self.across))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/piston.py` | 52 | `return 0.5 * self.mass * math.fsum(v * v for v in self.v)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/piston.py` | 114 | `return change, self.heat - self.work, bound` | returns bound, a name bound to a bare float |
| R1 | `engine/tier12_thermodynamics/piston.py` | 118 | `return 2.0 * self.energy_along() / (len(self.v) * boltzmann)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/piston.py` | 131 | `spread = math.sqrt(boltzmann * temperature / mass)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/piston.py` | 136 | `radius = math.sqrt(-2.0 * math.log(1.0 - uniform()))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/piston.py` | 136 | `radius = math.sqrt(-2.0 * math.log(1.0 - uniform()))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/piston.py` | 137 | `parts.append(spread * radius * math.cos(2.0 * math.pi * uniform()))` | math.cos returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 16 | `AGREES = math.erfc(3.0 / math.sqrt(2.0))  # 2.6998e-3` | math.erfc returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 16 | `AGREES = math.erfc(3.0 / math.sqrt(2.0))  # 2.6998e-3` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 17 | `DISAGREES = math.erfc(5.0 / math.sqrt(2.0))  # 5.7330e-7` | math.erfc returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 17 | `DISAGREES = math.erfc(5.0 / math.sqrt(2.0))  # 5.7330e-7` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 53 | `return math.sqrt(spread / n)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 89 | `return verdict(math.erfc(abs(sigmas) / math.sqrt(2.0)))` | math.erfc returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 89 | `return verdict(math.erfc(abs(sigmas) / math.sqrt(2.0)))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 114 | `return math.exp(-half) * total` | math.exp returns a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 114 | `return math.exp(-half) * total` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 126 | `return 0.5 * (low + high)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/statistics.py` | 160 | `return intercept, slope, math.sqrt(spread / sxx), residuals` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 39 | `return math.gamma(0.5 * axes) / math.pi ** (0.5 * (axes - 1))` | math.gamma returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 39 | `return math.gamma(0.5 * axes) / math.pi ** (0.5 * (axes - 1))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 53 | `return shape * math.sqrt(mass * boltzmann * temperature) / diameter ** (axes - 1)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 53 | `return shape * math.sqrt(mass * boltzmann * temperature) / diameter ** (axes - 1)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 61 | `return shape * boltzmann * math.sqrt(boltzmann * temperature / mass) / diameter ** (axes - 1)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 61 | `return shape * boltzmann * math.sqrt(boltzmann * temperature / mass) / diameter ** (axes - 1)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 71 | `return shape * math.sqrt(boltzmann * temperature / mass) / (density * diameter ** (axes - 1))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 71 | `return shape * math.sqrt(boltzmann * temperature / mass) / (density * diameter ** (axes - 1))` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 86 | `mean = math.sqrt(math.pi * boltzmann * temperature / (2.0 * mass))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 87 | `free = 1.0 / (math.sqrt(2.0) * density * 2.0 * diameter)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 88 | `return 0.5 * density * mass * mean * free` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 89 | `mean = math.sqrt(8.0 * boltzmann * temperature / (math.pi * mass))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 90 | `free = 1.0 / (math.sqrt(2.0) * density * math.pi * diameter**2)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 91 | `return density * mass * mean * free / 3.0` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 105 | `return mean - slope * centre, slope, 1.0 / math.sqrt(spread)` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/transport.py` | 105 | `return mean - slope * centre, slope, 1.0 / math.sqrt(spread)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 26 | `return 8.0 * t / (3.0 * v - 1.0) - 3.0 / (v * v)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 31 | `return 8.0 * t / 3.0 * math.log(3.0 * v - 1.0) + 3.0 / v` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 31 | `return 8.0 * t / 3.0 * math.log(3.0 * v - 1.0) + 3.0 / v` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 43 | `return middle, middle` | returns middle, a name bound to a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 48 | `return low, high` | returns high, a name bound to a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 58 | `return 4.0 * t * v**3 - (3.0 * v - 1.0) ** 2` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 62 | `return first, second` | returns first, a name bound to a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 73 | `return liquid, vapour` | returns liquid, a name bound to a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 89 | `return p, liquid, vapour` | returns p, a name bound to a bare float |
| R1 | `engine/tier12_thermodynamics/van_der_waals.py` | 113 | `return 27.0 * kt * kt / (64.0 * critical_pressure), kt / (8.0 * critical_pressure)` | returns arithmetic on a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 89 | `parts.append(inward * math.sqrt(-2.0 * scale * math.log(1.0 - uniform())))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 89 | `parts.append(inward * math.sqrt(-2.0 * scale * math.log(1.0 - uniform())))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 91 | `spread = math.sqrt(-2.0 * math.log(1.0 - uniform()))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 91 | `spread = math.sqrt(-2.0 * math.log(1.0 - uniform()))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 92 | `parts.append(math.sqrt(scale) * spread * math.cos(2.0 * math.pi * uniform()))` | math.cos returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 92 | `parts.append(math.sqrt(scale) * spread * math.cos(2.0 * math.pi * uniform()))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 102 | `spread = math.sqrt(-2.0 * math.log(1.0 - uniform()))` | math.log returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 102 | `spread = math.sqrt(-2.0 * math.log(1.0 - uniform()))` | math.sqrt returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 103 | `parts.append(spread * math.cos(2.0 * math.pi * uniform()))` | math.cos returns a bare float |
| R1 | `engine/tier12_thermodynamics/walls.py` | 104 | `size = math.sqrt(sum(p * p for p in parts)) or 1.0` | math.sqrt returns a bare float |

#### `engine/tier13a_continuum` (14)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier13a_continuum/cavity.py` | 42 | `return 2.0 * lid - u[i][n - 1]` | returns arithmetic on a bare float |
| R1 | `engine/tier13a_continuum/cavity.py` | 94 | `return worst` | returns worst, a name bound to a bare float |
| R1 | `engine/tier13a_continuum/cavity.py` | 149 | `return 0.9 / (2.0 * lid / h + 4.0 * nu / (h * h))` | returns arithmetic on a bare float |
| R1 | `engine/tier13a_continuum/cavity.py` | 212 | `return u_min, profile[j][0] + offset * state.h` | returns u_min, a name bound to a bare float |
| R1 | `engine/tier13a_continuum/cavity.py` | 245 | `return p, f3 - (f2 - f3) * h3 ** p / (h2 ** p - h3 ** p)` | returns p, a name bound to a bare float |
| R1 | `engine/tier13a_continuum/diffusion.py` | 46 | `return mass * math.exp(-x * x / variance) / math.sqrt(math.pi * variance)` | math.exp returns a bare float |
| R1 | `engine/tier13a_continuum/diffusion.py` | 46 | `return mass * math.exp(-x * x / variance) / math.sqrt(math.pi * variance)` | math.sqrt returns a bare float |
| R1 | `engine/tier13a_continuum/diffusion.py` | 60 | `return dx * dx / (2.0 * diffusivity)` | returns arithmetic on a bare float |
| R1 | `engine/tier13a_continuum/diffusion.py` | 154 | `return math.log2(error_coarse / error_fine)` | math.log2 returns a bare float |
| R1 | `engine/tier13a_continuum/projection.py` | 53 | `u = [[math.sin(x) * math.cos(y) for y in xs] for x in xs]` | math.cos returns a bare float |
| R1 | `engine/tier13a_continuum/projection.py` | 53 | `u = [[math.sin(x) * math.cos(y) for y in xs] for x in xs]` | math.sin returns a bare float |
| R1 | `engine/tier13a_continuum/projection.py` | 54 | `v = [[-math.cos(x) * math.sin(y) for y in xs] for x in xs]` | math.cos returns a bare float |
| R1 | `engine/tier13a_continuum/projection.py` | 54 | `v = [[-math.cos(x) * math.sin(y) for y in xs] for x in xs]` | math.sin returns a bare float |
| R1 | `engine/tier13a_continuum/projection.py` | 123 | `return worst` | returns worst, a name bound to a bare float |

#### `engine/tier13b_relativity` (14)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier13b_relativity/collisions.py` | 38 | `return (1.0 / rest_mass(four_momentum, c)) * four_momentum.space_part` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/collisions.py` | 46 | `return mass, (1.0 / mass) * whole.space_part` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/collisions.py` | 74 | `return mass, (1.0 / mass) * left.space_part` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/dynamics.py` | 99 | `return (1.0 / self._mass) * self._acting` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/functions.py` | 126 | `if m < math.sqrt(0.5):` | math.sqrt returns a bare float |
| R1 | `engine/tier13b_relativity/functions.py` | 175 | `return 0.5 * (exp_upper(x) + 1.0) * (1.0 + 2.0**-50)` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/gravity.py` | 57 | `return sure` | returns sure, a name bound to a bare float |
| R1 | `engine/tier13b_relativity/light_clock.py` | 125 | `return self.velocity + (1.0 / self.out) * self.across` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/light_clock.py` | 126 | `return self.velocity - (1.0 / self.back) * self.across` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/limits.py` | 37 | `return (2.0 * g + 1.0) * g1 / (2.0 * g * g)` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/lorentz.py` | 51 | `return 1.0 / sqrt(short * (1.0 + abs(b)))` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/lorentz.py` | 70 | `return share / (sqrt(1.0 + share) + 1.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/lorentz.py` | 75 | `return (1.0 / gamma(u, c)) * u` | returns arithmetic on a bare float |
| R1 | `engine/tier13b_relativity/lorentz.py` | 171 | `return 1.0 / (g * (1.0 - beta_value * cosine))` | returns arithmetic on a bare float |

#### `engine/tier1_vectors` (7)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier1_vectors/angles.py` | 24 | `return angle * PI / 180.0` | returns arithmetic on a bare float |
| R1 | `engine/tier1_vectors/closed_form.py` | 27 | `return x0 + v0 * t + 0.5 * a * t * t` | returns arithmetic on a bare float |
| R1 | `engine/tier1_vectors/curvilinear.py` | 107 | `return phase + rate * t + 0.5 * alpha * t * t` | returns arithmetic on a bare float |
| R1 | `engine/tier1_vectors/curvilinear.py` | 130 | `return abs(radius) * (w * w * w + 3.0 * w * s)` | returns arithmetic on a bare float |
| R1 | `engine/tier1_vectors/curvilinear.py` | 132 | `return abs(radius) * (w * w * w * w + 6.0 * w * w * s + 3.0 * s * s)` | returns arithmetic on a bare float |
| R1 | `engine/tier1_vectors/handedness.py` | 75 | `return v - (2.0 * v.dot(normal)) * normal` | returns arithmetic on a bare float |
| R1 | `engine/tier1_vectors/metric.py` | 75 | `return v * (1.0 / self.length(v, root))` | returns arithmetic on a bare float |

#### `engine/tier2_dynamics` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier2_dynamics/closed_form.py` | 93 | `return (net_force - up * along) * inverse` | returns arithmetic on a bare float |

#### `engine/tier3_energy` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier3_energy/energy.py` | 52 | `return 0.5 * mass * velocity.dot(velocity)` | returns arithmetic on a bare float |
| R1 | `engine/tier3_energy/energy.py` | 54 | `return 0.5 * mass * size * size` | returns arithmetic on a bare float |

#### `engine/tier4_momentum` (5)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier4_momentum/collisions.py` | 131 | `return v1 - (2.0 * weight / total) * share, v2 + (2.0 * m1 / total) * share` | returns arithmetic on a bare float |
| R1 | `engine/tier4_momentum/descartes.py` | 86 | `return common, common, "3"` | returns common, a name bound to a bare float |
| R1 | `engine/tier4_momentum/descartes.py` | 87 | `return -common, -common, "3"` | returns common, a name bound to a bare float |
| R1 | `engine/tier4_momentum/descartes.py` | 100 | `return -ub, 0.0, "4"` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier4_momentum/descartes.py` | 104 | `return -RULE_6_REBOUND * ub, (1.0 - RULE_6_REBOUND) * ub, "6"  # rule 6, art. 51` | returns arithmetic on a bare float |

#### `engine/tier5_gravitation` (34)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier5_gravitation/calculus.py` | 212 | `return 0.0 * (value.dimension / x.dimension)` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/enclosure.py` | 32 | `return math.sqrt(_dot(column, column))` | math.sqrt returns a bare float |
| R1 | `engine/tier5_gravitation/enclosure.py` | 40 | `return n * UNIT_ROUNDOFF / (1.0 - n * UNIT_ROUNDOFF)` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/enclosure.py` | 67 | `return [2.0 ** -round(math.log2(max(r, spread * largest))) for r in reach]` | math.log2 returns a bare float |
| R1 | `engine/tier5_gravitation/enclosure.py` | 108 | `return (worst + m * gamma(m) * 1.01) * UP` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/fields.py` | 279 | `return self.gm * (r - self.radius) / (r * self.radius)` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier5_gravitation/fields.py` | 287 | `return -(self.gm / r) * (1.0 - self.j2 * ratio * ratio * p2)  # A5.46: degree 2` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/fields.py` | 304 | `return central` | returns central, a name bound to a bare float |
| R1 | `engine/tier5_gravitation/fields.py` | 313 | `return central + bulge - pole` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/fields.py` | 346 | `return d * (1.0 / r) * (self.gm / (r * r))  # metric.direction(d), r measured once` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/fields.py` | 398 | `self.scale = math.exp(self.rate.value * time.value)  # A5.2: G0 exp(rate t)` | math.exp returns a bare float |
| R1 | `engine/tier5_gravitation/fields.py` | 442 | `return self._beyond(energy, r) * (1.0 / (self.power - 1))` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/fields.py` | 499 | `return d * (1.0 / r) * pull  # metric.direction(d), its length r measured once` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/fields.py` | 554 | `return 0.0 * x[0]` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/gravity.py` | 76 | `return 2.0 * PI * potential.sqrt(radius * radius * radius / (G * mass))` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 264 | `frequency = math.sqrt(math.sqrt(sum(s * s for row in slope for s in row)) / 2.0)` | math.sqrt returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 264 | `frequency = math.sqrt(math.sqrt(sum(s * s for row in slope for s in row)) / 2.0)` | math.sqrt returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 267 | `turning = math.hypot(*_times([slope[i * d + r] for r in range(d)], flat))` | math.hypot returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 275 | `size = math.hypot(*pair)` | math.hypot returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 279 | `change = math.hypot(*_times(block, relative))` | math.hypot returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 282 | `parts += math.hypot(*rest)` | math.hypot returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 313 | `block = math.sqrt(sum(slope[r][c] ** 2 for r in own for c in own))` | math.sqrt returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 314 | `pull = math.hypot(*pulls[i])` | math.hypot returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 317 | `r = math.sqrt(d + 3.0) * pull / block` | math.sqrt returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 327 | `e = math.sqrt(max(0.0, 1.0 - (r * r * vv - xv * xv) * inverse_a / gm))` | math.sqrt returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 328 | `if e > UNPROVEN_ECCENTRICITY and (1.0 - r * inverse_a) / e > math.cos(UNPROVEN_ANOMALY):` | math.cos returns a bare float |
| R1 | `engine/tier5_gravitation/integrators.py` | 563 | `return worst` | returns worst, a name bound to a bare float |
| R1 | `engine/tier5_gravitation/long_run.py` | 102 | `s = 1.0 / (r2 * math.sqrt(r2))` | math.sqrt returns a bare float |
| R1 | `engine/tier5_gravitation/long_run.py` | 155 | `potential -= self.gms[i] * self.gms[j] / math.sqrt(sum(c * c for c in d))` | math.sqrt returns a bare float |
| R1 | `engine/tier5_gravitation/long_run.py` | 156 | `return kinetic + potential` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/oblate.py` | 63 | `return angles.PI / 2.0 - asin(cos_i)` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/tides.py` | 75 | `return scale * ((power + 1) * u.dot(r) * u - r)` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/tides.py` | 98 | `return power * (power + 1) * k * offset * offset / (2.0 * _power_of(nearest, power + 2))` | returns arithmetic on a bare float |
| R1 | `engine/tier5_gravitation/tides.py` | 120 | `return (power + 1) * k * radius * radius / (2.0 * g * _power_of(distance, power + 1))` | returns arithmetic on a bare float |

#### `engine/tier6_rotation` (21)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier6_rotation/body.py` | 159 | `return self._inertia * self._omega * self._omega * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/closed_form.py` | 68 | `return theta0 + omega0 * t + alpha * t * t * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/closed_form_space.py` | 38 | `return max(a.upper, b.upper) - min(a.lower, b.lower)` | returns arithmetic on .upper, a float with no enclosure of its own |
| R1 | `engine/tier6_rotation/closed_form_space.py` | 82 | `return angles.PI * 2.0 / (p * agm(Quantity(1.0), k_prime))` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/closed_form_space.py` | 101 | `return angles.PI * 2.0 / (n * sqrt(gamma * 3.0))` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/closed_form_space.py` | 117 | `return -total * 1.5 * (c - a) / (c * spin) * angles.cos(angles.reduced(tilt))` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/frames.py` | 57 | `return place, velocity, acceleration` | returns acceleration, a name bound to a bare float |
| R1 | `engine/tier6_rotation/planet_frame.py` | 38 | `return c * u + s * POLE.cross(u) + ((1.0 - c) * POLE.dot(u)) * POLE` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/shapes.py` | 45 | `return checked_mass(mass, signs) * self.radius * self.radius * 0.5  # A2.2, as the universe has it` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier6_rotation/shapes.py` | 69 | `return checked_mass(mass, signs) * self.radius * self.radius * 2.0 / 5.0  # A2.2` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier6_rotation/shapes.py` | 90 | `return checked_mass(mass, signs) * self.radius * self.radius  # A2.2, as the universe has it` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier6_rotation/shapes.py` | 111 | `return checked_mass(mass, signs) * (w * w + h * h) / 12.0  # A2.2, as the universe has it` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/shapes.py` | 134 | `return checked_mass(mass, signs) * self.length * self.length * 0.25  # A2.2, as the universe has it` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/space.py` | 65 | `return (m * (b * b + c * c) / 5.0, m * (c * c + a * a) / 5.0, m * (a * a + b * b) / 5.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/space.py` | 212 | `return v + (2.0 * self.s) * twist + 2.0 * self.u.cross(twist)` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/space.py` | 319 | `return self._omega.dot(self.tensor.apply(self._omega)) * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/space.py` | 366 | `return (v[0] + 2.0 * (s * tx + uy * tz - uz * ty),` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/space.py` | 381 | `return (0.5 * dq[0], 0.5 * dq[1], 0.5 * dq[2], 0.5 * dq[3],` | returns arithmetic on a bare float |
| R1 | `engine/tier6_rotation/space.py` | 398 | `scale = 1.0 / math.sqrt(size)` | math.sqrt returns a bare float |
| R1 | `engine/tier6_rotation/space.py` | 409 | `k = 3.0 * gm / (r2 * r2 * math.sqrt(r2))` | math.sqrt returns a bare float |
| R1 | `engine/tier6_rotation/turning.py` | 95 | `return x1, v1, theta1, omega1` | returns x1, a name bound to a bare float |

#### `engine/tier7_collision` (15)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier7_collision/declared.py` | 332 | `return 2.0 * ends / line_length(manifold, bodies, i, j)` | returns arithmetic on a bare float |
| R1 | `engine/tier7_collision/declared.py` | 346 | `return length` | returns length, a name bound to a bare float |
| R1 | `engine/tier7_collision/impulse.py` | 81 | `return (1.0 + e) * push(closing) / k` | returns arithmetic on a bare float |
| R1 | `engine/tier7_collision/impulse.py` | 93 | `return 0.0 * u.dimension` | returns arithmetic on a bare float |
| R1 | `engine/tier7_collision/impulse.py` | 135 | `return arm` | returns arm, a name bound to a bare float |
| R1 | `engine/tier7_collision/impulse.py` | 136 | `return arm + shift  # A7.5 bent: the line moved by s, a couple on the pair` | returns arithmetic on a bare float |
| R1 | `engine/tier7_collision/narrow.py` | 34 | `near = math.hypot(*(max(0.0, c.lower, -c.upper) for c in gap))` | math.hypot returns a bare float |
| R1 | `engine/tier7_collision/narrow.py` | 35 | `far = math.hypot(*(max(abs(c.lower), abs(c.upper)) for c in gap))` | math.hypot returns a bare float |
| R1 | `engine/tier7_collision/outline.py` | 102 | `return shape_outline.centre - reach, shape_outline.centre + reach` | returns arithmetic on .centre, a float with no enclosure of its own |
| R1 | `engine/tier7_collision/restitution.py` | 37 | `return 1.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier7_collision/restitution.py` | 68 | `return self.unit.value * self.coefficient.value ** (1.0 / self.exponent.value)` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `engine/tier7_collision/restitution.py` | 113 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier7_collision/restitution.py` | 123 | `return 1.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier7_collision/rounding.py` | 33 | `return product` | returns product, a name bound to a bare float |
| R1 | `engine/tier7_collision/static.py` | 63 | `return 0.0 * RADIAN_PER_SECOND` | returns arithmetic on a bare float |

#### `engine/tier8_constraints` (33)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier8_constraints/constraint.py` | 308 | `return largest` | returns largest, a name bound to a bare float |
| R1 | `engine/tier8_constraints/contact.py` | 157 | `return (side * nominal(body.shape.radius)) * n` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier8_constraints/contact.py` | 165 | `return total + abs(rn.value) * body.omega.radius` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier8_constraints/correction.py` | 69 | `return total` | returns total, a name bound to a bare float |
| R1 | `engine/tier8_constraints/declared.py` | 168 | `return -row.e.value * c[j]` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `engine/tier8_constraints/declared.py` | 169 | `return 0.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier8_constraints/declared.py` | 492 | `return 0.5 * bound(a) * dt.lower * dt.lower * (1.0 - 2.0**-50)` | returns arithmetic on .lower, a float with no enclosure of its own |
| R1 | `engine/tier8_constraints/elliptic.py` | 44 | `return angles.PI / (2.0 * arithmetic_geometric_mean(one, modulus_complement))` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/friction.py` | 57 | `value = self.mu0 + self.b * math.log1p(rest / self.c)  # A8.24: mu0 + b ln(1 + t / c)` | math.log1p returns a bare float |
| R1 | `engine/tier8_constraints/friction.py` | 99 | `value = self.mu_inf - (self.mu_inf - self.mu0) * math.exp(-rest / self.tau)  # A8.24` | math.exp returns a bare float |
| R1 | `engine/tier8_constraints/friction.py` | 194 | `low = math.atan(max(static.lower, 0.0))` | math.atan returns a bare float |
| R1 | `engine/tier8_constraints/friction.py` | 195 | `high = math.atan(static.upper)` | math.atan returns a bare float |
| R1 | `engine/tier8_constraints/joints.py` | 387 | `return (-(k11.value * du[0] + k12.value * du[1]), -(k21.value * du[0] + k22.value * du[1]))` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `engine/tier8_constraints/joints.py` | 474 | `size = math.hypot(*centre)` | math.hypot returns a bare float |
| R1 | `engine/tier8_constraints/joints.py` | 477 | `return (1.0 / length(gap)) * gap` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/joints.py` | 489 | `return (1.0 / length(gap)) * gap` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 237 | `tau = math.sqrt(span / pull) if pull > 0.0 else 1.0` | math.sqrt returns a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 343 | `speed = sum(math.hypot(step.w_start[2 * e], step.w_start[2 * e + 1])` | math.hypot returns a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 344 | `+ math.hypot(start_v[2 * e], start_v[2 * e + 1]) for e in ends)  # fmt: skip` | math.hypot returns a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 345 | `dv = sum(math.hypot(change[2 * e], change[2 * e + 1]) for e in ends)` | math.hypot returns a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 369 | `delta = sum(math.hypot(reach[2 * e], reach[2 * e + 1]) for e, _ in ends)` | math.hypot returns a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 370 | `moving = sum(math.hypot(reach[k2 + 2 * e], reach[k2 + 2 * e + 1]) for e, _ in ends)` | math.hypot returns a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 375 | `relative = math.hypot(*[sum(s * w[2 * e + i] for e, s in ends) for i in (0, 1)])` | math.hypot returns a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 386 | `order = sorted(range(m), key=lambda j: -math.sqrt(sum(b[i][j] ** 2 for i in range(n))) * r[j])` | math.sqrt returns a bare float |
| R1 | `engine/tier8_constraints/lohner.py` | 391 | `norm = math.sqrt(sum(v * v for v in x))` | math.sqrt returns a bare float |
| R1 | `engine/tier8_constraints/pendulum.py` | 25 | `return 2.0 * angles.PI * sqrt(inertia_about_pin / (mass * g * arm)) / _mean(amplitude)` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/pendulum.py` | 30 | `return 2.0 * angles.PI * sqrt(length / g)` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/pendulum.py` | 43 | `return k2 * 0.25, k2 / (4.0 * (1.0 - k2))` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/pendulum.py` | 50 | `return amplitude * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/within.py` | 36 | `return 0.5 * dt * ((self.speed + self.change) + offset * (self.spin + self.turn))` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/within.py` | 44 | `return 0.5 * dt * (self.change + offset * self.turn)` | returns arithmetic on a bare float |
| R1 | `engine/tier8_constraints/within.py` | 114 | `return 0.0, arms` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier8_constraints/within.py` | 125 | `return 2.0 * shift / room` | returns arithmetic on a bare float |

#### `engine/tier9_oscillation` (31)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `engine/tier9_oscillation/air_drag.py` | 84 | `return 0.5 * self.density * self.drag_coefficient * self.area` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/air_drag.py` | 120 | `return start * time, 0.5 * start * time * time` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/air_drag.py` | 125 | `return speed, terminal * terminal / start * log_cosh` | returns speed, a name bound to a bare float |
| R1 | `engine/tier9_oscillation/chain.py` | 39 | `return sqrt(stiffness / mass) * 2.0` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/chain.py` | 120 | `return qa * qa * 0.125` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/closed_form.py` | 108 | `return x, v` | returns x, a name bound to a bare float |
| R1 | `engine/tier9_oscillation/closed_form.py` | 119 | `return force_per_mass * (detuning / size), force_per_mass * (friction / size)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/closed_form.py` | 143 | `return free_x + rate * t * s, free_v + rate * (s + omega0 * t * c)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/closed_form.py` | 148 | `return force / (mass * omega0 * 2.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/closed_form.py` | 153 | `return force * 2.0 / (mass * abs(omega0 * omega0 - drive * drive))` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/closed_form.py` | 197 | `return 1.0 / arithmetic_geometric_mean(Quantity(1.0), cos(reduced(amplitude * 0.5)))` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/closed_form.py` | 204 | `return 1.0 / arithmetic_geometric_mean(Quantity(1.0), cos(reduced(twist)))` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/closed_form.py` | 215 | `return complete_elliptic_k(kappa) * 4.0 / sqrt(whole)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/elliptic.py` | 37 | `return PI / (2.0 * arithmetic_geometric_mean(Quantity(1.0), sqrt(1.0 - k * k)))` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/elliptic.py` | 46 | `return 1.0 / arithmetic_geometric_mean(Quantity(1.0), cosine)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/functions.py` | 20 | `_SQRT_HALF = math.sqrt(0.5)` | math.sqrt returns a bare float |
| R1 | `engine/tier9_oscillation/linear.py` | 51 | `return u1, middle + a1 * half` | returns u1, a name bound to a bare float |
| R1 | `engine/tier9_oscillation/linear.py` | 85 | `return grow * t * s, grow * (s + self.omega0 * t * c)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/linear.py` | 119 | `return 1.0` | returns a float literal, a number with no enclosure |
| R1 | `engine/tier9_oscillation/rigid_limit.py` | 41 | `return abs(acceleration) * crossing * crossing * (2.0 / 3.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/spring.py` | 71 | `return found` | returns found, a name bound to a bare float |
| R1 | `engine/tier9_oscillation/spring.py` | 161 | `return separation * (self.push(length) / length * -1.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/spring.py` | 170 | `return self.modulus * sqrt(self.radius * compression) * compression * (4.0 / 3.0)` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `engine/tier9_oscillation/spring.py` | 174 | `return self.stiffness * compression * compression * 0.5` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/spring.py` | 176 | `return found * (8.0 / 15.0)` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/stepping.py` | 30 | `return 2**order / (2**order - 1.0) + 1.0` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/string.py` | 117 | `self.radius = math.sqrt(2.0 * (last + 1)) * (n * self._sum - self._weighted) * (1 + 1e-12)` | math.sqrt returns a bare float |
| R1 | `engine/tier9_oscillation/string.py` | 150 | `return 0.5 * mu * ds * moving + 0.5 * mu * c * c * stretched / ds` | returns arithmetic on a bare float |
| R1 | `engine/tier9_oscillation/string.py` | 157 | `2.0 / n_cells * sum(self.u[j] * math.sin(n * math.pi * j / n_cells)` | math.sin returns a bare float |
| R1 | `engine/tier9_oscillation/system.py` | 160 | `return total` | returns total, a name bound to a bare float |
| R1 | `engine/tier9_oscillation/system.py` | 195 | `return place * (1.0 / mass), momentum * (1.0 / mass)` | returns arithmetic on a bare float |

#### `simulation` (217)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `simulation/bodies_in_space.py` | 66 | `c, s = r * math.cos(u), r * math.sin(u)` | math.cos returns a bare float |
| R1 | `simulation/bodies_in_space.py` | 66 | `c, s = r * math.cos(u), r * math.sin(u)` | math.sin returns a bare float |
| R1 | `simulation/bodies_in_space.py` | 72 | `return self.radius * (angles.cos(u) * X + angles.sin(u) * self.normal_in_plane)` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `simulation/bodies_in_space.py` | 186 | `size = math.sqrt(sum(c * c for c in v))` | math.sqrt returns a bare float |
| R1 | `simulation/bodies_in_space.py` | 207 | `angle = math.atan2(_dot(a, side), _dot(a, ref))` | math.atan2 returns a bare float |
| R1 | `simulation/bodies_in_space.py` | 229 | `columns.append([math.sin(w * t) for t in times])` | math.sin returns a bare float |
| R1 | `simulation/bodies_in_space.py` | 230 | `columns.append([math.cos(w * t) for t in times])` | math.cos returns a bare float |
| R1 | `simulation/bodies_in_space.py` | 253 | `out.append(math.atan2(_dot(a, across), _dot(a, _unit(line))))` | math.atan2 returns a bare float |
| R1 | `simulation/bodies_in_space.py` | 272 | `tilt = Quantity(math.acos(q.s.value) * 2.0)` | math.acos returns a bare float |
| R1 | `simulation/charge_drawing.py` | 131 | `[x[0] + radius * math.cos(phase + 2.0 * math.pi * k / count),` | math.cos returns a bare float |
| R1 | `simulation/charge_drawing.py` | 132 | `x[1] + radius * math.sin(phase + 2.0 * math.pi * k / count)]  # fmt: skip` | math.sin returns a bare float |
| R1 | `simulation/charge_drawing.py` | 135 | `golden = math.pi * (3.0 - math.sqrt(5.0))` | math.sqrt returns a bare float |
| R1 | `simulation/charge_drawing.py` | 139 | `ring = math.sqrt(max(0.0, 1.0 - z * z))` | math.sqrt returns a bare float |
| R1 | `simulation/charge_drawing.py` | 140 | `found.append([x[0] + radius * ring * math.cos(golden * k),` | math.cos returns a bare float |
| R1 | `simulation/charge_drawing.py` | 141 | `x[1] + radius * ring * math.sin(golden * k), x[2] + radius * z])  # fmt: skip` | math.sin returns a bare float |
| R1 | `simulation/charge_drawing.py` | 216 | `size = math.sqrt(sum(c * c for c in field))` | math.sqrt returns a bare float |
| R1 | `simulation/charge_drawing.py` | 240 | `length = math.sqrt(sum(c * c for c in span))` | math.sqrt returns a bare float |
| R1 | `simulation/charge_drawing.py` | 274 | `size = math.sqrt(sum(c * c for c in v))` | math.sqrt returns a bare float |
| R1 | `simulation/charge_readings.py` | 83 | `size = math.sqrt(sum(p * p for p in parts))` | math.sqrt returns a bare float |
| R1 | `simulation/charge_readings.py` | 202 | `return beta * beta / (1.0 + sqrt(1.0 - beta * beta))` | returns arithmetic on a bare float |
| R1 | `simulation/charges.py` | 64 | `return (MU0 / (4.0 * PI) * self.strength / (r * r * r)) * d` | returns arithmetic on a bare float |
| R1 | `simulation/charges.py` | 199 | `return total` | returns total, a name bound to a bare float |
| R1 | `simulation/charges.py` | 206 | `return total` | returns total, a name bound to a bare float |
| R1 | `simulation/charges.py` | 276 | `return terminal + (v - terminal) * functions.exp(-zeta * dt / m)` | returns arithmetic on a bare float |
| R1 | `simulation/charges.py` | 280 | `return before + kick` | returns arithmetic on a bare float |
| R1 | `simulation/charges.py` | 284 | `return before + lorentz.magnetic_part(middle, s) + kick` | returns arithmetic on a bare float |
| R1 | `simulation/charges.py` | 400 | `return (e + q * lorentz.magnetic_part(velocity, b) + other) * (1.0 / obj.mass)` | returns arithmetic on a bare float |
| R1 | `simulation/constraints.py` | 708 | `return kind, acceleration, 1.0 + mu.upper` | returns arithmetic on .upper, a float with no enclosure of its own |
| R1 | `simulation/contacts.py` | 332 | `return Vector.zero(2, METRE_PER_SECOND_SQUARED), 0.0 * RADIAN_PER_SECOND_SQUARED` | returns arithmetic on a bare float |
| R1 | `simulation/contacts.py` | 394 | `return e.least(), 1.0` | returns a float literal, a number with no enclosure |
| R1 | `simulation/counted.py` | 73 | `return math.log(self.model.multiplicity())` | math.log returns a bare float |
| R1 | `simulation/counted.py` | 95 | `return math.log(self.model.multiplicity())` | math.log returns a bare float |
| R1 | `simulation/counted.py` | 121 | `return math.log(math.comb(self.sites, black))` | math.log returns a bare float |
| R1 | `simulation/data.py` | 104 | `residuals = [math.log(r.value / p.value) for r, p in zip(readings, predictions)]` | math.log returns a bare float |
| R1 | `simulation/data.py` | 105 | `share = math.sqrt(sum(r * r for r in residuals) / (len(readings) - fitted))` | math.sqrt returns a bare float |
| R1 | `simulation/demon.py` | 113 | `out = {"turns": len(turns), "kT ln 2": system.kt * math.log(2.0)}` | math.log returns a bare float |
| R1 | `simulation/demon.py` | 118 | `spread = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))` | math.sqrt returns a bare float |
| R1 | `simulation/demon.py` | 119 | `out[key] = (mean, spread / math.sqrt(len(values)))` | math.sqrt returns a bare float |
| R1 | `simulation/demon.py` | 123 | `spread = math.sqrt(math.fsum((v - mean) ** 2 for v in net) / (len(net) - 1))` | math.sqrt returns a bare float |
| R1 | `simulation/demon.py` | 124 | `out["net"] = (mean, spread / math.sqrt(len(net)))` | math.sqrt returns a bare float |
| R1 | `simulation/einstein.py` | 93 | `[draws.gauss(0.0, math.sqrt(k_t / heavy_mass)) for _ in self.size])` | math.sqrt returns a bare float |
| R1 | `simulation/einstein.py` | 96 | `[draws.gauss(0.0, math.sqrt(k_t / light_mass)) for _ in self.size])` | math.sqrt returns a bare float |
| R1 | `simulation/einstein.py` | 137 | `return (self.duration / 3.0, self.duration)` | returns arithmetic on a bare float |
| R1 | `simulation/engines.py` | 53 | `dwell = DWELL * self.size_to.value / math.sqrt(k * self.cold.value / self.mass)` | math.sqrt returns a bare float |
| R1 | `simulation/fields_that_move.py` | 52 | `return self.amplitude * math.sin(self.omega * t + self.phase)` | math.sin returns a bare float |
| R1 | `simulation/fields_that_move.py` | 54 | `return self.amplitude * math.exp(-(((t - self.delay) / self.width) ** 2))` | math.exp returns a bare float |
| R1 | `simulation/fields_that_move.py` | 390 | `found.append(grid.speed * source.width / math.sqrt(2.0) / grid.cell)` | math.sqrt returns a bare float |
| R1 | `simulation/fields_that_move.py` | 454 | `(math.hypot(v[2], v[3]) for v in vectors), default=0.0` | math.hypot returns a bare float |
| R1 | `simulation/fields_that_move.py` | 498 | `return amplitude * math.exp(-r2 / (2.0 * width * width))` | math.exp returns a bare float |
| R1 | `simulation/gas_readings.py` | 70 | `error = math.sqrt(math.fsum(w.error**2 for w in walls.values())) / len(walls)` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 82 | `widened = math.hypot(z_error, unshifted - predicted)  # A12.35: the shift, an estimate` | math.hypot returns a bare float |
| R1 | `simulation/gas_readings.py` | 110 | `spread = math.hypot(error, k_t * (model + eta * slope) * density_error)` | math.hypot returns a bare float |
| R1 | `simulation/gas_readings.py` | 127 | `found = [math.sqrt(sum(c * c for c in v)) for _, vs in gas.snapshots for v in vs]` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 158 | `found = [math.sqrt(sum(c * c for c in v)) for v in gas.engine.velocities_inside()]` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 163 | `top = 3.5 * math.sqrt(gas.axes * k * kelvin / m)  # 3.5 root-mean-square speeds` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 181 | `curve.append({"speed": v, "count": n, "low": max(0.0, n - math.sqrt(n)),` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 182 | `"high": n + math.sqrt(n)})  # fmt: skip` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 186 | `"edges": edges, "counts": counts, "errors": [math.sqrt(n) for n in counts],` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 229 | `return [gas.mass.value] * gas.count` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `simulation/gas_readings.py` | 281 | `speed = math.sqrt(sum(c * c for c in velocity))` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 413 | `speeds = [math.sqrt(sum(x * x for x in v)) for v in gas.engine.velocities_inside()]` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 418 | `share = math.exp(-0.5 * rest)` | math.exp returns a bare float |
| R1 | `simulation/gas_readings.py` | 421 | `share = math.erfc(math.sqrt(x)) + 2.0 * math.sqrt(x / math.pi) * math.exp(-x)` | math.erfc returns a bare float |
| R1 | `simulation/gas_readings.py` | 421 | `share = math.erfc(math.sqrt(x)) + 2.0 * math.sqrt(x / math.pi) * math.exp(-x)` | math.exp returns a bare float |
| R1 | `simulation/gas_readings.py` | 421 | `share = math.erfc(math.sqrt(x)) + 2.0 * math.sqrt(x / math.pi) * math.exp(-x)` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 421 | `share = math.erfc(math.sqrt(x)) + 2.0 * math.sqrt(x / math.pi) * math.exp(-x)` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 424 | `spread = math.sqrt(count * share * (1.0 - share))` | math.sqrt returns a bare float |
| R1 | `simulation/gas_readings.py` | 438 | `return hot, cold, 0.5 * (t_hot + t_cold)` | returns arithmetic on a bare float |
| R1 | `simulation/gases.py` | 71 | `scale = math.sqrt(wanted / total)` | math.sqrt returns a bare float |
| R1 | `simulation/gases.py` | 143 | `"rms": math.sqrt(math.fsum(g * g for g in gaps) / len(gaps)),` | math.sqrt returns a bare float |
| R1 | `simulation/gases.py` | 238 | `return [math.sqrt(k_t / m) * p for p in parts]` | math.sqrt returns a bare float |
| R1 | `simulation/gases.py` | 239 | `speed = math.sqrt(gas.axes * k_t / m)` | math.sqrt returns a bare float |
| R1 | `simulation/gases.py` | 240 | `length = math.sqrt(sum(p * p for p in parts))` | math.sqrt returns a bare float |
| R1 | `simulation/induction.py` | 84 | `return 0.5 * self.inductance * self.current * self.current` | returns arithmetic on a bare float |
| R1 | `simulation/induction.py` | 421 | `return total` | returns total, a name bound to a bare float |
| R1 | `simulation/lagrangian_systems.py` | 606 | `return {"e": (e[0], e[1]), "size": math.hypot(e[0], e[1]),` | math.hypot returns a bare float |
| R1 | `simulation/lagrangian_systems.py` | 607 | `"angle": math.degrees(math.atan2(e[1], e[0]))}  # fmt: skip` | math.atan2 returns a bare float |
| R1 | `simulation/lagrangian_systems.py` | 649 | `return float(found[0]), float(found[1])` | returns float(...), a number with no enclosure |
| R1 | `simulation/lagrangian_systems.py` | 659 | `moved = math.hypot(now[0] - record.e_start[0], now[1] - record.e_start[1])` | math.hypot returns a bare float |
| R1 | `simulation/lagrangian_systems.py` | 660 | `estimate = math.hypot(now[0] - half[0], now[1] - half[1]) * 2.0**order / (2.0**order - 1.0)` | math.hypot returns a bare float |
| R1 | `simulation/neptune.py` | 43 | `return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524.5` | returns arithmetic on a bare float |
| R1 | `simulation/neptune.py` | 59 | `step = (big_e - e * math.sin(big_e) - mean_anomaly) / (1.0 - e * math.cos(big_e))` | math.cos returns a bare float |
| R1 | `simulation/neptune.py` | 59 | `step = (big_e - e * math.sin(big_e) - mean_anomaly) / (1.0 - e * math.cos(big_e))` | math.sin returns a bare float |
| R1 | `simulation/neptune.py` | 63 | `return big_e` | returns big_e, a name bound to a bare float |
| R1 | `simulation/neptune.py` | 72 | `n = math.sqrt(mu / a**3)` | math.sqrt returns a bare float |
| R1 | `simulation/neptune.py` | 74 | `r = a * (1.0 - e * math.cos(big_e))` | math.cos returns a bare float |
| R1 | `simulation/neptune.py` | 75 | `nu = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(big_e / 2), math.sqrt(1 - e) * math.cos(big_e / 2))` | math.atan2 returns a bare float |
| R1 | `simulation/neptune.py` | 75 | `nu = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(big_e / 2), math.sqrt(1 - e) * math.cos(big_e / 2))` | math.cos returns a bare float |
| R1 | `simulation/neptune.py` | 75 | `nu = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(big_e / 2), math.sqrt(1 - e) * math.cos(big_e / 2))` | math.sin returns a bare float |
| R1 | `simulation/neptune.py` | 75 | `nu = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(big_e / 2), math.sqrt(1 - e) * math.cos(big_e / 2))` | math.sqrt returns a bare float |
| R1 | `simulation/neptune.py` | 75 | `nu = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(big_e / 2), math.sqrt(1 - e) * math.cos(big_e / 2))` | math.sqrt returns a bare float |
| R1 | `simulation/neptune.py` | 78 | `vr, vt = math.sqrt(mu / p) * e * math.sin(nu), math.sqrt(mu / p) * (1 + e * math.cos(nu))` | math.cos returns a bare float |
| R1 | `simulation/neptune.py` | 78 | `vr, vt = math.sqrt(mu / p) * e * math.sin(nu), math.sqrt(mu / p) * (1 + e * math.cos(nu))` | math.sin returns a bare float |
| R1 | `simulation/neptune.py` | 78 | `vr, vt = math.sqrt(mu / p) * e * math.sin(nu), math.sqrt(mu / p) * (1 + e * math.cos(nu))` | math.sqrt returns a bare float |
| R1 | `simulation/neptune.py` | 78 | `vr, vt = math.sqrt(mu / p) * e * math.sin(nu), math.sqrt(mu / p) * (1 + e * math.cos(nu))` | math.sqrt returns a bare float |
| R1 | `simulation/neptune.py` | 79 | `c, s = math.cos(lam), math.sin(lam)` | math.cos returns a bare float |
| R1 | `simulation/neptune.py` | 79 | `c, s = math.cos(lam), math.sin(lam)` | math.sin returns a bare float |
| R1 | `simulation/neptune.py` | 96 | `return a, float(el["e"]), varpi, mean, neptune.mass_over_sun(name), jd` | returns a, a name bound to a bare float |
| R1 | `simulation/neptune.py` | 109 | `lon = math.degrees(math.atan2(x[1], x[0])) % 360.0` | math.atan2 returns a bare float |
| R1 | `simulation/neptune.py` | 110 | `return (lon + predictions.precession_in_longitude(jd)) % 360.0, math.hypot(x[0], x[1]) / AU` | math.hypot returns a bare float |
| R1 | `simulation/neptune.py` | 110 | `return (lon + predictions.precession_in_longitude(jd)) % 360.0, math.hypot(x[0], x[1]) / AU` | returns arithmetic on a bare float |
| R1 | `simulation/neptune.py` | 198 | `found = (math.degrees(math.atan2(d[1], d[0])) % 360.0, math.sqrt(sum(c * c for c in d)) / AU)` | math.atan2 returns a bare float |
| R1 | `simulation/neptune.py` | 198 | `found = (math.degrees(math.atan2(d[1], d[0])) % 360.0, math.sqrt(sum(c * c for c in d)) / AU)` | math.sqrt returns a bare float |
| R1 | `simulation/neptune.py` | 268 | `return float(horizons.rows("b8_galle.txt")[0][0])` | returns float(...), a number with no enclosure |
| R1 | `simulation/neptune.py` | 288 | `e = math.hypot(p[8], p[9])` | math.hypot returns a bare float |
| R1 | `simulation/neptune.py` | 289 | `return (a, e, math.atan2(p[8], p[9]), p[7], p[6] * 1e16 / sun_gm(), END)` | math.atan2 returns a bare float |
| R1 | `simulation/neptune.py` | 289 | `return (a, e, math.atan2(p[8], p[9]), p[7], p[6] * 1e16 / sun_gm(), END)` | returns e, a name bound to a bare float |
| R1 | `simulation/neptune.py` | 307 | `guess = [0.0] * 6 + [1.0, math.radians(lon0), e0 * math.sin(varpi0), e0 * math.cos(varpi0)]` | math.cos returns a bare float |
| R1 | `simulation/neptune.py` | 307 | `guess = [0.0] * 6 + [1.0, math.radians(lon0), e0 * math.sin(varpi0), e0 * math.cos(varpi0)]` | math.sin returns a bare float |
| R1 | `simulation/neptune.py` | 342 | `return 360.0 * (a_true_au**-1.5 - a_fit_au**-1.5) * years` | returns arithmetic on a bare float |
| R1 | `simulation/neptune.py` | 404 | `length = math.sqrt(sum(c * c for c in line))` | math.sqrt returns a bare float |
| R1 | `simulation/neptune.py` | 408 | `t = -along + math.sqrt(along * along - sum(c * c for c in e) + rho * rho)` | math.sqrt returns a bare float |
| R1 | `simulation/neptune.py` | 411 | `return (lon + predictions.precession_in_longitude(float(jd))) % 360.0` | returns arithmetic on a bare float |
| R1 | `simulation/optics.py` | 200 | `return [(x + r * math.cos(k * turn), y + r * math.sin(k * turn)) for k in range(count + 1)]` | math.cos returns a bare float |
| R1 | `simulation/optics.py` | 200 | `return [(x + r * math.cos(k * turn), y + r * math.sin(k * turn)) for k in range(count + 1)]` | math.sin returns a bare float |
| R1 | `simulation/optics_readings.py` | 96 | `row["heading"] = math.atan2(heading[1].value, heading[0].value) * DEGREE` | math.atan2 returns a bare float |
| R1 | `simulation/optics_readings.py` | 98 | `math.atan2(b[1].value - a[1].value, b[0].value - a[0].value) * DEGREE` | math.atan2 returns a bare float |
| R1 | `simulation/oscillator.py` | 261 | `return centre + residual / effective, centre, effective, (gm, radius)` | returns arithmetic on a bare float |
| R1 | `simulation/phase_patch.py` | 124 | `dp = mass * math.sqrt(k / mass) * dx if k > 0.0 else 0.01` | math.sqrt returns a bare float |
| R1 | `simulation/phase_patch.py` | 149 | `return total` | returns total, a name bound to a bare float |
| R1 | `simulation/phase_patch.py` | 161 | `size = math.sqrt(sum(c.value * c.value for c in others.components))` | math.sqrt returns a bare float |
| R1 | `simulation/phase_patch.py` | 237 | `return 0.5 * abs(total)` | returns arithmetic on a bare float |
| R1 | `simulation/phase_patch.py` | 254 | `return 1.0 + theta**2` | returns arithmetic on a bare float |
| R1 | `simulation/phase_patch.py` | 256 | `return 1.0 - theta**6 / 72.0 + theta**8 / 576.0` | returns arithmetic on a bare float |
| R1 | `simulation/phase_patch.py` | 257 | `return 1.0` | returns a float literal, a number with no enclosure |
| R1 | `simulation/phase_patch.py` | 298 | `omega = math.sqrt(k / mass) if k > 0.0 else None` | math.sqrt returns a bare float |
| R1 | `simulation/phase_patch.py` | 349 | `reach, top = math.sqrt(2.0 * energy / k), math.sqrt(2.0 * mass * energy)` | math.sqrt returns a bare float |
| R1 | `simulation/phase_patch.py` | 349 | `reach, top = math.sqrt(2.0 * energy / k), math.sqrt(2.0 * mass * energy)` | math.sqrt returns a bare float |
| R1 | `simulation/phase_patch.py` | 351 | `(balance + reach * math.cos(2.0 * math.pi * i / count),` | math.cos returns a bare float |
| R1 | `simulation/phase_patch.py` | 352 | `top * math.sin(2.0 * math.pi * i / count))` | math.sin returns a bare float |
| R1 | `simulation/piston_readings.py` | 152 | `error = math.sqrt((g - 1) / g * math.fsum((x - centre) ** 2 for x in leave))` | math.sqrt returns a bare float |
| R1 | `simulation/piston_readings.py` | 180 | `"isothermal c": math.sqrt(k * kelvin / m * slope)}  # fmt: skip` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 75 | `r = math.sqrt(sum(c * c for c in d))` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 79 | `return 2.0 * math.pi * math.sqrt(a**3 / gm) / DAY, a` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 79 | `return 2.0 * math.pi * math.sqrt(a**3 / gm) / DAY, a` | returns arithmetic on a bare float |
| R1 | `simulation/predictions.py` | 151 | `return math.atan2(d[1], d[0]) % (2 * math.pi), math.atan2(d[2], math.hypot(d[0], d[1]))` | math.atan2 returns a bare float |
| R1 | `simulation/predictions.py` | 151 | `return math.atan2(d[1], d[0]) % (2 * math.pi), math.atan2(d[2], math.hypot(d[0], d[1]))` | math.atan2 returns a bare float |
| R1 | `simulation/predictions.py` | 151 | `return math.atan2(d[1], d[0]) % (2 * math.pi), math.atan2(d[2], math.hypot(d[0], d[1]))` | math.hypot returns a bare float |
| R1 | `simulation/predictions.py` | 189 | `speed = math.sqrt(run.gms[0] / radius)  # a circle: v^2 / r = G M / r^2` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 193 | `run.x.append([sun_x[0] + radius * math.cos(longitude),` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 194 | `sun_x[1] + radius * math.sin(longitude), sun_x[2]])  # fmt: skip` | math.sin returns a bare float |
| R1 | `simulation/predictions.py` | 195 | `run.v.append([sun_v[0] - speed * math.sin(longitude),` | math.sin returns a bare float |
| R1 | `simulation/predictions.py` | 196 | `sun_v[1] + speed * math.cos(longitude), sun_v[2]])  # fmt: skip` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 247 | `found = (*ecliptic_direction(d), math.sqrt(sum(c * c for c in d)))` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 258 | `rows.append((jd, dlon * math.cos(lat_sky) / ARCSEC, (lat_sky - lat) / ARCSEC))` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 307 | `return math.sqrt(sum(v * v for v in values) / len(values))` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 319 | `return (5028.796195 * t + 1.1054348 * t * t) / 3600.0` | returns arithmetic on a bare float |
| R1 | `simulation/predictions.py` | 416 | `return float(jd), lon, lon + precession_in_longitude(float(jd))` | returns float(...), a number with no enclosure |
| R1 | `simulation/predictions.py` | 453 | `r = math.sqrt(sum(c * c for c in d))` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 457 | `node = math.atan2(n[1], n[0])` | math.atan2 returns a bare float |
| R1 | `simulation/predictions.py` | 459 | `math.sqrt(sum(c * c for c in n)) * math.sqrt(sum(c * c for c in e))` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 459 | `math.sqrt(sum(c * c for c in n)) * math.sqrt(sum(c * c for c in e))` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 461 | `omega = math.acos(max(-1.0, min(1.0, cos_w)))` | math.acos returns a bare float |
| R1 | `simulation/predictions.py` | 464 | `return node + omega` | returns arithmetic on a bare float |
| R1 | `simulation/predictions.py` | 540 | `return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + noon - 1524.5` | returns arithmetic on a bare float |
| R1 | `simulation/predictions.py` | 556 | `n = math.sqrt(gm / a**3)` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 560 | `big_e -= (big_e - e * math.sin(big_e) - mean) / (1.0 - e * math.cos(big_e))` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 560 | `big_e -= (big_e - e * math.sin(big_e) - mean) / (1.0 - e * math.cos(big_e))` | math.sin returns a bare float |
| R1 | `simulation/predictions.py` | 561 | `b = a * math.sqrt(1.0 - e * e)` | math.sqrt returns a bare float |
| R1 | `simulation/predictions.py` | 562 | `r = a * (1.0 - e * math.cos(big_e))` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 564 | `xo, yo = a * (math.cos(big_e) - e), b * math.sin(big_e)` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 564 | `xo, yo = a * (math.cos(big_e) - e), b * math.sin(big_e)` | math.sin returns a bare float |
| R1 | `simulation/predictions.py` | 565 | `vxo, vyo = -a * math.sin(big_e) * rate, b * math.cos(big_e) * rate` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 565 | `vxo, vyo = -a * math.sin(big_e) * rate, b * math.cos(big_e) * rate` | math.sin returns a bare float |
| R1 | `simulation/predictions.py` | 566 | `co, so = math.cos(node), math.sin(node)` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 566 | `co, so = math.cos(node), math.sin(node)` | math.sin returns a bare float |
| R1 | `simulation/predictions.py` | 567 | `ci, si = math.cos(inclination), math.sin(inclination)` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 567 | `ci, si = math.cos(inclination), math.sin(inclination)` | math.sin returns a bare float |
| R1 | `simulation/predictions.py` | 568 | `cw, sw = math.cos(perihelion_arg), math.sin(perihelion_arg)` | math.cos returns a bare float |
| R1 | `simulation/predictions.py` | 568 | `cw, sw = math.cos(perihelion_arg), math.sin(perihelion_arg)` | math.sin returns a bare float |
| R1 | `simulation/predictions.py` | 593 | `return q, 1.0 - q / a, math.radians(180.0 - HALLEY_INCLINATION_DEG), node, argument` | returns arithmetic on a bare float |
| R1 | `simulation/predictions.py` | 606 | `return q, 1.0 - q / (a_au * AU), inclination, node, argument` | returns arithmetic on a bare float |
| R1 | `simulation/predictions.py` | 669 | `return float(HALLEY_TP_JD) - earlier[0] / DAY` | returns arithmetic on a bare float |
| R1 | `simulation/predictions.py` | 683 | `return a_au, tries` | returns a_au, a name bound to a bare float |
| R1 | `simulation/predictions.py` | 762 | `return float(HALLEY_EPOCH) - [t for t in times if t > 0.5 * CLAIRAUT_BACK_DAYS * DAY][0] / DAY` | returns arithmetic on a bare float |
| R1 | `simulation/predictions.py` | 878 | `"sigma_days": math.sqrt(sum(m * m for m in from_1607)),  # A5.31: in quadrature` | math.sqrt returns a bare float |
| R1 | `simulation/propagation.py` | 94 | `return total * (1.0 / mass)` | returns arithmetic on a bare float |
| R1 | `simulation/propagation.py` | 180 | `speed = chain["spacing"].value * math.sqrt(` | math.sqrt returns a bare float |
| R1 | `simulation/readings.py` | 2016 | `half = None if static is None else math.degrees(math.atan(static.value))` | math.atan returns a bare float |
| R1 | `simulation/relativity.py` | 214 | `return (1.0 / p.gamma) * (alpha - (alpha.dot(v) / (self.c * self.c)) * v)` | returns arithmetic on a bare float |
| R1 | `simulation/relativity.py` | 375 | `return sure` | returns sure, a name bound to a bare float |
| R1 | `simulation/relativity.py` | 558 | `return gm * (1.0 / r_reference - 1.0 / r_clock) / (c * c)` | returns arithmetic on a bare float |
| R1 | `simulation/rigidity.py` | 34 | `bound = found.sigma.value * math.sqrt(3.0)` | math.sqrt returns a bare float |
| R1 | `simulation/rigidity.py` | 42 | `return shape.radius * 2.0` | returns arithmetic on .radius, a float with no enclosure of its own |
| R1 | `simulation/rockets.py` | 76 | `return (1.0 / size) * direction` | returns arithmetic on a bare float |
| R1 | `simulation/rockets.py` | 331 | `return x, v` | returns x, a name bound to a bare float |
| R1 | `simulation/scene.py` | 2797 | `return toward * (reach / (r * r * r))` | returns arithmetic on a bare float |
| R1 | `simulation/system_readings.py` | 255 | `"thermal speed": math.sqrt(k * system.cold.value / system.mass),` | math.sqrt returns a bare float |
| R1 | `simulation/system_readings.py` | 277 | `error = math.sqrt(montecarlo.variance(efficiencies, mean) / len(efficiencies))` | math.sqrt returns a bare float |
| R1 | `simulation/system_readings.py` | 332 | `spread = math.sqrt(boltzmann * temperature / mass)` | math.sqrt returns a bare float |
| R1 | `simulation/system_readings.py` | 341 | `return 0.5 * (1.0 + math.erf(x / (spread * math.sqrt(2.0))))` | math.erf returns a bare float |
| R1 | `simulation/system_readings.py` | 341 | `return 0.5 * (1.0 + math.erf(x / (spread * math.sqrt(2.0))))` | math.sqrt returns a bare float |
| R1 | `simulation/system_readings.py` | 341 | `return 0.5 * (1.0 + math.erf(x / (spread * math.sqrt(2.0))))` | returns arithmetic on a bare float |
| R1 | `simulation/system_readings.py` | 487 | `"ln of all arrangements": math.log(total),` | math.log returns a bare float |
| R1 | `simulation/system_readings.py` | 489 | `"ln of its arrangements": math.log(peak[1]),` | math.log returns a bare float |
| R1 | `simulation/system_readings.py` | 509 | `"spread": math.sqrt(n) / 2,` | math.sqrt returns a bare float |
| R1 | `simulation/system_readings.py` | 515 | `exact["spread of the second half"] = math.sqrt(montecarlo.variance(half))` | math.sqrt returns a bare float |
| R1 | `simulation/system_readings.py` | 762 | `width = 0.25 * math.sqrt(axes) * spread` | math.sqrt returns a bare float |
| R1 | `simulation/system_readings.py` | 764 | `lengths = [math.sqrt(math.fsum(c * c for c in d)) for d in displacements]` | math.sqrt returns a bare float |
| R1 | `simulation/transport_readings.py` | 49 | `"kappa theory": c_theory * math.sqrt(reference) / UNIT,` | math.sqrt returns a bare float |
| R1 | `simulation/transport_readings.py` | 85 | `errors = [math.sqrt(s["temperature"]) * s["error"] for s in inner]` | math.sqrt returns a bare float |
| R1 | `simulation/transport_readings.py` | 89 | `c_error = abs(c_found) * math.hypot(flux_error / flux, slope_error / slope)` | math.hypot returns a bare float |
| R1 | `simulation/transport_readings.py` | 91 | `c_found * math.sqrt(reference) / UNIT,` | math.sqrt returns a bare float |
| R1 | `simulation/transport_readings.py` | 92 | `c_error * math.sqrt(reference) / UNIT,` | math.sqrt returns a bare float |
| R1 | `simulation/wave_bench.py` | 153 | `span = (0.0, math.sqrt(2.0 * radius.value * 0.5 * count * max(w.value for w in waves)))` | math.sqrt returns a bare float |
| R1 | `simulation/wave_bench.py` | 210 | `critical = math.asin(n2.at(w).value / n1.at(w).value) if (` | math.asin returns a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 77 | `g = (math.sqrt(5.0) - 1.0) / 2.0` | math.sqrt returns a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 91 | `return 0.5 * (a + b), 0.5 * (b - a)` | returns arithmetic on a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 152 | `return r * r / (radius.value + math.sqrt(radius.value**2 - r * r))` | math.sqrt returns a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 152 | `return r * r / (radius.value + math.sqrt(radius.value**2 - r * r))` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `simulation/wave_bench_sheets.py` | 157 | `high = math.sqrt(reach * (2.0 * radius.value - reach))` | math.sqrt returns a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 164 | `r = math.sqrt(t * (2.0 * radius.value - t))` | math.sqrt returns a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 204 | `y = z.value * math.tan(theta.value)` | math.tan returns a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 364 | `return _r(p["incident"].at(w).value, p["glass"].at(w).value) ** 2` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `simulation/wave_bench_sheets.py` | 395 | `return math.sqrt(1.0 - (cutoff.value / f) ** 2) if f > cutoff.value else 0.0` | math.sqrt returns a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 432 | `[centre[0].value + reach.value * math.cos(t) for t in turn],` | math.cos returns a bare float |
| R1 | `simulation/wave_bench_sheets.py` | 433 | `[centre[1].value + reach.value * math.sin(t)` | math.sin returns a bare float |

#### `simulation/datasets` (113)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `simulation/datasets/brownian.py` | 116 | `spread = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/brownian.py` | 117 | `return f"{mean:.4f}e22", f"{spread / math.sqrt(len(values)):.4f}e22"` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/brownian.py` | 122 | `measured(f"{label}, ring {k + 1}", str(n), f"{math.sqrt(n):.4g}", DIMENSIONLESS, source,` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/cavendish.py` | 75 | `s = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/cavendish.py` | 79 | `Quantity(s / math.sqrt(n), DIMENSIONLESS),` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/coulomb_repose.py` | 32 | `sigma = mu * math.sqrt((1 / force) ** 2 + (1 / load) ** 2)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/coulomb_repose.py` | 80 | `f"{13 / 74:.6g}", f"{(13 / 74) * math.sqrt((1 / 13) ** 2 + (1 / 74) ** 2):.3g}",` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/density.py` | 55 | `return a5 * (1.0 - (celsius + a1) ** 2 * (celsius + a2) / (a3 * (celsius + a4)))` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/electron.py` | 34 | `return decimal(esu_text, COULOMB) * 1e-10 / ESU_PER_COULOMB` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/electrostatics.py` | 55 | `return math.cos(half) / math.sin(half) ** 2` | math.cos returns a bare float |
| R1 | `simulation/datasets/electrostatics.py` | 55 | `return math.cos(half) / math.sin(half) ** 2` | math.sin returns a bare float |
| R1 | `simulation/datasets/electrostatics.py` | 61 | `scale = math.exp(sum(math.log(float(t) / s) for t, s in zip(TORSIONS, shapes)) / 3.0)` | math.exp returns a bare float |
| R1 | `simulation/datasets/electrostatics.py` | 61 | `scale = math.exp(sum(math.log(float(t) / s) for t, s in zip(TORSIONS, shapes)) / 3.0)` | math.log returns a bare float |
| R1 | `simulation/datasets/galileo.py` | 47 | `us = [math.log(float(x)) for x in xs]` | math.log returns a bare float |
| R1 | `simulation/datasets/galileo.py` | 48 | `vs = [math.log(float(y)) for y in ys]` | math.log returns a bare float |
| R1 | `simulation/datasets/galileo.py` | 54 | `sigma = math.sqrt(residual / (n - 2) / sxx)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/galileo.py` | 164 | `logs = [math.log(int(d)) - 0.5 * math.log(int(h)) for h, d in zip(HEIGHTS_116V, DISTANCES_116V)]` | math.log returns a bare float |
| R1 | `simulation/datasets/galileo.py` | 164 | `logs = [math.log(int(d)) - 0.5 * math.log(int(h)) for h, d in zip(HEIGHTS_116V, DISTANCES_116V)]` | math.log returns a bare float |
| R1 | `simulation/datasets/galileo.py` | 165 | `return math.exp(sum(logs) / len(logs))` | math.exp returns a bare float |
| R1 | `simulation/datasets/galileo.py` | 169 | `[Quantity(folio_116v_coefficient() * math.sqrt(int(h)), DIMENSIONLESS) for h in HEIGHTS_116V]` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 222 | `rounding = float(grain) * 3600.0 / 2.0 / math.sqrt(3.0)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 223 | `sigma_x = float(RESOLUTION_ARCMIN) / math.sqrt(3.0) / 60.0 * math.pi / 180.0  # radians` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 226 | `timing = math.sqrt(2.0) * sigma_x * period.value**2 / (2.0 * math.pi * seen * baseline)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 227 | `sigma = math.hypot(rounding, timing)` | math.hypot returns a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 304 | `total += (r - b * math.cos(phi)) / (r * r + b * b - 2.0 * r * b * math.cos(phi)) ** 1.5` | math.cos returns a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 304 | `total += (r - b * math.cos(phi)) / (r * r + b * b - 2.0 * r * b * math.cos(phi)) ** 1.5` | math.cos returns a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 305 | `return total / points * r * r` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 339 | `return sidereal, factor * found.sigma.value` | returns sidereal, a name bound to a bare float |
| R1 | `simulation/datasets/galileo_moons.py` | 370 | `spread = decimal(repr(math.sqrt(intervals)), DIMENSIONLESS)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/joule.py` | 93 | `return mean, s` | returns s, a name bound to a bare float |
| R1 | `simulation/datasets/joule.py` | 147 | `return decimal("9.7803267715", METRE_PER_SECOND_SQUARED) * (1.0 + k * s2) / root` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/light_speed.py` | 264 | `return 2.0 * ASTRONOMICAL_UNIT / c` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/miller_kusch.py` | 25 | `ROOT_THREE = math.sqrt(3.0)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/miller_kusch.py` | 102 | `s = math.sqrt(math.fsum(r * r for r in residuals) / (len(xs) - size))` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/miller_kusch.py` | 103 | `return coefficients, s` | returns s, a name bound to a bare float |
| R1 | `simulation/datasets/miller_kusch.py` | 114 | `sigma = math.sqrt(s * s + (READ_INTENSITY / ROOT_THREE) ** 2` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/moon_test.py` | 168 | `spread = math.sqrt(sum((v - centre) ** 2 for v in values) / (count - 1) / count)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/moon_test.py` | 190 | `return decimal(NEWTON_CIRCUMFERENCE_FEET, DIMENSIONLESS) * PARIS_FOOT / (2.0 * PI)` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/moons.py` | 113 | `spread = math.sqrt(sum((v - centre) ** 2 for v in values) / (count - 1) / count)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/neptune.py` | 114 | `return float(whole) + float(minutes) / 60.0` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/neptune.py` | 119 | `return float(top) / float(bottom)` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/optics.py` | 240 | `snell = math.degrees(math.asin(math.sin(math.radians(float(i))) / n))` | math.asin returns a bare float |
| R1 | `simulation/datasets/optics.py` | 240 | `snell = math.degrees(math.asin(math.sin(math.radians(float(i))) / n))` | math.sin returns a bare float |
| R1 | `simulation/datasets/optics.py` | 241 | `total += math.log(float(r) / snell) ** 2` | math.log returns a bare float |
| R1 | `simulation/datasets/optics.py` | 242 | `return total` | returns total, a name bound to a bare float |
| R1 | `simulation/datasets/optics.py` | 317 | `return 1.0 + p * standard * 1e-8 * scale / k["D"] - vapour * (3.7345 - s * 0.0401)` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/schiehallion.py` | 103 | `spread = math.sqrt(sum((v - centre) ** 2 for v in values) / (len(values) - 1) / len(values))` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/schiehallion.py` | 104 | `return centre, spread` | returns spread, a name bound to a bare float |
| R1 | `simulation/datasets/schiehallion.py` | 113 | `sigma = math.hypot(0.5 * math.hypot(west_sigma, east_sigma), SURVEY_SPREAD / math.sqrt(3.0))` | math.hypot returns a bare float |
| R1 | `simulation/datasets/schiehallion.py` | 113 | `sigma = math.hypot(0.5 * math.hypot(west_sigma, east_sigma), SURVEY_SPREAD / math.sqrt(3.0))` | math.hypot returns a bare float |
| R1 | `simulation/datasets/schiehallion.py` | 113 | `sigma = math.hypot(0.5 * math.hypot(west_sigma, east_sigma), SURVEY_SPREAD / math.sqrt(3.0))` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/schiehallion.py` | 129 | `relative = math.hypot(found.sigma.value / found.value.value,` | math.hypot returns a bare float |
| R1 | `simulation/datasets/schiehallion.py` | 130 | `HUTTON_PRECISION / math.sqrt(3.0))  # fmt: skip` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/thermal.py` | 50 | `logs = [math.log(float(decimal_text(d)) * a) for a, d in BOYLE_ROWS]` | math.log returns a bare float |
| R1 | `simulation/datasets/thermal.py` | 51 | `return math.exp(math.fsum(logs) / len(logs))` | math.exp returns a bare float |
| R1 | `simulation/datasets/transport.py` | 70 | `spread = math.sqrt(math.fsum((r - mean) ** 2 for r in found) / (len(found) - 1))` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/transport.py` | 73 | `error = spread * math.sqrt(2.0 / 3.0) / AIR_SHARE` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/trojans.py` | 54 | `spread = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/trojans.py` | 58 | `decimal(f"{spread / math.sqrt(n):.4f}", DIMENSIONLESS),` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/trojans.py` | 81 | `f"{len(ahead) / len(behind) * math.sqrt(1 / len(ahead) + 1 / len(behind)):.4f}",` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 85 | `return (jd - 2451545.0) / 36525.0` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/tycho.py` | 108 | `eccentric -= (eccentric - e * math.sin(eccentric) - mean) / (1 - e * math.cos(eccentric))` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 108 | `eccentric -= (eccentric - e * math.sin(eccentric) - mean) / (1 - e * math.cos(eccentric))` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 109 | `true = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(eccentric / 2),` | math.atan2 returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 109 | `true = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(eccentric / 2),` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 109 | `true = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(eccentric / 2),` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 110 | `math.sqrt(1 - e) * math.cos(eccentric / 2))  # fmt: skip` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 110 | `math.sqrt(1 - e) * math.cos(eccentric / 2))  # fmt: skip` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 111 | `return e, mean, true, math.radians(perihelion - node), math.radians(node), math.radians(inc)` | returns true, a name bound to a bare float |
| R1 | `simulation/datasets/tycho.py` | 118 | `x = math.cos(u) * math.cos(node) - math.sin(u) * math.sin(node) * math.cos(inc)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 118 | `x = math.cos(u) * math.cos(node) - math.sin(u) * math.sin(node) * math.cos(inc)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 118 | `x = math.cos(u) * math.cos(node) - math.sin(u) * math.sin(node) * math.cos(inc)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 118 | `x = math.cos(u) * math.cos(node) - math.sin(u) * math.sin(node) * math.cos(inc)` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 118 | `x = math.cos(u) * math.cos(node) - math.sin(u) * math.sin(node) * math.cos(inc)` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 119 | `y = math.cos(u) * math.sin(node) + math.sin(u) * math.cos(node) * math.cos(inc)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 119 | `y = math.cos(u) * math.sin(node) + math.sin(u) * math.cos(node) * math.cos(inc)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 119 | `y = math.cos(u) * math.sin(node) + math.sin(u) * math.cos(node) * math.cos(inc)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 119 | `y = math.cos(u) * math.sin(node) + math.sin(u) * math.cos(node) * math.cos(inc)` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 119 | `y = math.cos(u) * math.sin(node) + math.sin(u) * math.cos(node) * math.cos(inc)` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 120 | `return math.atan2(y, x)` | math.atan2 returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 128 | `rho = e * math.cos(mean) + math.sqrt(1.0 - (e * math.sin(mean)) ** 2)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 128 | `rho = e * math.cos(mean) + math.sqrt(1.0 - (e * math.sin(mean)) ** 2)` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 128 | `rho = e * math.cos(mean) + math.sqrt(1.0 - (e * math.sin(mean)) ** 2)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 129 | `return math.atan2(rho * math.sin(mean), -2.0 * e + rho * math.cos(mean))` | math.atan2 returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 129 | `return math.atan2(rho * math.sin(mean), -2.0 * e + rho * math.cos(mean))` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 129 | `return math.atan2(rho * math.sin(mean), -2.0 * e + rho * math.cos(mean))` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 135 | `return math.atan2(math.sin(mean), math.cos(mean) - e)` | math.atan2 returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 135 | `return math.atan2(math.sin(mean), math.cos(mean) - e)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 135 | `return math.atan2(math.sin(mean), math.cos(mean) - e)` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 171 | `spread = math.sqrt(sum(r * r for r in residuals) / len(residuals))` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 213 | `eccentric -= (eccentric - e * math.sin(eccentric) - mean) / (1 - e * math.cos(eccentric))` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 213 | `eccentric -= (eccentric - e * math.sin(eccentric) - mean) / (1 - e * math.cos(eccentric))` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 214 | `true = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(eccentric / 2),` | math.atan2 returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 214 | `true = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(eccentric / 2),` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 214 | `true = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(eccentric / 2),` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 215 | `math.sqrt(1 - e) * math.cos(eccentric / 2))  # fmt: skip` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 215 | `math.sqrt(1 - e) * math.cos(eccentric / 2))  # fmt: skip` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 216 | `return true, 1.0 - e * math.cos(eccentric)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 216 | `return true, 1.0 - e * math.cos(eccentric)` | returns true, a name bound to a bare float |
| R1 | `simulation/datasets/tycho.py` | 233 | `tycho = math.atan2(math.sin(mean), math.cos(mean) - TYCHO_SUN_ECCENTRICITY)` | math.atan2 returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 233 | `tycho = math.atan2(math.sin(mean), math.cos(mean) - TYCHO_SUN_ECCENTRICITY)` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 233 | `tycho = math.atan2(math.sin(mean), math.cos(mean) - TYCHO_SUN_ECCENTRICITY)` | math.sin returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 236 | `mars_r = mars_a * (1 - mars_e**2) / (1 + mars_e * math.cos(mars_true))` | math.cos returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 252 | `norm = math.exp(math.lgamma((dof + 1) / 2) - math.lgamma(dof / 2)) / math.sqrt(dof * math.pi)` | math.exp returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 252 | `norm = math.exp(math.lgamma((dof + 1) / 2) - math.lgamma(dof / 2)) / math.sqrt(dof * math.pi)` | math.lgamma returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 252 | `norm = math.exp(math.lgamma((dof + 1) / 2) - math.lgamma(dof / 2)) / math.sqrt(dof * math.pi)` | math.lgamma returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 252 | `norm = math.exp(math.lgamma((dof + 1) / 2) - math.lgamma(dof / 2)) / math.sqrt(dof * math.pi)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 264 | `return 1.0 - 2.0 * norm * middle` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/tycho.py` | 265 | `return 2.0 * norm * sum(w * tail(k / n) for w, k in zip(weights, range(n + 1))) / (3 * n)` | returns arithmetic on a bare float |
| R1 | `simulation/datasets/tycho.py` | 292 | `sigma = math.sqrt(sum((x - scale * y) ** 2 for x, y in zip(r, d)) / dof)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 293 | `error = sigma / math.sqrt(dd)` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 297 | `"rms ellipse": math.sqrt(sum(x * x for x in r) / len(r)),` | math.sqrt returns a bare float |
| R1 | `simulation/datasets/tycho.py` | 298 | `"rms equant": math.sqrt(equant / len(r)),` | math.sqrt returns a bare float |

#### `simulation/presets` (65)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R1 | `simulation/presets/bounce_drag.py` | 64 | `return (` | returns arithmetic on a bare float |
| R1 | `simulation/presets/bounce_drag.py` | 74 | `step = math.log(high / low) / SAMPLES` | math.log returns a bare float |
| R1 | `simulation/presets/bounce_drag.py` | 75 | `return [low * math.exp(step * i) for i in range(SAMPLES)] + [high]` | math.exp returns a bare float |
| R1 | `simulation/presets/bounce_drag.py` | 94 | `return diameter, BALL_LIMITS[ball_limits.BASKETBALL_MASS].value.lower` | returns diameter, a name bound to a bare float |
| R1 | `simulation/presets/bounce_drag.py` | 96 | `return diameter, BALL_LIMITS[ball_limits.TENNIS_MASS].value.lower` | returns diameter, a name bound to a bare float |
| R1 | `simulation/presets/bounce_drag.py` | 106 | `fastest = math.sqrt(2.0 * pull.upper * DROP_HEIGHT.upper)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/bounce_drag.py` | 130 | `fall = 1.0 - math.exp(-2.0 * kappa_h)` | math.exp returns a bare float |
| R1 | `simulation/presets/bounce_drag.py` | 131 | `return math.sqrt(math.log(1.0 + restitution * restitution * share * fall) / (2.0 * kappa_h))` | math.log returns a bare float |
| R1 | `simulation/presets/bounce_drag.py` | 131 | `return math.sqrt(math.log(1.0 + restitution * restitution * share * fall) / (2.0 * kappa_h))` | math.sqrt returns a bare float |
| R1 | `simulation/presets/evidence.py` | 27 | `LN2 = math.log(2.0)` | math.log returns a bare float |
| R1 | `simulation/presets/evidence.py` | 150 | `found = decimal("1", DIMENSIONLESS) * (math.log((y[0] - y[n]) / (y[0] - y[n // 2])) / LN2)` | math.log returns a bare float |
| R1 | `simulation/presets/tier0_history.py` | 163 | `return 1.0 - NEWTON_SECOND / POUND_FORCE_SECOND` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier10.py` | 132 | `speed = math.sqrt(gm * (1.0 + EARTH_E) / r)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier10.py` | 156 | `x, y = r * math.cos(angle) - mu * a, r * math.sin(angle)` | math.cos returns a bare float |
| R1 | `simulation/presets/tier10.py` | 156 | `x, y = r * math.cos(angle) - mu * a, r * math.sin(angle)` | math.sin returns a bare float |
| R1 | `simulation/presets/tier10.py` | 163 | `2.0 * math.pi * math.sqrt(JUPITER_DISTANCE.value**3 / (SUN_GM.value + JUPITER_GM.value))` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier10.py` | 177 | `return [math.degrees(math.atan2(q[1], q[0] + mu * a)) for q in trajectory["q"]]` | math.atan2 returns a bare float |
| R1 | `simulation/presets/tier11a_history.py` | 87 | `return 6.0 * PI * AIR_VISCOSITY * radius / (1.0 + SLIP)  # A11.88` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier11a_history.py` | 108 | `spread = math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier11a_history.py` | 110 | `return measured(f"Drop 6, mean {label}", f"{mean:.4f}", f"{spread / math.sqrt(len(values)):.4f}",` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier11a_history.py` | 141 | `return 2.0 * ARM * closed_form.functions.sin(half), closed_form.functions.cos(half)` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier11a_history.py` | 179 | `return 36.0 * (factor / (chord * chord)) * (first_chord * first_chord / first_factor)` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier11d.py` | 39 | `return decimal(text, DIMENSIONLESS) * (functions.PI / 180.0)` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier12_brownian.py` | 54 | `gauss = Quantity(0.5 * math.sqrt(math.pi), DIMENSIONLESS)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier12_gas.py` | 171 | `logs = [math.log(boyle_row(a).value.value * a / z(a)) for a, _ in BOYLE_ROWS]` | math.log returns a bare float |
| R1 | `simulation/presets/tier12_gas.py` | 172 | `constant = math.exp(math.fsum(logs) / len(logs))` | math.exp returns a bare float |
| R1 | `simulation/presets/tier12_piston.py` | 116 | `return math.pi * math.sqrt(uniform * pendulum)  # m/s: the pendulum of 2 s, π² L / s²` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier12_piston.py` | 124 | `return ratio, 3.0 * density.sigma.value / density.value.value` | returns ratio, a name bound to a bare float |
| R1 | `simulation/presets/tier12_piston.py` | 145 | `speed = math.sqrt(gamma * ratio)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier12_piston.py` | 164 | `speed = math.sqrt(gamma * k_t / m)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier13b.py` | 202 | `return 2.0 * C * (scene.light_clock(along).tick - across) * WAVELENGTHS / ARM` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier2.py` | 433 | `return weight / (obj.mass.value * pull)` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `simulation/presets/tier4_thought.py` | 209 | `return before_a * (quarter * -3.0), before_a * quarter` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier4_thought.py` | 213 | `return mean * way, mean * way` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier4_thought.py` | 215 | `return mean, mean` | returns mean, a name bound to a bare float |
| R1 | `simulation/presets/tier5.py` | 433 | `return (decimal(exponent, DIMENSIONLESS) + 1.0) / 2.0` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier5.py` | 449 | `return EARTH_GM / G / volume / WATER` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier5_neptune.py` | 37 | `return horizons.gm(name) / Quantity(G.value, G.dimension)` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `simulation/presets/tier5_newton_2.py` | 175 | `ratio = math.sqrt(sun.value) / n.value` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier5_newton_2.py` | 234 | `ratio = decimal(repr(math.sqrt(north.value / south.value)), DIMENSIONLESS)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier5_newton_2.py` | 285 | `c = math.cos(phi)` | math.cos returns a bare float |
| R1 | `simulation/presets/tier5_newton_2.py` | 288 | `s = a * c * (1.0 - math.cos(t))` | math.cos returns a bare float |
| R1 | `simulation/presets/tier5_newton_2.py` | 289 | `z = math.sqrt(max(2.0 * a * s * c - s * s, 0.0))` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier5_newton_2.py` | 290 | `total += (1.0 - s / math.sqrt(s * s + z * z)) * a * c * math.sin(t)` | math.sin returns a bare float |
| R1 | `simulation/presets/tier5_newton_2.py` | 290 | `total += (1.0 - s / math.sqrt(s * s + z * z)) * a * c * math.sin(t)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier5_newton_2.py` | 291 | `return total * (math.pi / n) ** 2` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier5_newton_2.py` | 403 | `sine = math.sqrt(1.0 - cosine * cosine) * (-1.0 if rate < 0.0 else 1.0)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier5_oblate.py` | 64 | `reach = a * b / math.sqrt((b * math.cos(psi)) ** 2 + (a * math.sin(psi)) ** 2)` | math.cos returns a bare float |
| R1 | `simulation/presets/tier5_oblate.py` | 64 | `reach = a * b / math.sqrt((b * math.cos(psi)) ** 2 + (a * math.sin(psi)) ** 2)` | math.sin returns a bare float |
| R1 | `simulation/presets/tier5_oblate.py` | 64 | `reach = a * b / math.sqrt((b * math.cos(psi)) ** 2 + (a * math.sin(psi)) ** 2)` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier5_oblate.py` | 179 | `reach = Quantity(math.hypot(xs[k], ys[k]), METRE, radius=2.0 * radius)` | math.hypot returns a bare float |
| R1 | `simulation/presets/tier5_oblate.py` | 217 | `return rate * DAY * (180.0 / angles.PI)` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier5_predictions.py` | 39 | `return horizons.gm(name) / Quantity(G.value, G.dimension)` | returns arithmetic on .value, a float with no enclosure of its own |
| R1 | `simulation/presets/tier5_predictions.py` | 135 | `return EARTH_GM / G / volume / WATER` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier5_predictions.py` | 239 | `apart = math.sqrt(sum((w.value - f) ** 2 for w, f in zip(world, floats)))` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier5_predictions.py` | 241 | `return apart, max(w.radius for w in world), inside` | returns apart, a name bound to a bare float |
| R1 | `simulation/presets/tier6_3d.py` | 104 | `return (math.sqrt((2.0 * energy - i3 * w3sq) / i1), 0.0, math.sqrt(w3sq))` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier6_3d.py` | 104 | `return (math.sqrt((2.0 * energy - i3 * w3sq) / i1), 0.0, math.sqrt(w3sq))` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier6_3d.py` | 104 | `return (math.sqrt((2.0 * energy - i3 * w3sq) / i1), 0.0, math.sqrt(w3sq))` | returns a float literal, a number with no enclosure |
| R1 | `simulation/presets/tier6_3d.py` | 136 | `return t, phi / t` | returns t, a name bound to a bare float |
| R1 | `simulation/presets/tier6_3d.py` | 163 | `return n, Orbiter("Earth", EARTH_GM, radius, n)` | returns n, a name bound to a bare float |
| R1 | `simulation/presets/tier8.py` | 348 | `return (law.static_at(rest).lower + law.static_at(rest).upper) / 2` | returns arithmetic on .lower, a float with no enclosure of its own |
| R1 | `simulation/presets/tier8.py` | 355 | `return start * (1.0 + PULL_RISE * t)` | returns arithmetic on a bare float |
| R1 | `simulation/presets/tier9_drag.py` | 102 | `fastest = min(terminal.value, math.sqrt(2.0 * pull.value * height.value))` | math.sqrt returns a bare float |
| R1 | `simulation/presets/tier9_drag.py` | 214 | `return 2.0 * SKYDIVER_MASS * GROUND_PULL / (SKY_AIR * SKY_TERMINAL * SKY_TERMINAL * SKY_AREA)` | returns arithmetic on a bare float |

### R2, tolerances

#### `engine/tier0_kinematics_scalar` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier0_kinematics_scalar/quantity.py` | 479 | `D = d if d < 2.0**-1021 else _down(d)  # D ≤ \|b\| − rb and D > 0` | the tolerance 2.0**-1021 names no derivation on its line |
| R2 | `engine/tier0_kinematics_scalar/rate_law.py` | 37 | `if rho >= 0.5:` | the tolerance 0.5 names no derivation on its line |

#### `engine/tier10_analytical` (4)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier10_analytical/integrators.py` | 177 | `if size <= 4e-16 * scale or (` | the tolerance 4e-16 names no derivation on its line |
| R2 | `engine/tier10_analytical/integrators.py` | 178 | `previous is not None and size >= previous and size < 1e-12 * scale` | the tolerance 1e-12 names no derivation on its line |
| R2 | `engine/tier10_analytical/modes.py` | 106 | `if max(abs(s) for s in step) <= 1e-15 * max(1.0, max(abs(x) for x in q)):` | the tolerance 1e-15 names no derivation on its line |
| R2 | `engine/tier10_analytical/modes.py` | 222 | `first = next(x for x in shape if abs(x) > 1e-12)` | the tolerance 1e-12 names no derivation on its line |

#### `engine/tier11a_charge` (7)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier11a_charge/closed_form.py` | 71 | `if _tan_sin_squared(Quantity(low + 0.5 * step)).upper < target.lower:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11a_charge/closed_form.py` | 73 | `if _tan_sin_squared(Quantity(high - 0.5 * step)).lower > target.upper:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11a_charge/functions.py` | 47 | `if x.value > 709.0 or x.radius >= 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11a_charge/functions.py` | 50 | `while abs(r) > 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11a_charge/functions.py` | 75 | `if _bound(term).value < _SMALL * max(abs(total.value), 1e-300):` | the tolerance 1e-300 names no derivation on its line |
| R2 | `engine/tier11a_charge/functions.py` | 93 | `if m < 0.7071067811865476:` | the tolerance 0.7071067811865476 names no derivation on its line |
| R2 | `engine/tier11a_charge/functions.py` | 134 | `if _bound(term).value < _SMALL * max(abs(total.value), 1e-300):` | the tolerance 1e-300 names no derivation on its line |

#### `engine/tier11b_induction` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier11b_induction/flux.py` | 57 | `if abs(n[0].value) > 0.9:` | the tolerance 0.9 names no derivation on its line |

#### `engine/tier11c_fields_that_move` (5)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier11c_fields_that_move/dispersion.py` | 82 | `if abs(norm - 1.0) > 1e-12:` | the tolerance 1e-12 names no derivation on its line |
| R2 | `engine/tier11c_fields_that_move/dispersion.py` | 104 | `if term < total * 2.0**-60 and n > y:` | the tolerance 2.0**-60 names no derivation on its line |
| R2 | `engine/tier11c_fields_that_move/field_momentum.py` | 98 | `if abs(step) < 1e-16:` | the tolerance 1e-16 names no derivation on its line |
| R2 | `engine/tier11c_fields_that_move/field_momentum.py` | 123 | `guess = (0.0, 0.0, 1.0) if abs(e3[2]) < 0.9 else (1.0, 0.0, 0.0)` | the tolerance 0.9 names no derivation on its line |
| R2 | `engine/tier11c_fields_that_move/refinement.py` | 14 | `TOLERANCE = 0.5  # an observed order further than this from ORDER flags the estimate` | the tolerance 0.5 names no derivation on its line |

#### `engine/tier11d_optics` (16)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier11d_optics/deviation.py` | 71 | `while b - a > 1e-15:` | the tolerance 1e-15 names no derivation on its line |
| R2 | `engine/tier11d_optics/diffraction.py` | 66 | `if falling and abs(c_term).upper < 1e-20 and abs(s_term).upper < 1e-20:` | the tolerance 1e-20 names no derivation on its line |
| R2 | `engine/tier11d_optics/diffraction.py` | 66 | `if falling and abs(c_term).upper < 1e-20 and abs(s_term).upper < 1e-20:` | the tolerance 1e-20 names no derivation on its line |
| R2 | `engine/tier11d_optics/diffraction.py` | 91 | `if rising or (abs(f_term).upper < 1e-20 and abs(g_term).upper < 1e-20) or m > 60:` | the tolerance 1e-20 names no derivation on its line |
| R2 | `engine/tier11d_optics/diffraction.py` | 91 | `if rising or (abs(f_term).upper < 1e-20 and abs(g_term).upper < 1e-20) or m > 60:` | the tolerance 1e-20 names no derivation on its line |
| R2 | `engine/tier11d_optics/diffraction.py` | 147 | `if abs(x).upper < 0.5:  # 2 J1(x)/x = 1 - x^2/8 + x^4/192 - ..., the next term bounding` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11d_optics/diffraction.py` | 302 | `if abs(term) < 1e-17 and k > half:` | the tolerance 1e-17 names no derivation on its line |
| R2 | `engine/tier11d_optics/functions.py` | 56 | `while abs(x.value) / 2.0**halvings > 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11d_optics/functions.py` | 71 | `if x.radius >= 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11d_optics/functions.py` | 130 | `margin = 4.0 * math.ulp(estimate) + 2e-15` | the tolerance 2e-15 names no derivation on its line |
| R2 | `engine/tier11d_optics/functions.py` | 159 | `if y.lower > 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11d_optics/functions.py` | 161 | `if y.upper < -0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11d_optics/graded.py` | 89 | `return abs(y.value - wall.value) <= 1e-12 * (1.0 + abs(wall.value))` | the tolerance 1e-12 names no derivation on its line |
| R2 | `engine/tier11d_optics/interference.py` | 62 | `if abs(x).upper < 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier11d_optics/rays.py` | 349 | `while b - a > 4e-16 * max(abs(a), abs(b), 1e-300):` | the tolerance 1e-300 names no derivation on its line |
| R2 | `engine/tier11d_optics/rays.py` | 349 | `while b - a > 4e-16 * max(abs(a), abs(b), 1e-300):` | the tolerance 4e-16 names no derivation on its line |

#### `engine/tier12_thermodynamics` (13)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier12_thermodynamics/distributions.py` | 27 | `if abs(2.0 * s - round(2.0 * s)) > 1e-12 or s <= 0.0:` | the tolerance 1e-12 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/distributions.py` | 29 | `if abs(s - round(s)) < 1e-12:` | the tolerance 1e-12 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/distributions.py` | 33 | `while a < s - 1e-12:` | the tolerance 1e-12 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/distributions.py` | 65 | `if abs(c * d - 1.0) < 1e-15:` | the tolerance 1e-15 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/distributions.py` | 158 | `while cumulative(top) < 1.0 - 1e-12:` | the tolerance 1e-12 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/einstein.py` | 33 | `picked = [k for k, t in enumerate(times) if start - 1e-15 <= t <= end + 1e-15]` | the tolerance 1e-15 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/einstein.py` | 33 | `picked = [k for k, t in enumerate(times) if start - 1e-15 <= t <= end + 1e-15]` | the tolerance 1e-15 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/equations_of_state.py` | 220 | `while high - low > 1e-13 * high:` | the tolerance 1e-13 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/exponential.py` | 177 | `if m < 0.7071067811865476:` | the tolerance 0.7071067811865476 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/gas.py` | 132 | `self.margin = 0.5 * (min(self.grid.widths) - widest)` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/moving_wall.py` | 23 | `EPSILON = 2.0**-52` | the tolerance 2.0**-52 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/piston.py` | 21 | `EPSILON = 2.0**-52` | the tolerance 2.0**-52 names no derivation on its line |
| R2 | `engine/tier12_thermodynamics/van_der_waals.py` | 18 | `TOLERANCE = 1e-13  # a bracket is narrowed to this share of its value` | the tolerance 1e-13 names no derivation on its line |

#### `engine/tier13a_continuum` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier13a_continuum/advection.py` | 35 | `CFL_TOLERANCE = 1e-12` | the tolerance 1e-12 names no derivation on its line |

#### `engine/tier13b_relativity` (6)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier13b_relativity/functions.py` | 126 | `if m < math.sqrt(0.5):` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier13b_relativity/functions.py` | 142 | `if abs(x.value) <= 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier13b_relativity/functions.py` | 160 | `if abs(x.value) <= 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier13b_relativity/functions.py` | 184 | `if abs(x.value) <= 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier13b_relativity/functions.py` | 199 | `if abs(x.value) <= 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier13b_relativity/functions.py` | 229 | `if abs(x.value) <= 0.5:` | the tolerance 0.5 names no derivation on its line |

#### `engine/tier5_gravitation` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier5_gravitation/oblate.py` | 78 | `if abs(term).upper < 1e-18:` | the tolerance 1e-18 names no derivation on its line |

#### `engine/tier7_collision` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier7_collision/declared.py` | 423 | `if abs(rows[pivot][col]) < 1e-12 * largest:` | the tolerance 1e-12 names no derivation on its line |

#### `engine/tier8_constraints` (3)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier8_constraints/declared.py` | 331 | `if abs(rows[pivot][col]) < 1e-12 * largest:` | the tolerance 1e-12 names no derivation on its line |
| R2 | `engine/tier8_constraints/lohner.py` | 219 | `if skew >= 0.5:` | the tolerance 0.5 names no derivation on its line |
| R2 | `engine/tier8_constraints/lohner.py` | 431 | `if abs(m[pivot][col]) < 1e-12 * largest:` | the tolerance 1e-12 names no derivation on its line |

#### `engine/tier9_oscillation` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `engine/tier9_oscillation/elliptic.py` | 26 | `if top - bottom <= 4e-16 * top:` | the tolerance 4e-16 names no derivation on its line |

#### `simulation` (23)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `simulation/bodies_in_space.py` | 128 | `while self.body.time.value + 0.5 * self.sub_step.value < target:` | the tolerance 0.5 names no derivation on its line |
| R2 | `simulation/bodies_in_space.py` | 202 | `ref = _unit(_cross(pole, (1.0, 0.0, 0.0) if abs(pole[0]) < 0.9 else (0.0, 1.0, 0.0)))` | the tolerance 0.9 names no derivation on its line |
| R2 | `simulation/charge_drawing.py` | 169 | `if n > 8 and math.dist(here, seed) < 0.9 * step:  # a line of B that closes` | the tolerance 0.9 names no derivation on its line |
| R2 | `simulation/charge_drawing.py` | 245 | `helper = [1.0, 0.0, 0.0] if abs(unit[0]) < 0.9 else [0.0, 1.0, 0.0]` | the tolerance 0.9 names no derivation on its line |
| R2 | `simulation/charge_drawing.py` | 254 | `helper = [1.0, 0.0, 0.0] if abs(axis[0]) < 0.9 else [0.0, 1.0, 0.0]` | the tolerance 0.9 names no derivation on its line |
| R2 | `simulation/demon.py` | 59 | `while self.done + self.turn_time <= time.value - self.origin + 1e-15:` | the tolerance 1e-15 names no derivation on its line |
| R2 | `simulation/engines.py` | 92 | `while self.gas.time < target - 1e-15 * max(target, 1e-300):` | the tolerance 1e-15 names no derivation on its line |
| R2 | `simulation/engines.py` | 92 | `while self.gas.time < target - 1e-15 * max(target, 1e-300):` | the tolerance 1e-300 names no derivation on its line |
| R2 | `simulation/engines.py` | 101 | `if self.leg_time >= duration * (1.0 - 1e-12):` | the tolerance 1e-12 names no derivation on its line |
| R2 | `simulation/fields_that_move.py` | 225 | `while grid.time + grid.dt <= time * (1.0 + 1e-12):` | the tolerance 1e-12 names no derivation on its line |
| R2 | `simulation/gas_readings.py` | 414 | `if not speeds or max(speeds) < 0.1 * c:` | the tolerance 0.1 names no derivation on its line |
| R2 | `simulation/induction.py` | 430 | `kept = abs(gap).value <= BALANCE_SHARE * scale.value + 1e-30` | the tolerance 1e-30 names no derivation on its line |
| R2 | `simulation/neptune.py` | 61 | `if abs(step) < 1e-15:` | the tolerance 1e-15 names no derivation on its line |
| R2 | `simulation/neptune.py` | 234 | `converged = all(abs(d) < 1e-6 * s for d, s in zip(delta, scales))` | the tolerance 1e-6 names no derivation on its line |
| R2 | `simulation/phase_patch.py` | 295 | `abs(force(cx + s * dx) - (middle - k * s * dx)) <= 1e-12 * (abs(middle) + abs(k * dx))` | the tolerance 1e-12 names no derivation on its line |
| R2 | `simulation/predictions.py` | 285 | `if all(abs(d) < 1e-6 * s for d, s in zip(delta, scales)):` | the tolerance 1e-6 names no derivation on its line |
| R2 | `simulation/predictions.py` | 668 | `earlier = [t for t in times if t > 0.5 * CLAIRAUT_BACK_DAYS * DAY]  # past the start's own` | the tolerance 0.5 names no derivation on its line |
| R2 | `simulation/predictions.py` | 762 | `return float(HALLEY_EPOCH) - [t for t in times if t > 0.5 * CLAIRAUT_BACK_DAYS * DAY][0] / DAY` | the tolerance 0.5 names no derivation on its line |
| R2 | `simulation/scene.py` | 395 | `rel_tol=1e-9, abs_tol=1e-12,` | the tolerance 1e-12 names no derivation on its line |
| R2 | `simulation/scene.py` | 395 | `rel_tol=1e-9, abs_tol=1e-12,` | the tolerance 1e-9 names no derivation on its line |
| R2 | `simulation/scene.py` | 4100 | `if (size * wait).upper >= 0.5 * speed.lower:` | the tolerance 0.5 names no derivation on its line |
| R2 | `simulation/spins.py` | 62 | `return [1 if self.random.random() < 0.5 else -1 for _ in range(count)]` | the tolerance 0.5 names no derivation on its line |
| R2 | `simulation/system_readings.py` | 185 | `if abs(temperature - critical.value) > 1e-6:` | the tolerance 1e-6 names no derivation on its line |

#### `simulation/presets` (3)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R2 | `simulation/presets/saved_runs.py` | 159 | `while pending and scene.time.value >= pending[0] - 1e-12:  # tools/run_preset.py's rule` | the tolerance 1e-12 names no derivation on its line |
| R2 | `simulation/presets/tier4_rockets.py` | 162 | `if scene.time.value < 2.5 - 1e-9:` | the tolerance 1e-9 names no derivation on its line |
| R2 | `simulation/presets/tier8.py` | 431 | `if all(r["state"] == "sticks" for r in friction) and held >= ceiling * (1 - 1e-9):` | the tolerance 1e-9 names no derivation on its line |

### R3, data

#### `engine/tier0_kinematics_scalar` (7)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier0_kinematics_scalar/quantity.py` | 43 | `and 2.0**-1021 - 1.5 * 2.0**-1022 == 0.5 * 2.0**-1022  # gradual underflow: a subnormal difference is kept` | 1021 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier0_kinematics_scalar/quantity.py` | 43 | `and 2.0**-1021 - 1.5 * 2.0**-1022 == 0.5 * 2.0**-1022  # gradual underflow: a subnormal difference is kept` | 1022 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier0_kinematics_scalar/quantity.py` | 43 | `and 2.0**-1021 - 1.5 * 2.0**-1022 == 0.5 * 2.0**-1022  # gradual underflow: a subnormal difference is kept` | 1022 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier0_kinematics_scalar/quantity.py` | 52 | `_TINY = 2.0**-1072  # the rounding of a radius formula's terms below the normal range` | 1072 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier0_kinematics_scalar/quantity.py` | 54 | `_SPLITTER = 134217729.0  # 2**27 + 1, the splitting constant for 53-bit significands (Dekker 1971, §6)` | 134217729.0 has 10 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier0_kinematics_scalar/quantity.py` | 479 | `D = d if d < 2.0**-1021 else _down(d)  # D ≤ \|b\| − rb and D > 0` | 1021 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier0_kinematics_scalar/rate_law.py` | 31 | `if abs(quantity.value) + quantity.radius > 700.0:` | 700.0 has 4 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier10_analytical` (3)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier10_analytical/action.py` | 41 | `return fine, abs(fine - coarse) / 15.0  # A10.10: Richardson's estimate` | 15.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier10_analytical/integrators.py` | 177 | `if size <= 4e-16 * scale or (` | 4e-16 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier10_analytical/modes.py` | 162 | `bound = 1.01 * max(sum(abs(e) for e in row) for row in a) + 1e-300` | 1.01 has 3 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier11a_charge` (14)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier11a_charge/closed_form.py` | 47 | `low, high = 0.0, 1.57  # just short of pi/2, where tan theta sin^2 theta = 1255.8` | 1.57 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/functions.py` | 33 | `_TAN_PI_8 = 0.41421356237309503  # tan(pi/8) rounded up: atan's series is summed below it` | 0.41421356237309503 has 17 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/functions.py` | 47 | `if x.value > 709.0 or x.radius >= 0.5:` | 709.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/functions.py` | 93 | `if m < 0.7071067811865476:` | 0.7071067811865476 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 54 | `1.25663706212e-6, NEWTON / (AMPERE * AMPERE), radius=SIGMAS * 0.00000000019e-6` | 0.00000000019e-6 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 54 | `1.25663706212e-6, NEWTON / (AMPERE * AMPERE), radius=SIGMAS * 0.00000000019e-6` | 1.25663706212e-6 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 62 | `ELECTRON_MASS = Quantity(9.1093837015e-31, KILOGRAM, radius=SIGMAS * 0.0000000028e-31)` | 0.0000000028e-31 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 62 | `ELECTRON_MASS = Quantity(9.1093837015e-31, KILOGRAM, radius=SIGMAS * 0.0000000028e-31)` | 9.1093837015e-31 has 11 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 63 | `PROTON_MASS = Quantity(1.67262192369e-27, KILOGRAM, radius=SIGMAS * 0.00000000051e-27)` | 0.00000000051e-27 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 63 | `PROTON_MASS = Quantity(1.67262192369e-27, KILOGRAM, radius=SIGMAS * 0.00000000051e-27)` | 1.67262192369e-27 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 64 | `ALPHA_MASS = Quantity(6.6446573357e-27, KILOGRAM, radius=SIGMAS * 0.0000000020e-27)` | 0.0000000020e-27 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 64 | `ALPHA_MASS = Quantity(6.6446573357e-27, KILOGRAM, radius=SIGMAS * 0.0000000020e-27)` | 6.6446573357e-27 has 11 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 65 | `ATOMIC_MASS_UNIT = Quantity(1.66053906660e-27, KILOGRAM, radius=SIGMAS * 0.00000000050e-27)` | 0.00000000050e-27 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11a_charge/units.py` | 65 | `ATOMIC_MASS_UNIT = Quantity(1.66053906660e-27, KILOGRAM, radius=SIGMAS * 0.00000000050e-27)` | 1.66053906660e-27 has 12 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier11b_induction` (7)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier11b_induction/eddy.py` | 31 | `REACH = 30.0  # the stack runs this many outer radii either side of the magnet` | 30.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11b_induction/eddy.py` | 44 | `return 45.0 / 1024.0 * MU0 * MU0 * moment * moment * conductivity * spread / 3.0` | 1024.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11b_induction/eddy.py` | 44 | `return 45.0 / 1024.0 * MU0 * MU0 * moment * moment * conductivity * spread / 3.0` | 45.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11b_induction/eddy.py` | 51 | `return 45.0 / 1024.0 * MU0 * MU0 * moment * moment * conductivity * wall / a4` | 1024.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11b_induction/eddy.py` | 51 | `return 45.0 / 1024.0 * MU0 * MU0 * moment * moment * conductivity * wall / a4` | 45.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11b_induction/flux.py` | 132 | `leading = MU0 * radius * (logarithm - (2.0 if surface else 1.75))` | 1.75 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11b_induction/ring.py` | 24 | `COPPER_RESISTIVITY = Quantity(1.0, OHM_METRE) / 58e6  # D11b.6: IACS, 1/58 Ohm mm^2/m at 20 C` | 58e6 has 2 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier11c_fields_that_move` (6)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier11c_fields_that_move/dispersion.py` | 98 | `if y > 700.0:` | 700.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11c_fields_that_move/grid_rounding.py` | 29 | `TINY = 2.0**-1074  # the absolute error a product may make where it underflows` | 1074 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11c_fields_that_move/grid_rounding.py` | 122 | `each = _up(each + 20.0 * TINY)` | 20.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11c_fields_that_move/grid_rounding.py` | 160 | `return _up(_up(2.0 * spread) + _up(10.0 * each))` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11c_fields_that_move/radiation.py` | 36 | `return p0 * p0 * w2 * w2 / (12.0 * PI * EPSILON0 * C * C * C)` | 12.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11c_fields_that_move/radiation.py` | 44 | `return MU0 * p0 * p0 * w2 * w2 * sin_theta * sin_theta / (32.0 * PI * PI * C * distance**2)` | 32.0 has 3 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier11d_optics` (33)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier11d_optics/diffraction.py` | 149 | `ratio = (1.0 - x2 / 8.0 + x2 * x2 / 192.0).widened_by(x2 * x2 * x2 / 9216.0)` | 192.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 149 | `ratio = (1.0 - x2 / 8.0 + x2 * x2 / 192.0).widened_by(x2 * x2 * x2 / 9216.0)` | 9216.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 158 | `j1 = functions.bessel_zero(1, 3.83)` | 3.83 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 191 | `(-0.9602898564975363, 0.1012285362903763),` | 0.1012285362903763 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 191 | `(-0.9602898564975363, 0.1012285362903763),` | 0.9602898564975363 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 192 | `(-0.7966664774136267, 0.2223810344533745),` | 0.2223810344533745 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 192 | `(-0.7966664774136267, 0.2223810344533745),` | 0.7966664774136267 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 193 | `(-0.5255324099163290, 0.3137066458778873),` | 0.3137066458778873 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 193 | `(-0.5255324099163290, 0.3137066458778873),` | 0.5255324099163290 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 194 | `(-0.1834346424956498, 0.3626837833783620),` | 0.1834346424956498 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 194 | `(-0.1834346424956498, 0.3626837833783620),` | 0.3626837833783620 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 195 | `(0.1834346424956498, 0.3626837833783620),` | 0.1834346424956498 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 195 | `(0.1834346424956498, 0.3626837833783620),` | 0.3626837833783620 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 196 | `(0.5255324099163290, 0.3137066458778873),` | 0.3137066458778873 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 196 | `(0.5255324099163290, 0.3137066458778873),` | 0.5255324099163290 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 197 | `(0.7966664774136267, 0.2223810344533745),` | 0.2223810344533745 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 197 | `(0.7966664774136267, 0.2223810344533745),` | 0.7966664774136267 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 198 | `(0.9602898564975363, 0.1012285362903763),` | 0.1012285362903763 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 198 | `(0.9602898564975363, 0.1012285362903763),` | 0.9602898564975363 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 216 | `count = max(4, int(math.ceil(10.0 * (high - low) / wavelength_scale)))` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 236 | `if k * z < 50.0:  # A11.70: Hankel's far form needs many wavelengths of distance` | 50.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 249 | `value, estimate = integrated(wavelet, a, b, min(scale, lam * 50.0, b - a))` | 50.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 272 | `if k * rho * a / z > 25.0:  # A11.70: J0's series is summed for arguments up to 25` | 25.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/diffraction.py` | 286 | `k * k * a * a * s**4 / (16.0 * z**4)` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/functions.py` | 30 | `LARGEST_EXPONENT = 700.0  # e^700 is near binary64's largest number (A0.2)` | 700.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/functions.py` | 119 | `return _plain(radians, "an angle") * 180.0 / PI` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/functions.py` | 130 | `margin = 4.0 * math.ulp(estimate) + 2e-15` | 2e-15 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/functions.py` | 240 | `if abs(x.value) + x.radius > 25.0:` | 25.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/guides.py` | 63 | `edge = functions.bessel_zero(0, 2.4)` | 2.4 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/interference.py` | 64 | `return (1.0 - x2 / 6.0 + x2 * x2 / 120.0).widened_by(x2 * x2 * x2 / 5040.0)` | 120.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/interference.py` | 64 | `return (1.0 - x2 / 6.0 + x2 * x2 / 120.0).widened_by(x2 * x2 * x2 / 5040.0)` | 5040.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/rays.py` | 349 | `while b - a > 4e-16 * max(abs(a), abs(b), 1e-300):` | 4e-16 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier11d_optics/scattering.py` | 35 | `return pi * pi * pi * 24.0 / (lam * lam * lam * lam * density * density) * ratio * ratio * king` | 24.0 has 3 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier12_thermodynamics` (15)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier12_thermodynamics/exponential.py` | 26 | `LN2 = Quantity(0.6931471805599453, DIMENSIONLESS, radius=2.0**-55)` | 0.6931471805599453 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/exponential.py` | 28 | `LARGEST_EXPONENT = 700.0  # e^700 = 1.0e304, near binary64's largest number` | 700.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/exponential.py` | 177 | `if m < 0.7071067811865476:` | 0.7071067811865476 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/ising_exact.py` | 55 | `return ex.power(inside, Quantity(0.125))` | 0.125 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/kinetic.py` | 82 | `return ratio / 8.0 - ratio * ratio / 192.0` | 192.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/moving_wall.py` | 27 | `FREEZING_PACKING = {2: 0.69, 3: 0.49}` | 0.49 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/moving_wall.py` | 27 | `FREEZING_PACKING = {2: 0.69, 3: 0.49}` | 0.69 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/moving_wall.py` | 138 | `meetings = 16.0 * EPSILON * 2.0 * max(energy, start_energy) / len(gas.discs)` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/statistics.py` | 119 | `low, high = 0.0, 10.0 * degrees + 100.0` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/statistics.py` | 119 | `low, high = 0.0, 10.0 * degrees + 100.0` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/transport.py` | 60 | `shape = axes * (axes + 2) ** 2 / (16.0 * (axes - 1)) * _geometry(axes)` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/units.py` | 25 | `DALTON = Quantity(1.66053906660e-27, KILOGRAM, radius=3 * 0.00000000050e-27)` | 0.00000000050e-27 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/units.py` | 25 | `DALTON = Quantity(1.66053906660e-27, KILOGRAM, radius=3 * 0.00000000050e-27)` | 1.66053906660e-27 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/van_der_waals.py` | 113 | `return 27.0 * kt * kt / (64.0 * critical_pressure), kt / (8.0 * critical_pressure)` | 27.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier12_thermodynamics/van_der_waals.py` | 113 | `return 27.0 * kt * kt / (64.0 * critical_pressure), kt / (8.0 * critical_pressure)` | 64.0 has 3 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier13a_continuum` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier13a_continuum/cavity.py` | 23 | `SOR_OMEGA = 1.8  # over-relaxation of the Poisson sweep, between 1 and 2 (A13a.2.2)` | 1.8 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier13a_continuum/cavity.py` | 24 | `MAX_TIME = 60.0  # s: the time limit of a run, in the cavity's units (L = U = 1)` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier13b_relativity` (3)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier13b_relativity/functions.py` | 23 | `LARGEST_EXPONENT = 700.0  # e^700 is near binary64's largest number` | 700.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier13b_relativity/functions.py` | 103 | `if reach > 0.36:  # A13.5: the series bounds its own tail for an exact argument up to 0.36` | 0.36 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier13b_relativity/functions.py` | 130 | `centre = _argument_spread(centre, ratio, lambda: 2.0 / (1.0 - 0.18**2))  # \|ratio\| < 0.172` | 0.18 has 2 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier1_vectors` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier1_vectors/angles.py` | 24 | `return angle * PI / 180.0` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier1_vectors/curvilinear.py` | 318 | `return second.widened_by(_each_axis(snap * h * h / 12.0, second.axes))  # A1.24` | 12.0 has 3 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier5_gravitation` (23)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier5_gravitation/calculus.py` | 179 | `if len(_SERIES) > 4096:` | 4096 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/enclosure.py` | 108 | `return (worst + m * gamma(m) * 1.01) * UP` | 1.01 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/fields.py` | 54 | `rounding = 2.3e-16 * max(abs(rate.value), 1e-300)  # one unit in the last place, and a bit` | 2.3e-16 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/fields.py` | 387 | `left_out = (abs(self.rate.value) * dt.value) ** 2 / 24.0` | 24.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/fields.py` | 394 | `if abs(self.rate.value * time.value) > 40.0:  # A5.2: the rate's rounding, as checked` | 40.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/integrators.py` | 63 | `TURN_LIMIT = 0.379` | 0.379 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/integrators.py` | 70 | `UNPROVEN_ECCENTRICITY = 1.0 - 2e-8` | 2e-8 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/sensitivity.py` | 25 | `END_BOX = 1.0625  # the end's slopes hold over a box a sixteenth wider, for the next step's start` | 1.0625 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/sensitivity.py` | 196 | `self.gamma = 3.01 * gamma(nd + 4)  # A5.25: three shears, each a sum of nd + 4 terms` | 3.01 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/tides.py` | 197 | `series = 1.0 - 2.5 * e2 + (13.0 / 16.0) * e2 * e2` | 13.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/tides.py` | 197 | `series = 1.0 - 2.5 * e2 + (13.0 / 16.0) * e2 * e2` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 15 | `6.67430e-11, Dimension(length=3, time=-2, mass=-1), radius=SIGMAS * 0.00015e-11` | 0.00015e-11 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 15 | `6.67430e-11, Dimension(length=3, time=-2, mass=-1), radius=SIGMAS * 0.00015e-11` | 6.67430e-11 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 20 | `EARTH_GM = Quantity(3.986004418e14, _GM, radius=SIGMAS * 8e5)  # A5.2` | 3.986004418e14 has 10 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 20 | `EARTH_GM = Quantity(3.986004418e14, _GM, radius=SIGMAS * 8e5)  # A5.2` | 8e5 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 21 | `EARTH_RADIUS = Quantity(6371008.8, Dimension(length=1))` | 6371008.8 has 8 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 28 | `MOON_GM = Quantity(4.9028001e12, _GM, radius=SIGMAS * 1e5)  # A5.2` | 4.9028001e12 has 8 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 29 | `MOON_RADIUS = Quantity(1737400.0, Dimension(length=1))` | 1737400.0 has 8 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 33 | `SUN_GM = Quantity(1.32712440041e20, _GM, radius=SIGMAS * 1e10)  # A5.2` | 1.32712440041e20 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 37 | `"earth": Quantity(7.292115e-5, _RATE, radius=1e-11),  # A5.27: left out, bounded` | 7.292115e-5 has 7 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 38 | `"moon": Quantity(2.6616995e-6, _RATE, radius=1e-10),  # A5.27: left out, bounded` | 2.6616995e-6 has 8 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 51 | `EARTH_J2 = Quantity(1.0826359e-3, DIMENSIONLESS, radius=SIGMAS * 1e-10)  # A5.46` | 1.0826359e-3 has 8 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier5_gravitation/units.py` | 52 | `EARTH_EQUATORIAL_RADIUS = Quantity(6378136.6, Dimension(length=1), radius=SIGMAS * 0.1)  # A5.46` | 6378136.6 has 8 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier6_rotation` (5)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier6_rotation/nodes.py` | 13 | `SHORT_PERIOD_E = 22.0 / 3.0  # Kozai's e terms at two readings: 2 (2 + 1 + 1/2 + 1/6)` | 22.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier6_rotation/shapes.py` | 111 | `return checked_mass(mass, signs) * (w * w + h * h) / 12.0  # A2.2, as the universe has it` | 12.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier6_rotation/space.py` | 32 | `RICHARDSON = 16.0 / 15.0  # 2^p / (2^p - 1) for the Runge-Kutta method of order p = 4 (A6.18)` | 15.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier6_rotation/space.py` | 32 | `RICHARDSON = 16.0 / 15.0  # 2^p / (2^p - 1) for the Runge-Kutta method of order p = 4 (A6.18)` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier6_rotation/space.py` | 335 | `allowance = 16.0 * UNIT_ROUNDOFF * self.steps` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier7_collision` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier7_collision/declared.py` | 96 | `growth = 1.0 + 16.0 * (len(pattern) + 1) * size * ROUNDING  # the floats' own rounding` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier7_collision/declared.py` | 199 | `growth = 1.0 + 64.0 * (len(active) + 1) ** 3 * ROUNDING  # the floats' own rounding` | 64.0 has 3 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier8_constraints` (4)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier8_constraints/declared.py` | 55 | `growth = 1.0 + 16.0 * (len(pattern) + 1) * size * ROUNDING  # the floats' own rounding` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier8_constraints/declared.py` | 215 | `growth = 1.0 + 64.0 * (len(active) + 1) ** 3 * ROUNDING  # the floats' own rounding` | 64.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier8_constraints/declared.py` | 309 | `growth = 1.0 + 64.0 * (len(active) + size + 1) ** 3 * ROUNDING  # the floats' own rounding` | 64.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier8_constraints/declared.py` | 439 | `part = mul_up(row.mu.radius * 1.0000001, bound(row.partner.impulse))` | 1.0000001 has 8 significant digits: a figure, to be a dataset record with its source |

#### `engine/tier9_oscillation` (8)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `engine/tier9_oscillation/air_drag.py` | 51 | `SPHERE_REGIME = (1.0e3, 2.0e5)` | 2.0e5 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier9_oscillation/chain.py` | 120 | `return qa * qa * 0.125` | 0.125 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier9_oscillation/elliptic.py` | 26 | `if top - bottom <= 4e-16 * top:` | 4e-16 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier9_oscillation/functions.py` | 17 | `LN2 = Quantity(0.6931471805599453, DIMENSIONLESS, math.ulp(0.6931471805599453))` | 0.6931471805599453 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier9_oscillation/functions.py` | 17 | `LN2 = Quantity(0.6931471805599453, DIMENSIONLESS, math.ulp(0.6931471805599453))` | 0.6931471805599453 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier9_oscillation/functions.py` | 19 | `LARGEST_EXPONENT = 700.0  # e^700 is 1e304, near the top of binary64` | 700.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier9_oscillation/spring.py` | 176 | `return found * (8.0 / 15.0)` | 15.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `engine/tier9_oscillation/units.py` | 21 | `LIGHT = Quantity(299792458.0, METRE_PER_SECOND)  # exact: the metre is defined by it` | 299792458.0 has 10 significant digits: a figure, to be a dataset record with its source |

#### `simulation/presets` (155)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R3 | `simulation/presets/bounce_drag.py` | 50 | `MAXWELL_SLOPE = 0.00365  # Table V of Maxwell (1866): mu = 0.01878 (1 + 0.00365 theta), theta in C` | 0.00365 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 51 | `ROOM_CELSIUS = 40.0  # the air of the drop lies between 0 C and this, the viscosity's range` | 40.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 53 | `REYNOLDS_CEILING = 2.0e5  # Re * C_D rises with Re below 2.14e5 (tests/test_evidence_data.py)` | 2.0e5 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 55 | `MARGIN = 1.001  # under 1e-4 of each figure, and each carries this share on top of it` | 1.001 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 63 | `first, second, third = re / 5.0, re / 2.63e5, re / 1.0e6` | 2.63e5 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 65 | `24.0 / re` | 24.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 66 | `+ 2.6 * first / (1.0 + first**1.52)` | 1.52 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 66 | `+ 2.6 * first / (1.0 + first**1.52)` | 2.6 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 67 | `+ 0.411 * second**-7.94 / (1.0 + second**-8.00)` | 0.411 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 67 | `+ 0.411 * second**-7.94 / (1.0 + second**-8.00)` | 7.94 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 67 | `+ 0.411 * second**-7.94 / (1.0 + second**-8.00)` | 8.00 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/bounce_drag.py` | 115 | `for re in _span(1.0e-3, REYNOLDS_FLOOR)` | 1.0e-3 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 36 | `EARTH_A, EARTH_E = 1.00000261, 0.01671123` | 0.01671123 has 7 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 36 | `EARTH_A, EARTH_E = 1.00000261, 0.01671123` | 1.00000261 has 9 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 46 | `scene.add_lagrangian_system("Pendulum", "double pendulum", _at_rest(120.0, 120.0))` | 120.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 46 | `scene.add_lagrangian_system("Pendulum", "double pendulum", _at_rest(120.0, 120.0))` | 120.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 55 | `scene.add_lagrangian_system(name, "pendulum", _at_rest(60.0))` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 62 | `scene.add_lagrangian_system("Cycloid", "bead on a cycloid", _at_rest(-179.0))` | 179.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 65 | `scene.add_lagrangian_system("Low on the cycloid", "bead on a cycloid", _at_rest(-60.0))` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 74 | `name, "bead on a hoop", _at_rest(10.0), {"spin": decimal(spin, RATE)}` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 83 | `scene.add_lagrangian_system(name, "pendulum", _at_rest(60.0))` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 95 | `for name, exponent in (("Newton's law, n = 2", 2.0), ("n = 2.1", 2.1)):` | 2.1 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 109 | `for name, degrees in (("Regular, from 10 degrees", 10.0), ("Chaotic, from 120 degrees", 120.0)):` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 109 | `for name, degrees in (("Regular, from 10 degrees", 10.0), ("Chaotic, from 120 degrees", 120.0)):` | 120.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 146 | `scene.stop_at_time(50 * 365 * DAY)` | 365 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 166 | `for name, start in (("At L4", _corner(60.0)), ("Tadpole, from 80 degrees", _corner(80.0)),` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 166 | `for name, start in (("At L4", _corner(60.0)), ("Tadpole, from 80 degrees", _corner(80.0)),` | 80.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier10.py` | 167 | `("Near L4, 2% farther out", _corner(60.0, 0.02))):  # fmt: skip` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11a_history.py` | 50 | `OIL_DENSITY = decimal("0.9199", DENSITY) * 1000.0  # printed in g/cm^3` | 1000.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11a_history.py` | 101 | `return Quantity(2.76e-6, METRE, 0.005e-6)` | 0.005e-6 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11a_history.py` | 101 | `return Quantity(2.76e-6, METRE, 0.005e-6)` | 2.76e-6 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11a_history.py` | 133 | `FIRST_PUSH = GRAIN * GROUND_PULL / 3400.0  # 36 degrees of twist = 1/3400 grain (p. 573)` | 3400.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11a_history.py` | 135 | `DEGREE = PI / 180.0` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11a_history.py` | 156 | `centre = 100.0 * n  # each trial its own balance, 100 m from the next` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11a_history.py` | 179 | `return 36.0 * (factor / (chord * chord)) * (first_chord * first_chord / first_factor)` | 36.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11c.py` | 47 | `cells=(1024,),` | 1024 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11c.py` | 82 | `scene.add_probe("probe", "plane", (0.45, 0.3))` | 0.45 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11c.py` | 113 | `angular_frequency=decimal("628318530.7179586", SECOND**-1), phase=1.5707963267948966,` | 1.5707963267948966 has 17 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11c.py` | 184 | `scene.add_driven_charge("watcher", decimal("0.000000001", COULOMB), Rest((0.0, 10.0, 0.0)))` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11c.py` | 205 | `"magnetron", "line", "oscillating", (0.03075,), 1, decimal("1", AMPERE / METRE),` | 0.03075 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11c.py` | 209 | `scene.add_probe(f"hot {j + 1}", "line", (0.030625 + 0.06125 * j,))` | 0.030625 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11c.py` | 209 | `scene.add_probe(f"hot {j + 1}", "line", (0.030625 + 0.06125 * j,))` | 0.06125 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11c.py` | 211 | `scene.add_probe(f"cold {j + 1}", "line", (0.06125 * (j + 1),))` | 0.06125 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 33 | `angle = decimal(degrees, DIMENSIONLESS) * (functions.PI / 180.0)` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 39 | `return decimal(text, DIMENSIONLESS) * (functions.PI / 180.0)` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 125 | `theta = decimal(angle, DIMENSIONLESS) * (functions.PI / 180.0)` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 136 | `theta = decimal(angle, DIMENSIONLESS) * (functions.PI / 180.0)` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 202 | `def _water_against_air(wavelength=589.3e-9):` | 589.3e-9 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 214 | `theta = decimal(angle, DIMENSIONLESS) * (functions.PI / 180.0)` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 223 | `predicted = functions.degrees(fresnel.brewster_angle(1.0, n)) * 60.0` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 233 | `radius = functions.degrees(deviation.bow_radius(n, 1)) * 60.0` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d.py` | 234 | `second = functions.degrees(deviation.bow_radius(n, 2)) * 60.0` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier11d_bench.py` | 85 | `m(f"{float(width) * 0.5e-6}"), m("0.5e-6"), m("50e-6"),` | 0.5e-6 has 1 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_einstein.py` | 33 | `"Heavy disc", 521, Vector(decimal("24e-9", METRE), decimal("19.7e-9", METRE)),` | 521 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 18 | `CO2_CRITICAL = (304.1282, 7.3773e6)  # Span and Wagner's T_c in K and P_c in Pa` | 304.1282 has 7 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 18 | `CO2_CRITICAL = (304.1282, 7.3773e6)  # Span and Wagner's T_c in K and P_c in Pa` | 7.3773e6 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 23 | `scene.add_van_der_waals("At t = 0.9", 0.9, 4.0, [(100.0, 0.9, 0.5)])` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 29 | `scene.add_van_der_waals("Carbon dioxide at 0 C", 273.15 / 304.1282, 4.0,` | 273.15 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 29 | `scene.add_van_der_waals("Carbon dioxide at 0 C", 273.15 / 304.1282, 4.0,` | 304.1282 has 7 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 30 | `[(100.0, 273.15 / 304.1282, 0.5)], critical=CO2_CRITICAL)  # fmt: skip` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 30 | `[(100.0, 273.15 / 304.1282, 0.5)], critical=CO2_CRITICAL)  # fmt: skip` | 273.15 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 30 | `[(100.0, 273.15 / 304.1282, 0.5)], critical=CO2_CRITICAL)  # fmt: skip` | 304.1282 has 7 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 36 | `scene.add_van_der_waals("Through boiling", 0.9, 3.0, [(60.0, 0.9, 0.55)])` | 0.55 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 36 | `scene.add_van_der_waals("Through boiling", 0.9, 3.0, [(60.0, 0.9, 0.55)])` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 38 | `[(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])  # fmt: skip` | 0.55 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 38 | `[(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])  # fmt: skip` | 0.55 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 38 | `[(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])  # fmt: skip` | 1.1 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 38 | `[(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])  # fmt: skip` | 1.1 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 38 | `[(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])  # fmt: skip` | 20.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 38 | `[(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])  # fmt: skip` | 20.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 38 | `[(20.0, 1.1, 3.0), (20.0, 1.1, 0.55), (20.0, 0.9, 0.55)])  # fmt: skip` | 20.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 44 | `scene.add_van_der_waals("At t_c", 1.0, 3.0, [(100.0, 1.0, 0.5)])` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 45 | `scene.add_van_der_waals("Above, t = 1.2", 1.2, 3.0, [(100.0, 1.2, 0.5)])` | 1.2 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 45 | `scene.add_van_der_waals("Above, t = 1.2", 1.2, 3.0, [(100.0, 1.2, 0.5)])` | 1.2 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 45 | `scene.add_van_der_waals("Above, t = 1.2", 1.2, 3.0, [(100.0, 1.2, 0.5)])` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 61 | `dieterici = Quantity(2.0 / math.e**2, DIMENSIONLESS, radius=4.0e-16)` | 4.0e-16 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_fluids.py` | 63 | `("van der Waals: Z_c = 3/8", _density_of(Quantity(0.375), temperature, pressure), density),` | 0.375 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_gas.py` | 101 | `FIGURE_MAXIMUM = 20.0  # the figure's intensity at its maximum, V = 1: its own units` | 20.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_gas.py` | 148 | `height = decimal(f"{spaces * 3.8}e-9", METRE)  # 3.8 nm of tube a space: chosen` | 3.8 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_ising.py` | 72 | `scene.add_spin_lattice("A ring of 256 at t = 0.8", 256, _reduced("0.8"), axes=1,` | 256 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_ising.py` | 117 | `rows.append(("Onsager and Yang's lattice: beta = 1/8", Quantity(0.125), ISING[label]))` | 0.125 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_piston.py` | 54 | `name, 264, Vector(length, width), decimal("273.15", KELVIN),` | 264 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_piston.py` | 70 | `name, 264, Vector(length, width), decimal("273.15", KELVIN),` | 264 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_piston.py` | 89 | `name, 264, Vector(length, width), decimal("273.15", KELVIN),` | 264 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_piston.py` | 103 | `P_STANDARD = 101325.0  # Pa: 760 mm of mercury, the standard atmosphere, exact by definition` | 101325.0 has 7 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_piston.py` | 142 | `("Kinetic theory, γ = 7/5 for a diatomic gas", 1.4, DIATOMIC_RANGE),` | 1.4 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_piston.py` | 160 | `k_t = BOLTZMANN.value * 273.16  # k exact since 2019` | 273.16 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier12_transport.py` | 30 | `for name, count, corner in (("Packing 0.010", 330, "0"), ("Packing 0.005", 165, "30e-9")):` | 165 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier13a_diffusion.py` | 23 | `D = 4.25e-10  # m²/s, fluorescein in water (Culbertson et al. 2002)` | 4.25e-10 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier13a_diffusion.py` | 24 | `RELEASE = 50.0  # s: the grid's drop is the closed form this long before the grid starts (A13a.0.2)` | 50.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier13a_diffusion.py` | 56 | `STREAM_CENTRE = 7.5e-3  # m: the window runs from -2.5 mm to 17.5 mm, the drop starts at the origin` | 7.5e-3 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier1_curvilinear.py` | 86 | `month = decimal("27.321661", SECOND) * 86400.0` | 86400.0 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier2.py` | 424 | `ROUNDING = 4.5e-16` | 4.5e-16 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier4_rockets.py` | 154 | `between = 41.0 * scene.step_size.value**2 / 2.0` | 41.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_neptune.py` | 28 | `LAST_DIGIT = 1.0 / 120.0  # degrees: half a minute of arc, the last printed digit of a longitude` | 120.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_neptune.py` | 32 | `FAMILY_STEP = 0.042` | 0.042 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_neptune.py` | 114 | `august = neptune.longitude_of_date("Adams, October 1845", neptune.julian_day(1846, 8, 4))[0]` | 1846 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 134 | `return fall.widened_by(Quantity(fall.value * speed.value * 60.0 / gap.value, METRE))` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 145 | `fall = fall.widened_by(Quantity(fall.value * angle.value**2 / 12.0, METRE))` | 12.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 197 | `SECONDS_PER_RADIAN = 180.0 * 3600.0 / math.pi` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 197 | `SECONDS_PER_RADIAN = 180.0 * 3600.0 / math.pi` | 3600.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 351 | `ARCMINUTES_PER_RADIAN = 180.0 * 60.0 / math.pi` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 351 | `ARCMINUTES_PER_RADIAN = 180.0 * 60.0 / math.pi` | 60.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 352 | `AU_METRES = 149597870700.0  # exact (IAU 2012 Resolution B2)` | 149597870700.0 has 13 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 413 | `end = (last_day - day) * 24.0 + sunsets()[last_day] + last_hours + 0.5 - ut` | 24.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 424 | `start = ((day - FIRST_NIGHT) * 24.0 + sunsets()[day] + float(hours) - _start_ut()) * 3600.0` | 24.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 424 | `start = ((day - FIRST_NIGHT) * 24.0 + sunsets()[day] + float(hours) - _start_ut()) * 3600.0` | 3600.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 425 | `window = (start - 1800.0, start + 1800.0)` | 1800.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_newton_2.py` | 425 | `window = (start - 1800.0, start + 1800.0)` | 1800.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_oblate.py` | 57 | `WGS84_A, WGS84_F = 6378137.0, 1.0 / 298.257223563` | 298.257223563 has 12 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_oblate.py` | 57 | `WGS84_A, WGS84_F = 6378137.0, 1.0 / 298.257223563` | 6378137.0 has 8 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_oblate.py` | 217 | `return rate * DAY * (180.0 / angles.PI)` | 180.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_predictions.py` | 236 | `run.run(43200.0, 7603200.0)` | 43200.0 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier5_predictions.py` | 236 | `run.run(43200.0, 7603200.0)` | 7603200.0 has 8 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 67 | `"Near the least axis": (0.95, 0.0, (1 - 0.95**2) ** 0.5 / 3.0),` | 0.95 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 67 | `"Near the least axis": (0.95, 0.0, (1 - 0.95**2) ** 0.5 / 3.0),` | 0.95 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 68 | `"Near the middle axis": (0.03, 0.4995, 0.0),` | 0.4995 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 69 | `"Near the greatest axis": (0.0, 0.15, (1 - 4 * 0.15**2) ** 0.5 / 3.0),` | 0.15 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 69 | `"Near the greatest axis": (0.0, 0.15, (1 - 4 * 0.15**2) ** 0.5 / 3.0),` | 0.15 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 83 | `a, b, c = 2.30, 1.20, 0.96` | 0.96 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 83 | `a, b, c = 2.30, 1.20, 0.96` | 1.20 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 83 | `a, b, c = 2.30, 1.20, 0.96` | 2.30 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 85 | `low, high = moments[0] * 1.0001, moments[1] * 0.9999` | 0.9999 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 85 | `low, high = moments[0] * 1.0001, moments[1] * 0.9999` | 1.0001 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 94 | `scale = roll / (roll_days * 86400.0)  # the periods scale as 1/\|L\|` | 86400.0 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 147 | `w = toutatis_spin(circling.value / roll.value, roll.value / 86400.0)` | 86400.0 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 152 | `scene.stop_at_time(DAY * 40.0)` | 40.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 178 | `scene.stop_at_time(DAY * 1600.0)` | 1600.0 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier6_3d.py` | 202 | `scene.stop_at_time(DAY * 365.25)` | 365.25 has 5 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 326 | `COULOMB_LOAD_LIVRES = 2474` | 2474 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 327 | `LIVRE_KG = 0.4895  # the livre poids de marc: a conventional factor, untraced to a page (notes)` | 0.4895 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 330 | `PULL_RISE = 10.0  # the pull rises by this many times its start each second: above the rate` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 332 | `PULL_BEGIN = 0.999  # the pull begins at this fraction of the model's start at the rest age` | 0.999 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 334 | `KINETIC_MU = 0.108  # A8.3: the sliding coefficient the law starts at, Coulomb's art. 44 (the notes)` | 0.108 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 342 | `return SaturatingRepose(KINETIC_MU, 0.4647, 0.943)` | 0.4647 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 342 | `return SaturatingRepose(KINETIC_MU, 0.4647, 0.943)` | 0.943 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 390 | `load = COULOMB_LOAD_LIVRES * LIVRE_KG * 9.82022  # N, the planet's pull at the ground` | 9.82022 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier8.py` | 412 | `load = COULOMB_LOAD_LIVRES * LIVRE_KG * 9.82022  # N` | 9.82022 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9.py` | 294 | `frequency = omega * (1.0 / (2.0 * 3.141592653589793))` | 3.141592653589793 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9.py` | 360 | `frequency = omega * (1.0 / (2.0 * 3.141592653589793))` | 3.141592653589793 has 16 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9.py` | 377 | `mass * 16.0 / (period * period),` | 16.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9.py` | 395 | `collapse = period * (1.0 / sqrt(Quantity(48.0, DIMENSIONLESS)))` | 48.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_collisions.py` | 180 | `_stack(scene, "Stiff top", "0.4", 0.0 * METRE, speed, floor, between * 100.0)` | 100.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 42 | `FOOT = 12.0 * INCH` | 12.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 43 | `DOME = 220.0 * FOOT  # Exp. 13, "220 English feet"` | 220.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 44 | `LANTERN = 272.0 * FOOT  # Exp. 14` | 272.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 68 | `NEWTON_WATER = 16600.0 * GRAIN / ((PI / 6.0) * (5.0 * INCH) ** 3)` | 16600.0 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 69 | `NEWTON_AIR = NEWTON_WATER / 860.0` | 860.0 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 99 | `c_d = Quantity(0.42, DIMENSIONLESS)` | 0.42 has 2 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 105 | `span = [sphere_drag_coefficient(LOWEST_RE * (top / LOWEST_RE) ** (k / 50.0))` | 50.0 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 189 | `LEAD_INCHES = f"{(6.0 * 11520 * 64.79891e-6 / (math.pi * 11340.0)) ** (1 / 3) / 0.0254:.3f}"` | 0.0254 has 3 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 189 | `LEAD_INCHES = f"{(6.0 * 11520 * 64.79891e-6 / (math.pi * 11340.0)) ** (1 / 3) / 0.0254:.3f}"` | 11340.0 has 6 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 189 | `LEAD_INCHES = f"{(6.0 * 11520 * 64.79891e-6 / (math.pi * 11340.0)) ** (1 / 3) / 0.0254:.3f}"` | 11520 has 4 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/tier9_drag.py` | 189 | `LEAD_INCHES = f"{(6.0 * 11520 * 64.79891e-6 / (math.pi * 11340.0)) ** (1 / 3) / 0.0254:.3f}"` | 64.79891e-6 has 7 significant digits: a figure, to be a dataset record with its source |
| R3 | `simulation/presets/universes.py` | 244 | `sound = LIGHT * 10.0` | 10.0 has 3 significant digits: a figure, to be a dataset record with its source |

### R4, assumptions

#### `engine/tier0_kinematics_scalar` (53)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 53 | `Assumption(` | id A0.3 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 61 | `Assumption(` | id A0.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 72 | `Assumption(` | id A0.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 89 | `Assumption(` | id A0.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 102 | `Assumption(` | id A0.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 145 | `Assumption(` | id A0.9 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 157 | `Assumption(` | id A0.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 199 | `Assumption(` | id A0.12 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 207 | `Assumption(` | id A0.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 219 | `Assumption(` | id A0.14 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 228 | `Assumption(` | id A0.15 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 239 | `Assumption(` | id A0.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 254 | `Assumption(` | id A0.17 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 261 | `Assumption(` | id A0.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 269 | `Assumption(` | id A0.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 277 | `Assumption(` | id A0.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 290 | `Assumption(` | id A0.21 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 302 | `Assumption(` | id A0.41 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/assumptions.py` | 312 | `Assumption(` | id A0.42 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/closed_form.py` | 56 | `if a.lower <= 0.0 <= a.upper:  # A0.11` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/closed_form.py` | 94 | `return []  # A0.19` | cites A0.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/closed_form.py` | 95 | `if q.lower <= 0.0 <= q.upper:  # A0.11` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/closed_form.py` | 98 | `if p.lower <= 0.0 <= p.upper:  # A0.11` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/particle.py` | 67 | `if dt.lower <= 0.0:  # A0.17` | cites A0.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/particle.py` | 69 | `truncation = 0.5 * abs(self._a) * dt * dt  # A0.16: Euler's error this step, a held (A0.15)` | cites A0.16, A0.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 34 | `# --- the arithmetic every bound below is proven for (A0.7) -------------------` | cites A0.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 86 | `object.__setattr__(self, "temperature", temperature)  # A0.42: kelvins, a base dimension` | cites A0.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 87 | `object.__setattr__(self, "current", current)  # A0.41: amperes, a base dimension` | cites A0.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 290 | `# A0.8: the ends value ∓ radius, rounded outward by the sign of TwoSum's exact error` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 329 | `raise AttributeError("a Quantity cannot be changed once made")  # A0.12` | cites A0.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 332 | `return self  # it never changes, so a copy is itself (A0.12)` | cites A0.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 338 | `# rebuilt from its value and both ends, bit for bit (A0.4)` | cites A0.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 356 | `if (value - (below - t)) - (lower + t) > 0.0:  # A0.8: rounded down; one step up holds it` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 360 | `if (upper - (above - t)) - (value + t) > 0.0:  # A0.8` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 382 | `# A0.8: x + y lies in [la + lb, ua + ub]. Each end sum is rounded to nearest, s, with` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 385 | `# number outward holds otherwise. The nominal value is the sum rounded once (A0.4).` | cites A0.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 401 | `if other is self:  # A0.20: one number, less itself, is exactly zero` | cites A0.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 415 | `# A0.8: -x lies in [-upper, -lower], exactly, since negation never rounds` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 419 | `# A0.8: \|x\| for x in [lower, upper] lies in [0, max(\|lower\|, \|upper\|)] when the range holds` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 445 | `# A0.8: the product's rounding error, plus \|(a + da)(b + db) - ab\| at its widest.` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 465 | `if abs(b) <= other.radius:  # A0.11` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 467 | `q = a / b  # A0.8: exact when q * b gives a back exactly, else within half an ulp` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 471 | `radius = h  # A0.8: the midpoint's rounding alone, when both ranges are points` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 480 | `radius = _up(h + N / D)  # A0.8: h + (ra + \|a/b\|·rb) / (\|b\| − rb), two roundings under _up` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 523 | `def __eq__(self, other):  # A0.9` | cites A0.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 587 | `if m[0] * ratio[1] >= ratio[0] * m[1]:  # A0.8: the written decimal holds the rational` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 610 | `return math.nextafter(f, math.inf) if fn * d < n * fd else f  # A0.8: never below the rational` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 624 | `while steps * scale_up * d < n * scale_down:  # A0.8: the decimal read back holds width, exactly` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 641 | `# The ends: value ∓ radius rounded outward by the sign of TwoSum's exact error (A0.8),` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 651 | `# A0.2: an infinite or undefined value or radius, or an end past binary64, leaves an end` | cites A0.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/quantity.py` | 783 | `if place > 400:  # A0.10: far beyond binary64's largest number` | cites A0.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/rate_law.py` | 106 | `if dt.lower <= 0.0:  # A0.17` | cites A0.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier0_kinematics_scalar/rate_law.py` | 111 | `reach = abs(self._x) * u * u / (2.0 * (1.0 - u))  # A0.45: Euler's error this step` | cites A0.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier10_analytical` (35)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier10_analytical/action.py` | 41 | `return fine, abs(fine - coarse) / 15.0  # A10.10: Richardson's estimate` | cites A10.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/assumptions.py` | 28 | `Assumption(` | id A10.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier10_analytical/assumptions.py` | 45 | `Assumption(` | id A10.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier10_analytical/assumptions.py` | 54 | `Assumption(` | id A10.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier10_analytical/assumptions.py` | 63 | `Assumption(` | id A10.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier10_analytical/assumptions.py` | 73 | `Assumption(` | id A10.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier10_analytical/assumptions.py` | 122 | `Assumption(` | id A10.12 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier10_analytical/assumptions.py` | 139 | `Assumption(` | id A10.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier10_analytical/assumptions.py` | 148 | `Assumption(` | id A10.14 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier10_analytical/brackets.py` | 39 | `surely = bracket.lower > 0.0 or bracket.upper < 0.0  # A10.13: proven to change` | cites A10.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/catalog.py` | 37 | `TURNING_EARTH = {**EARTH, "spin": SIDEREAL_RATES["earth"]}  # A5.30: the Earth turns` | cites A5.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/central.py` | 39 | `METRICS = ("euclidean", "manhattan", "chebyshev")  # A1.3: the metrics a universe may bend to` | cites A1.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/central.py` | 57 | `return self.exponent != 2.0  # A10.16: the eccentricity vector is promised at n = 2 alone` | cites A10.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/central.py` | 94 | `return q[0] * (c + s if metric == "manhattan" else larger(c, s))  # A1.3 bent` | cites A1.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/chaos.py` | 111 | `if upper - lower >= span:  # A10.11: the range covers the motion; no prediction holds` | cites A10.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/frames.py` | 62 | `first, second = vector(c, s), vector(-s, c)  # A10.12: the turning axes, inertially` | cites A10.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/frames.py` | 77 | `level = 1.0 - spin * spin * r * r * r / getattr(p, gm)  # A10.12: 1 - q, plumb to radius` | cites A10.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/frames.py` | 79 | `across = sqrt(cpl * cpl + spl * spl)  # A10.12: tan phi = (1 - q) tan phi_plumb` | cites A10.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/frames.py` | 82 | `up = vector(cp * ca, cp * sa, sp)  # A10.12: the ground's axes, as the stars see them` | cites A10.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/integrators.py` | 26 | `NEWTON_LIMIT = 40  # iterations before an implicit step is refused (A10.8)` | cites A10.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/integrators.py` | 128 | `mass = separable_mass(system, q, t)  # A10.9` | cites A10.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/integrators.py` | 255 | `if entry.lower > 0.0 or entry.upper < 0.0:  # A10.7: surely nonzero` | cites A10.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/krawczyk.py` | 22 | `INFLATIONS = 4  # boxes tried before a step is not proven (A10.8)` | cites A10.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/krawczyk.py` | 23 | `HALVINGS = 3  # times a step whose box fails is halved before it is refused (Q4, A10.8)` | cites A10.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/krawczyk.py` | 34 | `return None  # A10.8: K(X) leaves X, so nothing is proven` | cites A10.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/krawczyk.py` | 73 | `return None  # A10.8: no box tried holds its own image, so nothing is proven` | cites A10.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/lagrangian.py` | 48 | `if sign not in (1, -1):  # A10.1: L = T - U, or the "what if" L = T + U` | cites A10.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/lagrangian.py` | 141 | `return linear.solve(mass, right)  # A10.3: refused where a pivot may be zero` | cites A10.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/noether.py` | 125 | `continue  # A10.6: exactly zero, by L's form` | cites A10.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/noether.py` | 127 | `if lower > 0.0 or upper < 0.0:  # A10.6: surely nonzero, so nothing is promised` | cites A10.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/noether.py` | 129 | `found = EVIDENCE  # A10.6: zero within its range, at the states checked` | cites A10.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/numbers.py` | 291 | `if whole and exponent.dimension == DIMENSIONLESS:  # A10.2: an exact whole exponent` | cites A10.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/numbers.py` | 293 | `return exp(exponent * log(x))  # A9.5: log and exp refuse x <= 0, dim x, dim a` | cites A9.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/section.py` | 82 | `window = abs(fine - coarse) * h  # A10.14: the cubic's distance from the quintic's root` | cites A10.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier10_analytical/typed.py` | 188 | `u_tree = parse(potential, shared)  # A10.15: U of the places at one moment and of t` | cites A10.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier11a_charge` (40)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier11a_charge/charged_world.py` | 26 | `require(charge, COULOMB, "a charge")  # A11.1` | cites A11.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/closed_form.py` | 45 | `if target.lower <= 0.0:  # A11.18: like charges that attract hang together` | cites A11.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/coulomb.py` | 40 | `if sign not in (1.0, -1.0):  # A11.81: a universe's law has one of two signs` | cites A11.81, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/coulomb.py` | 42 | `checked_excess(delta)  # A11.3: the exponent 2 + delta, delta within the bend's range` | cites A11.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/coulomb.py` | 73 | `if not LEAST_EXCESS <= value <= MOST_EXCESS:  # A11.3: within the range a bend allows` | cites A11.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/coulomb.py` | 117 | `reads = "electric"  # A5.12: read per coulomb, in volts and V/m, apart from gravitation` | cites A5.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/coulomb.py` | 123 | `require(charge, COULOMB, "a charge")  # A11.1` | cites A11.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/coulomb.py` | 139 | `if count != len(self.charges):  # A11.1: one charge for each member` | cites A11.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/coulomb.py` | 169 | `push = self._pair_force(q, x, other, at, metric)  # A2.18: one end each` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/electrostatics.py` | 35 | `require(charge, COULOMB, "a charge")  # A11.1` | cites A11.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/electrostatics.py` | 51 | `require(charge, COULOMB, "a charge")  # A11.1` | cites A11.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/electrostatics.py` | 57 | `if gap.lower <= 0.0 <= gap.upper:  # A0.11: on the shell the field jumps` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/electrostatics.py` | 62 | `if r.lower <= 0.0:  # A0.11: the closed form is 0/0 at the centre` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/elliptic.py` | 30 | `_TINY = 1e-12  # the AGM stops once c is below this: the next c is below 1e-24 (A11.10)` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/elliptic.py` | 47 | `if m.lower < 0.0 or m.upper >= 1.0:  # A11.10: K and E are taken for 0 <= m < 1` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/elliptic.py` | 61 | `following = abs(c).upper ** 2 / (4.0 * floor)  # A11.10: c' = c^2 / (4 a')` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/elliptic.py` | 72 | `if m.radius > _WIDE:  # A11.10: monotone, so bounded by its ends` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/elliptic.py` | 83 | `if m.radius > _WIDE:  # A11.10: monotone, so bounded by its ends` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 60 | `total = total.widened_by(2.0 * _bound(term))  # A11.10: the tail is below twice its head` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 63 | `if x.radius:  # A11.10: \|e^(x + d) - e^x\| <= e^x \|d\| / (1 - \|d\|)` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 78 | `tail = _bound(term) / (1.0 - _bound(square))  # A11.10: a geometric bound on the rest` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 90 | `if x.lower <= 0.0:  # A11.10, A0.11` | cites A11.10, A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 97 | `if x.radius:  # A11.10: \|ln(x + d) - ln x\| <= \|d\| / (x - \|d\|)` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 117 | `term = power_ / float(n)  # A11.10: 1/n's rounding counted by the division (A0.8)` | cites A11.10, A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 137 | `return total.widened_by(_bound(term))  # A11.10: an alternating series' tail` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 164 | `if y.lower >= 0.0:  # A11.10: y is wholly non-negative` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 166 | `if y.upper < 0.0:  # A11.10: y is wholly negative` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 168 | `raise IndeterminateError(  # A11.10: y's range holds 0 and reaches below it` | cites A11.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/functions.py` | 174 | `raise IndeterminateError(  # A0.11: the box holds the origin, which has no angle` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/lorentz.py` | 26 | `if isinstance(field, Vector):  # A11.7: a flat scene's B is the number across its plane` | cites A11.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/magnetic.py` | 71 | `if sqrt(squared).lower < self.radius.upper:  # A11.9: a place within the wire is refused` | cites A11.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/magnetic.py` | 108 | `elif axis is not None:  # A11.7: a flat scene's loop lies in its plane` | cites A11.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/magnetic.py` | 125 | `if alpha2.lower <= 0.0:  # A11.9: the wire itself is refused` | cites A11.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/magnetic.py` | 155 | `if isinstance(moment, Vector) and at.axes == 2:  # A11.7: its field would leave the plane` | cites A11.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/units.py` | 51 | `SPEED_OF_LIGHT = decimal("299792458", METRE_PER_SECOND)  # A11.2: exact, SI 2019` | cites A11.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/units.py` | 52 | `ELEMENTARY_CHARGE = decimal("1.602176634e-19", COULOMB)  # A11.2: exact, SI 2019` | cites A11.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/units.py` | 55 | `)  # A11.2: CODATA 2018, measured` | cites A11.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/units.py` | 56 | `EPSILON0 = 1.0 / (MU0 * SPEED_OF_LIGHT * SPEED_OF_LIGHT)  # A11.2: derived once, F/m` | cites A11.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/units.py` | 57 | `COULOMB_CONSTANT = MU0 * SPEED_OF_LIGHT * SPEED_OF_LIGHT / (4.0 * PI)  # A11.2: N m^2/C^2` | cites A11.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11a_charge/units.py` | 61 | `# range three standard uncertainties (A0.40).` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier11b_induction` (37)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier11b_induction/assumptions.py` | 26 | `Assumption(` | id A11.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 38 | `Assumption(` | id A11.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 52 | `Assumption(` | id A11.21 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 64 | `Assumption(` | id A11.22 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 101 | `Assumption(` | id A11.24 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 109 | `Assumption(` | id A11.25 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 128 | `Assumption(` | id A11.26 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 138 | `Assumption(` | id A11.27 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 146 | `Assumption(` | id A11.28 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/assumptions.py` | 161 | `Assumption(` | id A11.29 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11b_induction/eddy.py` | 41 | `if inner.lower <= 0.0 or (outer - inner).lower <= 0.0:  # A11.29: a wall has a thickness` | cites A11.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/eddy.py` | 72 | `if (outer - inner).lower <= 0.0:  # A11.29: a wall has a thickness` | cites A11.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/eddy.py` | 100 | `if offset is not None and (offset.value != 0.0 or offset.radius != 0.0):  # A11.29` | cites A11.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/eddy.py` | 105 | `tail = TAIL * abs(fine)  # A11.29: the rings beyond the reach, proven below this share` | cites A11.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/field_energy.py` | 53 | `if not ring.perfect:  # A11.22: only a ring with no resistance keeps its flux` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/flux.py` | 24 | `THIN_RING = 0.1  # the thin-ring formula is used for b/a at most this (A11.22)` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/flux.py` | 85 | `if points < 8 or points % 2:  # A11.19: the check at half the points needs an even N` | cites A11.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/flux.py` | 110 | `if m.upper >= 1.0:  # A11.23: coincident circles have no finite mutual inductance` | cites A11.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/flux.py` | 129 | `if ratio.upper > THIN_RING or ratio.lower <= 0.0:  # A11.22: the thin-ring formula's domain` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/flux.py` | 133 | `next_term = MU0 * radius * ratio * ratio * (logarithm + 1.0)  # A11.22: declared, unproven` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/induced_field.py` | 77 | `if centre.axes == 3 and axis is None:  # A11.25: a solenoid in space has an axis` | cites A11.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/induced_field.py` | 123 | `if where is None:  # A11.25: on the wall the field lies between the two forms` | cites A11.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/induced_field.py` | 139 | `if m.upper >= 1.0:  # A11.25: on the wire the potential has no finite value` | cites A11.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/induced_field.py` | 197 | `if points < 8 or points % 2:  # A11.25: the check at half the points needs an even count` | cites A11.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/motional.py` | 48 | `if pieces < 2 or pieces % 2:  # A11.20: the check at half the pieces needs an even count` | cites A11.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/motional.py` | 78 | `if resistance.lower <= 0.0:  # A11.22: a bar with no resistance has no time constant` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/network.py` | 43 | `if total.lower <= 0.0:  # A11.23: the field's energy must be above zero` | cites A11.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/quasi_static.py` | 29 | `if time_scale.lower <= 0.0:  # A11.26: a source changing in no time has no quasi-static limit` | cites A11.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/ring.py` | 34 | `if lenz_sign not in (1, -1):  # A11.21: Faraday's law has one of two signs` | cites A11.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/ring.py` | 49 | `if lenz_sign not in (1, -1):  # A11.21` | cites A11.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/ring.py` | 51 | `if resistivity.lower < 0.0:  # A11.22: a resistance is never negative` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/ring.py` | 69 | `if self.perfect:  # A11.22: a perfect ring has no time constant; its flux is kept` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/ring.py` | 84 | `if self.perfect:  # A11.22: a perfect ring's current follows from the flux it keeps` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/ring.py` | 87 | `tau = self.time_constant * float(s)  # A11.21: reversed, the current runs away` | cites A11.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/ring.py` | 93 | `drift = abs(emf_rate_bound) * reach  # A11.24: the EMF's change within the step` | cites A11.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/ring.py` | 109 | `if not self.perfect:  # A11.22: only a ring with no resistance keeps its flux` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11b_induction/transformer.py` | 29 | `check_positive_definite([[primary, mutual], [mutual, secondary]])  # A11.23` | cites A11.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier11c_fields_that_move` (37)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier11c_fields_that_move/assumptions.py` | 33 | `Assumption(` | id A11.34 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11c_fields_that_move/assumptions.py` | 74 | `Assumption(` | id A11.37 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11c_fields_that_move/assumptions.py` | 136 | `Assumption(` | id A11.42 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11c_fields_that_move/assumptions.py` | 184 | `Assumption(` | id A11.46 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11c_fields_that_move/assumptions.py` | 197 | `Assumption(` | id A11.48 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier11c_fields_that_move/dispersion.py` | 50 | `cap = (PI / 2.0).upper  # an upper bound of pi/2, so of asin on [0, 1] (A11.38)` | cites A11.38, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/dispersion.py` | 58 | `low = 0.0  # not proven in 30 moves: asin(x.lower) >= 0 (A11.38)` | cites A11.38, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/dispersion.py` | 65 | `high = cap  # not proven in 30 moves: asin(x.upper) <= pi/2 <= cap (A11.38)` | cites A11.38, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/dispersion.py` | 177 | `painted = _up(abs(amplitude) * 8.0 * 2.0**-53 * math.prod(cells))  # A11.38: the floats` | cites A11.38, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/field_momentum.py` | 268 | `if not (grid.faraday_on and grid.ampere_on):  # A11.44: a what if bends the theorem` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/field_momentum.py` | 302 | `holds = None  # A11.44: Faraday's law or the displacement current switched off` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/field_momentum.py` | 306 | `)  # A11.44, A11.41: Poynting's theorem, the layer's drink in` | cites A11.44, A11.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/grid_rounding.py` | 86 | `# A11.39: kappa = sqrt((1 + r)/(1 - r)) = (1 + r)/sqrt(1 - r^2), r = S sqrt(d); its` | cites A11.39, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/layer_reflection.py` | 36 | `TARGET = 0.01  # the share a layer may return and still be called absorbing (A11.41)` | cites A11.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/layer_reflection.py` | 41 | `return found["returned"][1] <= target  # A11.41: the reflection as measured` | cites A11.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/layer_reflection.py` | 72 | `margin = max((steps - 2 * int(layer)) // 2 + 2, 2)  # 2 (layer + margin) > steps (A11.41)` | cites A11.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/layer_reflection.py` | 92 | `else:  # A11.50: E along the axes only as a swirl, Gauss's law kept` | cites A11.50, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/layer_reflection.py` | 191 | `r = _up(test.radius() + reference.radius())  # each value of either grid (A11.39)` | cites A11.39, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/retarded.py` | 222 | `return c * (t - tr) - numbers.sqrt(_dot(d, d))  # A11.34: news leaves at c, no sooner` | cites A11.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/retarded.py` | 269 | `)  # A11.43: R = 0 exactly where x is the charge's present place` | cites A11.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/retarded.py` | 277 | `_apart(R2, x, f"at {t} s")  # A11.43` | cites A11.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/retarded.py` | 304 | `_apart(R2, x, "now")  # A11.43, A11.48: undefined at the charge's own place` | cites A11.43, A11.48, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/units.py` | 40 | `if speed.lower <= 0.0:  # A11.51: light's speed is surely positive` | cites A11.51, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 28 | `POLARIZATIONS = ("in plane", "across", "both")  # A11.42: which components a flat grid holds` | cites A11.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 29 | `BOUNDARIES = ("periodic", "conducting", "absorbing")  # A11.41` | cites A11.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 54 | `while courant_against_limit(s, axes) > 0:  # A11.36: above the limit, step down` | cites A11.36, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 118 | `courant = checked_courant(courant, len(cells))  # A11.36, proven on the exact float` | cites A11.36, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 146 | `polarization = "both"  # A11.42: in space every component is held` | cites A11.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 150 | `self.dt = courant * self.cell / self.speed  # s, a float: one cell in S / c (A11.34)` | cites A11.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 151 | `self.eps0 = 1.0 / (MU0 * self.speed * self.speed)  # F/m, mu0's midpoint (A11.33)` | cites A11.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 156 | `self.faraday_on, self.ampere_on = True, True  # A11.51: what ifs switch either off` | cites A11.51, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 158 | `self.painted, self.sourced = False, False  # what has set the field: A11.33's share` | cites A11.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 201 | `return False  # A11.41: tangential E is zero on a wall, an absorbing layer's too` | cites A11.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 330 | `switched_on = self.faraday_on if law == "faraday" else self.ampere_on  # A11.51` | cites A11.51, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 354 | `self.E[a][index] -= kick  # A11.33: the current drains E, (dt / eps0) J` | cites A11.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 359 | `for a, index, keep, scale, alpha in self._layer["E" if law == "ampere" else "B"]:  # A11.41` | cites A11.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11c_fields_that_move/yee.py` | 363 | `drunk.append(alpha * both * both)  # A11.39: the loss's fall of the energy` | cites A11.39, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier11d_optics` (45)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier11d_optics/complex_numbers.py` | 32 | `if re.dimension != im.dimension:  # A11.58: one dimension for both parts` | cites A11.58, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/complex_numbers.py` | 74 | `if size.lower <= 0.0:  # A0.11: a divisor that may be zero` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/complex_numbers.py` | 100 | `def __eq__(self, other):  # A0.9` | cites A0.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/complex_numbers.py` | 197 | `raise IndeterminateError(  # A11.58: the root jumps across the negative real axis` | cites A11.58, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/deviation.py` | 41 | `if square.lower <= 0.0 or square.upper >= 1.0:  # A11.73: no stationary ray in the drop` | cites A11.73, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/deviation.py` | 69 | `if not (_slope(a, n, reflections) < 0.0 < _slope(b, n, reflections)):  # A11.73` | cites A11.73, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/deviation.py` | 97 | `if abs(leaving).upper >= 1.0:  # A11.73: total reflection at the prism's second face` | cites A11.73, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/diffraction.py` | 236 | `if k * z < 50.0:  # A11.70: Hankel's far form needs many wavelengths of distance` | cites A11.70, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/diffraction.py` | 272 | `if k * rho * a / z > 25.0:  # A11.70: J0's series is summed for arguments up to 25` | cites A11.70, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/diffraction.py` | 283 | `# the obliquity and distance (z/R)^2 within s^2/z^2, the 1/(i k R) term (A11.70)` | cites A11.70, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/fresnel.py` | 52 | `if abs(s).upper > 1.0:  # A11.57: the critical angle lies within the ranges` | cites A11.57, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/fresnel.py` | 60 | `if ratio.upper >= 1.0:  # A11.57: total reflection needs the denser medium first` | cites A11.57, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/fresnel.py` | 126 | `if isinstance(n, Complex):  # A11.57: an absorbing medium takes what is not reflected` | cites A11.57, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/fresnel.py` | 129 | `if abs(s).lower > 1.0:  # A11.57: past the critical angle no power crosses` | cites A11.57, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/fresnel.py` | 144 | `if excess.lower <= 0.0:  # A11.57: short of the critical angle the wave travels on` | cites A11.57, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/fresnel.py` | 173 | `if polarization not in POLARIZATIONS:  # A11.57: s, p, or their incoherent mean` | cites A11.57, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/functions.py` | 30 | `LARGEST_EXPONENT = 700.0  # e^700 is near binary64's largest number (A0.2)` | cites A0.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/functions.py` | 66 | `# A11.67: for \|r\| <= 1/2 every later term is at most half the one before it.` | cites A11.67, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/functions.py` | 157 | `if y.lower > 1.0 or y.upper < -1.0:  # A11.67: no angle has this sine` | cites A11.67, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/functions.py` | 263 | `if sign_a == 0 or sign_a != -sign_b:  # A11.67: no decided change of sign to bisect` | cites A11.67, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/graded.py` | 70 | `beta = n * functions.cos(angle)  # A11.61: n cos(theta) is kept along the ray` | cites A11.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/graded.py` | 109 | `elif run.lower > 0.0 and not run.lower > best.upper:  # A11.61` | cites A11.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/graded.py` | 125 | `if disc.lower <= 0.0:  # A11.61: a ray that touches a boundary at its turning point` | cites A11.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/guides.py` | 38 | `if square.lower <= 0.0:  # A11.76: a guide's core must be denser than its cladding` | cites A11.76, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/guides.py` | 49 | `if ratio.upper >= 1.0:  # A11.76: the half-angle is undecided at NA = n0` | cites A11.76, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/guides.py` | 99 | `if square.lower <= 0.0:  # A11.76: below the cutoff the wave dies along the guide` | cites A11.76, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/guides.py` | 110 | `if square.lower <= 0.0:  # A11.76: above the cutoff the wave travels on` | cites A11.76, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/interference.py` | 44 | `if spreading not in SPREADING:  # A11.69` | cites A11.69, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/interference.py` | 160 | `if square.upper >= 1.0:  # A11.69: the round trip along the wind never ends at v >= c` | cites A11.69, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/interference.py` | 212 | `if ratio.upper >= 1.0:  # A11.69: below c/n the wavelets never add in phase` | cites A11.69, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/layers.py` | 33 | `if thickness.lower < 0.0:  # A11.68: a layer has a thickness of zero or more` | cites A11.68, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/layers.py` | 60 | `raise ValueError(f"a stack takes s- or p-light, not {polarization!r}")  # A11.68` | cites A11.68, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/layers.py` | 103 | `if incoming.lower <= 0.0:  # A11.68: the incident medium carries the wave in` | cites A11.68, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/paraxial.py` | 30 | `if q.lower <= 0.0 <= q.upper:  # A11.72: a focal length or distance that may be infinite` | cites A11.72, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/paraxial.py` | 42 | `return 1.0 / (1.0 / f - _reciprocal(s, "an object distance"))  # A11.72` | cites A11.72, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 36 | `if size.lower <= 0.0:  # A11.59: a ray has a direction` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 56 | `if facing.lower <= 0.0 <= facing.upper:  # A11.59: it may run along the plane` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 85 | `if self.radius.lower <= 0.0:  # A11.59: a round surface has a size` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 105 | `if leaving:  # A11.59: the ray starts on this surface; the root at zero is the point left` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 106 | `if b.lower <= 0.0 <= b.upper:  # A11.59: it may run along the surface` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 112 | `if t.lower <= self.radius.value * SKIN:  # A11.59: a hit at the start, undecided` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 146 | `if kind not in KINDS:  # A11.59` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 205 | `if direction.components[0].dimension != DIMENSIONLESS:  # A11.59: a direction is pure` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 310 | `if abs(rate).lower <= 0.0:  # A11.59: a ray parallel to the line never crosses it` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier11d_optics/rays.py` | 347 | `if slope(a).upper >= 0.0 or slope(b).lower <= 0.0:  # A11.59: no decided change of sign` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier12_thermodynamics` (127)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 22 | `Assumption(` | id A12.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 65 | `Assumption(` | id A12.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 78 | `Assumption(` | id A12.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 92 | `Assumption(` | id A12.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 101 | `Assumption(` | id A12.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 118 | `Assumption(` | id A12.9 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 127 | `Assumption(` | id A12.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 153 | `Assumption(` | id A12.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 161 | `Assumption(` | id A12.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 179 | `Assumption(` | id A12.31 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 188 | `Assumption(` | id A12.32 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/assumptions.py` | 205 | `Assumption(` | id A12.34 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier12_thermodynamics/brownian.py` | 32 | `MOST_REYNOLDS = 0.01  # A12.85: the grain's Reynolds number at most this, the drag linear in v` | cites A12.85, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/brownian.py` | 38 | `if viscosity <= 0.0 or radius <= 0.0:  # A12.85` | cites A12.85, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/brownian.py` | 50 | `if temperature <= 0.0 or drag <= 0.0:  # A12.86` | cites A12.86, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/brownian.py` | 57 | `if mass <= 0.0 or drag <= 0.0:  # A12.87: a grain of mass, dragged` | cites A12.87, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/brownian.py` | 97 | `if not (0.0 < first <= 1.0 and 0.0 <= second <= 1.0):  # A12.18` | cites A12.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/brownian.py` | 160 | `if degrees < 1:  # A12.8: a test needs a degree of freedom left` | cites A12.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/brownian.py` | 192 | `if axis_mean_square <= 0.0:  # A12.86: a grain that moved` | cites A12.86, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/brownian.py` | 202 | `if temperature <= 0.0 or buoyant_mass <= 0.0 or gravity <= 0.0:  # A12.88: grains that sink` | cites A12.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/counting.py` | 28 | `if oscillators < 1 or quanta < 0:  # A12.77` | cites A12.77, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/counting.py` | 69 | `if first < 1 or second < 1 or quanta_first < 0 or quanta_second < 0:  # A12.77` | cites A12.77, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/counting.py` | 102 | `if not 0 <= in_first <= count:  # A12.77` | cites A12.77, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/counting.py` | 136 | `if len(self.colours) != len(self.marked) or len(self.colours) < 2:  # A12.78` | cites A12.78, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/cycles.py` | 74 | `if isinstance(terms, bool) or not isinstance(terms, int) or terms < 1:  # A12.71` | cites A12.71, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/cycles.py` | 78 | `if t.lower <= 0.0:  # A12.71: an absolute temperature lies above zero` | cites A12.71, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/cycles.py` | 130 | `if abs(a - b).lower > 0.0:  # A12.72: a cycle returns to its first state` | cites A12.72, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/cycles.py` | 133 | `if leg.heat.lower < 0.0 < leg.heat.upper and not leg.stored:  # A12.72` | cites A12.72, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/cycles.py` | 201 | `if not squeeze.end.temperature.upper < hottest.lower:  # A12.72: the heating heats` | cites A12.72, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/diagnostics.py` | 34 | `return total * 2.0 / (len(pairs) * axes * BOLTZMANN)  # A12.1` | cites A12.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/diagnostics.py` | 51 | `values.append(total / (len(velocities) * axes * k))  # A12.1: the bodies present` | cites A12.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/distributions.py` | 155 | `if bins % 2 == 0:  # A12.8: the tail's closed form needs an even number of degrees` | cites A12.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/einstein.py` | 19 | `LEAST_PAIRS = 3  # A12.102: a jackknife needs three pairs of runs at least` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/einstein.py` | 24 | `if len(xs) < 2 or len(xs) != len(ys):  # A12.102: a slope needs two points` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/einstein.py` | 34 | `if len(picked) < 2:  # A12.102: a window holds two samples at least` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/einstein.py` | 51 | `if force <= 0.0:  # A12.102: a force along the first axis, surely positive` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/einstein.py` | 69 | `if len(free) != len(driven) or len(free) < LEAST_PAIRS:  # A12.102` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/einstein.py` | 74 | `# A12.102: D from every axis of the free runs and the driven runs' axes across the force,` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/equations_of_state.py` | 71 | `# A hard wall holds extra discs against it (A12.35). At second order in the density a centre` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/equations_of_state.py` | 89 | `if axes not in EXCESS_MOMENT:  # A12.35: the excess is derived in a plane and in space` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/equations_of_state.py` | 104 | `# The adiabat of hard bodies (A12.95). Their energy is all kinetic, E = (d/2) N k T, and the` | cites A12.95, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/exponential.py` | 45 | `return between(_exp_at(x.lower), _exp_at(x.upper))  # A12.61: e^x rises with x` | cites A12.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/exponential.py` | 58 | `if x.lower <= 0.0:  # A0.11` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/exponential.py` | 62 | `return between(_log_at(x.lower), _log_at(x.upper))  # A12.61: ln x rises with x` | cites A12.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/exponential.py` | 128 | `found = between(a, b)  # A12.61: the mean lies within [b, a] at every step` | cites A12.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/exponential.py` | 153 | `if a > LARGEST_EXPONENT:  # A0.2: the result would leave binary64's range` | cites A0.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/exponential.py` | 155 | `if a < -LARGEST_EXPONENT:  # A12.61: below e^-700, the range [0, e^-700] holds it` | cites A12.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/exponential.py` | 167 | `# A12.61: \|t\| < 1 and n >= 1, so the terms left out sum to at most twice the first.` | cites A12.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/exponential.py` | 189 | `# A12.61: each term left out is below s^2 = 0.03 of the one before, so they sum to` | cites A12.61, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/fluctuations.py` | 27 | `MODEL_ERROR = 0.03  # A12.93: S(0) for a part many molecules wide, within 3 percent` | cites A12.93, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/fluctuations.py` | 37 | `if not 0.0 <= eta < 0.5:  # A12.93: a fluid, below where discs and spheres freeze` | cites A12.93, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/fluctuations.py` | 43 | `else:  # A12.93: a fluid of discs or spheres` | cites A12.93, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/fluctuations.py` | 50 | `if not 0.0 < share < 1.0:  # A12.93: a part, smaller than the box` | cites A12.93, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 41 | `NO_GAS = (  # A2.2 bent: a negative mass has no thermal state` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 61 | `self.mass = checked_mass(mass, signs, NO_GAS)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 72 | `self.lost_after = None  # its meetings with other discs when its proof ended (A12.5)` | cites A12.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 74 | `self.escaped = False  # through a hole in the box's wall, out of the gas (A12.34)` | cites A12.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 135 | `self.virial = 0.0  # Σ σ \|J\| over the meetings: the discs' own push (A12.2)` | cites A12.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 137 | `self.pushed = 0.0  # work done on the gas by pushes, J, nominal (A12.101)` | cites A12.101, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 226 | `if disc.escaped:  # A12.34: a disc out of the box has no events` | cites A12.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 233 | `for j in self._neighbours(disc, cells) if self.meet else ():  # A12.3: discs meet` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 246 | `self._lose(disc, "a range past the margin")  # A12.14: neighbours unproven` | cites A12.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 426 | `disc.count += 1  # A12.5: the proven choices are stale, the partners' too` | cites A12.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 432 | `if not decided:  # A12.4: the ranges leave the meeting undecided` | cites A12.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 440 | `):  # A12.4: which comes first is undecided` | cites A12.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 450 | `except IndeterminateError:  # A12.4: the line of centres is lost in the ranges` | cites A12.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 461 | `self.virial += (a.r + b.r) * a.m * change.dot(change) ** 0.5  # A12.2: σ \|J\|` | cites A12.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 470 | `va, vb = collisions.elastic(a.mass, xa, a.v, b.mass, xb, b.v)  # A12.3` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 492 | `):  # A12.4` | cites A12.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 502 | `if not plane.inner:  # A12.34: out through the box's wall, out of the gas` | cites A12.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 511 | `kick = disc.m * abs(after[plane.axis] - before[plane.axis])  # A12.2: \|J\| on the wall` | cites A12.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 518 | `self.wall_heat[plane.name] += given  # A12.92: the heat each wall gives, apart` | cites A12.92, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 533 | `return mirror(disc.v, plane.axis)  # A12.3: exact` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 535 | `if self.uniform is None:  # A12.18: draws come from the simulation's stream` | cites A12.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 642 | `self._predict(disc)  # A12.5: every event chosen again, in binary64` | cites A12.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 683 | `if impulse.axes != self.axes:  # A12.101: an impulse on the gas's own axes` | cites A12.101, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 685 | `if disc.escaped:  # A12.34, A12.101: a disc out of the box is pushed no more` | cites A12.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 689 | `change = (1.0 / disc.mass) * impulse  # A12.101: Δv = J / m, with its ranges` | cites A12.101, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 692 | `change = (1.0 / disc.m) * BINARY64.vector(impulse)  # A12.101: Δv = J / m` | cites A12.101, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 697 | `self.pushed += 0.5 * disc.m * (after - before)  # A12.101: the push's work, counted` | cites A12.101, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/gas.py` | 698 | `disc.count += 1  # its pending events stale; its partners' choose again (A12.101)` | cites A12.101, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising.py` | 28 | `if side < 2 or axes < 1:  # A12.63` | cites A12.63, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising.py` | 36 | `raise ValueError("a lattice's spins are +1 or -1, one a site")  # A12.63` | cites A12.63, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising.py` | 110 | `if temperature <= 0.0:  # A12.63` | cites A12.63, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising.py` | 122 | `if chance >= 1.0 or uniforms() < chance:  # A12.64: detailed balance` | cites A12.64, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising.py` | 136 | `if temperature <= 0.0:  # A12.63` | cites A12.63, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising.py` | 138 | `joining = -math.expm1(-2.0 / temperature)  # A12.64: the bond's chance to join the cluster` | cites A12.64, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising.py` | 184 | `if field != 0.0:  # A12.64: a cluster flip ignores the field's energy` | cites A12.64, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising_exact.py` | 36 | `if temperature.lower <= 0.0:  # A12.63` | cites A12.63, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising_exact.py` | 197 | `if not _opposite(gap(low), gap(high)):  # A12.65` | cites A12.65, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising_exact.py` | 208 | `return between(Quantity(low), Quantity(high))  # A12.65: a root lies between, by continuity` | cites A12.65, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/ising_exact.py` | 220 | `if lattice.count > 24:  # A12.65: 2^24 states is the most counted here` | cites A12.65, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/kinetic.py` | 67 | `if axes not in (2, 3):  # A12.104: a gas in a plane or in space` | cites A12.104, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/kinetic.py` | 69 | `if min(density, reach, mass, temperature) <= 0.0:  # A12.104: a hot gas of bodies` | cites A12.104, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/meeting.py` | 24 | `if closing is False:  # A12.4: decided apart, or parting` | cites A12.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/meeting.py` | 30 | `if real is False:  # A12.4: decided to pass each other by` | cites A12.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/meeting.py` | 33 | `if closing and real and clear:  # A12.3: decided to meet` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/montecarlo.py` | 67 | `if lag >= WINDOW_FACTOR * tau:  # A12.62: the window closes here` | cites A12.62, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/moving_wall.py` | 24 | `# Below the packing where the fluid ends (A12.94): hard discs turn hexatic from 0.700 (E. P.` | cites A12.94, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/moving_wall.py` | 47 | `self.rounding = 0.0  # the bound on the books' rounding, J (A12.94)` | cites A12.94, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/moving_wall.py` | 72 | `for disc in gas.discs:  # A12.94: every disc starts on the gas's side, clear of the face` | cites A12.94, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/piston.py` | 31 | `if axes not in (1, 2, 3):  # A12.74` | cites A12.74, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/piston.py` | 33 | `if not 0.0 < length or any(not 0.0 <= x <= length for x in places):  # A12.73` | cites A12.73, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/piston.py` | 38 | `if axes == 1 and any(self.across):  # A12.74: one axis carries no motion across it` | cites A12.74, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/piston.py` | 43 | `self.rounding = 0.0  # the bound on the books' rounding, J (A12.73)` | cites A12.73, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/piston.py` | 59 | `if end_length <= 0.0:  # A12.73: the piston never reaches the end wall` | cites A12.73, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/piston.py` | 61 | `if bath is not None and (bath <= 0.0 or uniform is None):  # A12.73` | cites A12.73, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/statistics.py` | 14 | `# The two-sided tails of a normal distribution beyond 3 and 5 sigma (A0.40, A12.7):` | cites A0.40, A12.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/statistics.py` | 65 | `if len(blocks) < MIN_BLOCKS:  # A12.6: too few to estimate a correlated error` | cites A12.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/statistics.py` | 80 | `if tail >= AGREES:  # A12.7: within 3 sigma` | cites A12.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/statistics.py` | 82 | `if tail < DISAGREES:  # A12.7: beyond 5 sigma` | cites A12.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/statistics.py` | 107 | `if degrees <= 0 or degrees % 2:  # A12.8: the closed form needs an even count` | cites A12.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/transport.py` | 31 | `FIRST_APPROXIMATION = 0.03  # A12.91: the first approximation within 3 percent of the exact` | cites A12.91, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/transport.py` | 32 | `DENSE_SHARE = 6.0  # A12.91: Enskog's correction at packing φ below 6 φ, relative` | cites A12.91, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/transport.py` | 33 | `MOST_PACKING = 0.02  # A12.91: dilute: the packing at most this, Enskog's term below 12 percent` | cites A12.91, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/transport.py` | 37 | `if axes not in (2, 3):  # A12.91: a gas in a plane or in space` | cites A12.91, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/transport.py` | 43 | `if temperature <= 0.0 or mass <= 0.0 or diameter <= 0.0:  # A12.91: a hot gas of bodies` | cites A12.91, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/transport.py` | 68 | `if density <= 0.0:  # A12.91: a gas has molecules` | cites A12.91, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/transport.py` | 77 | `if not 0.0 <= packing <= MOST_PACKING:  # A12.91: the dilute gas the theory is for` | cites A12.91, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/transport.py` | 97 | `if len(xs) < 3:  # A12.92: a gradient needs three slabs at least, one degree of freedom` | cites A12.92, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/units.py` | 18 | `KELVIN = Dimension(temperature=1)  # the SI unit of temperature (A0.42)` | cites A0.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/units.py` | 20 | `BOLTZMANN = decimal("1.380649e-23", JOULE_PER_KELVIN)  # exact (A12.11)` | cites A12.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/units.py` | 21 | `AVOGADRO = decimal("6.02214076e23", DIMENSIONLESS)  # entities in a mole, exact (A12.11)` | cites A12.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/units.py` | 24 | `# uncertainties either side, as every measured constant's (A0.40).` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/van_der_waals.py` | 24 | `if v <= 1.0 / 3.0:  # A12.80: the molecules fill the volume` | cites A12.80, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/van_der_waals.py` | 37 | `if f_low * f(high) > 0.0:  # A12.81: no proven sign change, no root claimed` | cites A12.81, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier12_thermodynamics/van_der_waals.py` | 54 | `if not 0.0 < t < 1.0:  # A12.81: a loop exists only below the critical temperature` | cites A12.81, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier13a_continuum` (54)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier13a_continuum/advection.py` | 34 | `# taken as exactly dx / \|u\|, so the bound is checked with this slack and no more (A13a.1.1).` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/advection.py` | 40 | `if dt <= 0.0 or dx <= 0.0:  # A13a.1.1: a step and a spacing above zero` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/advection.py` | 49 | `if n < 2:  # A13a.0.1: a grid of two or more places` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/advection.py` | 52 | `if courant > 1.0 + CFL_TOLERANCE:  # A13a.1.1: the Courant number \|u\| dt / dx at most one` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/advection.py` | 55 | `flux = [u * c[i] if u >= 0.0 else u * c[(i + 1) % n] for i in range(n)]  # A13a.1.2: the seam's face wraps` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/advection.py` | 57 | `return [c[i] - ratio * (flux[i] - flux[i - 1]) for i in range(n)]  # A13a.1.2: flux[-1] wraps to the first place` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/advection.py` | 75 | `return crank_nicolson_step(advected, diffusion_number(diffusivity, dt, dx))  # A13a.1.3: one of each, in turn` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 19 | `Assumption(` | id A13a.0.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 33 | `Assumption(` | id A13a.0.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 50 | `Assumption(` | id A13a.0.3 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 59 | `Assumption(` | id A13a.0.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 70 | `Assumption(` | id A13a.0.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 84 | `Assumption(` | id A13a.1.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 106 | `Assumption(` | id A13a.1.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 116 | `Assumption(` | id A13a.1.3 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 127 | `Assumption(` | id A13a.2.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/assumptions.py` | 151 | `Assumption(` | id A13a.2.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 20 | `PRESSURE_TOLERANCE = 1e-6  # 1/s: the largest divergence left after the correction (A13a.2.2)` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 21 | `STEADY_TOLERANCE = 1e-3  # 1/s: the largest rate of change of a face velocity at steady state (A13a.2.2)` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 22 | `MAX_SWEEPS = 5000  # A13a.2.2: SOR sweeps before the solver refuses to converge` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 23 | `SOR_OMEGA = 1.8  # over-relaxation of the Poisson sweep, between 1 and 2 (A13a.2.2)` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 39 | `if j < 0:  # A13a.2.2: no slip at y = 0, the ghost is the negative of its neighbour` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 41 | `if j >= n:  # A13a.2.2: no slip at the lid, the ghost makes the mean of its neighbour and 2 U` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 48 | `if i < 0:  # A13a.2.2: no slip at x = 0` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 50 | `if i >= n:  # A13a.2.2: no slip at x = L` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 64 | `dudx = (c - u[i - 1][j]) / h if c >= 0.0 else (u[i + 1][j] - c) / h  # A13a.2.2: upwind in x` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 68 | `us[i][j] = c + dt * (nu * lap - (c * dudx + va * dudy))  # A13a.2.2: the predictor` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 74 | `dvdy = (c - v[i][j - 1]) / h if c >= 0.0 else (v[i][j + 1] - c) / h  # A13a.2.2: upwind in y` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 77 | `vs[i][j] = c + dt * (nu * lap - (ua * dvdx + c * dvdy))  # A13a.2.2: the predictor` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 128 | `if sweep % 4 == 0 and _poisson_residual(phi, b, n, h) <= PRESSURE_TOLERANCE:  # A13a.2.2: the residual check` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 155 | `if n < 4:  # A13a.2.2: the cavity has four or more places per side` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 176 | `if rate <= tolerance:  # A13a.2.2: the steady criterion` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 194 | `if n % 2:  # A13a.2.2: x = 1/2 is a face only for an even number of places` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 206 | `if j == 0 or j == len(values) - 1:  # A13a.2.2: the minimum is interior to the centreline` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 220 | `if not profile[0][0] <= y <= profile[-1][0]:  # A13a.2.2: y between the first and the last cell centre` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 234 | `if not h1 > h2 > h3 or (f1 - f2) * (f2 - f3) <= 0.0:  # A13a.2.2: three refined grids, monotone in h` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/cavity.py` | 239 | `if gap(lo) * gap(hi) > 0.0:  # A13a.2.2: an order between 0.01 and 8` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 34 | `if count < 2 or dx <= 0.0:  # A13a.0.1: a grid of two or more places, spaced above zero` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 43 | `if diffusivity <= 0.0 or t <= 0.0:  # A13a.0.2: D above zero, read after the release` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 51 | `if diffusivity <= 0.0 or dt <= 0.0 or dx <= 0.0:  # A13a.0.2` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 58 | `if diffusivity <= 0.0 or dx <= 0.0:  # A13a.0.3` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 73 | `if not 0.0 < r <= 0.5:  # A13a.0.3: dt <= dx^2 / (2 D), that is r <= 1/2` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 85 | `if r <= 0.0:  # A13a.0.4: a positive diffusion number` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 99 | `if n < 2:  # A13a.0.1` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 127 | `if scheme not in STEPS:  # A13a.0.5: the schemes named here, no others` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 144 | `if len(c) != len(exact):  # A13a.0.1` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/diffusion.py` | 152 | `if error_coarse <= 0.0 or error_fine <= 0.0:  # A13a.0.5` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/projection.py` | 27 | `PROJECTION_TOLERANCE = 1e-12  # 1/s: the largest divergence the solver may leave (A13a.2.1)` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/projection.py` | 28 | `MAX_SWEEPS = 20000  # A13a.2.1: sweeps before the solver refuses to converge` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/projection.py` | 86 | `if courant > 1.0 + CFL_TOLERANCE:  # A13a.1.1: the Courant number at most one` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/projection.py` | 109 | `_check_courant(max(abs(x) for row in u for x in row), dt, h)  # A13a.1.1: the u speed` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/projection.py` | 110 | `_check_courant(max(abs(x) for row in v for x in row), dt, h)  # A13a.1.1: the v speed` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/projection.py` | 136 | `if n < 3:  # A13a.2.1: a periodic grid of three or more places per side` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13a_continuum/projection.py` | 145 | `if _worst_residual(p, b, h) <= tolerance:  # A13a.2.1: the residual at or below the tolerance` | cites A13a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier13b_relativity` (42)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier13b_relativity/assumptions.py` | 13 | `ASSUMPTIONS = (Assumption(` | id A13.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 30 | `Assumption(` | id A13.3 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 37 | `), Assumption("A13.4", "Frames are related by Lorentz's transformation, below c", "A boost, or a body's speed, whose ...` | id A13.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 53 | `), Assumption("A13.6", "A body's state is its place and proper velocity", "u = γ v; p = m u; E = γ m c^2; and E^2 = (...` | id A13.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 60 | `Assumption("A13.7", "A force is the rate of change of momentum", "F = dp/dt at every speed; a force held through a st...` | id A13.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 67 | `Assumption("A13.8", "Rest mass includes internal energy", "A body's rest mass is the same in every frame and surely a...` | id A13.8 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 75 | `Assumption("A13.9", "Collisions keep the 4-momentum", "Sticking, an elastic bounce and an emission each keep the tota...` | id A13.9 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 83 | `Assumption(` | id A13.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 93 | `Assumption(` | id A13.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 101 | `Assumption(` | id A13.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/assumptions.py` | 111 | `Assumption(` | id A13.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier13b_relativity/closed_form.py` | 59 | `if size.lower <= 0.0:  # A0.11: a direction the ranges cannot fix` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/collisions.py` | 31 | `if gap.lower <= 0.0:  # A13.8: a lightlike or spacelike total has no rest frame` | cites A13.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/dynamics.py` | 41 | `if mass.lower <= 0.0:  # A13.8: a body with a mass has a rest mass above zero` | cites A13.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/dynamics.py` | 65 | `self.u = _vector(u, METRE_PER_SECOND, "a proper velocity")  # A13.4: below c` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/dynamics.py` | 92 | `self.u = lorentz.proper_velocity(velocity, self.c)  # A13.4: refused at c` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/dynamics.py` | 103 | `if self._mass is not None:  # A13.7: a body with a mass is moved by forces` | cites A13.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/dynamics.py` | 148 | `if self._mass is None:  # A13.27: a body without a mass is moved by its given a` | cites A13.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/dynamics.py` | 192 | `if not agrees(direction.magnitude(), ONE):  # A13.18: light moves at c` | cites A13.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/functions.py` | 86 | `if x.upper > LARGEST_EXPONENT:  # A13.5, A0.2` | cites A13.5, A0.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/functions.py` | 89 | `# A13.5, A0.2: every e^x lies in [0, e^-700], within [0, U] for U = exp_upper(-700) proven` | cites A13.5, A0.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/functions.py` | 91 | `tiny = exp_upper(-LARGEST_EXPONENT) * 0.5  # A13.5, A0.2` | cites A13.5, A0.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/functions.py` | 105 | `centre = _argument_spread(centre, r, lambda: _exp_series(Quantity(reach)).upper * 2.0**k)  # A13.5` | cites A13.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/functions.py` | 123 | `if x.lower <= 0.0:  # A13.5, A0.11` | cites A13.5, A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/functions.py` | 227 | `if reach >= 1.0:  # A13.5, A13.4` | cites A13.5, A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/light_clock.py` | 71 | `if self.length.lower <= 0.0:  # A13.28: two mirrors surely apart` | cites A13.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/light_clock.py` | 74 | `self.gamma = lorentz.gamma_of_speed(velocity.magnitude(), c)  # A13.4: below c` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/light_clock.py` | 76 | `room = c * c - velocity.dot(velocity)  # c^2 - v^2, above zero by A13.4` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/light_clock.py` | 78 | `self.out = (lean + root) / room  # A13.28: the flash meets the moving second mirror` | cites A13.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/light_clock.py` | 89 | `if speed.lower <= 0.0:  # A13.28: the direction of a speed whose range holds zero is unknown` | cites A13.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/limits.py` | 27 | `u = lorentz.proper_velocity(v, c)  # A13.4: a body below c` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/limits.py` | 35 | `u = lorentz.proper_velocity(v, c)  # A13.4` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/limits.py` | 42 | `return lorentz.gamma_minus_one(lorentz.proper_velocity(v, c), c)  # A13.4` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/lorentz.py` | 49 | `if short.lower <= 0.0:  # A13.4: no body and no frame reaches c` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/lorentz.py` | 91 | `proper_velocity = _to_proper(velocity, c)  # A13.4` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/lorentz.py` | 126 | `u = proper_velocity(_velocity(of, "a velocity"), c)  # A13.4: the body moves below c` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/lorentz.py` | 127 | `frame = Boost(_velocity(seen_from, "a frame's velocity"), c=c)  # A13.4: so does the frame` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/lorentz.py` | 170 | `g = gamma_of_speed(beta_value, 1.0)  # A13.4` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/spacetime.py` | 24 | `)  # exact by the metre's definition, in every frame (A13.1)` | cites A13.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/spacetime.py` | 107 | `if s2.upper < 0.0:  # A13.3: surely below zero` | cites A13.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/spacetime.py` | 109 | `if s2.lower > 0.0:  # A13.3: surely above zero` | cites A13.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier13b_relativity/spacetime.py` | 111 | `return "lightlike" if lightlike else "undecided"  # A13.3, A13.1` | cites A13.3, A13.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier1_vectors` (43)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier1_vectors/angles.py` | 35 | `turns = round(angle.value / (2.0 * PI.value))  # A1.9: whole turns, 2π's range k times` | cites A1.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/angles.py` | 55 | `if abs(angle.value) + angle.radius > LARGEST_ANGLE:  # A1.9` | cites A1.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 24 | `Assumption(` | id A1.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 37 | `Assumption(` | id A1.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 75 | `Assumption(` | id A1.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 82 | `Assumption(` | id A1.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 95 | `Assumption(` | id A1.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 118 | `Assumption(` | id A1.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 126 | `Assumption(` | id A1.8 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 139 | `Assumption(` | id A1.9 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 152 | `Assumption(` | id A1.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 160 | `Assumption(` | id A1.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 167 | `Assumption(` | id A1.12 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 181 | `Assumption(` | id A1.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 214 | `Assumption(` | id A1.22 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/assumptions.py` | 243 | `Assumption(` | id A1.24 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 32 | `PER_SECOND = SECOND**-1  # a rate of turning, rad/s, a radian being a plain number (A1.9)` | cites A1.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 36 | `UP = Vector2(Quantity(0.0), ONE)  # ŷ, the unit vector up (A1.10)` | cites A1.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 75 | `if not r.axes == v.axes == a.axes:  # A1.20, A1.2` | cites A1.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 129 | `# triangle inequality: \|jerk\| ≤ \|R\| (\|θ̇\|³ + 3 \|θ̇\| \|θ̈\|), R signed (A1.24)` | cites A1.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 131 | `# snap = R (θ̇⁴ - 3 θ̈²) ê_r - 6 R θ̇² θ̈ ê_θ: \|snap\| ≤ \|R\| (θ̇⁴ + 6 θ̇² \|θ̈\| + 3 θ̈²) (A1.24)` | cites A1.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 175 | `return abs(radius) * abs(rate) ** order  # the hub moves uniformly, so \|r⁽ⁿ⁾\| = \|R\| \|ω\|ⁿ (A1.24)` | cites A1.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 201 | `return reduced(rate * t)  # kut, within half a turn (A1.9)` | cites A1.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 204 | `return abs(amplitude) * abs(rate) ** order  # \|dⁿ/dtⁿ A sin(kut)\| ≤ \|A\| \|ku\|ⁿ (A1.24)` | cites A1.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 253 | `if out.normal.lower > 0.0:  # A1.22: N and ρ only where the path surely turns` | cites A1.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 305 | `return middle.widened_by(_each_axis(jerk * h * h / 6.0, middle.axes))  # A1.24` | cites A1.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/curvilinear.py` | 318 | `return second.widened_by(_each_axis(snap * h * h / 12.0, second.axes))  # A1.24` | cites A1.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/handedness.py` | 19 | `RIGHT = 1  # the handedness of a frame whose triple product is positive (A1.27)` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/handedness.py` | 20 | `LEFT = -1  # a frame whose triple product is negative (A1.27)` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/handedness.py` | 34 | `return -found  # A1.27: a left-handed frame reverses every cross product` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/handedness.py` | 44 | `if not isinstance(v, Vector) or v.axes != 3:  # A1.27: a frame has three axes` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/particle.py` | 44 | `if not x.axes == v.axes == a.axes:  # A1.2` | cites A1.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/particle.py` | 77 | `if value.axes != self.axes:  # A1.2` | cites A1.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/particle.py` | 90 | `truncation = 0.5 * self._a.axis_sizes() * dt * dt  # 1/2 \|a_i\| dt^2 on each axis (A1.7)` | cites A1.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 41 | `if component.dimension != dimension:  # A1.4` | cites A1.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 46 | `raise AttributeError("a Vector cannot be changed once made")  # A1.11` | cites A1.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 80 | `if type(other) is not type(self):  # A1.1: each kind of vector is a space of its own` | cites A1.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 130 | `if type(other) is not type(self):  # A1.1: each kind of vector is a space of its own` | cites A1.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 135 | `if other.axes != self.axes:  # A1.2` | cites A1.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 161 | `if type(other) is not type(self):  # A1.1: each kind of vector is a space of its own` | cites A1.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 166 | `if other.axes != self.axes:  # A1.2` | cites A1.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 172 | `if self.axes != 3:  # A1.6: a cross product is of two vectors in a plane or in space` | cites A1.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier1_vectors/vector.py` | 236 | `def __eq__(self, other):  # A1.11` | cites A1.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier2_dynamics` (26)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier2_dynamics/assumptions.py` | 111 | `Assumption(` | id A2.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier2_dynamics/assumptions.py` | 123 | `Assumption(` | id A2.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier2_dynamics/assumptions.py` | 131 | `Assumption(` | id A2.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier2_dynamics/assumptions.py` | 139 | `Assumption(` | id A2.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier2_dynamics/assumptions.py` | 151 | `Assumption(` | id A2.8 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier2_dynamics/assumptions.py` | 159 | `Assumption(` | id A2.9 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier2_dynamics/assumptions.py` | 168 | `Assumption(` | id A2.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 19 | `POSITIVE = "positive"  # our universe's masses: every one surely positive (A2.2)` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 20 | `SIGNS = (POSITIVE, "either")  # the rules a universe may bend A2.2 to` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 24 | `NEWTONS = Quantity(0.0, RESISTANCE)  # ours: no medium sets the speed, F = m a (A2.3)` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 25 | `THICKEST = 1e6  # the largest medium a universe may bend A2.3 to, kg/s` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 32 | `if resistance.value == 0.0 and resistance.radius == 0.0:  # A2.3: ours` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 57 | `if signs not in SIGNS:  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 62 | `ISOTROPIC = Quantity(0.0, Dimension())  # ours: inertia the same in every direction (A2.21)` | cites A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 63 | `MOST_ANISOTROPY = 1.0  # the largest share δ a universe may bend A2.21 to` | cites A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 88 | `if anisotropy.value == 0.0 and anisotropy.radius == 0.0:  # A2.21: ours, one inertia` | cites A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 92 | `along = net_force[1] * (anisotropy / (1.0 + anisotropy))  # A2.21: M⁻¹'s part along ŷ` | cites A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/closed_form.py` | 105 | `return field * checked_mass(mass, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/frames.py` | 34 | `m = closed_form.checked_mass(mass, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/frames.py` | 46 | `return _vector(seen_acceleration) - closed_form.acceleration(counted_force, mass)  # A2.10` | cites A2.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/particle.py` | 27 | `if not isinstance(x, Vector):  # A1.2: a particle's place is a vector` | cites A1.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/particle.py` | 31 | `self._signs = closed_form.checked_signs(signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/particle.py` | 32 | `self._mass = closed_form.checked_mass(mass, signs)  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/particle.py` | 52 | `raise AttributeError("a body with a mass is accelerated by forces: apply_force")  # A2.8` | cites A2.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/particle.py` | 72 | `self._net_force = self._net_force + force  # A2.4` | cites A2.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier2_dynamics/particle.py` | 82 | `self._a = closed_form.acceleration(self._net_force, self._mass, self._signs)  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier3_energy` (13)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier3_energy/assumptions.py` | 12 | `Assumption(` | id A3.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier3_energy/assumptions.py` | 24 | `Assumption(` | id A3.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier3_energy/assumptions.py` | 35 | `Assumption(` | id A3.3 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier3_energy/assumptions.py` | 48 | `Assumption(` | id A3.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier3_energy/assumptions.py` | 60 | `Assumption(` | id A3.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier3_energy/assumptions.py` | 76 | `Assumption(` | id A3.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier3_energy/assumptions.py` | 86 | `Assumption(` | id A3.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier3_energy/energy.py` | 50 | `mass = checked_mass(mass, signs)  # A2.2, as bent` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier3_energy/energy.py` | 51 | `if norm is None or norm.name == "euclidean":  # A1.26: Euclid's norm, the dot product's` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier3_energy/energy.py` | 53 | `size = norm.length(velocity)  # A1.26 bent: the length by the universe's norm` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier3_energy/energy.py` | 67 | `return -(checked_mass(mass, signs) * field.dot(position - reference))  # A2.2, as bent` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier3_energy/energy.py` | 77 | `signs = getattr(particle, "signs", POSITIVE)  # A2.2, as its universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier3_energy/units.py` | 9 | `KELVIN = Dimension(temperature=1)  # A0.42: a base dimension, the one Tier 12's units name` | cites A0.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier4_momentum` (21)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier4_momentum/assumptions.py` | 15 | `Assumption(` | id A4.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier4_momentum/assumptions.py` | 23 | `Assumption(` | id A4.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier4_momentum/assumptions.py` | 67 | `Assumption(` | id A4.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier4_momentum/assumptions.py` | 79 | `Assumption(` | id A4.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier4_momentum/assumptions.py` | 99 | `Assumption(` | id A4.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier4_momentum/assumptions.py` | 112 | `Assumption(` | id A4.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 24 | `PAIR = Quantity(1.0, DIMENSIONLESS)  # our universe's reaction: the impulses a pair (A4.3)` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 25 | `REACTIONS = (0.0, 2.0)  # the reactions a universe may bend to, as plain numbers (A4.3)` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 91 | `if size.lower <= 0.0:  # A4.5: the centres may coincide, and the line may point anywhere` | cites A4.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 98 | `if room.lower <= 0.0:  # A4.5: the centres may coincide, and the line may point anywhere` | cites A4.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 124 | `m1, m2 = checked_mass(m1, signs), checked_mass(m2, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 126 | `normal = line_of_centres(x1, x2)  # A4.5: the velocities change along it alone` | cites A4.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 129 | `total = checked_total(m1 + weight, "an elastic collision")  # A2.2: m1 + λ m2 surely not 0` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 130 | `# A2.18, A4.3: m1 (v1' - v1) = -2 λ m1 m2 / (m1 + λ m2) share = -λ m2 (v2' - v2)` | cites A2.18, A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 142 | `# A2.18, A4.3: m1 (v' - v1) = -λ m2 (v' - v2), the first body's impulse λ times the reaction` | cites A2.18, A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 143 | `m1, m2 = checked_mass(m1, signs), checked_mass(m2, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/collisions.py` | 148 | `total = checked_total(m1 + weight, "two bodies that stick")  # A2.2: m1 + λ m2 surely not 0` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/descartes.py` | 27 | `# the error of its step (A4.9), far larger than rounding; a difference beyond it is a difference` | cites A4.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/momentum.py` | 27 | `return velocity * checked_mass(mass, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/rocket.py` | 54 | `mass = checked_mass(mass, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier4_momentum/rocket.py` | 106 | `mass, part = checked_mass(mass, signs), checked_mass(part, signs)  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier5_gravitation` (132)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier5_gravitation/assumptions.py` | 77 | `Assumption(` | id A5.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 86 | `Assumption(` | id A5.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 99 | `Assumption(` | id A5.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 172 | `Assumption(` | id A5.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 189 | `Assumption(` | id A5.12 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 221 | `Assumption(` | id A5.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 243 | `Assumption(` | id A5.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 275 | `Assumption(` | id A5.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 300 | `Assumption(` | id A5.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 318 | `Assumption(` | id A5.21 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 348 | `Assumption(` | id A5.23 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 371 | `Assumption(` | id A5.24 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 398 | `Assumption(` | id A5.25 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 454 | `Assumption(` | id A5.32 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 512 | `Assumption(` | id A5.41 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/assumptions.py` | 537 | `Assumption(` | id A5.42 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier5_gravitation/calculus.py` | 23 | `_LAST_TAG = [0]  # A5.18: the last seed's tag; each new seed's is one more` | cites A5.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/calculus.py` | 80 | `if other is self:  # A0.20: one number less itself is exactly zero, slope and all` | cites A0.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/calculus.py` | 176 | `require(angle, DIMENSIONLESS, "an angle")  # A1.9` | cites A1.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/calculus.py` | 264 | `if x.axes < 2:  # A1.14: a curl needs two axes at least` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/calculus.py` | 267 | `if x.axes > 3:  # A1.14 bent: the exterior derivative's parts, one per pair of axes` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/enclosure.py` | 18 | `UP = 1.0 + 2.0**-40  # A5.25: a float sum of at most 4096 nonnegative terms, made a bound` | cites A5.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/enclosure.py` | 19 | `BLOCK = 8  # A5.25: the steps a young parallelepiped gathers before it is frozen` | cites A5.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/enclosure.py` | 24 | `# Lists of floats: the numbers mix dimensions (A1.4), and A5.25's margins count the rounding.` | cites A1.4, A5.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/enclosure.py` | 166 | `if strayed >= 0.5:  # A5.25: Q's inverse is bounded only while Q is near orthonormal` | cites A5.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 36 | `INVERSE_SQUARE = 2  # our universe's power of distance in gravitation's law (A5.3)` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 37 | `POWERS = (2, 3, 4)  # the powers a universe may bend it to (A5.3)` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 38 | `REACH = Quantity(1.0, METRE)  # where a bent law's pull equals Newton's (A5.3)` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 40 | `STEADY = Quantity(0.0, PER_SECOND)  # our universe's rate Gdot / G: G does not change (A5.2)` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 41 | `FASTEST = 1.0  # the largest \|Gdot / G\| a universe may bend it to, per second (A5.2)` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 55 | `if rate.radius > rounding or abs(rate.value) > FASTEST:  # A5.2: a plain rate within +-1 /s` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 63 | `if isinstance(power, bool) or power not in POWERS:  # A5.3` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 229 | `approximable = True  # a closed form follows it, its error bounded by variation (A5.28)` | cites A5.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 256 | `self.centre = Vector.zero(axes, METRE) if centred else -depth  # A5.27: or below` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 257 | `# A5.28: a closed form of constant pull follows a body near the ground; an orbit` | cites A5.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 287 | `return -(self.gm / r) * (1.0 - self.j2 * ratio * ratio * p2)  # A5.46: degree 2` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 311 | `bulge = central * (share * (1.0 - 5.0 * s * s))  # A5.46: the gradient's radial part` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 370 | `self.G = G  # CODATA's, with its range (A5.2); a World may seed it (A5.23)` | cites A5.2, A5.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 371 | `self.power = checked_power(power)  # A5.3: 2, or the power a universe bends it to` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 372 | `self.rate = checked_rate(rate)  # A5.2: zero, or the rate a universe bends it to` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 374 | `self.gms = None  # each member's G M where its pull is given by it, else None (A5.43)` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 383 | `if self.rate.value == 0.0:  # A5.2: ours, G constant` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 398 | `self.scale = math.exp(self.rate.value * time.value)  # A5.2: G0 exp(rate t)` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 418 | `require(gm, GM, "a pull's G M")  # A5.43: a G M, m^3/s^2` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 426 | `return self._gm(self.gms[j])  # A5.43: G M as measured, without G's range` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 469 | `return self._per_power(-(m1 * self._gm(gm2)) / r, r)  # A5.43: G M as measured, without G` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 476 | `# A5.43: the pair's energy by whichever end is given by its G M` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 496 | `pull = self._beyond(self._g() * m1 * m2 / (r * r), r)  # A5.3, the field's power` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 497 | `else:  # A5.43: G M as measured, without G's range` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 509 | `pull = self.pair_force(m, x, other, at, metric, self._given_gm(j))  # A2.18` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 519 | `phi = self._per_power(-self._strength(j, m) / r, r)  # A5.43: G M or G m` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 533 | `k = self._strength(j, m)  # A5.43: G M where given, else G m` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/fields.py` | 785 | `# A2.18: a field's pulls between its members are pairs, adding nothing to the total` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/gravity.py` | 26 | `checked_mass(mass, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/gravity.py` | 41 | `return acceleration(m2, x2, x1, signs=signs) * checked_mass(m1, signs)  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/gravity.py` | 50 | `m1, m2 = checked_mass(m1, signs), checked_mass(m2, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/gravity.py` | 63 | `mass = checked_mass(mass, signs, NO_ORBIT)  # A2.2: G M / r < 0 has no square root` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/gravity.py` | 75 | `mass = checked_mass(mass, signs, NO_ORBIT)  # A2.2: r^3 / (G M) < 0 has no square root` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/gravity.py` | 86 | `checked_mass(mass, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/gravity.py` | 98 | `return G * checked_mass(mass, signs) / (radius * radius)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/gravity.py` | 122 | `bottom = G * checked_mass(mass, signs) / far  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 48 | `# for Verlet's even expansion. It takes the table to its third column (A5.6).` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 51 | `# A5.6: the share of the margin \|T1(h) - T2\| that the remainder the third column estimates,` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 57 | `# A5.32: the largest turn h kappa a step may take, the step allowed only while h kappa is` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 65 | `# A5.32: the corner of near-radial orbits near their collision that the proof leaves out` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 73 | `# A5.6: a third column under 2^-40 of a place's or velocity's length is the runs' rounding alone` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 74 | `# (the share below which a range rides in the rounding, A5.23).` | cites A5.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 104 | `signs = checked_signs(signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 114 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 127 | `signs = checked_signs(signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 135 | `]  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 142 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 158 | `signs = checked_signs(signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 169 | `]  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 177 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 184 | `return getattr(body, "signs", POSITIVE)  # A2.2, as the body's universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 235 | `return [0.5 * along[0]]  # A5.3: the inverse square's degree, -2` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 280 | `if change > 0.0:  # A5.32: the pair's own crossing rate, its two-body orbit's` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 323 | `if inverse_a == 0.0:  # A5.32: a parabola, between the proof's ellipses and hyperbolas` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 325 | `if inverse_a < 0.0:  # A5.32: a hyperbola, e >= 1, proven at every place` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 329 | `return f"body {i}: e = {e:.10g} within {UNPROVEN_ANOMALY} rad of its collision"  # A5.32` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 390 | `kinetic = _sum(energy.kinetic(b.mass, b.v, _signs(b)) for b in self.bodies)  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 402 | `)  # A2.2, as each body's universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 418 | `# A5.32: allowed only strictly under the limit, on an orbit the bound is proven on` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 422 | `if self.turn_passed:  # A5.32: the step reaches past the expansion's radius` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 424 | `elif self.remainder_share > REMAINDER_SHARE:  # A5.6: the terms stopped shrinking` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 438 | `if sensitivity.significant(number):  # A5.23` | cites A5.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 454 | `# the slopes and pulls at the start are read once, for both readings of the turn (A5.32)` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 459 | `)  # A5.32` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 529 | `margin = (first - second).magnitude()  # A5.6: the rest, its direction unknown` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/integrators.py` | 559 | `if remainder <= ROUNDING_SHARE * a.magnitude().value:  # A5.6: the runs' rounding alone` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/long_run.py` | 47 | `ORDER = 2  # velocity Verlet's order (A5.5)` | cites A5.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/long_run.py` | 63 | `if gm.value < 0.0:  # A5.29: a mass parameter is zero (a comet) or above` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/long_run.py` | 65 | `if x.axes != 3 or v.axes != 3:  # A5.29: the sky has three axes` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/long_run.py` | 100 | `if not r2 > 0.0:  # A5.29: two bodies at one place have no pull defined` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/long_run.py` | 114 | `if not h > 0.0:  # A5.29: time only steps forward` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/long_run.py` | 216 | `if not h > 0.0 or not duration >= 0.0:  # A5.29: time only steps forward` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/oblate.py` | 53 | `left_out = abs(rate) * (TRUNCATION * share.upper)  # A5.46: the first order's range` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 24 | `SEED_SHARE = 2.0**-40  # A5.23: a range wider than this share of its size is seeded` | cites A5.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 44 | `# Lists of floats: the World's state is m numbers of mixed dimensions (A1.4), bounded by A5.25.` | cites A1.4, A5.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 117 | `if significant(number):  # A5.23` | cites A5.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 121 | `self.estimated = 0  # steps whose remainder was estimated (A5.24)` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 191 | `self.size = list(start)  # s (A5.25)` | cites A5.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 192 | `self.q = [0.0] * carried.m  # the remainder (A5.24)` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 196 | `self.gamma = 3.01 * gamma(nd + 4)  # A5.25: three shears, each a sum of nd + 4 terms` | cites A5.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 200 | `self.r_h = nominal.dt.radius  # the step's range, seeded or not (A5.24)` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 253 | `rho = self.nominal.rounding[:nd]  # A5.25: the exact nominal places, within rho` | cites A5.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 255 | `box = [(d + e) * UP for d, e in zip(reach, rho)]  # A5.24: every place the true run takes` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 319 | `if any(x > o for x, o in zip(X, others)):  # A5.24: X leads, so take it by the Hessian too` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/sensitivity.py` | 392 | `carried.estimated += any(pull.estimated for pull in self.used)  # A5.24: an estimate` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/slopes.py` | 23 | `_NO_SLOPE = (IndeterminateError, ZeroDivisionError)  # A5.24: a place with no slope` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/slopes.py` | 78 | `except _NO_SLOPE:  # A5.24: no slope somewhere in the box` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/slopes.py` | 81 | `except _NO_SLOPE:  # A5.24: none at the places themselves` | cites A5.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/tides.py` | 41 | `for _ in range(checked_power(power) - INVERSE_SQUARE):  # A5.3, as the universe bends it` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/tides.py` | 50 | `if r.dot(r).upper >= d.dot(d).lower:  # A5.41: the series in r / d holds for r < d` | cites A5.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/tides.py` | 94 | `if offset.upper >= distance.lower:  # A5.41: the segment stays clear of the source` | cites A5.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/tides.py` | 116 | `if radius.upper >= distance.lower:  # A5.42: the source stands outside the planet` | cites A5.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/tides.py` | 159 | `if abs(latitude).upper > angles.PI.lower / 2.0:  # A5.42: a latitude lies within 90 degrees` | cites A5.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/tides.py` | 194 | `if eccentricity.lower < 0.0 or eccentricity.upper >= 0.1:  # A5.42: the series in e` | cites A5.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 12 | `SIGMAS = 3  # a measured constant's range: three standard uncertainties either side (A5.2)` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 16 | `)  # A5.2` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 18 | `GM = Dimension(length=3, time=-2)  # a gravitational parameter G M, m^3/s^2 (A5.43)` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 20 | `EARTH_GM = Quantity(3.986004418e14, _GM, radius=SIGMAS * 8e5)  # A5.2` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 28 | `MOON_GM = Quantity(4.9028001e12, _GM, radius=SIGMAS * 1e5)  # A5.2` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 32 | `# (2010), Technical Note 36, Table 1.1. It raises the solar tide (tides.py, A5.2).` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 33 | `SUN_GM = Quantity(1.32712440041e20, _GM, radius=SIGMAS * 1e10)  # A5.2` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 37 | `"earth": Quantity(7.292115e-5, _RATE, radius=1e-11),  # A5.27: left out, bounded` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 38 | `"moon": Quantity(2.6616995e-6, _RATE, radius=1e-10),  # A5.27: left out, bounded` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 41 | `# The Earth's oblateness to degree 2 (A5.46): J2 and the radius it is referred to, the` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 51 | `EARTH_J2 = Quantity(1.0826359e-3, DIMENSIONLESS, radius=SIGMAS * 1e-10)  # A5.46` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 52 | `EARTH_EQUATORIAL_RADIUS = Quantity(6378136.6, Dimension(length=1), radius=SIGMAS * 0.1)  # A5.46` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier5_gravitation/units.py` | 53 | `OBLATENESS = {"earth": (EARTH_J2, EARTH_EQUATORIAL_RADIUS)}  # A5.46: degree 2, by planet` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier6_rotation` (41)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier6_rotation/assumptions.py` | 15 | `Assumption(` | id A6.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 24 | `Assumption(` | id A6.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 41 | `Assumption(` | id A6.3 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 54 | `Assumption(` | id A6.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 73 | `Assumption(` | id A6.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 86 | `Assumption(` | id A6.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 103 | `Assumption(` | id A6.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 115 | `Assumption(` | id A6.8 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 128 | `Assumption(` | id A6.14 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 155 | `Assumption(` | id A6.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 179 | `Assumption(` | id A6.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 191 | `Assumption(` | id A6.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/assumptions.py` | 205 | `Assumption(` | id A6.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier6_rotation/body.py` | 48 | `NO_RIGID = (  # A2.2 bent: a shape's contacts need an effective mass above zero` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/body.py` | 69 | `checked_mass(mass, signs, NO_RIGID)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/body.py` | 132 | `self.apply_force(force)  # A6.14: the whole body feels the push in this step` | cites A6.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/body.py` | 164 | `super().step(dt)  # A6.14: the centre and every point with it, at once` | cites A6.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/closed_form.py` | 55 | `mass = checked_mass(mass, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/closed_form_space.py` | 44 | `if width >= prev_span:  # A6.20: not narrower, so the step before was the narrowest` | cites A6.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/closed_form_space.py` | 47 | `return between(prev_b, prev_a)  # A6.20: the mean lies in the span of the iterates` | cites A6.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/closed_form_space.py` | 53 | `if (i2 - i1).lower <= 0.0 or (i3 - i2).lower <= 0.0:  # A6.20: Jacobi's case` | cites A6.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/closed_form_space.py` | 80 | `else:  # A6.20: on the separatrix the period is infinite` | cites A6.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/frames.py` | 67 | `m = closed_form.checked_mass(mass, signs)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/planet_frame.py` | 29 | `POLE = Vector3(_ZERO, _ZERO, _ONE)  # k, the planet's axis, the scene's last (A5.45)` | cites A5.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/planet_frame.py` | 36 | `reduced = angles.reduced(angle)  # A1.9: whole turns first` | cites A1.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/shapes.py` | 45 | `return checked_mass(mass, signs) * self.radius * self.radius * 0.5  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/shapes.py` | 49 | `return [(checked_mass(mass, signs), Vector.zero(2, METRE))]  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/shapes.py` | 69 | `return checked_mass(mass, signs) * self.radius * self.radius * 2.0 / 5.0  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/shapes.py` | 90 | `return checked_mass(mass, signs) * self.radius * self.radius  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/shapes.py` | 111 | `return checked_mass(mass, signs) * (w * w + h * h) / 12.0  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/shapes.py` | 115 | `return [(checked_mass(mass, signs), Vector.zero(2, METRE))]  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/shapes.py` | 134 | `return checked_mass(mass, signs) * self.length * self.length * 0.25  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/shapes.py` | 138 | `half = checked_mass(mass, signs) * 0.5  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/space.py` | 31 | `UNIT_DRIFT = 1e-9  # A6.17: a guard of the estimate path in _rk4; its derivation is Sprint 11's` | cites A6.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/space.py` | 32 | `RICHARDSON = 16.0 / 15.0  # 2^p / (2^p - 1) for the Runge-Kutta method of order p = 4 (A6.18)` | cites A6.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/space.py` | 33 | `NO_SPIN = (  # A2.2 bent: a body in space turns about principal moments above zero` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/space.py` | 63 | `m = checked_mass(mass, signs, NO_SPIN)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/space.py` | 105 | `m = checked_mass(mass, signs, NO_SPIN)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/space.py` | 203 | `self.checked_unit()  # A6.17` | cites A6.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/space.py` | 269 | `self.mass = checked_mass(mass, signs, NO_SPIN)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier6_rotation/space.py` | 334 | `# A6.18: the estimate, plus 16 units of rounding of each component for every step run` | cites A6.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier7_collision` (55)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier7_collision/assumptions.py` | 31 | `Assumption(` | id A7.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier7_collision/assumptions.py` | 64 | `Assumption(` | id A7.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier7_collision/assumptions.py` | 166 | `Assumption(` | id A7.9 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier7_collision/assumptions.py` | 215 | `Assumption(` | id A7.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier7_collision/assumptions.py` | 223 | `Assumption(` | id A7.23 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier7_collision/broad.py` | 26 | `if fixed[i] and fixed[j]:  # A7.2: neither moves` | cites A7.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/broad.py` | 28 | `if not apart(boxes[i], boxes[j]):  # A7.2` | cites A7.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/declared.py` | 56 | `q = row(point, entries, n, rn_a, rn_b, point.reaction)  # A4.3: the kick, a's share λ times` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/declared.py` | 126 | `q = row(point, entries, n, rn_a, rn_b, point.reaction)  # A4.3: the kick` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/declared.py` | 153 | `]  # A4.3: a's share λ times` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/declared.py` | 187 | `]  # A4.3: a's share λ times` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/declared.py` | 215 | `line = point.line  # A7.5: the pushes' lines, as the universe has them` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/declared.py` | 218 | `k = inverse_effective_mass(bodies[i], bodies[j], rn_a, rn_b, point.reaction)  # A4.3` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/declared.py` | 232 | `for body, sign, rn in ((point.b, 1.0, rn_b), (point.a, -reaction, rn_a)):  # A4.3` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/declared.py` | 257 | `if point.k_a is None:  # A4.3: a static body's pair keeps λ = 1` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 31 | `OURS = (0.0, 1.0)  # e within 0, the points staying together, and 1, elastic (A7.6)` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 32 | `PUSH_ONLY = -1.0  # below it 1 + e < 0 and the impulse would pull (A7.6)` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 57 | `if isinstance(e, SpeedLaw):  # A7.23: a law's values lie in 0 to 1, so within must hold them` | cites A7.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 112 | `ONE_LINE = None  # the two pushes act on one line, through the contact point (A7.5)` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 113 | `LINES = 0.1  # the largest offset s a universe may move each push's line by, in metres (A7.5)` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 130 | `if isinstance(body.shape, Disc):  # A7.5: a push between discs passes through the centre` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 134 | `if shift is ONE_LINE:  # A7.5: one line for both pushes, ours` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 136 | `return arm + shift  # A7.5 bent: the line moved by s, a couple on the pair` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/impulse.py` | 148 | `if reaction != 1.0:  # A4.3 bent: body a takes λ times the impulse b takes` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 133 | `if separation.lower > 0.0:  # A7.3: surely apart` | cites A7.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 154 | `if separation.value > margin:  # A7.3: apart on the values reached (A8.6: by the margin)` | cites A7.3, A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 181 | `if s.value > r.value + margin:  # A7.3: beyond a face's line by more than the radius (A8.6)` | cites A7.3, A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 188 | `if distance.value > r.value + margin:  # A7.3: the corner farther than the radius (A8.6)` | cites A7.3, A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 195 | `if leave is not None and leave(gap, distance, r):  # A8.25: the centre leaves the corner` | cites A8.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 258 | `if separation.value > margin:  # A7.3: a face's line separates them (A8.6: by the margin)` | cites A7.3, A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 266 | `for j, f in enumerate(facing):  # A7.4: an incident face tying within the ranges` | cites A7.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 274 | `if any(p.depth.lower <= 0.0 for p in points):  # A7.3: a point that may not touch` | cites A7.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 286 | `for s, other, k in faces:  # A7.4: another face tying within the ranges` | cites A7.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/narrow.py` | 310 | `if s.value <= margin:  # A7.4: beneath the reference face (A8.6: or within the margin)` | cites A7.4, A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/restitution.py` | 31 | `REL = 2.0**-40  # the relative widening of each float bound: a power is rounded in binary64 (A7.23)` | cites A7.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/restitution.py` | 164 | `if isinstance(e, SpeedLaw):  # A7.23: e depends on the normal impact speed alone` | cites A7.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 44 | `ITERATIONS = 10  # passes over the points a step, as in box2d-lite's sample (A7.7)` | cites A7.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 45 | `# Why an island's ranges are an estimate (A7.9, A7.10). Each reason is named in its record.` | cites A7.9, A7.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 109 | `body.x = body.x.widened_by(dx)  # A7.11: the place keeps its value` | cites A7.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 127 | `reaction = checked_reaction(reaction)  # A4.3: λ within 0 and 2, as the universe has it` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 154 | `if not isinstance(bodies[i], StaticBody) and not isinstance(bodies[j], StaticBody):  # A7.8` | cites A7.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 188 | `for i, spread in enumerate(declared.reaction_spread(points, dofs, reaction)):  # A4.3` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 234 | `checked_restitution(e, within, bent)  # A7.6, within the universe's range` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 242 | `point.reaction = 1.0 if static else nominal(reaction).value  # A4.3, as bent` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 246 | `point.rn_a = lever_arm(bodies[i], point.r_a, n, line)  # A7.5, as the universe has it` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 250 | `)  # A4.3: a's share λ times` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 255 | `)  # A4.3: a's part, for λ's range` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 257 | `point.e = restitution_at(e, point.u0)  # A7.23: e read at this impact's normal speed` | cites A7.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 258 | `approaching = point.u0.value < 0.0  # A7.6: a separating point gets no impulse` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 263 | `if CLOSING not in undecided and _closing_undecided(bodies, point):  # A7.6` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 286 | `clamped = total.value < 0.0  # A7.6: the total impulse never pulls` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 312 | `)  # A7.10: the motion the change would have made, had it come up to a step sooner` | cites A7.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 326 | `return total.lower <= 0.0 <= total.upper  # A7.6` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/solver.py` | 360 | `for k, sign, rn in ((point.b, 1.0, point.rn_b), (point.a, -reaction, point.rn_a)):  # A4.3` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier7_collision/static.py` | 32 | `if not isinstance(x, Vector) or x.axes != 2:  # A7.8, as a rigid body (A6.5)` | cites A6.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier8_constraints` (107)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier8_constraints/assumptions.py` | 21 | `Assumption(` | id A8.1 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 30 | `Assumption(` | id A8.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 53 | `Assumption(` | id A8.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 62 | `Assumption(` | id A8.5 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 70 | `Assumption(` | id A8.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 84 | `Assumption(` | id A8.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 92 | `Assumption(` | id A8.8 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 115 | `Assumption(` | id A8.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 123 | `Assumption(` | id A8.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 134 | `Assumption(` | id A8.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 151 | `Assumption(` | id A8.21 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 167 | `Assumption(` | id A8.23 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 184 | `Assumption(` | id A8.25 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 204 | `Assumption(` | id A8.26 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 219 | `Assumption(` | id A8.27 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 231 | `Assumption(` | id A8.28 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/assumptions.py` | 240 | `Assumption(` | id A8.29 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 26 | `LOOSE = 1e-6  # m/s: a point still sliding this fast at its ceiling after the passes slides (A8.2)` | cites A8.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 27 | `FRACTION = decimal("0.2", DIMENSIONLESS)  # Baumgarte's fraction, box2d-lite's biasFactor (A8.7)` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 28 | `SLOP = decimal("0.00001", METRE)  # the overlap a contact keeps, so that it persists (A8.7)` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 83 | `if correction not in CORRECTIONS:  # A8.7` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 101 | `self.undone = {}  # body index -> (dv_x, dv_y, domega): what the passes left undone (A8.8)` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 102 | `self.turned = []  # each a {(body index, axis): part}: a turned part of the errors (A8.8)` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 179 | `for row, impulse in constraint.warm():  # A8.6: the step before's impulse first` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 180 | `row.impulse = nominal(impulse)  # the solve runs on nominal values (A8.8)` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 183 | `if _broke_loose(rows, state):  # A8.2: what static friction cannot hold slides, all the step` | cites A8.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 230 | `found.append(CLOSING)  # A7.6` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 248 | `if hasattr(unit, "rows"):  # a block of rows, solved together (A8.14)` | cites A8.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 252 | `change = nominal((row.target - rate(state, row)) / row.k)  # nominal values alone (A8.8)` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 256 | `if total.value < 0.0:  # A7.6: the total impulse never pulls; a rope never pushes` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 260 | `elif row.kind == FRICTION and row.mu.value < 0.0:  # A8.3 bent: friction that pushes` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 265 | `bound = row.mu.value * row.partner.impulse  # A8.1: \|P_t\| <= mu P_n` | cites A8.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 289 | `if moving and abs(row.impulse.value) >= ceiling * (1.0 - 1e-12):  # A8.2: at its ceiling` | cites A8.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 353 | `if lagged:  # A7.10: a fresh contact began within the step` | cites A7.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 355 | `else:  # A8.8: every row began before the step` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 358 | `undone = declared.unfinished(rows, dofs)  # A8.10: the force carried is known to this` | cites A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/constraint.py` | 405 | `part = (sign * row.impulse) * along(row, side)  # A8.4 as bent: each body's own` | cites A8.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 41 | `self.within = within  # A7.6: the universe's range for e, ours unless a bend widens it` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 42 | `self.e = checked_restitution(e, self.within, bent)  # A7.6` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 44 | `self.rest = rest  # A8.24: the seconds the pair's relative sliding has stayed at zero` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 71 | `row.within = self.within  # A7.6: the range the estimate's impulse holds e to` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 74 | `row.r_a, row.r_b = offset(bodies[i], p, n, 1.0), offset(bodies[j], p, n, -1.0)  # A8.23` | cites A8.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 79 | `row.spread = spread(bodies[i], row.rn_a, n) + spread(bodies[j], row.rn_b, n)  # A8.6` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 80 | `row.persistent = settings.memory and self.began  # A8.6: no impact, no lag` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 82 | `if row.persistent:  # A8.6: no impact; a gap within the margin is held as it is` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 84 | `else:  # A7.6: a fresh contact's closing speed turns into -e u` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 86 | `if settings.correction == "baumgarte":  # A8.7: the depth beyond the slop, as a speed` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 104 | `row.state = sliding_state(row.start)  # A8.2` | cites A8.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 106 | `row.mu = self.friction.coefficient(row.state, self.rest)  # A8.24: mu_s at the rest time` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 117 | `if not unit.persistent:  # A8.6: an impact's impulse is never carried` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 135 | `separating = normal.u0.value > normal.spread  # A8.6: beyond the declared range` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 136 | `if not unit.persistent or separating:  # A8.6: fresh or separating` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/contact.py` | 156 | `if isinstance(getattr(body, "shape", None), Disc):  # A8.23: the rim, side R n` | cites A8.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/correction.py` | 89 | `error = nominal(joint.violation(bodies, moved))  # A8.26: the string's length, removed` | cites A8.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 64 | `]  # A7.10: the solve's change over the lag, where a contact began within the step` | cites A7.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 104 | `if all(f <= p + o for f, p, o in zip(found[0], plain, own)):  # A8.8: within the width` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 264 | `rate_reach += end.get((k, axis), 0.0) * after[index]  # A8.8: the row at the end` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 276 | `if mean:  # A8.8: the impulse, and its change by the rate's reach, over its mean turn` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 298 | `turned = []  # each joint's or held contact's row: M^-1 J^T A^-1 e_p times its reach (A8.8)` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 307 | `if p.kind in (JOINT, ROPE) or p.persistent:  # A8.8, A8.23: a held contact's too` | cites A8.8, A8.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 379 | `(normal.position - bodies[i].x).widened_by(Vector(shift_a, shift_a)))  # A8.23` | cites A8.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 381 | `(normal.position - bodies[j].x).widened_by(Vector(shift_b, shift_b)))  # A8.23` | cites A8.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 384 | `r_a = _rim(bodies[i], n, 1.0, normal.r_a, normal.position - bodies[i].x)  # A8.23` | cites A8.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 385 | `r_b = _rim(bodies[j], n, -1.0, normal.r_b, normal.position - bodies[j].x)  # A8.23` | cites A8.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 406 | `rim = (side * body.shape.radius) * n  # A8.23: the rim on the normal, a Vector relation` | cites A8.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 480 | `stated = _declared(body.a[axis], dt)  # A8.8: what Euler's step widened it by` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/declared.py` | 485 | `stated = _declared(body.alpha, dt)  # A8.8: what Euler's turn widened it by` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/elliptic.py` | 21 | `if a.lower <= 0.0 or b.lower <= 0.0:  # A8.11: the means of two positive numbers` | cites A8.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 14 | `OURS = "coulomb"  # A8.3, ours: both at least zero, kinetic at most static` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 15 | `PUSHING = "friction that pushes"  # A8.3 bent: a kinetic coefficient below zero` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 16 | `INVERTED = "static below kinetic"  # A8.3 bent: kinetic above static` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 57 | `value = self.mu0 + self.b * math.log1p(rest / self.c)  # A8.24: mu0 + b ln(1 + t / c)` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 99 | `value = self.mu_inf - (self.mu_inf - self.mu0) * math.exp(-rest / self.tau)  # A8.24` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 121 | `# A8.3, A8.24: refused only where kinetic friction is certainly above the law's start; a` | cites A8.3, A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 138 | `return self.repose.static_at(rest)  # A8.24: the static coefficient at rest` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 164 | `if rule == PUSHING and kinetic.upper < 0.0:  # A8.3 bent: friction that pushes` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 171 | `if rule == INVERTED:  # A8.3 bent: kinetic may lie above static` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/friction.py` | 184 | `return STICKS if speed.lower <= 0.0 <= speed.upper else SLIDES  # A8.2` | cites A8.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 84 | `row.key, row.persistent = (self.key, 0), True  # A8.6: a joint began before the step` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 88 | `if distance.lower <= 0.0:  # A0.11: anchors that may coincide have no line between them` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 100 | `if settings.correction == "baumgarte":  # A8.7: -beta C / dt` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 105 | `row.span = length(ranged)  # A8.8: the line's length over the ranges, for its turn` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 150 | `if self.violation(bodies).upper < 0.0:  # A8.13: a slack rope holds nothing` | cites A8.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 222 | `if d_1.lower <= 0.0 or d_2.lower <= 0.0:  # A0.11: an end on a tangent point has no leg` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 227 | `row.key, row.persistent = (self.key, 0), True  # A8.6: a joint began before the step` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 228 | `row.normal = u_2  # A8.28: the string has no mass, its row's K is the bodies' alone` | cites A8.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 237 | `if settings.correction == "baumgarte":  # A8.7: -beta C / dt` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 273 | `rows = [row_1, row_2]  # A8.27: no slip, n_1 . v_1 - R w = 0 and n_2 . v_2 + R w = 0` | cites A8.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 279 | `if settings.correction == "baumgarte":  # A8.7: each row takes half the string's -beta C / dt` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 295 | `part = inverse_inertia(body) * square(rn)  # A8.29: the axle adds no friction torque` | cites A8.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 354 | `return length(leg_1) + length(leg_2) - self.length  # A8.26: the string's length, held` | cites A8.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 416 | `if settings.correction == "baumgarte":  # A8.7: -beta C / dt on each axis` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/joints.py` | 483 | `if room <= 0.0:  # A0.11: anchors that may coincide have no line between them` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/lohner.py` | 32 | `CONDITION = 1e6  # A's condition number above which the frame is not carried (A8.21)` | cites A8.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/lohner.py` | 195 | `for i in range(k2):  # A8.8: half the step's change of velocity times dt, beyond Euler's` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/lohner.py` | 348 | `if room <= 0.0:  # A0.11: the joint's ends may meet within the step` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/pendulum.py` | 41 | `if k2.upper >= 1.0:  # A8.11: a swing to the top has no period` | cites A8.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/pendulum.py` | 48 | `if amplitude.lower <= 0.0 or amplitude.upper >= angles.PI.lower:  # A8.11` | cites A8.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/rows.py` | 40 | `# A8.4 as bent: each body's own direction, a Vector, or None for the shared d (the` | cites A8.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/rows.py` | 44 | `self.spread = 0.0  # m/s: a normal row's rate's declared range (A8.6)` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/rows.py` | 47 | `self.within = OURS  # A7.6: our universe's range for e, unless a contact sets it` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/rows.py` | 48 | `self.line = ONE_LINE  # A7.5: Tier 8's rows keep one line for both pushes` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/rows.py` | 49 | `self.reaction = 1.0  # A4.3: a row keeps the pair; the scene refuses Tier 8 where it is bent` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/within.py` | 97 | `return []  # A7.10: a fresh contact's geometry is widened by the step's drift` | cites A7.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/within.py` | 123 | `if room <= 0.0:  # A0.11: the joint's anchors may meet within the step` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/within.py` | 146 | `if reach >= tier7.line_length(manifold, bodies, i, j):  # A8.8: Dunkl-Williams' room` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier8_constraints/within.py` | 150 | `if point.clipped:  # a clipped point slides along its edge (A7.10)` | cites A7.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `engine/tier9_oscillation` (59)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `engine/tier9_oscillation/air_drag.py` | 47 | `# A9.27: a smooth sphere's C_d is near constant between these Reynolds numbers. Below 10^3` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/air_drag.py` | 103 | `return low <= re.lower and re.upper <= high  # A9.27: C_d held constant only here` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/air_drag.py` | 109 | `if kappa.upper <= 0.0:  # A9.27: no drag, no terminal speed` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/air_drag.py` | 143 | `if kappa.upper <= 0.0:  # A9.27: no drag, the free fall's sqrt(2 h m / W)` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/air_drag.py` | 145 | `if kappa.lower <= 0.0:  # A9.27: a range from no drag up is wider than its corners say` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/assumptions.py` | 42 | `Assumption(` | id A9.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier9_oscillation/assumptions.py` | 72 | `Assumption(` | id A9.4 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier9_oscillation/assumptions.py` | 88 | `Assumption(` | id A9.6 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier9_oscillation/assumptions.py` | 155 | `Assumption(` | id A9.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier9_oscillation/assumptions.py` | 184 | `Assumption(` | id A9.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier9_oscillation/assumptions.py` | 212 | `Assumption(` | id A9.15 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier9_oscillation/assumptions.py` | 221 | `Assumption(` | id A9.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier9_oscillation/assumptions.py` | 234 | `Assumption(` | id A9.23 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `engine/tier9_oscillation/chain.py` | 53 | `if ends == "fixed":  # A9.16: u_0 = u_(N+1) = 0` | cites A9.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/chain.py` | 57 | `elif ends == "free":  # A9.16: no spring beyond either end; n = 0 is the whole chain` | cites A9.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/chain.py` | 60 | `else:  # A9.16: u_0 = 0, and the last mass has no spring beyond it` | cites A9.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/chain.py` | 90 | `if omega.value == 0.0 and omega.radius == 0.0:  # A9.16: the free chain's translation` | cites A9.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/closed_form.py` | 50 | `return "undecided"  # A9.15: the range of gamma - omega_0 holds zero` | cites A9.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/closed_form.py` | 63 | `if decided in ("critical", "undecided") or reach <= SERIES_REACH:  # A9.15` | cites A9.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/driving.py` | 27 | `if angular_frequency.lower < 0.0:  # A9.4: a frequency is at least zero` | cites A9.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/elliptic.py` | 21 | `if a.lower <= 0.0 or b.lower <= 0.0:  # A9.23: the mean of two positive numbers` | cites A9.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/functions.py` | 34 | `r = x - LN2 * turns if turns else x  # A9.5: ln 2's range counted n times` | cites A9.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/functions.py` | 43 | `tail = abs(term).upper / (1.0 - abs(r.value))  # A9.5: everything the series left out` | cites A9.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/functions.py` | 47 | `# The roundings of the products and sums are within _up's 2^-50 in widened_by (A0.8).` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/functions.py` | 48 | `if r.radius > 0.0:  # A9.5: ρ = 0 spreads nothing, e^0 − 1 = 0` | cites A9.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/functions.py` | 49 | `spread = (total.upper + tail) * (r.radius * exp(Quantity(r.radius)).upper)  # A9.5` | cites A9.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/functions.py` | 79 | `tail = abs(term).upper / shrink  # A9.5: everything the series left out` | cites A9.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/linear.py` | 32 | `STABLE = 2.0  # Verlet and symplectic Euler are stable while omega dt < 2 (A9.7)` | cites A9.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/spring.py` | 18 | `OURS = "positive"  # A9.1 in our universe: a spring pulls back toward its rest length` | cites A9.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/spring.py` | 19 | `SIGNS = (OURS, "either sign")  # A9.1 bent (A0.43): a stiffness below zero pushes away from it` | cites A9.1, A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/spring.py` | 60 | `if self._linear():  # A9.1: zero rest length, k times the separation exactly` | cites A9.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/spring.py` | 186 | `if compression.upper <= 0.0:  # A9.12: apart, a contact gives no force` | cites A9.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/stepping.py` | 116 | `places.append(x.widened_by((x - x_half).axis_sizes() * factor + cx))  # A9.6` | cites A9.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/stepping.py` | 139 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/stepping.py` | 142 | `for i in members:  # A9.13: the step's overshoot, declared as a lag` | cites A9.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/stepping.py` | 157 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/string.py` | 23 | `GRID = 2.0**-40  # m: a pluck's displacements are whole multiples of it (A9.8)` | cites A9.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/string.py` | 24 | `SMALL_SLOPE = 0.1  # the linear wave equation's domain: \|du/ds\| at most this (A9.11)` | cites A9.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/string.py` | 53 | `self.dt = self.spacing * courant / speed  # the step the string takes (A9.9)` | cites A9.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/string.py` | 57 | `self._sum, self._weighted = 0.0, 0.0  # sum e_m and sum m e_m (A9.8)` | cites A9.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/string.py` | 70 | `self.u[j] = round(top * share / GRID) * GRID  # A9.8: on the grid, chosen so` | cites A9.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/string.py` | 110 | `worst = max(worst, error + r2_error * abs(lap))  # A9.8: this step's rounding` | cites A9.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/string.py` | 116 | `n = self.steps  # A9.8: an error made at step m reaches step n at most (n - m) times it` | cites A9.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/string.py` | 138 | `return self.largest_slope() <= SMALL_SLOPE  # A9.11` | cites A9.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 44 | `self.signs = checked_signs(signs)  # A2.2: the signs its masses may take, as bent` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 46 | `self.contacts = {}  # name -> Link of a ContactSpring (A9.12)` | cites A9.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 47 | `self.airs = {}  # index -> AirDrag: drag as the square of the speed (A9.27)` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 48 | `self.lump = list(range(len(self.masses)))  # each body's lump: masses that met (A9.13)` | cites A9.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 99 | `continue  # A9.13: a spring inside a lump pulls on nothing outside it` | cites A9.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 100 | `pull = link.element.pull(here, there)  # A9.1: equal and opposite on its ends` | cites A9.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 106 | `push = link.element.pull(here, there)  # A9.12: apart along the line, or nothing` | cites A9.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 120 | `for index, air in self.airs.items():  # A9.27: -kappa \|v\| v, a scalar times v` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 135 | `shared = total * (1.0 / checked_total(mass, "a lump"))  # A2.2: surely not 0` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 159 | `total = total + link.element.energy((there - here).magnitude())  # A9.12` | cites A9.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 172 | `if (there - here).nominal().dot(link.reference).value <= 0.0:  # A9.13` | cites A9.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/system.py` | 194 | `mass = checked_total(mass, "a lump")  # A2.2: masses that met may sum to zero where bent` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/units.py` | 22 | `DENSITY = KILOGRAM / (METRE * METRE * METRE)  # a fluid's density, kg/m^3 (A9.27)` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/units.py` | 23 | `VISCOSITY = NEWTON * SECOND / (METRE * METRE)  # a fluid's dynamic viscosity, Pa s (A9.27)` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `engine/tier9_oscillation/units.py` | 24 | `AREA = METRE * METRE  # a body's cross-section facing the flow (A9.27)` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `simulation` (992)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `simulation/assumptions.py` | 19 | `Assumption(` | id A0.22 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 28 | `Assumption(` | id A0.23 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 36 | `Assumption(` | id A0.24 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 44 | `Assumption(` | id A0.25 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 52 | `Assumption(` | id A0.26 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 81 | `Assumption(` | id A0.27 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 92 | `Assumption(` | id A0.28 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 104 | `Assumption(` | id A0.29 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 112 | `Assumption(` | id A0.30 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 124 | `Assumption(` | id A0.31 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 132 | `Assumption(` | id A0.32 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 144 | `Assumption(` | id A0.33 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 156 | `Assumption(` | id A0.34 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 163 | `Assumption(` | id A0.35 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 170 | `Assumption(` | id A0.36 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 179 | `Assumption(` | id A0.37 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 186 | `Assumption(` | id A0.38 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 194 | `Assumption(` | id A0.39 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 317 | `Assumption(` | id A1.15 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 331 | `Assumption(` | id A1.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 344 | `Assumption(` | id A1.17 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 356 | `Assumption(` | id A1.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 368 | `Assumption(` | id A1.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 395 | `Assumption(` | id A2.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 413 | `Assumption(` | id A2.12 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 432 | `Assumption(` | id A2.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 445 | `Assumption(` | id A2.14 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 459 | `Assumption(` | id A2.15 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 468 | `Assumption(` | id A2.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 479 | `Assumption(` | id A2.17 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 622 | `Assumption(` | id A3.8 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 635 | `Assumption(` | id A3.9 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 647 | `Assumption(` | id A3.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 664 | `Assumption(` | id A3.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 694 | `Assumption(` | id A4.8 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 702 | `Assumption(` | id A4.9 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 715 | `Assumption(` | id A4.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 735 | `Assumption(` | id A4.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 746 | `Assumption(` | id A4.12 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 812 | `Assumption(` | id A5.7 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 826 | `Assumption(` | id A5.8 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 863 | `Assumption(` | id A5.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 895 | `Assumption(` | id A6.10 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 903 | `Assumption(` | id A6.11 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 922 | `Assumption(` | id A6.12 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 977 | `Assumption(` | id A5.14 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 989 | `Assumption(` | id A5.15 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1016 | `Assumption(` | id A5.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1039 | `Assumption(` | id A5.17 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1049 | `Assumption(` | id A5.22 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1064 | `Assumption(` | id A5.26 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1114 | `Assumption(` | id A5.28 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1187 | `Assumption(` | id A5.44 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1206 | `Assumption(` | id A5.51 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1244 | `Assumption(` | id A7.13 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1270 | `Assumption(` | id A7.15 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1289 | `Assumption(` | id A7.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1323 | `Assumption(` | id A7.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1345 | `Assumption(` | id A7.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1355 | `Assumption(` | id A7.21 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1374 | `Assumption(` | id A7.22 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1399 | `Assumption(` | id A10.17 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1409 | `Assumption(` | id A10.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1427 | `Assumption(` | id A10.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1436 | `Assumption(` | id A10.21 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1475 | `Assumption(` | id A11.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1497 | `Assumption(` | id A11.17 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1516 | `Assumption(` | id A11.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1587 | `Assumption(` | id A13.14 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1599 | `Assumption(` | id A13.15 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1609 | `Assumption(` | id A13.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1621 | `Assumption(` | id A13.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1630 | `Assumption(` | id A13.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1647 | `Assumption(` | id A13.22 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1655 | `Assumption(` | id A13.25 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1663 | `Assumption(` | id A13.27 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1705 | `Assumption(` | id A11.49 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1749 | `Assumption(` | id A11.52 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1766 | `Assumption(` | id A11.45 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1782 | `Assumption(` | id A11.53 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1811 | `Assumption(` | id A9.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1822 | `Assumption(` | id A9.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1831 | `Assumption(` | id A9.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1845 | `Assumption(` | id A9.21 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1854 | `Assumption(` | id A9.22 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1863 | `Assumption(` | id A9.24 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/assumptions.py` | 1900 | `Assumption(` | id A9.28 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/bends.py` | 16 | `# --- Tier 1: the metric of space (A1.3, A5.14) ---------------------------------------------` | cites A1.3, A5.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 48 | `# --- Tier 1: the norm of a vector's length (A1.26) -----------------------------------------` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 94 | `if held:  # A1.26: a contact's energies are read by Euclid's norm alone` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 96 | `if scene.charges():  # A1.26: a charge's speed over c is Euclid's` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 98 | `if scene._relativity.on:  # A1.26: the speed of light bounds a Euclidean speed` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 100 | `if scene.lagrangian_systems() or scene.systems():  # A1.26: their energies are Euclid's` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 106 | `scene._laws_restart("the norm changed (A1.26)")  # the scene's own restart (A5.16)` | cites A5.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 132 | `# --- Tier 1: the number of axes of space (A1.14) --------------------------------------------` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 177 | `# --- Tier 1: the handedness of frames (A1.27) ----------------------------------------------` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 241 | `# --- Tier 2: the sign of mass (A2.2) --------------------------------------------------------` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 261 | `if signs == closed_form.POSITIVE and held:  # A2.2: ours takes positive masses alone` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 275 | `if scene.rule("A2.2") == closed_form.POSITIVE:  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 317 | `# --- Tier 2: the second law, or Aristotle's (A2.3) ------------------------------------------` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 375 | `# --- Tier 2: inertia the same in every direction (A2.21) -----------------------------------` | cites A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 432 | `# --- Tier 2: Newton's third law for pushes between two bodies (A2.19) ----------------------` | cites A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 483 | `# --- Tier 4: momentum at a collision (A4.3) -------------------------------------------------` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 503 | `if scene.collision_kind == "contact":  # A4.3 at Tier 7's points: two moving shapes` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 540 | `# --- Tier 4: the collision law (A4.16) ------------------------------------------------------` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 542 | `NEWTON_LAW = "newton"  # our universe's law: the pair's impulses are equal and opposite (A4.3)` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 570 | `if scene._relativity.on:  # A4.16: Einstein's collisions keep their own 4-momentum (A13.9)` | cites A13.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 609 | `# --- Tier 5: the power of distance in gravitation's law (A5.3) ------------------------------` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 628 | `if scene.axes > 3 and power != scene.axes - 1:  # A5.3, A1.14: Gauss's law in d axes` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 631 | `if scene.planet is not None and power != fields.INVERSE_SQUARE:  # A5.3` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 639 | `found.power = scene.rule("A5.3")  # A5.3, as the universe has it` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 662 | `# --- Tier 5: Newton's constant in time (A5.2) -----------------------------------------------` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 684 | `if scene.planet is not None and rate.value != 0.0:  # A5.2` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bends.py` | 692 | `found.rate = fields.checked_rate(scene.rule("A5.2"))  # A5.2, as the universe has it` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/bodies_in_space.py` | 166 | `signs=self.rule("A2.2"))  # fmt: skip  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 33 | `MOST_GRAINS = 10_000  # A12.89: a reading of every grain fits a frame` | cites A12.89, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 34 | `MOST_DEPARTURE = 1e-3  # A12.87: the walk's model error, relative, at most this` | cites A12.87, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 48 | `# A13a.1.1: a current's velocity along the first axis, carrying every grain; None in still water` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 53 | `self.drag = brownian.drag_coefficient(eta, a)  # A12.85` | cites A12.85, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 56 | `)  # fmt: skip  A12.86` | cites A12.86, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 60 | `# √(2 D t) an axis, with the range its inputs carry (A12.86, A12.87)` | cites A12.86, A12.87, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 70 | `)  # fmt: skip  A12.87: the walk is the limit` | cites A12.87, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 82 | `if not self.kicks:  # A12.90 bent: each grain keeps a velocity drawn at T` | cites A12.90, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 103 | `if self.kicks:  # A12.90: the liquid kicks the grain, each interval one Gaussian step` | cites A12.90, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 105 | `else:  # A12.90 bent: no kicks, a straight flight` | cites A12.90, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 107 | `# A13a.1.1: the current carries each grain by its drift times the interval, the walk added` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 137 | `if mean <= 0.0:  # A12.86: grains that never moved count no atoms` | cites A12.86, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 161 | `raise ValueError(f"1 to {MOST_GRAINS} grains, not {count!r}")  # A12.89` | cites A12.89, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 162 | `if axes not in (1, 2, 3):  # A12.89: a line, a plane or space` | cites A12.89, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 166 | `if value.lower <= 0.0:  # A12.85, A12.86` | cites A12.85, A12.86, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 168 | `if drift is not None:  # A13a.1.1: a current's speed along the first axis, as a velocity` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 170 | `kicks = self.rule("A12.90")  # A12.90: the liquid kicks its grains, as the universe has it` | cites A12.90, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 180 | `system.kicks = scene.rule("A12.90")  # A12.90, as the universe has it` | cites A12.90, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/brownian.py` | 189 | `if value.lower <= 0.0:  # A12.85` | cites A12.85, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charge_drawing.py` | 123 | `half = max(0.75 * max(b - a for a, b in zip(low, high)), 1e-3)  # A11.16: drawing only` | cites A11.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charge_drawing.py` | 327 | `low, high, half = region(scene, rows, half, centre)  # A11.16: drawing, nominal` | cites A11.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charge_readings.py` | 18 | `COARSE = 16  # at most this many cells a side, each sample keeps its range (A11.16)` | cites A11.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charge_readings.py` | 55 | `ranged, found = cells <= COARSE, []  # A11.16: ranges on a coarse grid, middles on a fine` | cites A11.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 38 | `ORDER = 2  # Boris is second order: the shadow's difference times 4/3 estimates the error (A5.6)` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 39 | `FAST = 0.01  # a charge's beta past which the Newtonian bound is flagged (A11.14)` | cites A11.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 57 | `if at.axes != 3:  # A11.7: a pole's field points away from it, out of any plane` | cites A11.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 80 | `self.interacting = True  # the charges push one another by Coulomb's law (A11.3)` | cites A11.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 81 | `self.between = False  # the charges' slow-speed magnetic fields on one another (A11.13)` | cites A11.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 82 | `self.along = 0.0  # the share of a magnetic force along v: A11.6's bend, 0 in ours` | cites A11.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 83 | `self.leaks = {}  # object id -> rate, 1/s, where A11.1 is bent (A11.18)` | cites A11.1, A11.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 84 | `self.drags = {}  # object id -> Stokes's coefficient zeta, kg/s (A11.88)` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 104 | `self.drags.pop(object_id, None)  # A11.88: the drag belongs to a charged drop` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 106 | `require(charge, COULOMB, "a charge")  # A11.1` | cites A11.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 107 | `if scene.get_object(object_id).mass is None:  # A11.1: a charge moves by a force` | cites A11.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 124 | `if object_id not in self.charges:  # A11.88: a drop is stepped with the charges` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 133 | `self.drags[object_id] = 6.0 * PI * viscosity * radius / (1.0 + slip)  # A11.88` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 140 | `half = 0.5 * (self.charges[first] + self.charges[second])  # A11.89, A11.1: total kept` | cites A11.89, A11.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 224 | `if self.between:  # A11.13: each moving charge's slow-speed field` | cites A11.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 257 | `if self.along:  # A11.6, as the universe has it: a share of the force along v` | cites A11.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 274 | `if zeta is not None:  # A11.88: no turn, so the relaxation is the step's exact answer` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 291 | `if zeta is not None and dt.value < 0.0:  # A11.88: step() runs a drop forward` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 330 | `if scene._oscillation.holds(obj.id):  # A11.15: one stepper holds a body` | cites A11.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 356 | `for k, zeta in self.drags.items():  # A11.88: run forward, since back the drag explodes` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 365 | `x_error = (places[k] - shadow[0][k]).axis_sizes() * factor  # A5.6` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 398 | `if obj.id in self.drags:  # A11.88: Stokes's drag, -zeta v` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 423 | `found = {}  # A11.6's and A11.1's bends withhold energy themselves, named (A0.43)` | cites A11.6, A11.1, A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 424 | `if self.drags:  # A11.88: the drag turns the drop's energy into the gas's heat` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 427 | `if outside:  # A11.17: a fixed source pushes from outside the bodies` | cites A11.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 430 | `elif self.between and len(self.charges) > 1:  # A11.13, A2.18: no equal, opposite pair` | cites A11.13, A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 433 | `return found  # a bent exponent stays central and keeps both (A11.18)` | cites A11.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 465 | `# --- the bends of Tier 11a's assumptions (A0.43, docs/UNIVERSES.md) ------------------------` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 472 | `scene.rule("A11.3").value,  # A11.3, as the universe has it: the exponent 2 + delta` | cites A11.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 473 | `1.0 if scene.rule("A11.81") else -1.0,  # A11.81, as the universe has it: the sign` | cites A11.81, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 551 | `if not -1.0 <= number <= 1.0:  # A11.6: the share a bend allows` | cites A11.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/charges.py` | 568 | `scene._charges.along = scene.rule("A11.6").value  # A11.6, as the universe has it` | cites A11.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraint_assumptions.py` | 13 | `Assumption(` | id A8.12 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/constraint_assumptions.py` | 22 | `Assumption(` | id A8.15 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/constraint_assumptions.py` | 31 | `Assumption(` | id A8.16 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/constraint_assumptions.py` | 40 | `Assumption(` | id A8.17 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/constraint_assumptions.py` | 48 | `Assumption(` | id A8.18 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/constraint_assumptions.py` | 57 | `Assumption(` | id A8.19 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/constraint_assumptions.py` | 66 | `Assumption(` | id A8.20 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/constraint_assumptions.py` | 75 | `Assumption(` | id A8.22 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/constraints.py` | 37 | `FRAMES = ("lohner", "axes")  # A8.22: a joint island's error in Lohner's turned frame, or per axis` | cites A8.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 39 | `HOLDING = True  # A8.19: a held stretch, its forces known to the passes' residual of two steps` | cites A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 40 | `STILL = 1e-9  # m/s and rad/s: a velocity this small at both ends of a step is rest (A8.19)` | cites A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 54 | `self.axle, self.radius = axle, radius  # A8.26: a pulley's wheel, its centre and radius` | cites A8.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 55 | `self.wheel_id = wheel_id  # A8.27: a massive wheel's body, None for an ideal one` | cites A8.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 101 | `self.frame = "lohner"  # A8.22: how a joint island's error is carried` | cites A8.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 108 | `self.carried = {}  # key -> impulses at the end of the last step (A8.6)` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 109 | `self.turned = None  # the last solve's turned parts, by object id, and its widths (A8.8)` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 110 | `self.forces = {}  # object id -> {name: (force, torque)} for the next step (A8.10)` | cites A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 111 | `self.undone = {}  # object id -> what the last solve's passes left undone (A8.8, A8.10)` | cites A8.8, A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 113 | `self.rest = {}  # frozenset of two ids -> seconds their sliding has stayed at zero (A8.24)` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 114 | `self.start = {}  # object id -> (v, omega) when the step began (A8.2)` | cites A8.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 115 | `self.begun = {}  # object id -> (x, v) when the step began (A8.21)` | cites A8.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 116 | `self.frames = {}  # island key -> (Frame, nominal state, radii) after the last step (A8.21)` | cites A8.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 117 | `self.from_start = set()  # ids of bodies placed in contact at rest (A8.6, A8.19)` | cites A8.6, A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 118 | `self.held = {}  # object id -> the closed form its calculator keeps (A8.19)` | cites A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 180 | `}  # A8.21: the start of the step a joint island's frame carries` | cites A8.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 191 | `}  # A8.6: bodies placed touching and at rest rest in contact from the start` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 223 | `_released(scene, state, members, earlier)  # A8.25: a body whose contact ended flies on` | cites A8.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 226 | `_released(scene, state, [o for o in members if o.id not in kept], earlier)  # A8.25` | cites A8.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 235 | `solution.apply(bodies)  # A7.21: each impulse moves the whole body at once` | cites A7.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 237 | `_carry_frames(scene, state, members, bodies, solution, plus, moved)  # A8.21` | cites A8.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 241 | `_rest(state, constraints, scene.step_size)  # A8.24` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 243 | `contact_state.apart = {key for key in apart if not key & touched}  # A7.16` | cites A7.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 259 | `scene)  # A8.6, A8.25` | cites A8.6, A8.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 263 | `# A7.6: the restitution's range is the universe's, Tier 7's and Tier 8's solvers alike` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 270 | `pair = state.surfaces.pair(a.id, b.id)  # A8.16: no row, frictionless` | cites A8.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 277 | `contact.pair = key  # A8.24: the pair whose rest time it reads` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 298 | `kept[key] = state.rest.get(key, 0.0) + dt.value if sticking(rows) else 0.0  # A8.24` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 329 | `if state.frame != "lohner":  # A8.22: the scene carries its errors per axis` | cites A8.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 353 | `else:  # the first step, or a range set since by hand: the box per axis (A8.21)` | cites A8.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 392 | `except lohner.LohnerError:  # A8.21: the island keeps its ranges per axis this step` | cites A8.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 455 | `obj.particle.x = old + dx  # A8.7: moved by no law of motion, declared` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 483 | `if not row.persistent:  # A8.6: an impact acts within its step, carried by none` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 487 | `if body == k:  # A8.4 as bent: each body pushed along its own direction` | cites A8.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 494 | `forces[name] = ((1.0 / dt) * linear, angular / dt)  # A8.10: force = P / dt` | cites A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 496 | `for k, now in solution.undone.items():  # A8.8, A8.10: what the passes left` | cites A8.8, A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 500 | `# A8.10: P_n = P*_n + M (e_n - e_(n-1)): the impulse also took back the error the last` | cites A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 544 | `contacts._checked(record)  # A7.17` | cites A7.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 597 | `if island["fixed"]:  # A8.18: a fixed point pushes from outside` | cites A8.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 599 | `if any(r.kind == FRICTION and r.impulse.value != 0.0 for r in rows):  # A8.17` | cites A8.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 619 | `scene.hold(obj, "rest")  # A8.19: held at rest by its constraints` | cites A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 631 | `if lagged:  # A7.15: a fresh contact sets a velocity in an instant` | cites A7.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 633 | `else:  # A8.19: a persistent constraint's velocity is motion` | cites A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 646 | `state.forces.pop(obj.id, None)  # A8.25: the contact's force ends with it` | cites A8.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 738 | `# --- Tier 8: Coulomb's coefficients (A8.3) ------------------------------------------------` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/constraints.py` | 774 | `checked_friction(pair.static.value, pair.kinetic.value, value)  # A8.3` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 41 | `ELASTIC = decimal("1", DIMENSIONLESS)  # the scene's restitution until one is chosen (A7.14)` | cites A7.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 103 | `self.crossings = {}  # A7.21, A9.14: each moving body's rigid limit, set by resolve` | cites A7.21, A9.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 105 | `alone = not static_ids  # A7.17: a static body is outside the system` | cites A7.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 107 | `one_line = lines is ONE_LINE  # A7.5: two lines apart make a couple, and turn the pair` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 119 | `if reaction is not None:  # A4.3 bent: a's impulse λ times b's, so no law is promised` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 121 | `if alone:  # A4.3: the momentum changes by (1 - λ) Σ j n, and by nothing else` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 152 | `return self.pairs.get(frozenset((first_id, second_id)), self.restitution)  # A7.14` | cites A7.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 156 | `self.restitution = checked_restitution(e, *rule)  # A7.14, by the engine's check (A7.6)` | cites A7.14, A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 164 | `self.pairs[key] = checked_restitution(e, *rule)  # A7.14, by the engine's check (A7.6)` | cites A7.14, A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 172 | `self.apart = {key for key in self.apart if object_id not in key}  # A7.16` | cites A7.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 189 | `return obj.shape is not None and outline.has_outline(obj.shape)  # A7.13` | cites A7.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 206 | `fresh = [_key(candidates, i, j) in state.apart for i, j, _, _ in touching]  # A7.16` | cites A7.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 214 | `reaction = scene.rule("A4.3")  # A4.3: λ between two moving bodies, as the universe has it` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 218 | `)  # fmt: skip  # A7.6, A7.5, A4.3: e's range, the pushes' lines and λ, as the universe has them` | cites A7.6, A7.5, A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 219 | `resolution.apply(bodies)  # A7.21: each impulse moves the whole body at once, the rigid limit` | cites A7.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 226 | `record.crossings = _crossings(scene, record)  # A7.21, A9.14: the limit's declared band` | cites A7.21, A9.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 230 | `state.apart = {key for key in apart if not key & touched}  # A7.16: touched, so not apart` | cites A7.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 252 | `leave = _leave_hook(scene, candidates, outlines, i, j)  # A8.25` | cites A8.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 339 | `if obj.id in was:  # A7.20: the planet's pull along the step's path` | cites A7.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 344 | `a = a.widened_by(scene.planet_variation(span, x1))  # A7.20` | cites A7.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 363 | `reaction = scene.rule("A4.3")  # A4.3, as the universe has it` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 445 | `scene.begin_after_contact(obj)  # A7.15` | cites A7.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 462 | `if not (a.static and b.static) and _ends(e)[0] < 1.0:  # A7.18: e < 1 loses energy` | cites A7.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 469 | `if floor is not None:  # A7.18: a static body is outside the system` | cites A7.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 481 | `# --- the bends of Tier 7's assumptions (A0.43, docs/UNIVERSES.md) --------------------------` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 500 | `checked_range((lowest.value, highest.value))  # A7.6: the lowest at least -1` | cites A7.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 580 | `if material is None:  # A7.21: no speed of sound, so the infinite one is assumed` | cites A7.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/contacts.py` | 592 | `return ONE_LINE if shift.value == 0.0 and shift.radius == 0.0 else shift  # A7.5` | cites A7.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/counted.py` | 21 | `self.reversals = []  # ticks at which a ring turns round (A12.79)` | cites A12.79, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/counted.py` | 132 | `if first + second > 100_000 or hops > 100_000:  # A12.79: a tick fits a step` | cites A12.79, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/counted.py` | 143 | `if not 1 <= count <= 100_000 or in_first > count:  # A12.79` | cites A12.79, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/counted.py` | 154 | `if not 2 <= sites <= 100_000 or not 0.0 <= marked_share <= 1.0:  # A12.78` | cites A12.78, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/counted.py` | 174 | `if isinstance(v, bool) or not isinstance(v, int) or v < 0:  # A12.77` | cites A12.77, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 12 | `SIGMAS = 3  # a measured range spans three standard uncertainties either side (A0.40)` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 13 | `DISCOVERY = 5  # beyond five, a theory disagrees with a measurement (A0.40)` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 22 | `LIMIT_VERDICTS = ("allowed", "excluded")  # a prediction beside an upper limit (A0.40)` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 54 | `if self.sigma is None:  # A0.40: no uncertainty known, so no measured range` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 72 | `if spread.lower <= 0.0:  # A0.40: a measurement with no uncertainty is a definition` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 78 | `else:  # A0.40: a maximum a, the rectangular distribution's sigma = a / sqrt(3)` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 102 | `if len(readings) <= fitted:  # A0.40: no degrees of freedom left, no scatter to read` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 134 | `if bound.lower <= 0.0:  # A0.40: a bound on a size is above zero` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 166 | `if isinstance(measurement, UpperLimit):  # A0.40: some value allowed lies below the bound` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 171 | `if measurement.sigma is None:  # A0.40: a figure with no known uncertainty decides nothing` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 175 | `if least <= SIGMAS:  # A0.40: some value the prediction allows lies within SIGMAS sigma` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/data.py` | 177 | `elif least > DISCOVERY:  # A0.40: every value it allows lies beyond DISCOVERY sigma` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/demon.py` | 36 | `stroked = self.erase and price  # A12.83: an erasure is a stroke, unless it is free` | cites A12.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/demon.py` | 48 | `self.turns = []  # {"side", "work", "heat", "erasure", "erasure heat"} per turn (A12.84)` | cites A12.84, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/demon.py` | 68 | `if side == "right":  # A12.83: the demon pushes on whichever side is empty` | cites A12.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/demon.py` | 77 | `if self.erase and not self.price:  # A12.83 bent: the record wiped for nothing` | cites A12.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/demon.py` | 80 | `elif self.erase:  # A12.83: the memory, its partition lifted, squeezed into one half` | cites A12.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/demon.py` | 102 | `raise ValueError("a temperature, a length and a speed above zero")  # A12.84` | cites A12.84, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/demon.py` | 104 | `price = self.rule("A12.83")  # A12.83: erasing a bit costs, as the universe has it` | cites A12.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 32 | `MOST_RUNS = 400  # A12.103: pairs of runs a system holds` | cites A12.103, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 33 | `MOST_LIGHT = 4000  # A12.103: light discs in each run` | cites A12.103, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 114 | `)  # A12.102: the heavy disc's meetings with the walls, counted` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 120 | `if driven:  # A12.101: F Δ at the step's middle` | cites A12.101, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 202 | `if self.axes != 2:  # A12.103: the heavy disc in a plane` | cites A12.103, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 208 | `signs = self.rule("A2.2")  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 209 | `light_m = checked_mass(light_mass, signs, NO_GAS).value  # A2.2: a gas` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 210 | `heavy_m = checked_mass(heavy_mass, signs, NO_GAS).value  # A2.2: in that gas` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 219 | `if not (isinstance(pairs, int) and 3 <= pairs <= MOST_RUNS):  # A12.102, A12.103` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/einstein.py` | 221 | `if min(kelvin, r, newtons, times[1]) <= 0.0 or times[0] < 0.0:  # A12.103` | cites A12.103, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/engines.py` | 131 | `if cycle not in CYCLES:  # A12.75` | cites A12.75, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/engines.py` | 135 | `if not cold.upper < hot.lower:  # A12.75: heat runs from the hot bath to the cold` | cites A12.75, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/engines.py` | 139 | `if not 0.0 < size_from.lower and size_from.upper < size_to.lower:  # A12.75` | cites A12.75, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/engines.py` | 142 | `if piston_speed.lower <= 0.0:  # A12.75` | cites A12.75, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/engines.py` | 145 | `raise ValueError(f"a cylinder holds 1 to 20 000 molecules, not {count!r}")  # A12.75` | cites A12.75, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 110 | `self.faraday = rule in ("maxwell", "no displacement current")  # A11.33, as bent` | cites A11.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 111 | `self.displacement = rule in ("maxwell", "no faraday")  # A11.33, as bent` | cites A11.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 125 | `self.formulation = kind  # A11.49` | cites A11.49, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 142 | `self.accounts[name] = EnergyAccount(grid)  # A11.44: counted from the painted field` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 159 | `self.accounts[name] = EnergyAccount(grid)  # A11.44: the paint is the field's start` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 165 | `self.accounts[name] = EnergyAccount(self.grids[name])  # A11.44` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 178 | `path.check(self.speed)  # A11.43` | cites A11.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 200 | `if self.accounts.get(name) is None:  # A11.44: counted again after a lesson's half-step` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 213 | `self.accounts[name] = None  # A11.44: a lone half-step leaves W undefined; begun again` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 224 | `self.accounts[name] = EnergyAccount(grid)  # A11.44` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 247 | `continue  # A11.46: a charge's own field does not act on it` | cites A11.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 253 | `except retarded.SourcePlaceError as refused:  # A11.43: R = 0 at the charge's place` | cites A11.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 273 | `except retarded.SourcePlaceError as refused:  # A11.43: two charges at one place` | cites A11.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 278 | `found[name] = retarded.force(charge, *field, v)  # A11.53` | cites A11.53, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 293 | `continue  # A11.46: a charge's own field does not act on it` | cites A11.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 332 | `row.update(field_rate=tuple(rate), estimate=estimate, holds=gap <= allowed)  # A11.45` | cites A11.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 354 | `"rounding_growth": grid.rounding.kappa,  # A11.39: kappa, wide near the limit` | cites A11.39, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 362 | `if account is not None:  # A11.44: Poynting's theorem, kept on the grid` | cites A11.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 414 | `holds=layer_reflection.within_target(found),  # A11.41: the reflection as measured` | cites A11.41, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 501 | `grid.paint_swirl(field, component, bump)  # A11.50: a swirl keeps Gauss's law` | cites A11.50, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 531 | `self._hand_refuses("a field grid, its curls")  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 559 | `self._hand_refuses("a field source, its curls")  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 571 | `self._hand_refuses("a probe, its c B")  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 581 | `self._hand_refuses("a driven charge, its field")  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 599 | `# --- the bend of A11.33: Maxwell's equations, each of the two laws that make a wave kept or not` | cites A11.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 615 | `if rule not in MAXWELL_RULES:  # A0.43: only these four universes are offered` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fields_that_move.py` | 642 | `scene.moving_fields.set_laws(scene.rule("A11.33"))  # A11.33, as the universe has it` | cites A11.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/fluids.py` | 83 | `if not (t > 0.0 and v > 1.0 / 3.0 and duration > 0.0):  # A12.80` | cites A12.80, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 41 | `signs = scene.rule("A2.2")  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 42 | `fictitious = {"frame": moving.frame_force(obj.mass, origin[2], signs)}  # A2.20: -m A` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 43 | `if spin is not None:  # A6.13: read along axes that turn, by the product rule` | cites A6.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 48 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 51 | `if scene.fictitious_forces:  # A2.20: the observer counts the frame's forces` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 66 | `"holds": moving.holds(leftover),  # A2.20: a' - F_counted / m holds zero` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 85 | `if spin is not None:  # A6.13: read along axes that turn, by the product rule` | cites A6.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 89 | `angle = angle - spin[0]  # A6.13: the frame's axes stand at θ` | cites A6.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 157 | `d = _place(trace, i) - _place(track, j)  # A2.20: x - X` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 159 | `d = turning.seen(d, _angle_then(spins, trace, i))  # A6.13: Rᵀ(θ(t)) d` | cites A6.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/frames.py` | 182 | `angle = _angle_then(spins, track, i)  # the rider's turning calculator then (A6.11)` | cites A6.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_assumptions.py` | 25 | `Assumption(` | id A12.26 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/gas_assumptions.py` | 33 | `Assumption(` | id A12.28 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/gas_assumptions.py` | 42 | `Assumption(` | id A12.30 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/gas_readings.py` | 27 | `)  # A12.94: a moving wall does work on the gas` | cites A12.94, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 38 | `work = math.fsum(w.work() for w in engine.bodies)  # A12.94: a piston's work is no drift` | cites A12.94, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 40 | `if isolated(gas):  # A12.28: the energy is kept, so the temperature is proven` | cites A12.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 43 | `if len(gas.snapshots) >= 8:  # A12.28: an average over snapshots is a statistic` | cites A12.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 64 | `if end <= start or any(p.holes for p in engine.planes):  # A12.34: a leaking gas has no` | cites A12.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 66 | `if engine.bodies:  # A12.94: a piston changes the volume; piston_readings reads it` | cites A12.94, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 81 | `predicted = states.reach_z(gas.axes, eta, sigma, sides)  # A12.35: the walls' excess` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 82 | `widened = math.hypot(z_error, unshifted - predicted)  # A12.35: the shift, an estimate` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 100 | `if len(found) < statistics.MIN_BLOCKS:  # A12.6: a block average needs its blocks` | cites A12.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 120 | `return statistics.verdict_of_separation((found - prediction) / error)  # A12.7` | cites A12.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 128 | `if len(found) < 5 * bins:  # A12.8: five expected in every bin` | cites A12.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 201 | `inside = gas.engine.velocities_inside()  # A12.34: the discs that passed out hold no share` | cites A12.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 215 | `if middle:  # A12.35: the middle's density is the one the gas's pressure answers to` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 219 | `else:  # A12.35: with no middle, the reach's Z against the walls' excess allowed` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 238 | `if len(found) < 5 * bins:  # A12.8: five expected in every bin` | cites A12.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 378 | `if any(p.holes for p in gas.engine.planes) or gas.wall_settings:  # A12.93: equilibrium only` | cites A12.93, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 383 | `if len(counts) < 40:  # A12.93: 20 blocks of two snapshots at least` | cites A12.93, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 387 | `# A12.93: the bulk's packing lies between the whole box's and the box the centres reach` | cites A12.93, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gas_readings.py` | 393 | `radius = 0.5 * abs(ends[0] - ends[1]) + fluctuations.MODEL_ERROR * max(ends)  # A12.93` | cites A12.93, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 29 | `MIDDLE_INSET = 4  # diameters from each wall to the box's middle, past the walls' layers (A12.35)` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 44 | `self.meet = True  # A12.3: the discs meet, unless the universe bends it` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 46 | `self.holes = []  # (wall name, low, high): openings in the box's walls (A12.34)` | cites A12.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 47 | `self.pistons = []  # (wall name, [(duration s, inward speed m/s)]): moving walls (A12.94)` | cites A12.94, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 66 | `draws = random.Random(f"{self.seed} velocities")  # A12.23: a stream apart from the places'` | cites A12.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 68 | `if self.start == "maxwellian":  # A12.23: the drawn spread scaled to the temperature asked` | cites A12.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 85 | `if plane.name in self.wall_settings:  # A12.92: one wall set apart, say hot or cold` | cites A12.92, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 87 | `stream = random.Random(f"{self.seed} walls").random  # A12.18: the walls' own numbers` | cites A12.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 92 | `for wall, stretches in self.pistons:  # A12.94: a box wall made a piston` | cites A12.94, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 139 | `if disc.proven:  # A12.5: a proven range that holds the start proves the return` | cites A12.5, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 165 | `if any(s <= 2.0 * inset for s in self.size):  # A12.35: a middle past the walls' layers` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 270 | `if name in self._gas_table():  # A12.23: a name names one gas` | cites A12.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 272 | `if self.axes not in (2, 3):  # A12.30: a gas fills a plane or space` | cites A12.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 278 | `if arithmetic not in ARITHMETICS:  # A12.27` | cites A12.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 290 | `if temperature.lower <= 0.0:  # A12.1: a temperature is surely above zero kelvin` | cites A12.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 292 | `checked_mass(mass, self.rule("A2.2"), NO_GAS)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 294 | `if diameter.lower <= 0.0:  # A12.3: a hard disc takes room` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 299 | `walls.Plane("probe", 0, 0.0, kind=walls_kind, temperature=wall_kelvin)  # A12.17: checked` | cites A12.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 303 | `gas.meet = self.rule("A12.3")  # A12.3: the discs meet, as the universe has it` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 312 | `if spacing.lower <= 0.0:  # A12.8` | cites A12.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 348 | `if arithmetic not in ARITHMETICS:  # A12.27` | cites A12.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 362 | `probe = walls.Plane("probe", 0, 0.0, kind=kind, temperature=kelvin)  # A12.17: checked` | cites A12.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/gases.py` | 377 | `probe = walls.Plane("probe", 0, 0.0, kind=kind, temperature=kelvin)  # A12.17: checked` | cites A12.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 33 | `SCHEMES = tuple(diffusion.STEPS)  # "explicit" and "crank_nicolson" (A13a.0.3, A13a.0.4)` | cites A13a.0, A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 47 | `self.r = diffusion.diffusion_number(diffusivity.value, dt.value, dx.value)  # A13a.0.2` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 67 | `if self.speed != 0.0:  # A13a.1.1, A13a.1.3: the current's upwind step, then the diffusion` | cites A13a.1, A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 69 | `self.c = diffusion.STEPS[self.scheme](self.c, self.r)  # A13a.0.2 to A13a.0.4` | cites A13a.0, A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 79 | `if len(values) < 2:  # A13a.0.1: a grid of two or more places` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 87 | `largest = max(abs(speed.lower), abs(speed.upper))  # A13a.1.1: the speed's whole range` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 109 | `if dx.lower <= 0.0:  # A13a.0.1: a spacing above zero` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 111 | `dt = self._checked_tick(dt, "a grid's time step")  # A12.66: a tick surely above zero` | cites A12.66, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 113 | `if diffusivity.lower <= 0.0:  # A13a.0.2: D above zero` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 118 | `if scheme not in SCHEMES:  # A13a.0.3, A13a.0.4: the schemes named here, no others` | cites A13a.0, A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 125 | `_check_courant(speed, dt, dx)  # A13a.1.1: refused at the call, before the grid exists` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/grid_field.py` | 135 | `_check_courant(speed, grid.dt, grid.dx)  # A13a.1.1: refused before the grid moves` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/handedness.py` | 16 | `# x̂, ŷ and ẑ, the scene's axes (A1.10): the frame whose handedness is read` | cites A1.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/handedness.py` | 31 | `triple = chirality.triple_product(*AXES, handed=sign)  # A1.27: the sign is the handedness` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/handedness.py` | 47 | `cross = scene.cross(r, state.v)  # A1.27: the scene's cross product, its sign by the bend` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/handedness.py` | 69 | `cross = scene.cross(reading.x, reading.v)  # A1.27: the scene's cross product` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/handedness.py` | 81 | `if entry.path.kind != "helix":  # A1.27: only a helix has a triad this reads` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/handedness.py` | 84 | `triple = chirality.triple_product(v, a, j, handed=scene.handedness)  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/handedness.py` | 101 | `if scene.axes < 2 or scene.axes > 3:  # A1.10: a line has no cross product. A1.27: a cross` | cites A1.10, A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/history.py` | 53 | `# --- a bath the scene's heat warms (A3.13) -----------------------------------------------` | cites A3.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/history.py` | 70 | `return heat.warming(self.spring_heat(), self.heat_bath())  # A3.13: all the heat` | cites A3.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/history.py` | 72 | `# --- a clock register (A0.46) -----------------------------------------------------------` | cites A0.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/history.py` | 81 | `self._register = (tick, chopped(tick, fraction_bits), fraction_bits)  # A0.44` | cites A0.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/history.py` | 114 | `# --- bodies on a rate law (A0.47) -------------------------------------------------------` | cites A0.47, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 45 | `FORCE = "induction"  # the name of the push each carrier feels (A11.30)` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 46 | `BALANCE_SHARE = 0.01  # the ledger is read as kept while its gap is below this share (A11.31)` | cites A11.31, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 117 | `None  # A11.22: a perfect ring keeps the flux it starts with` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 126 | `self.heat = Quantity(0.0, JOULE)  # A11.27: Joule heat, rings, bars and tubes` | cites A11.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 159 | `if not isinstance(offset, Vector):  # a line: the ring's axis is the line (A11.30)` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 194 | `if any(c.value != 0.0 or c.radius != 0.0 for c in across):  # A11.30: rings on its axis` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 270 | `rate = 2.0 * abs(last - first) / h  # A11.30: the rate bound, estimated from the ends` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 271 | `if ring.perfect:  # A11.22: a perfect ring keeps its flux` | cites A11.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 274 | `if self.ignore_inductance:  # A11.32: a what if, the current follows EMF/R at once` | cites A11.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 340 | `if along is None or not _on_axis(gap, first.axis):  # A11.23: coaxial rings alone` | cites A11.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 392 | `sign = float(self.lenz_sign)  # A11.21: reversed, the brake drives` | cites A11.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 394 | `force = _newtons(force)  # A11.30: at its nominal value` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 397 | `self.heat = self.heat + h * coefficient * speed2  # A11.27: R I^2, either sign of Lenz` | cites A11.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 480 | `ON_AXIS = 1e-12  # across the axis by at most this share of the length: on it (A11.30)` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 534 | `if name in system.rings:  # A11.30: a name names one ring` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 536 | `if isinstance(turns, bool) or not isinstance(turns, int) or turns < 1:  # A11.30` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 540 | `if self.axes == 3 and axis is None:  # A11.30: a ring in space has an axis` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 597 | `if self.axes == 1:  # A11.30: a solenoid's induced field circles its axis, off any line` | cites A11.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction.py` | 633 | `if sign not in (1, -1):  # A11.21` | cites A11.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/induction_assumptions.py` | 11 | `Assumption(` | id A11.30 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/induction_assumptions.py` | 31 | `Assumption(` | id A11.31 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/induction_assumptions.py` | 45 | `Assumption(` | id A11.32 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/inputs.py` | 53 | `"gm": GM,  # a body's G M, where its pull is what is measured (A5.43)` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/inputs.py` | 103 | `COULOMB_OAK_TAU = 0.943  # seconds: Coulomb's oak on oak fit (A8.24; the notes, Coulomb's repose)` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/inputs.py` | 177 | `return Vector(*components)  # a component of another unit is refused here (A1.4)` | cites A1.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/inputs.py` | 226 | `}  # A11.15: SI units throughout, a charge in C, a current in A, a moment in A m^2` | cites A11.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/inputs.py` | 234 | `if axes == 4:  # A11.15: the field tables are of a plane and of space; none of four axes` | cites A11.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/inputs.py` | 290 | `AIR_VISCOSITY_TEXT = "0.0000182"  # Pa s, air near 20 C (A9.27); it sets Re alone and leaves the force as it is` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 56 | `if action is None or not scene.third_law:  # A2.19: the bent law makes no reaction` | cites A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 58 | `return pairs.reaction(action)  # A2.18: the other end` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 64 | `if partner is not None:  # A2.18` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 76 | `engines = scene.rockets()  # A4.13: an engine's thrust is a push between body and exhaust` | cites A4.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 92 | `if not third_law:  # A2.19: one end alone, a force from outside the pair` | cites A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 148 | `second.gm)  # A5.43: G M where given  # fmt: skip` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 150 | `first.gm)  # A5.43: G M where given  # fmt: skip` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 151 | `except IndeterminateError:  # A5.17` | cites A5.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 165 | `if scene.universe.is_bent("A4.3"):  # A4.3 bent: the first's impulse is λ to 1` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 167 | `if scene.universe.is_bent("A4.16"):  # A4.16 bent: Descartes's impulses are no pair` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 183 | `if bent:  # A4.3 bent: a takes λ times b's impulse` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 195 | `if pair.get("law") == "descartes":  # A4.16 bent: no pair; the scene checks the quantity of motion` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 197 | `if pair["kind"] == "push" and not scene.third_law:  # A2.19: the bent law` | cites A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/interactions.py` | 206 | `reaction = pair.get("reaction")  # A4.3 as the universe has it: λ, or a pair` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 35 | `READS_METRIC = ("central power",)  # A1.3: the kinds whose pull measures by the universe's metric` | cites A1.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 36 | `UNIVERSE_KEYS = {"metric": "A1.3", "exponent": "A5.3"}  # a central pull's laws, as bent (A0.43)` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 37 | `ON_TURNING_GROUND = ("foucault pendulum", "eastward fall")  # A5.30: their places turn` | cites A5.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 39 | `SYMPLECTIC_EVERY = 100  # steps between checks of a step's Jacobian (A10.7, question Q5)` | cites A10.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 40 | `KEPT_SHARE = 1e-9  # a kept quantity's drift from rounding, as a share of its scale (A10.18)` | cites A10.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 63 | `self.universe = ()  # the parameters the scene's universe sets for the caller (A0.43)` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 72 | `if self.method == "stormer-verlet":  # A10.9: M checked constant once, then kept` | cites A10.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 149 | `parameters.update({key: universe[key] for key in taken})  # A1.3, A5.3 as bent` | cites A1.3, A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 180 | `if method == "stormer-verlet":  # A10.9: Verlet only where H is separable` | cites A10.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 187 | `if dt.lower <= 0.0:  # A0.35: a step is surely positive` | cites A0.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 202 | `record.parameters.update(changed)  # A1.3, A5.3: the bent rules, read on this line` | cites A1.3, A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 303 | `for cut in cuts:  # A10.14: each crossing with its window` | cites A10.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 307 | `if record.twin_of is None:  # A10.10: a shadow at half the substep, twins aside` | cites A10.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 338 | `return False  # A10.7: neither keeps phase-space area; the readings name them so` | cites A10.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 342 | `if proven is None:  # A10.8: the step is not proven, so neither is its Jacobian` | cites A10.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 350 | `mass = integrators.separable_mass(system, q, t)  # A10.9` | cites A10.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 370 | `if record.twin_of is not None:  # A10.10: a twin carries its original's estimate` | cites A10.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 405 | `estimate = abs(value - half) * 2.0**order / (2.0**order - 1.0)  # A10.10` | cites A10.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 406 | `kept = abs(value - start) <= 3.0 * estimate + KEPT_SHARE * scale  # A10.18` | cites A10.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 448 | `verdict = "BROKEN"  # A10.18: a promise of L the run did not keep` | cites A10.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 454 | `bent = ["A1.3"]  # A1.3 bent: our universe's L has this symmetry` | cites A1.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 465 | `"at_once": True,  # A10.15: U of the coordinates at one moment` | cites A10.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 525 | `except SingularMassError:  # A10.3: no H where the mass matrix fails` | cites A10.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 661 | `kept = moved <= 3.0 * estimate + KEPT_SHARE  # A10.10, A10.18` | cites A10.10, A10.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/lagrangian_systems.py` | 662 | `expected = exponent == 2.0  # A10.16: promised at n = 2 alone` | cites A10.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/neptune.py` | 55 | `if not 0.0 <= e < 1.0:  # A5.29: an ellipse has 0 <= e < 1` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/neptune.py` | 134 | `if not gm > 0.0:  # A5.29: a body's G M is zero or above; a planet that pulls, above` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 44 | `if isinstance(index, Dispersion) and index.spread:  # A11.78: accuracy in the readings` | cites A11.78, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 83 | `self.road = None  # a layer of air over a hot road, traced by strata (A11.80)` | cites A11.80, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 84 | `self.fermat = {}  # paths of least time across a boundary, by name (A11.86)` | cites A11.86, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 167 | `# A11.80: the equation's 1.9e-7 is common to every layer, a share of 7e-4 of the` | cites A11.80, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 227 | `if axes not in (2, 3):  # A11.59: rays are traced in a plane or in space` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 242 | `if what not in WHAT_IFS:  # A11.78` | cites A11.78, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 315 | `if table.elements or table.axes != 2:  # A11.80: the road's air is the table's medium` | cites A11.80, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 317 | `if not 1 <= layers <= 64:  # A11.80` | cites A11.80, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 341 | `least_time_crossing(record)  # A11.86: the ends lie on opposite sides of the boundary` | cites A11.86, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 350 | `if which not in ("start", "end"):  # A11.86: a path has two ends` | cites A11.86, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 390 | `if start.axes != found.axes:  # A11.59: a ray lives in its table's axes` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics.py` | 441 | `if start.axes != 2:  # A11.59: a beam's spread is drawn in a plane` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/optics_assumptions.py` | 15 | `Assumption(` | id A11.77 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/optics_assumptions.py` | 47 | `Assumption(` | id A11.80 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/optics_assumptions.py` | 58 | `Assumption(` | id A11.82 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/optics_readings.py` | 115 | `except IndeterminateError:  # A11.59: a ray along the axis never crosses it` | cites A11.59, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/orbit_readings.py` | 65 | `h = scene.cross(space_r, space_v)  # A1.27: h flips in a left-handed world` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/orbit_readings.py` | 66 | `e_space = scene.cross(space_v, h) * (1.0 / mu) - space_r * (1.0 / distance)  # A1.27: e does not` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/orbit_readings.py` | 70 | `if energy.upper < 0.0:  # A5.51: bound only where the whole range of eps is below zero` | cites A5.51, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/orbit_readings.py` | 72 | `elif energy.lower >= 0.0:  # A5.51: unbound where the whole range is at or above zero` | cites A5.51, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 51 | `self.airs = {}  # id -> AirDrag, drag as the square of the speed (A9.27)` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 54 | `self.strings = {}  # name -> {"string", "origin", "along", "density"} (A9.8)` | cites A9.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 154 | `self.drags[object_id] = elements.checked_damping(damping)  # A9.3` | cites A9.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 198 | `made = SpringSystem([o.mass for o in bodies], scene.rule("A2.2"))  # A2.2, as bent` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 202 | `if r.start is None:  # A9.13: the separation it started with, nominal` | cites A9.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 213 | `made.add_contact(name, r.element, index[r.first], second, r.anchor)  # A9.12` | cites A9.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 217 | `made.set_air_drag(index[object_id], drag)  # A9.27` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 257 | `except ValueError as reason:  # A9.7: a step past the stable limit is refused` | cites A9.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 264 | `for i, obj in enumerate(bodies):  # A9.6: a closed form's body carries the proven bound` | cites A9.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 270 | `except ValueError:  # A9.25: past an anchor the line's law ends, and so does its form` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 275 | `self.heat = self.heat + (before[0] + after[0]) * (dt * 0.5)  # A9.18: the trapezoid` | cites A9.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 281 | `self.retire(end=time)  # A9.25: the forms were not advanced past this step's start` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 294 | `if drag.inside(speed):  # A9.28: inside the regime nothing is flagged` | cites A9.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 358 | `for index, drag in system.airs.items():  # A9.27: kappa \|v\|^3` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 434 | `if ends not in chains.ENDS:  # A9.16: the three ends whose modes are closed forms` | cites A9.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 453 | `if ends in ("fixed", "fixed-free"):  # A9.16: u_0 = 0, a wall one spacing before` | cites A9.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 455 | `if ends == "fixed":  # A9.16: u_(N+1) = 0, a wall one spacing beyond` | cites A9.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 486 | `place = place + below * (1.0 / segment)  # A9.1: the stretch k x carries the weight` | cites A9.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillation.py` | 542 | `# --- the bends of Tier 9 (A0.43): a stiffness below zero, a sound faster than light ------------` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 50 | `self.bound = None  # the run's proven error along the line (A9.6)` | cites A9.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 76 | `for anchor in self.anchors:  # A9.25: Hooke's pull along the line flips at the anchor` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 125 | `linear.checked_step(scene.integrator, calculator.omega0, scene.step_size)  # A9.7` | cites A9.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 133 | `else:  # A9.6: the error so far is the body's own range now` | cites A9.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 156 | `if _too_soft(made[1]):  # A9.1 bent: the decision _calculator takes` | cites A9.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 158 | `if _runs_away(obj.mass):  # A2.2 bent: the decision _calculator takes` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 186 | `if obj.id in component.airs:  # A9.27: a drag as the square of the speed is not linear` | cites A9.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 227 | `if _too_soft(links):  # A9.1 bent: no swing, so no harmonic form` | cites A9.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/oscillator.py` | 229 | `if _runs_away(mass):  # A2.2 bent: k / m < 0, so ω₀ = √(k / m) is no real rate; it runs away` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/phase_patch.py` | 148 | `total += element.pull(here, there).components[axis].value  # A5.44: springs alone` | cites A5.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/phase_patch.py` | 159 | `others = scene.net_force(body_id)  # A5.44: named forces, weight, pulls: not the springs` | cites A5.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/phase_patch.py` | 168 | `if body_id in (record.first, record.second):  # A5.44: a dashpot's or contact's` | cites A5.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/phase_patch.py` | 171 | `reasons.append("the body's drag and drives are left out")  # A5.44` | cites A5.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/phase_patch.py` | 174 | `reasons.append("a spring's other end is a body, held at its start")  # A5.44` | cites A5.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/phase_patch.py` | 178 | `reasons.append("the body starts moving off the axis")  # A5.44: one axis` | cites A5.44, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 44 | `heat = math.fsum(engine.wall_heat.values())  # A12.92: the heat the thermal walls gave` | cites A12.92, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 47 | `if not adiabatic:  # A12.97: the books take the heat in; its rounding, 4 units a joule` | cites A12.97, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 49 | `resting = wall.times[-1] <= engine.now  # A12.97: the adiabat reads a gas at rest` | cites A12.97, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 51 | `t0 = 2.0 * start / (d * n * k)  # A12.1: all the energy is kinetic` | cites A12.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 161 | `share = states.wall_excess_share(first.axes, eta, sigma, sides)  # A12.35: the middle` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 164 | `if not first.meet:  # A12.97: with no meetings, no local equilibrium, so no front to predict` | cites A12.97, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 170 | `radius = abs(front - thinner)  # A12.35: the model's range, a bound` | cites A12.35, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 226 | `if not found["meet"]:  # A12.97: Rankine and Hugoniot need meetings` | cites A12.97, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/piston_readings.py` | 244 | `if found["adiabatic"] and found["resting"]:  # A12.97: the adiabat reads a gas at rest` | cites A12.97, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/predictions.py` | 375 | `continue  # A5.29: a guess that throws a planet onto Uranus is dropped` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/predictions.py` | 641 | `# Halley's comet as Clairaut made it (A5.31). Halley's 76 years is a mean of past revolutions,` | cites A5.31, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/predictions.py` | 655 | `CLAIRAUT_MISS_DAYS = 0.01  # A5.31: the run backward meets 1607 within this` | cites A5.31, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/predictions.py` | 682 | `if abs(tries[-1][1]) < CLAIRAUT_MISS_DAYS:  # A5.31: met 1607 within 0.01 days` | cites A5.31, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/predictions.py` | 760 | `run.v = [[-c for c in w] for w in run.v]  # the run backward (A5.31)` | cites A5.31, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/predictions.py` | 808 | `# The trace of the shoot's miss (A5.31), with Jupiter and Saturn at h. Halley's errors of 1682` | cites A5.31, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/predictions.py` | 816 | `# prediction's standard uncertainty from his elements, an estimate (A0.40, A5.31).` | cites A0.40, A5.31, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/predictions.py` | 878 | `"sigma_days": math.sqrt(sum(m * m for m in from_1607)),  # A5.31: in quadrature` | cites A5.31, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/prescribed.py` | 51 | `if start.axes != self.axes:  # A1.25, A1.2: the scene's number of axes` | cites A1.25, A1.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/prescribed.py` | 100 | `split = curvilinear.intrinsic(state)  # A1.21, A1.22` | cites A1.21, A1.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/prescribed.py` | 111 | `parts = curvilinear.polar_split(state, pole)  # A1.23` | cites A1.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/propagation.py` | 60 | `flagged = ratio > tolerance  # A11.52: past the tolerance the assumption is named` | cites A11.52, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/propagation.py` | 122 | `if min(m1, m2) < 0.0:  # A2.2 bent: no circular orbit about a negative mass` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/propagation.py` | 182 | `)  # A9.14: the continuum's wave speed, the chain's at long wavelengths` | cites A9.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/propagation.py` | 224 | `flagged = at_once and ratio > scene.model_tolerance.value  # A11.52` | cites A11.52, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 108 | `AXIS_NAMES = ("x", "y", "z", "w")  # along, up, across (A1.10), and the fourth of four (A1.14)` | cites A1.10, A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 109 | `RESTARTS = ("v", "collision", "contact")  # A4.11, A7.15: velocities set in an instant` | cites A4.11, A7.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 118 | `size = value.magnitude() if norm is None else norm.length(value)  # A1.26, as bent` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 142 | `if watch.kind == "proper time":  # A13.20: the body's own clock` | cites A13.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 230 | `body["net_force"] = row["counted"]  # A2.20: what the frame counts` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 241 | `PLANE_AXES = ("x", "y")  # the plane a space of four axes is drawn on: its first two (A1.14)` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 322 | `objects, norm = [], scene.norm  # A1.26: every vector's length by the universe's norm` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 327 | `# A1.26 bent: the speed and ½ m \|v\|² by the universe's norm; the engine's are Euclid's` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 354 | `),  # A2.2; A1.26: its length by the universe's norm` | cites A2.2, A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 355 | `"turning_left_out": _figure_or_none(scene.turning_left_out(obj.id)),  # A5.27` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 357 | `if scene.planet_spin is not None and scene.axes == 3:  # A5.45: the Earth's view` | cites A5.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 406 | `"third_law": scene.third_law,  # A2.19` | cites A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 407 | `"frame": frame(scene),  # A2.20` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 408 | `"fictitious_forces": scene.fictitious_forces,  # A2.20` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 410 | `"world_estimate": world_estimate(scene),  # A5.6` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 417 | `"paths": prescribed.rows(scene, figure),  # A1.25: each prescribed path, split` | cites A1.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 418 | `"handedness": frame_sense.snapshot(scene, figure),  # A1.27: the axes and cross products` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 559 | `state = _calculator_or_none(scene, obj.id, moment, phase)  # A5.9, A9.25` | cites A5.9, A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 602 | `from simulation.orbit_readings import kepler_state  # A5.51` | cites A5.51, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 604 | `if not scene.gravitation or scene.axes == 1 or scene.axes > 3:  # A1.27: no cross in four axes` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 610 | `strength = {o.id: o.gm if o.gm is not None else G * o.mass for o in pulling}  # A5.43` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 666 | `"speed": figure(scene.norm.length(velocity)),  # A1.26: by the universe's norm` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 668 | `"distance": figure(scene.metric.length(position)),  # A1.3: a distance is the metric's` | cites A1.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 835 | `"total": figure(scene.acceleration_from_change(change)),  # A0.26: the sum` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 855 | `return bool(scene._oscillation.past.get(object_id))  # A9.25: a stretch that ended` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 876 | `if scene._charges.holds(object_id):  # A11.12` | cites A11.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 878 | `return "gravitation", None, None  # A5.9` | cites A5.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 980 | `kinetic = energies.kinetic(obj.mass, reading.v, scene.rule("A2.2"), scene.norm)  # A2.2, A1.26` | cites A2.2, A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 981 | `potential = scene.field_potential(object_id, reading.x)  # A3.8, A5.27` | cites A3.8, A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 983 | `if scene.pulled(object_id):  # A5.10: the pairs' energy is the system's, read by system()` | cites A5.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1035 | `kinetic = energies.kinetic(obj.mass, v, scene.rule("A2.2"), scene.norm)  # A2.2, A1.26` | cites A2.2, A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1036 | `potential = scene.field_potential(object_id, x)  # A3.8, A5.27` | cites A3.8, A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1061 | `signs = scene.rule("A2.2")  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1065 | `)  # A4.11: a collision's velocity, like one set by hand, starts the account over` | cites A4.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1081 | `if phase.planet is not None:  # A5.27: a planet's pull does m (phi(start) - phi(end))` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1088 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1096 | `norm = scene.norm  # A1.26: K by the universe's norm, so a bent norm parts K from the work` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1119 | `return None if value is None else figure(value, norm)  # A1.26: the length by 'norm'` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1172 | `k = energies.kinetic(mass, v, scene.rule("A2.2"), scene.norm)  # A2.2, A1.26, as bent` | cites A2.2, A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1175 | `return kinetic, None, kinetic  # A9.18, A11.3: springs and charges hold energy too` | cites A9.18, A11.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1244 | `if since is not None:  # A5.16: from the moment the present stretch began` | cites A5.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1249 | `start_masses = [scene.start_mass(o.id) for o in bodies]  # A4.15: a rocket's, full` | cites A4.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1252 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1261 | `if scene.axes == 2:  # A5.13: the system's angular momentum about the origin, in a plane` | cites A5.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1270 | `spinning = {"": None, "_start": None}  # A6.12: a rigid body's 1/2 I omega^2 is kinetic too` | cites A6.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1277 | `began = since["time"] if since else 0.0 * SECOND  # A5.2: the start's G, where it changes` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1290 | `except IndeterminateError:  # A0.11: a distance that may be zero within its range` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1303 | `breaks = scene.law_breaks()  # A5.16: a law not kept at some step of the stretch is not kept` | cites A5.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1325 | `if pushed:  # A9.18: a named force's work stands outside the springs' account` | cites A9.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1327 | `if since is None and "" in decided and "_start" in decided:  # A9.18: one stretch, one sum` | cites A9.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1411 | `"small_slopes": string.small_slopes(),  # A9.11` | cites A9.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1516 | `part = scene.cross(x, v * obj.mass)  # A1.27: L flips in a left-handed world` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1541 | `systems = scene.lagrangian_component().law_rows()  # A10.18: the systems' own laws` | cites A10.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1587 | `ids = ["A5.6", "A5.32"] if found["left_by"] == "turn" else ["A5.6"]  # A5.32: the turn rose` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1651 | `elif found["left_by"] == "turn":  # A5.32: the step reached past the expansion's radius` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1661 | `if found["unproven"]:  # A5.32: the orbit lies outside the proof` | cites A5.32, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1702 | `# --- the potential and the field over the plane (Tier 5, A5.12) -----------------------------` | cites A5.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 1954 | `if joint.kind == "pulley":  # A8.26: the string's length, the two legs from the tangents` | cites A8.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 2013 | `static = row["mu"]  # A8.24: mu_s at the pair's rest time, as the step clamped it` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 2096 | `"repose": _repose_of(pair),  # A8.24: the rest law's three numbers, or None` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 2100 | `resting = [  # A8.24: each touching pair's seconds at rest, its sliding stayed at zero` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/readings.py` | 2135 | `# --- measured data beside the theories (A0.40) --------------------------------------------` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 102 | `# A13.29: the rate from the speed alone, the height's part declared by gravity_left_out` | cites A13.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 119 | `self.impulses = tuple(  # A2.18: what each body was given, m' u' - m u` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 159 | `self.gravity_at_c = False  # A13.30: each pull aimed at its source's retarded place` | cites A13.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 168 | `if scene.axes == 1:  # A13.19: world lines are drawn against x along a plane's axis` | cites A13.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 170 | `if scene.fields() or scene.gravity is not None:  # A13.16: a pull at once` | cites A13.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 172 | `if any(o.shape is not None for o in scene.objects()):  # A13.14: infinite sound (A7.21)` | cites A13.14, A7.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 174 | `if scene.springs():  # A13.15: a massless spring acts at once along its length` | cites A13.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 181 | `if obj.id in self.flashes:  # A13.18: light, made again at its start` | cites A13.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 269 | `scene.cross(o.particle.x, o.particle.momentum) for o in bodies  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 308 | `return lorentz.Boost(frame, c=self.c)  # A13.4: a frame below c` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 382 | `if t.upper <= 0.0:  # A13.30: before the start, uniform motion at the start velocity` | cites A13.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 394 | `massive = [o for o in scene.objects() if o.mass is not None]  # a flash has no mass (A13.18)` | cites A13.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 431 | `if scene.relativistic:  # A13.19: Einstein's scene has no Newtonian model error` | cites A13.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 442 | `error = limits.speed_error(u, scene.speed_of_light)  # A13.13` | cites A13.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 443 | `if flagged is None and error.lower > tolerance.upper:  # A13.19: surely outside` | cites A13.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 564 | `if c.lower <= 0.0:  # A13.25` | cites A13.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 608 | `except ValueError as refused:  # A13.28: a clock its mirrors no longer make is shown refused` | cites A13.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 635 | `except ValueError:  # A13.8: light alone has no rest frame` | cites A13.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 663 | `for name, (t, place) in rel.events.items():  # A13.21: each named event, in the frame` | cites A13.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/relativity.py` | 700 | `"gamma": lorentz.gamma_of_speed(abs(along), scene.speed_of_light),  # A13.4` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rigidity.py` | 67 | `"estimated": True,  # A9.14: proven for a uniform bar; a disc, a box, a dumbbell are not` | cites A9.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 61 | `self.masses = [[mass]]  # per stage: the masses parcel after parcel (A4.13)` | cites A4.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 174 | `if held.turning is not None:  # A4.15: the direction at the step's middle` | cites A4.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 185 | `force = shedding.thrust(held.parcel / h, exhaust)  # A4.13: T = -mdot u` | cites A4.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 202 | `obj.particle = shedding.lightened(obj.particle, held.parcel)  # A2.1, A4.13` | cites A2.1, A4.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 204 | `self._book(held, momenta.of(held.parcel, exhaust))  # A4.13: the parcel's m v` | cites A4.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 211 | `if stage.dry.value > 0.0 and stage.dry.upper < obj.particle.mass.lower:  # A4.14` | cites A4.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 213 | `held.drops.append((self.time, stage.dry, obj.particle.x, v))  # A4.14` | cites A4.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 215 | `self._book(held, momenta.of(stage.dry, v))  # A4.14: the stage's m v` | cites A4.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/rockets.py` | 277 | `low, high = shedding.log_bracket(masses)  # A4.13: the sums that hold ln(m_0 / m)` | cites A4.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 110 | `from simulation import bends  # noqa: F401  registers Tiers 0 to 6's bends (A0.43)` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 111 | `from simulation import handedness as frame_sense  # A1.27: the frames' handedness, read` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 112 | `from simulation import thermal_bends  # noqa: F401  registers Tier 12's bends (A0.43)` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 153 | `RUN_STEP_LIMIT = 2_000_000  # run() stops here whatever it waits for (A0.33)` | cites A0.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 156 | `MOST_AXES = 3  # our universe's space: three axes at most (A1.14); a universe may bend it to 4` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 157 | `COLLISIONS = (None, "elastic", "stick", "contact")  # what touching bodies do (A4.8, A7.13)` | cites A4.8, A7.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 159 | `LAWS = ("energy", "momentum", "angular momentum")  # the conservation laws checked (A5.16)` | cites A5.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 160 | `QUARTER_TURN = 1.5707963267948966  # a pole's latitude, pi/2 rad (A5.30)` | cites A5.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 194 | `self.scale = 1.0  # A8.19: a sliding body's closed form varies by (1 + mu_k) the pull's` | cites A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 262 | `# the acceleration the body is given (A0.26): its particle's acceleration is this plus` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 269 | `self.gm = None  # its G M where its pull is given by it, else None: G m (A5.43)` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 338 | `)  # A2.18: what each body was given, m (v' - v), one end of a pair each` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 339 | `self.momentum_before = momenta.total_momentum(zip(masses, before), signs)  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 340 | `self.momentum_after = momenta.total_momentum(zip(masses, after), signs)  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 341 | `# A1.26: each K is ½ m \|v\|² by the universe's norm, Euclid's when 'norm' is None` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 344 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 347 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 350 | `# A4.3 as the universe has it: the first body's impulse is -λ times the second's` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 362 | `return quantities_agree((after[0] - after[1]).dot(d), -1.0 * closing)  # A4.10` | cites A4.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 382 | `if size.value <= 0.0:  # A4.16: two centres at one place have no line between them` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 389 | `ua2, ub2, _ = descartes.collide(ma, ua, mb, ub)  # A4.16: arts. 46 to 52, a's and b's motions` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 396 | `)  # A4.16, art. 40: the scalar quantity of motion, size times speed` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 626 | `self._field_schedule = []  # A5.15: fields turned on or off at a moment` | cites A5.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 628 | `self._ended = set()  # the scheduled contributions whose end has been made (A0.26)` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 640 | `self._fields = {}  # name -> engine field (A5.15)` | cites A5.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 643 | `self._laws_since = None  # A5.16: the system the laws are checked from; None, the start` | cites A5.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 646 | `self._law_checks = set()  # A5.22: the laws watched, each a warning when not kept` | cites A5.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 648 | `self._estimate_left_at = None  # A5.6: (the World, the moment its estimate stopped)` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 652 | `self._materials = {}  # Tier 9: a body's material, for its speed of sound (A9.20)` | cites A9.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 655 | `self._planet_latitude = None  # A5.30: the planet does not turn unless the scene asks` | cites A5.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 656 | `self._planet_spins = False  # A5.45: a centred planet turns only when the scene asks` | cites A5.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 657 | `self._universe = universes.Universe()  # A0.43: the assumptions this scene bends` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 659 | `self._pairs = interactions.Pairs()  # A2.18: the pushes set as pairs` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 660 | `self._frame = None  # A2.20: the frame the scene is read in; None, its own` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 661 | `self._fictitious = True  # A2.20: whether the frame's forces are counted there` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 680 | `self._replan_rockets()  # A4.15: a first parcel is a flow times the step` | cites A4.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 686 | `if dt.lower <= 0.0:  # A0.35, as the engine's A0.17` | cites A0.35, A0.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 693 | `# --- the universe: assumptions bent (A0.43) -------------------------------------------` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 705 | `if found.when == universes.BEFORE_A_RUN and not self._at_start():  # A0.43` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 708 | `found.admits(self, value)  # A0.43: nothing the scene holds is left outside the rule` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 711 | `self._lagrangian.universe_changed(self._central_universe())  # A1.3, A5.3, as bent` | cites A1.3, A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 808 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 866 | `if self._axes == 1:  # A1.14: a line's bodies are Tier 0's, a plane's or a solid's Tier 1's` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 878 | `if self._relativity.on:  # A13.27: its given acceleration is its proper acceleration` | cites A13.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 896 | `if self._axes == 1:  # A2.17` | cites A2.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 901 | `require(gm, GM, "a body's G M")  # A5.43: G M in m^3/s^2` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 902 | `mass = gm / G  # A5.43: the inertia's mass, G's range in it; the pull keeps G M` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 903 | `particle = MassiveParticle(x=x, v=v, mass=mass, signs=self.rule("A2.2"))  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 911 | `obj.gm = gm  # A5.43: the pull's G M, or None for G m` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 913 | `for name in self._fields:  # A5.15: a new body is registered to every field` | cites A5.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 915 | `if self._relativity.on:  # A13.6: a body at any speed below c` | cites A13.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 933 | `self._norm_refuses("a rigid body, its contacts' energies")  # A1.26` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 934 | `self._hand_refuses("a rigid body, its torques and contacts")  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 935 | `if self._relativity.on:  # A13.14: a rigid body is A7.21's limit of infinite sound` | cites A13.14, A7.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 940 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 960 | `if held is not None:  # A8.10: the constraints' torque acts through the next step` | cites A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1007 | `self._contacts.forget(object_id)  # A7.16: turned by hand, no longer known apart` | cites A7.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1046 | `self._norm_refuses("a static body, its contacts' energies")  # A1.26` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1047 | `self._hand_refuses("a static body, its contacts")  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1154 | `state.memory = True  # A8.6: warm started by default; set_warm_starting(False) after` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1164 | `self._constraints.memory = True  # A8.6: Tier 8's solver remembers unless told not to` | cites A8.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1191 | `if not isinstance(count, int) or isinstance(count, bool) or count < 1:  # A7.7` | cites A7.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1203 | `if kind not in holding.FRAMES:  # A8.22` | cites A8.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1224 | `if kind not in holding.CORRECTIONS:  # A8.7` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1231 | `if fraction.lower <= 0.0 or fraction.upper > 1.0:  # A8.7` | cites A8.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1272 | `law = repose  # A8.24: the saturating form, built by the caller` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1274 | `law = ReposeLaw(*repose)  # A8.24: Dieterich's form, from its three numbers` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1277 | `)  # A8.3, as bent; A8.24 the law` | cites A8.3, A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1291 | `if object_id not in self._objects:  # A8.16: a pair is two bodies that touch` | cites A8.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1294 | `self._constraints.rest[frozenset((first_id, second_id))] = seconds.value  # A8.24` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1342 | `if wheel_mass is not None:  # A8.27: a disc of the radius, pinned at the axle` | cites A8.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1380 | `self._laws_restart(f"the joint {name} was added")  # A8.15` | cites A8.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1387 | `self._laws_restart(f"the joint {name} was removed")  # A8.15` | cites A8.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1414 | `)  # A2.2, A2.21` | cites A2.2, A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1427 | `weight = None if g is None else dynamics.weight(obj.mass, g, self.rule("A2.2"))  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1433 | `planet = self._fields["planet"] if self._acts_on("planet", obj) else None  # A5.28` | cites A5.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1459 | `if unforeseen is not None:  # A8.19: the constraint's force changed within the step` | cites A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1520 | `if obj.shape is None:  # A9.20: a point has no length for sound to cross` | cites A9.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1522 | `if material not in rigidity.materials():  # A9.21: a material is a dataset's row` | cites A9.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1545 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1546 | `else:  # A6.9: a rigid body keeps its shape, angle and spin; its inertia follows the mass` | cites A6.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1551 | `obj.gm = None  # A5.43: a mass set by hand is what is given; its pull is G m` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1576 | `# --- the environment: space and its fields (A5.15) ----------------------------------` | cites A5.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1581 | `return METRICS[self._universe.value("A1.3")]  # A1.3, as the universe has it (A0.43)` | cites A1.3, A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1590 | `if name not in METRICS:  # A5.14` | cites A5.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1592 | `if not self._at_start():  # A5.14` | cites A5.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1603 | `return METRICS[self._universe.value("A1.26")]  # A1.26, as the universe has it (A0.43)` | cites A1.26, A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1620 | `# --- the handedness of frames (A1.27) ---------------------------------------------------` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1640 | `return chirality.product(self.handedness, a, b)  # A1.27: the bend reverses the sign` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1666 | `if isinstance(found, environment.PlanetField):  # A5.27: its pull at the ground` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1669 | `if found.centred:  # A5.27, centred: the ground along the first axis` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1672 | `info["centred"], info["degree"] = found.centred, found.degree  # A5.46` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1749 | `self._oscillation.forces_changed()  # A9.25: each closed form begins a new stretch` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1750 | `self._charges.changed()  # A11.15` | cites A11.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1781 | `if self._relativity.on:  # A13.9: the 4-momentum, rest energy and light included` | cites A13.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1790 | `}  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1792 | `if shed is not None:  # A4.13, A4.14: the exhaust and the stages keep what they took` | cites A4.13, A4.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1797 | `# A2.2, A1.26: the sign of mass and the norm, as the universe has them` | cites A2.2, A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1815 | `part = self.cross(x, v * obj.mass)  # A1.27: L flips in a left-handed world` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1871 | `self._refuse_at_once(relativity.GRAVITY_AT_ONCE)  # A13.16: Newton's pull at once` | cites A13.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1873 | `power = self.rule("A5.3")  # A5.3, the power of distance as the universe has it` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1874 | `if self._axes > 3:  # A1.14, A5.3: Gauss's law in d axes, the pull as 1 / r^(d - 1)` | cites A1.14, A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1876 | `rate = self.rule("A5.2")  # A5.2, G's rate of change as the universe has it` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1878 | `self._fields["gravitation"].at(self._time)  # A5.2: G as it is now` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1892 | `if self.rule("A2.3").value != 0.0:  # A2.3: the calculator's closed form is F = m a` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1894 | `if self._oscillation.holds(obj.id):  # A9.17: a held body has no constant acceleration` | cites A9.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1896 | `if self._charges.holds(obj.id):  # A11.12: a charge is stepped by Boris` | cites A11.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1901 | `)  # A5.28: a planet's pull keeps a closed form, its error bounded` | cites A5.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1924 | `]  # A11.12: a charge is stepped by Boris` | cites A11.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1948 | `return found.by_gm([bodies[k].gm for k in sorted(members)])  # A5.43` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 1974 | `found.append(a)  # A2.2, A2.21, as the universe has them` | cites A2.2, A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2020 | `growing.at(at)  # A5.2: G as it was at 'at', the start of the laws' stretch` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2027 | `if self._oscillation.springs or self._oscillation.contacts:  # A9.18: springs' energy` | cites A9.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2030 | `if self._charges.charges:  # A11.3: the charges' electric energy, beside the rest` | cites A11.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2093 | `).items():  # A2.18; A2.19's bend below` | cites A2.18, A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2096 | `stick = self._collisions == "stick" and not self._relativity.on  # A13.8: heat weighs` | cites A13.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2097 | `if stick and len(bodies) > 1:  # A4.8, A5.16` | cites A4.8, A5.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2106 | `for law, reason in touching.withheld(self).items():  # A7.18` | cites A7.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2109 | `for law, reason in holding.withheld(self).items():  # A8.17, A8.18` | cites A8.17, A8.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2112 | `for law, reason in self._oscillation.withheld(self).items():  # A9.18` | cites A9.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2115 | `for law, reason in self.rockets_withheld().items():  # A4.15` | cites A4.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2118 | `for law, reason in self._charges.withheld(self).items():  # A11.17` | cites A11.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2121 | `if found["energy"][0] and self._charges.magnetic:  # A11.17, A5.13: B does no work` | cites A11.17, A5.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2124 | `for law, bent in self._universe.withheld(self).items():  # A0.43: what each bend withdraws` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2212 | `self._norm_refuses("a charge, its speed over c")  # A1.26` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2213 | `self._hand_refuses("a charge, its Lorentz force")  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2277 | `self._hand_refuses(f"the magnetic source {name}, its B")  # A1.27` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2278 | `self._charges.add_source(name, made, table)  # A11.15: named, at any moment` | cites A11.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2307 | `elif isinstance(field, Vector):  # A11.7: a flat scene's B is one number across it` | cites A11.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2443 | `self._refuse_at_once(relativity.SPRING_AT_ONCE)  # A13.15: a spring is a body` | cites A13.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2447 | `made = elements.Spring(stiffness, rest, cubic, self.rule("A9.1"))  # A9.1, as bent` | cites A9.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2459 | `self._refuse_at_once(relativity.SPRING_AT_ONCE)  # A13.15: a dashpot acts at once too` | cites A13.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2476 | `made = elements.ContactSpring.hertz(modulus, radius, reach)  # A9.12` | cites A9.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2511 | `drive = driving.DrivingForce(amplitude, angular_frequency, phase)  # A9.4` | cites A9.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2580 | `if still and found["terminal speed"] is not None:  # A9.28: a fall from rest, pulled` | cites A9.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2619 | `self._refuse_at_once(relativity.SPRING_AT_ONCE)  # A13.15: its links act at once` | cites A13.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2629 | `self._refuse_at_once(relativity.SPRING_AT_ONCE)  # A13.15: its links act at once` | cites A13.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2648 | `self._norm_refuses("a system in generalized coordinates")  # A1.26` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2665 | `parameters.setdefault(key, value)  # A5.30: the scene's planet and its turning` | cites A5.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2790 | `if metric.name != "euclidean" or planet.degree == 2:  # A5.46: J2's pull is -grad phi` | cites A5.46, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2794 | `def pull(place):  # Newton's law, which is -grad phi in Euclidean space (A5.27)` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2839 | `if kind not in COLLISIONS:  # A4.8, A7.13` | cites A4.8, A7.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2857 | `total = momenta.total_momentum(bodies, self.rule("A2.2"))  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2859 | `return total if shed is None else total + shed  # A4.13, A4.14` | cites A4.13, A4.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2879 | `self._norm_refuses("Einstein's mechanics, its speed of light")  # A1.26` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2880 | `if not self._at_start():  # A13.19: one mechanics through a run` | cites A13.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2886 | `self._relativity.gravity_at_c = False  # A13.30: a relativistic scene's alone` | cites A13.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2898 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2906 | `if self._relativity.on:  # A13.15, A13.16: no signal faster than light` | cites A13.15, A13.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2923 | `if not self._at_start():  # A13.30: one law of gravity through a run` | cites A13.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2948 | `if not self._at_start():  # A13.25` | cites A13.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2951 | `self.moving_fields.set_speed(self._relativity.c.value)  # A11.51: the fields' c is it` | cites A11.51, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2970 | `return self._objects[object_id].particle.proper_time  # A13.20` | cites A13.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2978 | `if not self._relativity.on:  # A13.20: one clock in a Newtonian scene` | cites A13.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 2997 | `if not self._relativity.on:  # A13.18: light in a Newtonian scene has no speed of its own` | cites A13.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3016 | `if not self._relativity.on:  # A13.28: light between the mirrors runs at c` | cites A13.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3020 | `light_clock.LightClock(at, across, velocity, self._relativity.c)  # A13.28, before any body` | cites A13.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3046 | `return light_clock.LightClock(x1, x2 - x1, v1, self._relativity.c)  # A13.28` | cites A13.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3080 | `lorentz.Boost(velocity, c=self._relativity.c)  # A13.4: a frame below c` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3104 | `reaction = self.rule("A4.3")  # A4.3, the reaction as the scene's universe has it (A0.43)` | cites A4.3, A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3105 | `signs = self.rule("A2.2")  # A2.2, the signs of mass as the scene's universe has them` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3106 | `law = self.rule("A4.16")  # A4.16, Newton's pair or Descartes's rules, as the universe has it` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3115 | `if self._relativity.on:  # A13.9: the 4-momentum kept` | cites A13.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3121 | `if law == bends.DESCARTES_LAW:  # A4.16 bent: Descartes's rules on the line of centres` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3126 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3130 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3135 | `reaction, signs,  # A2.2, the signs of mass as the universe has them` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3136 | `self.norm,  # A1.26: the kinetic energies by the universe's norm` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3138 | `if law == bends.DESCARTES_LAW:  # A4.16 bent: the quantity of motion is kept` | cites A4.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3141 | `# A1.26 bent: ½ m \|v\|² by another norm is no longer kept, so e = 1 is the` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3146 | `elif self._universe.is_bent("A4.3"):  # A4.3 bent: the impulses λ to 1, e = 1 kept` | cites A4.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3175 | `if self._axes == 1:  # A2.17` | cites A2.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3178 | `self._refuse_at_once(relativity.GRAVITY_AT_ONCE)  # A13.16: a field set at once` | cites A13.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3239 | `self._refuse_at_once(relativity.GRAVITY_AT_ONCE)  # A13.16: a planet's pull at once` | cites A13.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3250 | `self._planet_latitude = latitude if turning and not centred else None  # A5.30` | cites A5.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3251 | `self._planet_spins = bool(turning and centred)  # A5.45: still unless asked` | cites A5.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3252 | `if self._axes == 1:  # A2.17` | cites A2.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3321 | `rate = self.planet_spin  # A5.45: a still planet carries its ground at no speed` | cites A5.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3347 | `if obj.mass is None or not self._acts_on("planet", obj):  # A5.27: off the planet` | cites A5.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3350 | `if planet.centred:  # A5.45: a centred scene is inertial, its bodies need neither term` | cites A5.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3356 | `)  # A5.27: Omega^2 r + 2 Omega \|v\|; A1.26: \|Omega x v\| <= Omega \|v\| by Euclid's norm,` | cites A5.27, A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3373 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3398 | `return None if g is None else dynamics.weight(obj.mass, g, self.rule("A2.2"))  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3433 | `)  # A5.43: the other's G M where given` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3434 | `except IndeterminateError:  # A5.17: no force where the law has no slope` | cites A5.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3458 | `)  # A5.43: the other's G M where given` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3469 | `found = [] if g is None else [dynamics.weight(obj.mass, g, self.rule("A2.2"))]  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3471 | `if held:  # A8.10: a constraint's force, its impulse of the step before over dt` | cites A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3494 | `if self._relativity.on:  # A13.7: dv/dt of F = dp/dt` | cites A13.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3499 | `medium = self.rule("A2.3")  # A2.3: F = m a, or Aristotle's v = F / R` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3502 | `if not self._calculated(obj):  # the pull the World's next step applies (A5.9)` | cites A5.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3504 | `if self._oscillation.holds(obj.id):  # A9.17: stepped with the springs` | cites A9.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3506 | `if self._charges.holds(obj.id):  # A11.6: the Lorentz force and the rest` | cites A11.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3509 | `except IndeterminateError:  # A5.17: the pulls the law defines here, alone` | cites A5.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3510 | `signs = self.rule("A2.2")  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3511 | `inertia = self.rule("A2.21")  # A2.21, as the universe has it` | cites A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3515 | `)  # A2.2, A2.21` | cites A2.2, A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3539 | `self._oscillation.forces_changed()  # A9.25: a held body's closed form begins a new stretch` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3562 | `self._set_force(second_id, name, interactions.reaction_of(self, force))  # A2.18, A2.19` | cites A2.18, A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3568 | `return self.rule("A2.19")  # A2.19, as the universe has it` | cites A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3625 | `rider = self._massive(rider_id)  # A2.20: a frame rides a body with a mass` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3656 | `if self._frame is not None and self._frame["rider"] == object_id:  # A2.20` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3679 | `self._objects[object_id].name = name  # A0.34: an authoring fact` | cites A0.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3683 | `self._objects[object_id].color = color  # A0.34: an authoring fact` | cites A0.34, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3690 | `self._refuse_rate_body([object_id], "given velocity")  # A0.47` | cites A0.47, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3694 | `self._refuse_rate_body([object_id], "given acceleration")  # A0.47` | cites A0.47, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3695 | `if self._objects[object_id].mass is not None:  # A2.11` | cites A2.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3703 | `if name == "a":  # A0.26: the given acceleration; the changes in force stay on top of it` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3707 | `self._contacts.forget(object_id)  # A7.16: moved by hand, no longer known apart` | cites A7.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3708 | `self._constraints.forget(object_id)  # A8.8: its error is no longer the solve's` | cites A8.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3709 | `self._oscillation.restart(self)  # A9.17: the springs' estimate begins again` | cites A9.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3710 | `self._charges.changed()  # A11.15: Boris begins again from the edited state` | cites A11.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3730 | `set_now = ("v", "collision", "contact")  # A4.9, A7.15: a velocity set in an instant` | cites A4.9, A7.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3738 | `if self._relativity.on:  # A13.7: the force held, along its exact closed form` | cites A13.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3741 | `if self.on_rate_law(obj):  # A0.47: the calculator follows x0 e^(k t)` | cites A0.47, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3746 | `weight = None if g is None else dynamics.weight(obj.mass, g, self.rule("A2.2"))  # A2.2` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3749 | `)  # A5.9: no pulls in a phase; A2.2, as the universe has it` | cites A5.9, A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3750 | `planet = self._fields["planet"] if self._acts_on("planet", obj) else None  # A5.28` | cites A5.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3752 | `forces = {**obj.forces, **dict(self._constraints.force_on(obj.id))}  # A8.10` | cites A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3769 | `if self._relativity.on:  # A13.20: each body's clock, beside the scene's` | cites A13.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3781 | `self._refuse_rate_body([object_id], "scheduled acceleration")  # A0.47` | cites A0.47, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3782 | `if self._objects[object_id].mass is not None:  # A2.11` | cites A2.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3790 | `if until.lower <= time.upper:  # A0.26: a change ends after it begins` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3823 | `opposite = None if force is None else pairs.reaction(force)  # A2.18: the other end` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3857 | `if isinstance(change, ScheduledAcceleration) and change in self._applied:  # A0.26` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3874 | `for change in self.field_schedule():  # A5.15: a field turned on or off` | cites A5.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3887 | `if change.reaction and not self.third_law:  # A2.19 as bent: no reaction is made` | cites A2.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3889 | `self._put_force(obj, change.name, change.force)  # A2.12` | cites A2.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3914 | `obj.particle.a = self._total_acceleration(obj)  # A0.26: the sum in force, at this step` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3927 | `if change not in self._ended:  # A0.26: a contribution in force adds to it` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 3980 | `self._refuse_rate_body(watch.object_ids, "watch: its calculator has no roots")  # A0.47` | cites A0.47, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4013 | `if watch.kind == "proper time":  # A13.20: a body's own clock` | cites A13.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4040 | `if self._relativity.on:  # A13.7: the closed form's moments within the step` | cites A13.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4142 | `return False  # A0.33: a stop at or before now is never reached, so no step is taken` | cites A0.33, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4157 | `for change in reversed(self.field_schedule()):  # A5.15: each field as it began` | cites A5.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4167 | `self._lagrangian.reset()  # A10.17: each system at its start` | cites A10.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4170 | `self._reset_systems()  # A12.67: each statistical system back to its start` | cites A12.67, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4171 | `if self._em is not None:  # A0.24: each grid as its calls made it` | cites A0.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4173 | `self._reset_gases()  # A12.23: each gas rebuilt from its seed` | cites A12.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4174 | `self._reset_rockets()  # A4.15: each rocket full, its first stage lit` | cites A4.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4177 | `if obj.given_a is not None:  # A0.26: the start's given acceleration, edits undone` | cites A0.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4179 | `if self._relativity.on:  # A13.20: each body at its start, its clock at zero` | cites A13.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4181 | `elif self.on_rate_law(obj):  # A0.47: back at its start, its velocity k x` | cites A0.47, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4185 | `elif obj.shape is None:  # A2.12: a fresh particle, and the forces it started with` | cites A2.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4188 | `)  # A2.2, as the universe has it` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4190 | `else:  # A6.9: a fresh rigid body at its start angle and spin, its start torques` | cites A6.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4211 | `if self._axes > 3:  # A1.14 bent: four axes hold bodies, their pushes and gravitation` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4219 | `bends.negative_mass_reach(self)  # A2.2: where a negative mass is taken, and where refused` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4220 | `if self._at_start() and not self._lookahead:  # A5.16: the laws are checked from here` | cites A5.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4224 | `if planet_bodies and ground_turns:  # A5.30, A5.45: a centred planet's scene is` | cites A5.30, A5.45, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4232 | `if self._constraints.engaged(self):  # A8.2: the velocities the step begins from` | cites A8.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4235 | `medium = self.rule("A2.3")  # A2.3: F = m a, or Aristotle's v = F / R` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4242 | `or self._universe.is_bent("A2.21")  # A2.21: the particle's own step is F / m` | cites A2.21, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4247 | `if growing is not None:  # A5.2: G at the step's middle, as the universe has it` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4251 | `self.world().step(self._step_size)  # A5.7: the World steps the bodies with a mass` | cites A5.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4252 | `if self._relativity.on and self._relativity.gravity_at_c:  # A13.30: news at c` | cites A13.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4254 | `self._oscillation.step(self)  # A9.17: the springs step the bodies they hold` | cites A9.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4255 | `self._charges.step(self)  # A11.12: Boris steps the charges` | cites A11.12, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4259 | `for tau in obj.torques.values():  # A6.10: a rigid body's torques, for this step` | cites A6.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4262 | `if held is not None:  # A8.10: the constraints' torque acts through the step` | cites A8.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4265 | `if aristotle:  # A2.3 bent: the speed follows the force, v = F / R` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4269 | `if obj.shape is not None:  # A6.11: it turns by the scene's integrator` | cites A6.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4272 | `for force in self._forces_on(obj):  # A2.11: applied for this step alone` | cites A2.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4280 | `self._estimate_left_at = (stepped, self._time)  # A5.6: the moment it rose` | cites A5.6, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4281 | `if growing is not None:  # A5.2: G as it is at the step's end, for the readings` | cites A5.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4283 | `if self._em is not None:  # A11.49: the grids catch up with the scene's clock` | cites A11.49, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4286 | `self._lagrangian.step(self)  # A10.17: each system on the scene's clock` | cites A10.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4287 | `if not aristotle:  # A2.3: Aristotle's step bounds its own weight's change` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4292 | `self._resolve_contacts(was)  # A7.15: shapes that touch, after the step's check` | cites A7.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4294 | `self._burn_rockets()  # A4.13: each rocket lighter by its parcel, the next planned` | cites A4.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4296 | `self._advance_systems()  # A12.66: each statistical system to the new time` | cites A12.66, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4297 | `self._advance_gases()  # A12.26: each gas to the new time` | cites A12.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4299 | `self._check_pairs()  # A2.18: every interaction a pair` | cites A2.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4300 | `self._check_frame()  # A2.20: the first law's verdict in the frame` | cites A2.20, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4309 | `except generalized.SystemError as reason:  # A10.3, A10.8, A10.9: a system refuses` | cites A10.3, A10.8, A10.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4311 | `except oscillation.OscillationError as reason:  # A9.17, A9.25: the springs refuse` | cites A9.17, A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4313 | `except charging.ChargeError as reason:  # A11.15: the charges refuse` | cites A11.15, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4315 | `except IndeterminateError as reason:  # A5.17: the law is undefined here` | cites A5.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4333 | `x1 = x0 + dynamics.aristotle_velocity(self._net_force(obj), medium) * dt  # A2.3` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4334 | `if self._acts_on("planet", obj):  # A5.28: the weight's change across the step` | cites A5.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4340 | `obj.particle.v = dynamics.aristotle_velocity(self._net_force(obj), medium)  # A2.3` | cites A2.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4374 | `span = [between(p, q) for p, q in zip(_parts(x0), _parts(x1))]  # axis by axis (A1.17)` | cites A1.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4383 | `if phase.planet is None:  # A8.19: held at rest, its closed form needs no pull` | cites A8.19, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4404 | `if self._relativity.on and (late := self._relativity.validate(self)):  # A13.10` | cites A13.10, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4407 | `if not self._calculated(obj):  # A5.9: no closed form to check against` | cites A5.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4416 | `if obj.shape is not None:  # A6.11: its turning, against the turning calculator` | cites A6.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4434 | `if tracker.roots is None or self._relativity.on:  # A13.7: found step by step` | cites A13.7, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4440 | `root = self._root_widened(watch, root, states)  # A5.28` | cites A5.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4441 | `except IndeterminateError as reason:  # A0.11: no moment where it cannot tell` | cites A0.11, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4460 | `# --- proving and validating an event (A0.28, A0.30) ---------------------------------------` | cites A0.28, A0.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4475 | `occurrence.validated = None  # A5.9` | cites A5.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4477 | `if any(self._oscillation.holds(i) for i in occurrence.watch.object_ids):  # A9.25` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4482 | `if any(i in self._oscillation.airs for i in occurrence.watch.object_ids):  # A9.28` | cites A9.28, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4510 | `break  # A5.9: a body with no closed form gives the calculator no moment` | cites A5.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4524 | `records[id(self._lagrangian)] = generalized.Systems()  # A10.17: systems are not run ahead` | cites A10.17, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4596 | `if self._oscillation.holds(object_id):  # A9.25: a body on springs, the oscillator's` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4602 | `*calculated,  # A5.9: none under gravitation` | cites A5.9, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/scene.py` | 4620 | `if self._oscillation.holds(object_id):  # A9.25: the oscillator's closed form` | cites A9.25, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 30 | `if start not in STARTS:  # A12.67` | cites A12.67, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 32 | `if algorithm not in ising.ALGORITHMS:  # A12.64` | cites A12.64, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 37 | `self.scheduled = []  # (sweep, setting, value): changes made on the clock (A12.68)` | cites A12.68, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 54 | `self.stretch_start = 0  # A12.68: the sweep the present stretch began at` | cites A12.68, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 61 | `if self.start == "random":  # A12.67: each spin up or down at even odds, from the seed` | cites A12.67, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 83 | `if self._clusters is None and algorithm == "wolff":  # A12.64: fixed for the stretch` | cites A12.64, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 126 | `self.stretch_start = self.sweeps  # A12.68: a new stretch from here` | cites A12.68, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 167 | `if isinstance(side, bool) or not isinstance(side, int) or not 2 <= side <= 256:  # A12.63` | cites A12.63, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 169 | `if isinstance(axes, bool) or not isinstance(axes, int) or not 1 <= axes <= 4:  # A12.63` | cites A12.63, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 171 | `if side**axes > 70_000:  # A12.66: a sweep must fit a step of the sandbox` | cites A12.66, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 193 | `if algorithm not in ising.ALGORITHMS:  # A12.64` | cites A12.64, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/spins.py` | 233 | `if positive and value.lower <= 0.0:  # A12.63` | cites A12.63, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 23 | `Assumption(` | id A12.66 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 40 | `Assumption(` | id A12.67 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 55 | `Assumption(` | id A12.68 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 70 | `Assumption(` | id A12.69 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 80 | `Assumption(` | id A12.70 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 89 | `Assumption(` | id A12.75 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 101 | `Assumption(` | id A12.76 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 111 | `Assumption(` | id A12.79 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 123 | `Assumption(` | id A12.82 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 137 | `Assumption(` | id A12.83 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 152 | `Assumption(` | id A12.84 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 163 | `Assumption(` | id A12.89 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/statistical_assumptions.py` | 175 | `Assumption(` | id A12.90 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `simulation/surfaces.py` | 55 | `self.friction = Friction(self.static.value, self.kinetic.value, rule, repose)  # A8.3, A8.24` | cites A8.3, A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/surfaces.py` | 93 | `return self.table.get(frozenset((a, b)))  # A8.16: no row, frictionless` | cites A8.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/system_readings.py` | 278 | `found = montecarlo.Estimate(mean, error, 0.5, len(efficiencies))  # A12.76: turn by turn` | cites A12.76, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/system_readings.py` | 472 | `)  # A12.62: thinned, still correlated` | cites A12.62, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/system_readings.py` | 663 | `if error == 0.0:  # A12.83 bent: every erasure free, a figure exact with no spread` | cites A12.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/system_readings.py` | 845 | `if len(system.free) < einstein.LEAST_PAIRS:  # A12.102: a jackknife needs three pairs` | cites A12.102, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/system_readings.py` | 859 | `BOLTZMANN.value),  # fmt: skip  A12.104` | cites A12.104, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/systems.py` | 38 | `self._norm_refuses(f"the system {system.name}")  # A1.26` | cites A1.26, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/systems.py` | 40 | `if system.name in table:  # A12.66: a name names one system` | cites A12.66, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/systems.py` | 61 | `if tick.lower <= 0.0:  # A12.66` | cites A12.66, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/thermal_bends.py` | 26 | `# --- A12.3: molecules meet -----------------------------------------------------------------` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/thermal_bends.py` | 38 | `gas.meet = scene.rule("A12.3")  # A12.3, as the universe has it` | cites A12.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/thermal_bends.py` | 60 | `# --- A12.83: the price of a bit (Landauer) --------------------------------------------------` | cites A12.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/thermal_bends.py` | 73 | `system.set_price(scene.rule("A12.83"))  # A12.83, as the universe has it` | cites A12.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/thermal_bends.py` | 95 | `# --- A12.90: the liquid kicks a grain ------------------------------------------------------` | cites A12.90, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/tide_readings.py` | 17 | `return reading.gm if reading.gm is not None else G * reading.mass  # A5.43` | cites A5.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/tide_readings.py` | 33 | `power = scene.rule("A5.3")  # A5.3: the tide of the universe the scene bends to` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/transport_readings.py` | 25 | `MARGIN = 2.0  # A12.92: slabs this many free paths from either wall, and farther, are read` | cites A12.92, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/transport_readings.py` | 43 | `radius = transport.model_error(packing)  # A12.91: the first approximation's range` | cites A12.91, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/transport_readings.py` | 58 | `if len(logged) < 8:  # A12.8: too few snapshots to read a statistic` | cites A12.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/transport_readings.py` | 77 | `interior = low >= MARGIN * free and high <= length - MARGIN * free  # A12.92` | cites A12.92, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/transport_readings.py` | 81 | `if len(inner) < 3:  # A12.92: too short a gas, or too rarefied, to hold an interior` | cites A12.92, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/universe.py` | 110 | `if assumption_id in BENDS:  # A0.43: the bends only grow, one per assumption` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/universe.py` | 129 | `if assumption_id not in BENDS:  # A0.43: only a registered assumption bends` | cites A0.43, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/wave_bench.py` | 29 | `WAVES_ACROSS = 50.0  # k z, at least: Hankel's far form for a wave behind an opening (A11.70)` | cites A11.70, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/wave_bench.py` | 60 | `def advance_to(self, time):  # A11.82: the patterns are steady; the clock changes nothing` | cites A11.82, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/wave_bench.py` | 165 | `for w in waves:  # A11.83: Fraunhofer's far field, its path error pi F at the far edge` | cites A11.83, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/wave_bench_sheets.py` | 121 | `if not flip:  # A11.84: the what-if "no half-wave flip"` | cites A11.84, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/wave_bench_sheets.py` | 358 | `if not flip:  # A11.84` | cites A11.84, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/wave_bench_sheets.py` | 439 | `except ValueError:  # A11.87: below the medium's light speed no cone forms` | cites A11.87, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `simulation/datasets` (5)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `simulation/datasets/miller_kusch.py` | 113 | `# reading errors in intensity and, through the curve's slope, in V (A0.40)` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/datasets/optics.py` | 280 | `if density is None:  # A11.62: the density is read from IAPWS-95 at these temperatures` | cites A11.62, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/datasets/optics.py` | 308 | `if not (-40.0 <= t.value <= 100.0 and 60e3 <= p.value <= 120e3):  # A11.62: Edlen's range` | cites A11.62, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/datasets/predictions.py` | 97 | `# = 0.29 days (A0.40). SAO/1759 lies at 13.06 TDB, 1 h 39 min after midnight, Paris mean time.` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/datasets/tides.py` | 34 | `# equilibrium range at that latitude, tides.local_range (A5.42).` | cites A5.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

#### `simulation/presets` (55)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R4 | `simulation/presets/bounce_drag.py` | 102 | `diameter, mass = _ball(ball)  # A7.22: the largest, lightest regulation ball, smooth` | cites A7.22, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier11a.py` | 161 | `if excess is not None:  # Coulomb's exponent 2 + delta, a bend of A11.3` | cites A11.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier11a.py` | 298 | `scene.set_magnetism_between_charges(True)  # A11.13: each moving charge's slow-speed field` | cites A11.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier11a_history.py` | 87 | `return 6.0 * PI * AIR_VISCOSITY * radius / (1.0 + SLIP)  # A11.88` | cites A11.88, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier11a_history.py` | 165 | `scene.share_charge(fixed.id, needle.id)  # A11.89: the balls touch, and take q each` | cites A11.89, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier12_gas.py` | 121 | `distributions.knudsen(free, opening)  # A12.39: the slit narrower than the free path` | cites A12.39, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier12_ising.py` | 15 | `SWEEP = decimal("1e-12", SECOND)  # a sweep stands for 1 ps of the clock (A12.69)` | cites A12.69, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier12_piston.py` | 104 | `DIATOMIC_RANGE = 1e-3  # A12.98: the share of c an estimate allows for what γ = 7/5 leaves out` | cites A12.98, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier12_piston.py` | 146 | `radius = speed * (0.5 * share + estimate)  # A12.98: c ∝ √(P/ρ); the estimate added` | cites A12.98, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13a_diffusion.py` | 24 | `RELEASE = 50.0  # s: the grid's drop is the closed form this long before the grid starts (A13a.0.2)` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13a_diffusion.py` | 39 | `GRID_STEP = decimal("2.5", SECOND)  # the grid's tick: r = D dt / dx² = 2.66, a Crank-Nicolson step (A13a.0.4)` | cites A13a.0, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13a_diffusion.py` | 53 | `STREAM_SPEED = decimal("1e-3", METRE_PER_SECOND)  # illustrative: a millimetre a second (A13a.1.1)` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13a_diffusion.py` | 55 | `STREAM_TICK = decimal("0.02", SECOND)  # C = u dt / dx = 1: the upwind step is an exact shift (A13a.1.1)` | cites A13a.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13b.py` | 122 | `timed = RELATIVITY[f"Bertozzi flight time at {run} MeV"].range  # A0.40: 3σ either side` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13b.py` | 332 | `contracted = decimal("20", METRE) / gamma  # A13.4: the pole's length in the barn's frame` | cites A13.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13b.py` | 338 | `# A13.14: had the far door stayed shut, the front stops there; the earliest the rear can` | cites A13.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13b.py` | 556 | `TIER13B_PRESETS += PROPAGATION_PRESETS  # A13.14 to A13.16, A13.30: no force at once` | cites A13.14, A13.16, A13.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13b_propagation.py` | 37 | `scene.set_gravity_at_light_speed(True)  # A13.30: the pull's change at c` | cites A13.30, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13b_propagation.py` | 39 | `scene.set_gravitation(True)  # A5.1: the pull at once` | cites A5.1, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier13b_propagation.py` | 64 | `speed = find("SOUND")["mild steel, bar"].value  # c_s, A9.14` | cites A9.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier1_handedness.py` | 43 | `scene.bend("A1.27", "left")  # A1.27: every cross product reversed, before the run` | cites A1.27, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier2.py` | 419 | `# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier2.py` | 423 | `# engine's own product W = m g lies within this of 1 (A0.8).` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier4.py` | 459 | `# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5.py` | 427 | `# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_neptune.py` | 31 | `# error for a method of second order is 4/3 \|r_h - r_(h/2)\| = 0.042, rounded up (A5.29, an estimate)` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_newton.py` | 77 | `if power == INVERSE_SQUARE:  # A5.3: our universe` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_newton.py` | 105 | `if quantity.lower <= 0.0:  # A0.8: a root of a range that may reach zero is refused here` | cites A0.8, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_newton.py` | 140 | `if power == INVERSE_SQUARE:  # A5.3: our universe's law gives a mass from an orbit` | cites A5.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_oblate.py` | 82 | `scene.set_formulation("planet", "potential")  # -grad phi by the calculus's gradient (A5.18)` | cites A5.18, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_predictions.py` | 62 | `if sigma is None:  # A0.40: an unknown uncertainty on either side decides nothing` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_predictions.py` | 165 | `planets = Quantity(fine, DIMENSIONLESS, radius=abs(coarse - fine) / 3)  # A5.29: estimate` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_predictions.py` | 240 | `inside = all(w.lower <= f <= w.upper for w, f in zip(world, floats))  # A5.29: the check` | cites A5.29, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_surface.py` | 67 | `# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_tides.py` | 121 | `# --- the evidence: each prediction a proven range, beside the measured figure (A0.40) ---` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_tides.py` | 140 | `omitted = UNMODELLED_PERTURBATION * ratio.value  # A5.42: an estimate and no bound` | cites A5.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier5_tides.py` | 153 | `local = tides.local_range(moon, degrees(latitude))  # A5.42: H cos^2 phi` | cites A5.42, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier6_3d.py` | 53 | `scene.set_axes(3)  # a body turning in three axes (A1.14)` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier6_3d.py` | 63 | `scene.set_axes(3)  # a body turning in three axes (A1.14)` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier6_3d.py` | 141 | `scene.set_axes(3)  # a body turning in three axes (A1.14)` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier6_3d.py` | 167 | `scene.set_axes(3)  # a body turning in three axes (A1.14)` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier6_3d.py` | 192 | `scene.set_axes(3)  # a body turning in three axes (A1.14)` | cites A1.14, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier7.py` | 409 | `# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------` | cites A0.40, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier7_ice.py` | 27 | `MASS = "0.1"  # kg: chosen (an ice sphere of 2.75 cm holds 0.080 kg at 917 kg/m³); e does not depend on it (A7.23)` | cites A7.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier7_ice.py` | 61 | `scene.set_restitution(ice_law())  # A7.23: e falls with the impact speed` | cites A7.23, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier8.py` | 324 | `# sliding after each rest age. The rest age is set at the start (A8.24, set_rest_age); the pull` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier8.py` | 334 | `KINETIC_MU = 0.108  # A8.3: the sliding coefficient the law starts at, Coulomb's art. 44 (the notes)` | cites A8.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier8.py` | 389 | `scene.set_rest_age(sled.id, floor.id, decimal(rest, SECOND))  # A8.24` | cites A8.24, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier8.py` | 432 | `found = (island.time.value - dt, ceiling)  # A8.2: at the ceiling, pull not held` | cites A8.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier8_history.py` | 279 | `if rolls:  # A8.16: the sliding ball has no surface, so its pairs are frictionless` | cites A8.16, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/tier9.py` | 156 | `# the spacing is L/N and k = E A / spacing = m c^2 / spacing^2 (A9.13)` | cites A9.13, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/universes.py` | 591 | `tier=5,  # A2.2 is bent, but the chase needs gravitation between bodies, Tier 5's` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/universes.py` | 604 | `tier=4,  # A2.2 is bent, but the collision is Tier 4's` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/universes.py` | 616 | `tier=9,  # A2.2 is bent, but the spring is Tier 9's` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `simulation/presets/universes.py` | 629 | `tier=5,  # A2.2 is bent, but the pull between the two is Tier 5's` | cites A2.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |

### R5, duplicates

#### `engine/tier0_kinematics_scalar` (4)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier0_kinematics_scalar/quantity.py` | 555 | `def written_range(value, radius, spec=""):` | written_range (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier0_kinematics_scalar/quantity.py` | 704 | `def sqrt(quantity):` | sqrt (sqrt): the operation is defined in 5 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/modes.py, engine/tier10_analytical/numbers.py, engine/tier11d_optics/complex_numbers.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier0_kinematics_scalar/rate_law.py` | 24 | `def exp(quantity):` | exp (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier0_kinematics_scalar/rate_law.py` | 43 | `def _exp_point(u):` | _exp_point (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |

#### `engine/tier10_analytical` (13)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier10_analytical/central.py` | 108 | `def eccentricity_vector(system, q, p):` | eccentricity_vector (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier10_analytical/integrators.py` | 48 | `def rk4(system, state, dt):` | rk4 (rk4): the operation is defined in 4 modules: engine/tier10_analytical/integrators.py, engine/tier6_rotation/space.py, simulation/phase_patch.py, simulation/presets/tier5_phase.py |
| R5 | `engine/tier10_analytical/integrators.py` | 122 | `def stormer_verlet(system, phase, dt, mass=None):` | stormer_verlet (verlet): the operation is defined in 3 modules: engine/tier10_analytical/integrators.py, engine/tier11d_optics/graded.py, simulation/presets/tier5.py |
| R5 | `engine/tier10_analytical/modes.py` | 67 | `def gradient(system, q, t=0.0):` | gradient (gradient): the operation is defined in 6 modules: engine/tier10_analytical/modes.py, engine/tier11d_optics/graded.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py, engine/tier5_gravitation/fields.py, engine/tier6_rotation/space.py |
| R5 | `engine/tier10_analytical/modes.py` | 242 | `def _sqrt_range(value):` | _sqrt_range (sqrt): the operation is defined in 5 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/modes.py, engine/tier10_analytical/numbers.py, engine/tier11d_optics/complex_numbers.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier10_analytical/numbers.py` | 193 | `def sin(x):` | sin (sin): the operation is defined in 6 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier10_analytical/numbers.py` | 204 | `def cos(x):` | cos (cos): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py, engine/tier6_rotation/frames.py, engine/tier9_oscillation/closed_form.py |
| R5 | `engine/tier10_analytical/numbers.py` | 215 | `def sqrt(x):` | sqrt (sqrt): the operation is defined in 5 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/modes.py, engine/tier10_analytical/numbers.py, engine/tier11d_optics/complex_numbers.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier10_analytical/numbers.py` | 227 | `def exp(x):` | exp (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier10_analytical/numbers.py` | 237 | `def log(x):` | log (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier10_analytical/section.py` | 115 | `def _cubic(ends, h, s):` | _cubic (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier10_analytical/section.py` | 126 | `def _quintic(ends, h, s):` | _quintic (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier10_analytical/section.py` | 139 | `def _quintic_rate(ends, h, s):` | _quintic_rate (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |

#### `engine/tier11a_charge` (13)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier11a_charge/closed_form.py` | 27 | `def _tan_sin_squared(theta):` | _tan_sin_squared (tan): the operation is defined in 2 modules: engine/tier11a_charge/closed_form.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11a_charge/dipole.py` | 12 | `def _dot(moment, field):` | _dot (dot): the operation is defined in 7 modules: engine/tier11a_charge/dipole.py, engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier5_gravitation/enclosure.py, engine/tier5_gravitation/sensitivity.py, engine/tier8_constraints/declared.py, simulation/bodies_in_space.py |
| R5 | `engine/tier11a_charge/functions.py` | 41 | `def exp(x):` | exp (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier11a_charge/functions.py` | 69 | `def _log_series(u):` | _log_series (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier11a_charge/functions.py` | 85 | `def log(x):` | log (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier11a_charge/functions.py` | 107 | `def _atan_term(power_, n, negative):` | _atan_term (atan): the operation is defined in 2 modules: engine/tier11a_charge/functions.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11a_charge/functions.py` | 121 | `def _atan_series(y):` | _atan_series (atan): the operation is defined in 2 modules: engine/tier11a_charge/functions.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11a_charge/functions.py` | 140 | `def _atan_unit(y):` | _atan_unit (atan): the operation is defined in 2 modules: engine/tier11a_charge/functions.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11a_charge/functions.py` | 147 | `def atan(x):` | atan (atan): the operation is defined in 2 modules: engine/tier11a_charge/functions.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11a_charge/functions.py` | 158 | `def atan2(y, x):` | atan2 (atan2): the operation is defined in 2 modules: engine/tier11a_charge/functions.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11a_charge/functions.py` | 178 | `def asin(s):` | asin (asin): the operation is defined in 4 modules: engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/functions.py, engine/tier5_gravitation/oblate.py |
| R5 | `engine/tier11a_charge/functions.py` | 185 | `def sin(angle):` | sin (sin): the operation is defined in 6 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier11a_charge/functions.py` | 192 | `def cos(angle):` | cos (cos): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py, engine/tier6_rotation/frames.py, engine/tier9_oscillation/closed_form.py |

#### `engine/tier11b_induction` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier11b_induction/flux.py` | 64 | `def _circulation(centre, e1, e2, radius, vector_potential, points):` | _circulation (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier11b_induction/induced_field.py` | 189 | `def curl_of_induced_field(sources, at):` | curl_of_induced_field (curl): the operation is defined in 2 modules: engine/tier11b_induction/induced_field.py, engine/tier5_gravitation/calculus.py |

#### `engine/tier11c_fields_that_move` (7)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier11c_fields_that_move/dispersion.py` | 39 | `def asin(x):` | asin (asin): the operation is defined in 4 modules: engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/functions.py, engine/tier5_gravitation/oblate.py |
| R5 | `engine/tier11c_fields_that_move/dispersion.py` | 93 | `def exp_negative_upper(y):` | exp_negative_upper (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier11c_fields_that_move/field_momentum.py` | 39 | `def _cross(a, b):` | _cross (cross): the operation is defined in 7 modules: engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier11d_optics/scattering.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |
| R5 | `engine/tier11c_fields_that_move/field_momentum.py` | 47 | `def _dot(a, b):` | _dot (dot): the operation is defined in 7 modules: engine/tier11a_charge/dipole.py, engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier5_gravitation/enclosure.py, engine/tier5_gravitation/sensitivity.py, engine/tier8_constraints/declared.py, simulation/bodies_in_space.py |
| R5 | `engine/tier11c_fields_that_move/grid_rounding.py` | 55 | `def gamma(n):` | gamma (gamma): the operation is defined in 5 modules: engine/tier11c_fields_that_move/grid_rounding.py, engine/tier12_thermodynamics/distributions.py, engine/tier13b_relativity/lorentz.py, engine/tier5_gravitation/enclosure.py, simulation/presets/tier13b.py |
| R5 | `engine/tier11c_fields_that_move/retarded.py` | 46 | `def _dot(a, b):` | _dot (dot): the operation is defined in 7 modules: engine/tier11a_charge/dipole.py, engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier5_gravitation/enclosure.py, engine/tier5_gravitation/sensitivity.py, engine/tier8_constraints/declared.py, simulation/bodies_in_space.py |
| R5 | `engine/tier11c_fields_that_move/retarded.py` | 53 | `def _cross(a, b):` | _cross (cross): the operation is defined in 7 modules: engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier11d_optics/scattering.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |

#### `engine/tier11d_optics` (18)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier11d_optics/complex_numbers.py` | 148 | `def exp(z):` | exp (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier11d_optics/complex_numbers.py` | 154 | `def cos(z):` | cos (cos): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py, engine/tier6_rotation/frames.py, engine/tier9_oscillation/closed_form.py |
| R5 | `engine/tier11d_optics/complex_numbers.py` | 161 | `def sin(z):` | sin (sin): the operation is defined in 6 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier11d_optics/complex_numbers.py` | 168 | `def sqrt(z):` | sqrt (sqrt): the operation is defined in 5 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/modes.py, engine/tier10_analytical/numbers.py, engine/tier11d_optics/complex_numbers.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier11d_optics/deviation.py` | 65 | `def least_incidence_by_bisection(n, reflections=1):` | least_incidence_by_bisection (bisect): the operation is defined in 2 modules: engine/tier11d_optics/deviation.py, engine/tier12_thermodynamics/van_der_waals.py |
| R5 | `engine/tier11d_optics/functions.py` | 46 | `def exp(x):` | exp (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier11d_optics/functions.py` | 78 | `def sinh(x):` | sinh (sinh): the operation is defined in 3 modules: engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier11d_optics/functions.py` | 83 | `def cosh(x):` | cosh (cosh): the operation is defined in 3 modules: engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier11d_optics/functions.py` | 102 | `def sin(angle):` | sin (sin): the operation is defined in 6 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier11d_optics/functions.py` | 107 | `def cos(angle):` | cos (cos): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py, engine/tier6_rotation/frames.py, engine/tier9_oscillation/closed_form.py |
| R5 | `engine/tier11d_optics/functions.py` | 112 | `def tan(angle):` | tan (tan): the operation is defined in 2 modules: engine/tier11a_charge/closed_form.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11d_optics/functions.py` | 147 | `def asin(y):` | asin (asin): the operation is defined in 4 modules: engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/functions.py, engine/tier5_gravitation/oblate.py |
| R5 | `engine/tier11d_optics/functions.py` | 183 | `def atan(y):` | atan (atan): the operation is defined in 2 modules: engine/tier11a_charge/functions.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11d_optics/functions.py` | 206 | `def atan2(y, x):` | atan2 (atan2): the operation is defined in 2 modules: engine/tier11a_charge/functions.py, engine/tier11d_optics/functions.py |
| R5 | `engine/tier11d_optics/graded.py` | 138 | `def verlet_ray(gradient, start, heading, index, step, count):` | verlet_ray (verlet): the operation is defined in 3 modules: engine/tier10_analytical/integrators.py, engine/tier11d_optics/graded.py, simulation/presets/tier5.py |
| R5 | `engine/tier11d_optics/graded.py` | 156 | `def flat_gradient(square_slope):` | flat_gradient (gradient): the operation is defined in 6 modules: engine/tier10_analytical/modes.py, engine/tier11d_optics/graded.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py, engine/tier5_gravitation/fields.py, engine/tier6_rotation/space.py |
| R5 | `engine/tier11d_optics/rays.py` | 291 | `def reflected_share(n1, n2, cos_i, cos_t):` | reflected_share (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier11d_optics/scattering.py` | 29 | `def cross_section(wavelength, n, density, king=1.0):` | cross_section (cross): the operation is defined in 7 modules: engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier11d_optics/scattering.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |

#### `engine/tier12_thermodynamics` (15)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier12_thermodynamics/distributions.py` | 20 | `def lower_gamma(s, x):` | lower_gamma (gamma): the operation is defined in 5 modules: engine/tier11c_fields_that_move/grid_rounding.py, engine/tier12_thermodynamics/distributions.py, engine/tier13b_relativity/lorentz.py, engine/tier5_gravitation/enclosure.py, simulation/presets/tier13b.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 33 | `def exp(x):` | exp (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 48 | `def log(x):` | log (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 74 | `def log_of_whole(n):` | log_of_whole (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 89 | `def sinh(x):` | sinh (sinh): the operation is defined in 3 modules: engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 95 | `def cosh(x):` | cosh (cosh): the operation is defined in 3 modules: engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 101 | `def tanh(x):` | tanh (tanh): the operation is defined in 2 modules: engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 115 | `def atanh(x):` | atanh (atanh): the operation is defined in 2 modules: engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 143 | `def derivative(f, x):` | derivative (derivative): the operation is defined in 3 modules: engine/tier12_thermodynamics/exponential.py, engine/tier7_collision/declared.py, engine/tier8_constraints/declared.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 149 | `def _exp_at(a):` | _exp_at (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier12_thermodynamics/exponential.py` | 172 | `def _log_at(a):` | _log_at (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier12_thermodynamics/ising_exact.py` | 73 | `def log_partition_torus(rows, columns, coupling):` | log_partition_torus (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier12_thermodynamics/ising_exact.py` | 126 | `def ring_log_partition(count, coupling, field):` | ring_log_partition (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier12_thermodynamics/kinetic.py` | 60 | `def epstein_drag(axes, density, reach, mass, temperature, boltzmann):` | epstein_drag (simpson_weights): the operation is defined in 3 modules: engine/tier12_thermodynamics/kinetic.py, simulation/presets/tier5.py, simulation/presets/tier6_3d.py |
| R5 | `engine/tier12_thermodynamics/van_der_waals.py` | 34 | `def _bisect(f, low, high):` | _bisect (bisect): the operation is defined in 2 modules: engine/tier11d_optics/deviation.py, engine/tier12_thermodynamics/van_der_waals.py |

#### `engine/tier13a_continuum` (7)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier13a_continuum/cavity.py` | 81 | `def _cell_divergence(us, vs, n, h):` | _cell_divergence (divergence): the operation is defined in 3 modules: engine/tier13a_continuum/cavity.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier13a_continuum/cavity.py` | 116 | `def _poisson(b, phi, n, h):` | _poisson (matrix_product): the operation is defined in 4 modules: engine/tier13a_continuum/cavity.py, engine/tier7_collision/declared.py, engine/tier8_constraints/declared.py, engine/tier8_constraints/lohner.py |
| R5 | `engine/tier13a_continuum/cavity.py` | 182 | `def max_divergence(state):` | max_divergence (divergence): the operation is defined in 3 modules: engine/tier13a_continuum/cavity.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier13a_continuum/cavity.py` | 228 | `def richardson(sides, values):` | richardson (richardson): the operation is defined in 3 modules: engine/tier13a_continuum/cavity.py, engine/tier5_gravitation/long_run.py, engine/tier9_oscillation/stepping.py |
| R5 | `engine/tier13a_continuum/projection.py` | 58 | `def divergence(field, h):` | divergence (divergence): the operation is defined in 3 modules: engine/tier13a_continuum/cavity.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier13a_continuum/projection.py` | 69 | `def gradient(p, h, dimension=DIMENSIONLESS):` | gradient (gradient): the operation is defined in 6 modules: engine/tier10_analytical/modes.py, engine/tier11d_optics/graded.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py, engine/tier5_gravitation/fields.py, engine/tier6_rotation/space.py |
| R5 | `engine/tier13a_continuum/projection.py` | 160 | `def max_divergence(field, h):` | max_divergence (divergence): the operation is defined in 3 modules: engine/tier13a_continuum/cavity.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py |

#### `engine/tier13b_relativity` (13)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier13b_relativity/functions.py` | 54 | `def _exp_series(r):` | _exp_series (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier13b_relativity/functions.py` | 60 | `def _atanh_series(z):` | _atanh_series (atanh): the operation is defined in 2 modules: engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier13b_relativity/functions.py` | 79 | `def exp(x):` | exp (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier13b_relativity/functions.py` | 109 | `def exp_upper(x):` | exp_upper (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier13b_relativity/functions.py` | 114 | `def log(x):` | log (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier13b_relativity/functions.py` | 136 | `def sinh(x):` | sinh (sinh): the operation is defined in 3 modules: engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier13b_relativity/functions.py` | 156 | `def cosh(x):` | cosh (cosh): the operation is defined in 3 modules: engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier13b_relativity/functions.py` | 173 | `def cosh_upper(x):` | cosh_upper (cosh): the operation is defined in 3 modules: engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier13b_relativity/functions.py` | 178 | `def tanh(x):` | tanh (tanh): the operation is defined in 2 modules: engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier13b_relativity/functions.py` | 219 | `def atanh(x):` | atanh (atanh): the operation is defined in 2 modules: engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py |
| R5 | `engine/tier13b_relativity/lorentz.py` | 44 | `def gamma_of_speed(speed, c=C):` | gamma_of_speed (gamma): the operation is defined in 5 modules: engine/tier11c_fields_that_move/grid_rounding.py, engine/tier12_thermodynamics/distributions.py, engine/tier13b_relativity/lorentz.py, engine/tier5_gravitation/enclosure.py, simulation/presets/tier13b.py |
| R5 | `engine/tier13b_relativity/lorentz.py` | 62 | `def gamma(u, c=C):` | gamma (gamma): the operation is defined in 5 modules: engine/tier11c_fields_that_move/grid_rounding.py, engine/tier12_thermodynamics/distributions.py, engine/tier13b_relativity/lorentz.py, engine/tier5_gravitation/enclosure.py, simulation/presets/tier13b.py |
| R5 | `engine/tier13b_relativity/lorentz.py` | 67 | `def gamma_minus_one(u, c=C):` | gamma_minus_one (gamma): the operation is defined in 5 modules: engine/tier11c_fields_that_move/grid_rounding.py, engine/tier12_thermodynamics/distributions.py, engine/tier13b_relativity/lorentz.py, engine/tier5_gravitation/enclosure.py, simulation/presets/tier13b.py |

#### `engine/tier1_vectors` (3)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier1_vectors/angles.py` | 39 | `def sin(angle):` | sin (sin): the operation is defined in 6 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier1_vectors/angles.py` | 44 | `def cos(angle):` | cos (cos): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py, engine/tier6_rotation/frames.py, engine/tier9_oscillation/closed_form.py |
| R5 | `engine/tier1_vectors/curvilinear.py` | 92 | `def circle(centre, radius, phase, rate, rate_change=None):` | circle (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |

#### `engine/tier4_momentum` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier4_momentum/rocket.py` | 76 | `def log_bracket(masses):` | log_bracket (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |

#### `engine/tier5_gravitation` (12)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier5_gravitation/calculus.py` | 135 | `def sqrt(x):` | sqrt (sqrt): the operation is defined in 5 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/modes.py, engine/tier10_analytical/numbers.py, engine/tier11d_optics/complex_numbers.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier5_gravitation/calculus.py` | 146 | `def sin(x):` | sin (sin): the operation is defined in 6 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier5_gravitation/calculus.py` | 156 | `def cos(x):` | cos (cos): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py, engine/tier6_rotation/frames.py, engine/tier9_oscillation/closed_form.py |
| R5 | `engine/tier5_gravitation/calculus.py` | 229 | `def gradient(f, x):` | gradient (gradient): the operation is defined in 6 modules: engine/tier10_analytical/modes.py, engine/tier11d_optics/graded.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py, engine/tier5_gravitation/fields.py, engine/tier6_rotation/space.py |
| R5 | `engine/tier5_gravitation/calculus.py` | 239 | `def divergence(F, x):` | divergence (divergence): the operation is defined in 3 modules: engine/tier13a_continuum/cavity.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier5_gravitation/calculus.py` | 253 | `def curl(F, x):` | curl (curl): the operation is defined in 2 modules: engine/tier11b_induction/induced_field.py, engine/tier5_gravitation/calculus.py |
| R5 | `engine/tier5_gravitation/enclosure.py` | 25 | `def _dot(a, b):` | _dot (dot): the operation is defined in 7 modules: engine/tier11a_charge/dipole.py, engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier5_gravitation/enclosure.py, engine/tier5_gravitation/sensitivity.py, engine/tier8_constraints/declared.py, simulation/bodies_in_space.py |
| R5 | `engine/tier5_gravitation/enclosure.py` | 35 | `def gamma(n):` | gamma (gamma): the operation is defined in 5 modules: engine/tier11c_fields_that_move/grid_rounding.py, engine/tier12_thermodynamics/distributions.py, engine/tier13b_relativity/lorentz.py, engine/tier5_gravitation/enclosure.py, simulation/presets/tier13b.py |
| R5 | `engine/tier5_gravitation/fields.py` | 575 | `def _gradient_force(energy_at, position):` | _gradient_force (gradient): the operation is defined in 6 modules: engine/tier10_analytical/modes.py, engine/tier11d_optics/graded.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py, engine/tier5_gravitation/fields.py, engine/tier6_rotation/space.py |
| R5 | `engine/tier5_gravitation/long_run.py` | 225 | `def richardson(coarse, fine, order=ORDER):` | richardson (richardson): the operation is defined in 3 modules: engine/tier13a_continuum/cavity.py, engine/tier5_gravitation/long_run.py, engine/tier9_oscillation/stepping.py |
| R5 | `engine/tier5_gravitation/oblate.py` | 66 | `def asin(s):` | asin (asin): the operation is defined in 4 modules: engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/functions.py, engine/tier5_gravitation/oblate.py |
| R5 | `engine/tier5_gravitation/sensitivity.py` | 45 | `def _dot(a, b):` | _dot (dot): the operation is defined in 7 modules: engine/tier11a_charge/dipole.py, engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier5_gravitation/enclosure.py, engine/tier5_gravitation/sensitivity.py, engine/tier8_constraints/declared.py, simulation/bodies_in_space.py |

#### `engine/tier6_rotation` (9)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier6_rotation/closed_form_space.py` | 58 | `def polhode_period(tensor, omega):` | polhode_period (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier6_rotation/frames.py` | 35 | `def motion(d, d_rate, d_acceleration, theta, omega, alpha):` | motion (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier6_rotation/frames.py` | 76 | `def _cos_sin(theta):` | _cos_sin (cos): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py, engine/tier6_rotation/frames.py, engine/tier9_oscillation/closed_form.py |
| R5 | `engine/tier6_rotation/space.py` | 246 | `def gravity_gradient_torque(gm, offset, tensor, q):` | gravity_gradient_torque (gradient): the operation is defined in 6 modules: engine/tier10_analytical/modes.py, engine/tier11d_optics/graded.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py, engine/tier5_gravitation/fields.py, engine/tier6_rotation/space.py |
| R5 | `engine/tier6_rotation/space.py` | 352 | `def _quaternion_product(a, b):` | _quaternion_product (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier6_rotation/space.py` | 362 | `def turn_floats(q, v):` | turn_floats (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier6_rotation/space.py` | 387 | `def _rk4(state, t, h, moments, torque):` | _rk4 (rk4): the operation is defined in 4 modules: engine/tier10_analytical/integrators.py, engine/tier6_rotation/space.py, simulation/phase_patch.py, simulation/presets/tier5_phase.py |
| R5 | `engine/tier6_rotation/space.py` | 402 | `def gravity_gradient_floats(gm, offset, moments, q):` | gravity_gradient_floats (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier6_rotation/space.py` | 402 | `def gravity_gradient_floats(gm, offset, moments, q):` | gravity_gradient_floats (gradient): the operation is defined in 6 modules: engine/tier10_analytical/modes.py, engine/tier11d_optics/graded.py, engine/tier13a_continuum/projection.py, engine/tier5_gravitation/calculus.py, engine/tier5_gravitation/fields.py, engine/tier6_rotation/space.py |

#### `engine/tier7_collision` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier7_collision/declared.py` | 141 | `def derivative(points, pattern, entries):` | derivative (derivative): the operation is defined in 3 modules: engine/tier12_thermodynamics/exponential.py, engine/tier7_collision/declared.py, engine/tier8_constraints/declared.py |
| R5 | `engine/tier7_collision/declared.py` | 141 | `def derivative(points, pattern, entries):` | derivative (matrix_product): the operation is defined in 4 modules: engine/tier13a_continuum/cavity.py, engine/tier7_collision/declared.py, engine/tier8_constraints/declared.py, engine/tier8_constraints/lohner.py |

#### `engine/tier8_constraints` (5)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier8_constraints/declared.py` | 130 | `def derivative(rows, units, pattern, entries, needed):` | derivative (derivative): the operation is defined in 3 modules: engine/tier12_thermodynamics/exponential.py, engine/tier7_collision/declared.py, engine/tier8_constraints/declared.py |
| R5 | `engine/tier8_constraints/declared.py` | 172 | `def _dot(c, w):` | _dot (dot): the operation is defined in 7 modules: engine/tier11a_charge/dipole.py, engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier5_gravitation/enclosure.py, engine/tier5_gravitation/sensitivity.py, engine/tier8_constraints/declared.py, simulation/bodies_in_space.py |
| R5 | `engine/tier8_constraints/declared.py` | 237 | `def geometric(rows, bodies, entries, state, rates, dt, lagged, turns=None):` | geometric (matrix_product): the operation is defined in 4 modules: engine/tier13a_continuum/cavity.py, engine/tier7_collision/declared.py, engine/tier8_constraints/declared.py, engine/tier8_constraints/lohner.py |
| R5 | `engine/tier8_constraints/lohner.py` | 282 | `def _pushes(joints, which, im, k2):` | _pushes (matrix_product): the operation is defined in 4 modules: engine/tier13a_continuum/cavity.py, engine/tier7_collision/declared.py, engine/tier8_constraints/declared.py, engine/tier8_constraints/lohner.py |
| R5 | `engine/tier8_constraints/lohner.py` | 295 | `def _rates(joints, which, w, k2):` | _rates (matrix_product): the operation is defined in 4 modules: engine/tier13a_continuum/cavity.py, engine/tier7_collision/declared.py, engine/tier8_constraints/declared.py, engine/tier8_constraints/lohner.py |

#### `engine/tier9_oscillation` (9)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `engine/tier9_oscillation/closed_form.py` | 25 | `def _cos_sin(angle):` | _cos_sin (cos): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier1_vectors/angles.py, engine/tier5_gravitation/calculus.py, engine/tier6_rotation/frames.py, engine/tier9_oscillation/closed_form.py |
| R5 | `engine/tier9_oscillation/closed_form.py` | 31 | `def harmonic(x0, v0, omega, t):` | harmonic (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier9_oscillation/closed_form.py` | 53 | `def damped(x0, v0, omega0, gamma, t):` | damped (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier9_oscillation/closed_form.py` | 111 | `def driven_response(force_per_mass, drive, omega0, gamma):` | driven_response (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier9_oscillation/closed_form.py` | 122 | `def driven(x0, v0, omega0, gamma, force_per_mass, drive, phase, t):` | driven (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier9_oscillation/closed_form.py` | 168 | `def spring_with_mass(load, spring_mass, stiffness, steps=60):` | spring_with_mass (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `engine/tier9_oscillation/functions.py` | 24 | `def exp(x):` | exp (exp): the operation is defined in 9 modules: engine/tier0_kinematics_scalar/rate_law.py, engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier11c_fields_that_move/dispersion.py, engine/tier11d_optics/complex_numbers.py, engine/tier11d_optics/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier13b_relativity/functions.py, engine/tier9_oscillation/functions.py |
| R5 | `engine/tier9_oscillation/functions.py` | 56 | `def log(x):` | log (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `engine/tier9_oscillation/stepping.py` | 23 | `def richardson(method):` | richardson (richardson): the operation is defined in 3 modules: engine/tier13a_continuum/cavity.py, engine/tier5_gravitation/long_run.py, engine/tier9_oscillation/stepping.py |

#### `simulation` (8)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `simulation/bodies_in_space.py` | 190 | `def _dot(a, b):` | _dot (dot): the operation is defined in 7 modules: engine/tier11a_charge/dipole.py, engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier5_gravitation/enclosure.py, engine/tier5_gravitation/sensitivity.py, engine/tier8_constraints/declared.py, simulation/bodies_in_space.py |
| R5 | `simulation/bodies_in_space.py` | 194 | `def _cross(a, b):` | _cross (cross): the operation is defined in 7 modules: engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier11d_optics/scattering.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |
| R5 | `simulation/charge_drawing.py` | 269 | `def _cross(a, b):` | _cross (cross): the operation is defined in 7 modules: engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier11d_optics/scattering.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |
| R5 | `simulation/constraints.py` | 530 | `def _log(scene, state, members, solution, before, touching):` | _log (log): the operation is defined in 8 modules: engine/tier10_analytical/numbers.py, engine/tier11a_charge/functions.py, engine/tier12_thermodynamics/exponential.py, engine/tier12_thermodynamics/ising_exact.py, engine/tier13b_relativity/functions.py, engine/tier4_momentum/rocket.py, engine/tier9_oscillation/functions.py, simulation/constraints.py |
| R5 | `simulation/neptune.py` | 66 | `def ellipse_state(a, e, perihelion, mean_longitude, mu, dt):` | ellipse_state (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `simulation/phase_patch.py` | 197 | `def rk4(points, force, mass, h):` | rk4 (rk4): the operation is defined in 4 modules: engine/tier10_analytical/integrators.py, engine/tier6_rotation/space.py, simulation/phase_patch.py, simulation/presets/tier5_phase.py |
| R5 | `simulation/predictions.py` | 467 | `def _cross(a, b):` | _cross (cross): the operation is defined in 7 modules: engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier11d_optics/scattering.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |
| R5 | `simulation/predictions.py` | 549 | `def ecliptic_state(q, e, inclination, node, perihelion_arg, gm, since_perihelion):` | ecliptic_state (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |

#### `simulation/datasets` (4)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `simulation/datasets/moon_test.py` | 181 | `def newton_period():` | newton_period (newton): the operation is defined in 7 modules: simulation/datasets/moon_test.py, simulation/datasets/moons.py, simulation/datasets/third_law.py, simulation/presets/tier12_piston.py, simulation/presets/tier13b.py, simulation/presets/tier5_surface.py, simulation/presets/tier5_tides.py |
| R5 | `simulation/datasets/moons.py` | 87 | `def newton_period(moon):` | newton_period (newton): the operation is defined in 7 modules: simulation/datasets/moon_test.py, simulation/datasets/moons.py, simulation/datasets/third_law.py, simulation/presets/tier12_piston.py, simulation/presets/tier13b.py, simulation/presets/tier5_surface.py, simulation/presets/tier5_tides.py |
| R5 | `simulation/datasets/third_law.py` | 147 | `def newton_period(planet):` | newton_period (newton): the operation is defined in 7 modules: simulation/datasets/moon_test.py, simulation/datasets/moons.py, simulation/datasets/third_law.py, simulation/presets/tier12_piston.py, simulation/presets/tier13b.py, simulation/presets/tier5_surface.py, simulation/presets/tier5_tides.py |
| R5 | `simulation/datasets/tycho.py` | 114 | `def _ecliptic(anomaly, argument, node, inc):` | _ecliptic (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |

#### `simulation/presets` (14)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R5 | `simulation/presets/tier12_piston.py` | 47 | `def newton_against_laplace(scene):` | newton_against_laplace (newton): the operation is defined in 7 modules: simulation/datasets/moon_test.py, simulation/datasets/moons.py, simulation/datasets/third_law.py, simulation/presets/tier12_piston.py, simulation/presets/tier13b.py, simulation/presets/tier5_surface.py, simulation/presets/tier5_tides.py |
| R5 | `simulation/presets/tier12_piston.py` | 107 | `def newton_from_his_data():` | newton_from_his_data (newton): the operation is defined in 7 modules: simulation/datasets/moon_test.py, simulation/datasets/moons.py, simulation/datasets/third_law.py, simulation/presets/tier12_piston.py, simulation/presets/tier13b.py, simulation/presets/tier5_surface.py, simulation/presets/tier5_tides.py |
| R5 | `simulation/presets/tier13b.py` | 56 | `def velocity_of_gamma(gamma):` | velocity_of_gamma (gamma): the operation is defined in 5 modules: engine/tier11c_fields_that_move/grid_rounding.py, engine/tier12_thermodynamics/distributions.py, engine/tier13b_relativity/lorentz.py, engine/tier5_gravitation/enclosure.py, simulation/presets/tier13b.py |
| R5 | `simulation/presets/tier13b.py` | 84 | `def newton_speed(energy):` | newton_speed (newton): the operation is defined in 7 modules: simulation/datasets/moon_test.py, simulation/datasets/moons.py, simulation/datasets/third_law.py, simulation/presets/tier12_piston.py, simulation/presets/tier13b.py, simulation/presets/tier5_surface.py, simulation/presets/tier5_tides.py |
| R5 | `simulation/presets/tier13b.py` | 220 | `def muons_at_gamma_29(scene):` | muons_at_gamma_29 (gamma): the operation is defined in 5 modules: engine/tier11c_fields_that_move/grid_rounding.py, engine/tier12_thermodynamics/distributions.py, engine/tier13b_relativity/lorentz.py, engine/tier5_gravitation/enclosure.py, simulation/presets/tier13b.py |
| R5 | `simulation/presets/tier1_handedness.py` | 52 | `def flat_cross_product(scene):` | flat_cross_product (cross): the operation is defined in 7 modules: engine/tier11c_fields_that_move/field_momentum.py, engine/tier11c_fields_that_move/retarded.py, engine/tier11d_optics/scattering.py, simulation/bodies_in_space.py, simulation/charge_drawing.py, simulation/predictions.py, simulation/presets/tier1_handedness.py |
| R5 | `simulation/presets/tier5.py` | 36 | `def verlet_energy_kept(scene):` | verlet_energy_kept (verlet): the operation is defined in 3 modules: engine/tier10_analytical/integrators.py, engine/tier11d_optics/graded.py, simulation/presets/tier5.py |
| R5 | `simulation/presets/tier5.py` | 69 | `def satellite_verlet(scene):` | satellite_verlet (verlet): the operation is defined in 3 modules: engine/tier10_analytical/integrators.py, engine/tier11d_optics/graded.py, simulation/presets/tier5.py |
| R5 | `simulation/presets/tier5.py` | 445 | `def earth_density():` | earth_density (simpson_weights): the operation is defined in 3 modules: engine/tier12_thermodynamics/kinetic.py, simulation/presets/tier5.py, simulation/presets/tier6_3d.py |
| R5 | `simulation/presets/tier5_newton_2.py` | 275 | `def _vertical_integral(n):` | _vertical_integral (complex_multiply): the operation is defined in 14 modules: engine/tier0_kinematics_scalar/quantity.py, engine/tier10_analytical/central.py, engine/tier10_analytical/section.py, engine/tier11b_induction/flux.py, engine/tier11d_optics/rays.py, engine/tier1_vectors/curvilinear.py, engine/tier6_rotation/closed_form_space.py, engine/tier6_rotation/frames.py, engine/tier6_rotation/space.py, engine/tier9_oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R5 | `simulation/presets/tier5_phase.py` | 61 | `def patch_rk4(scene):` | patch_rk4 (rk4): the operation is defined in 4 modules: engine/tier10_analytical/integrators.py, engine/tier6_rotation/space.py, simulation/phase_patch.py, simulation/presets/tier5_phase.py |
| R5 | `simulation/presets/tier5_surface.py` | 33 | `def uniform_field_from_newton(scene):` | uniform_field_from_newton (newton): the operation is defined in 7 modules: simulation/datasets/moon_test.py, simulation/datasets/moons.py, simulation/datasets/third_law.py, simulation/presets/tier12_piston.py, simulation/presets/tier13b.py, simulation/presets/tier5_surface.py, simulation/presets/tier5_tides.py |
| R5 | `simulation/presets/tier5_tides.py` | 159 | `def _newton_evidence(scene):` | _newton_evidence (newton): the operation is defined in 7 modules: simulation/datasets/moon_test.py, simulation/datasets/moons.py, simulation/datasets/third_law.py, simulation/presets/tier12_piston.py, simulation/presets/tier13b.py, simulation/presets/tier5_surface.py, simulation/presets/tier5_tides.py |
| R5 | `simulation/presets/tier6_3d.py` | 62 | `def poinsot_construction(scene):` | poinsot_construction (simpson_weights): the operation is defined in 3 modules: engine/tier12_thermodynamics/kinetic.py, simulation/presets/tier5.py, simulation/presets/tier6_3d.py |

### R6, units

#### `engine/tier0_kinematics_scalar` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier0_kinematics_scalar/quantity.py` | 613 | `def rounded_up(width, digits=2):` | parameter width (a physical quantity) is passed to math or has .value accessed |

#### `engine/tier11c_fields_that_move` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier11c_fields_that_move/field_momentum.py` | 69 | `def interaction_momentum(fields_one, fields_two, nodes, eps0):` | parameter fields_two is a plain float or int for a physical quantity |
| R6 | `engine/tier11c_fields_that_move/units.py` | 34 | `def constants(speed=C):` | parameter speed (a physical quantity) is passed to math or has .value accessed |

#### `engine/tier11d_optics` (2)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier11d_optics/functions.py` | 91 | `def reduced(angle):` | parameter angle (a physical quantity) is passed to math or has .value accessed |
| R6 | `engine/tier11d_optics/interference.py` | 85 | `def grating(slits, separation, width, wavelength, theta):` | parameter width (a physical quantity) is passed to math or has .value accessed |

#### `engine/tier12_thermodynamics` (5)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier12_thermodynamics/equations_of_state.py` | 134 | `def adiabat_in_box(axes, temperature, count, diameter, sides, axis, length, steps=2000):` | parameter length (a physical quantity) is passed to math or has .value accessed |
| R6 | `engine/tier12_thermodynamics/ising.py` | 49 | `def energy(self, field=0.0):` | parameter field is a plain float or int for a physical quantity |
| R6 | `engine/tier12_thermodynamics/ising_exact.py` | 146 | `def ring_averages(count, temperature, field=0.0):` | parameter field is a plain float or int for a physical quantity |
| R6 | `engine/tier12_thermodynamics/ising_exact.py` | 183 | `def mean_field_magnetization(axes, temperature, field=0.0):` | parameter field is a plain float or int for a physical quantity |
| R6 | `engine/tier12_thermodynamics/ising_exact.py` | 230 | `def exact_averages(counts, sites, temperature, field=0.0):` | parameter field is a plain float or int for a physical quantity |

#### `engine/tier13a_continuum` (3)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier13a_continuum/cavity.py` | 146 | `def stable_time_step(n, lid, nu, length=1.0):` | parameter length is a plain float or int for a physical quantity |
| R6 | `engine/tier13a_continuum/cavity.py` | 152 | `def run_to_steady(n, reynolds, lid=1.0, length=1.0, tolerance=STEADY_TOLERANCE, max_time=MAX_TIME):` | parameter length is a plain float or int for a physical quantity |
| R6 | `engine/tier13a_continuum/diffusion.py` | 40 | `def gaussian(x, diffusivity, t, mass=1.0):` | parameter mass is a plain float or int for a physical quantity |

#### `engine/tier1_vectors` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier1_vectors/angles.py` | 27 | `def reduced(angle):` | parameter angle (a physical quantity) is passed to math or has .value accessed |

#### `engine/tier2_dynamics` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier2_dynamics/closed_form.py` | 28 | `def checked_resistance(resistance):` | parameter resistance (a physical quantity) is passed to math or has .value accessed |

#### `engine/tier5_gravitation` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier5_gravitation/fields.py` | 376 | `def at(self, time, dt=None):` | parameter time (a physical quantity) is passed to math or has .value accessed |

#### `engine/tier7_collision` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier7_collision/restitution.py` | 77 | `def value(self, speed):` | parameter speed is a plain float or int for a physical quantity |

#### `engine/tier9_oscillation` (4)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `engine/tier9_oscillation/stepping.py` | 95 | `def step(self, time, dt):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `engine/tier9_oscillation/string.py` | 59 | `def pluck(self, at, width, height):` | parameter height (a physical quantity) is passed to math or has .value accessed |
| R6 | `engine/tier9_oscillation/string.py` | 59 | `def pluck(self, at, width, height):` | parameter width (a physical quantity) is passed to math or has .value accessed |
| R6 | `engine/tier9_oscillation/string.py` | 140 | `def energy(self, mass_per_length):` | parameter mass_per_length (a physical quantity) is passed to math or has .value accessed |

#### `simulation` (33)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `simulation/bodies_in_space.py` | 113 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/bodies_in_space.py` | 125 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/brownian.py` | 72 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/brownian.py` | 95 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/counted.py` | 24 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/counted.py` | 35 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/demon.py` | 39 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/demon.py` | 57 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/demon.py` | 93 | `def add_szilard_engine(self, name, temperature, length, piston_speed, erase=True, seed=1,` | parameter mass (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/einstein.py` | 60 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/einstein.py` | 67 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/engines.py` | 68 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/engines.py` | 88 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/engines.py` | 124 | `def add_heat_engine(self, name, cycle, hot, cold, size_from, size_to, piston_speed,` | parameter mass (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/fields_that_move.py` | 555 | `def add_field_source(self, name, grid, kind, at, component, amplitude,` | parameter angular_frequency (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/fields_that_move.py` | 555 | `def add_field_source(self, name, grid, kind, at, component, amplitude,` | parameter width (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/fluids.py` | 28 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/fluids.py` | 46 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/grid_field.py` | 50 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/grid_field.py` | 59 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/grid_field.py` | 129 | `def set_field_speed(self, name, speed):` | parameter speed (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/optics.py` | 87 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/optics.py` | 93 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/optics_readings.py` | 84 | `def path_row(table, path, wavelength, elapsed):` | parameter wavelength (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/oscillation.py` | 96 | `def form_at(self, object_id, time, began=None):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/phase_patch.py` | 74 | `def show_phase_patch(self, body_id, half_place=None, half_momentum=None, method=None,` | parameter half_momentum (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/relativity.py` | 246 | `def record(self, obj, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/scene.py` | 498 | `def append(self, time, x, v, a, phase):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/scene.py` | 4615 | `def calculator_state(self, object_id, time, phase=None):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/spins.py` | 43 | `def begin(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/spins.py` | 69 | `def advance_to(self, time):` | parameter time (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/wave_bench.py` | 204 | `def add_gap(self, bench, name, block, gap, angle, wavelength, gaps, widest):` | parameter angle (a physical quantity) is passed to math or has .value accessed |
| R6 | `simulation/wave_bench_sheets.py` | 116 | `def film_function(n_in, n_film, n_sub, wavelength, flip):` | parameter wavelength (a physical quantity) is passed to math or has .value accessed |

#### `simulation/presets` (1)

| Rule | File | Line | Code | Reason |
| --- | --- | ---: | --- | --- |
| R6 | `simulation/presets/tier9_drag.py` | 94 | `def morrison(self, rho, pull, height):` | parameter height (a physical quantity) is passed to math or has .value accessed |

