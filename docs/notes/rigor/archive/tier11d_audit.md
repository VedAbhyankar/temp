# Tier 11d's optics: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 11d). It audits `physics/electromagnetism/optics/` on `main` at 6fef1932: `complex_numbers.py`, `functions.py`,
`indices.py`, `fresnel.py`, `rays.py`, `graded.py`, `paraxial.py`, `deviation.py`, `guides.py`, `layers.py`,
`interference.py`, `diffraction.py`, `polarization.py`, `scattering.py` and `assumptions.py`, with the simulation code
that enforces Tier 11d's assumptions: `simulation/optics.py`, `simulation/optics_assumptions.py`,
`simulation/optics_readings.py`, `simulation/wave_bench.py`, `simulation/wave_bench_sheets.py`,
`simulation/wave_bench_readings.py`, and the records of `simulation/datasets/optics.py` those modules read. The
presets' evidence functions (`simulation/presets/tier11d.py`, `tier11d_bench.py`) go to the presets' sweep; their
data are judged here where the dataset holds them. `Quantity` belongs to the Tier 0 audit and `Vector` to the Tier 1
audit. The elementary functions of `functions.py` are audited across tiers in `elementary_functions_audit.md` (its
rows for Tier 11d; sprints S12, S15, S17, S18 and S19 make them imports); this audit cites them and checks what Tier
11d builds on them. `complex_numbers.py` is audited against `docs/project/plans/mathematics_advanced.md` 2.1, the disc type it
foreshadows.

Line numbers are those of 6fef1932. The runs are one scratch script: every closed form against the same quantity
worked to 110 digits in `decimal` (sine and cosine from their series, the Fresnel integrals and Bessel's functions
from their power series summed until the terms fall below 10⁻¹⁰⁰), and the engine's calls at the edges of their
branches.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the
check and go through one named `enforce` (owner items 81 and 88, `docs/project/plans/creative_mode.md` section 1; the module
`mathematics/enforcement.py` is not yet on main); whether each comparison decides by the ranges
(item 76) and what it does with a branch the ranges leave open (item 89); whether it is written in vector notation
with dimensions; whether the law it computes is a named function; whether a truncated model carries its model error
(`docs/guides/data.md`, "A model's own error", item 72); whether each passage from the discrete to the continuous is named
with its criterion and model error (item 86, `docs/project/plans/discrete_to_continuous.md`): here rays as the wave's limit of
short wavelengths, and a medium's molecules as a continuous index; and whether each tolerance names its derivation.

The runs:

- Fresnel's integrals C(u) and S(u) at 300 random u in [−6, 6], both the power series (|u| ≤ 3) and DLMF's auxiliary
  functions (beyond): 300 checks, 0 failures.
- Bessel's J0 and J1 at 300 random x in [−25, 25]: 0 failures. J0(24.9) is 1.5e-5 wide, the width the
  series' cancellation costs (terms near 10⁹). The zeros: J0's first in [2.40482555769577, 2.4048255576957747], J1's in
  [3.83170597020751, 3.831705970207518].
- Fresnel's r_s and r_p from air into n = 1.5 at 300 random angles in [0, 1.5] rad: 0 failures. Past the critical
  angle from n = 1.5 into air, R_s holds 1 at 100 random angles in [0.75, 1.5]: 0 failures; at 1.2 rad the range is
  [0.999999999999989, 1.0000000000000107].
- Snell's law at 30° from air into N-BK7 at 587.6 nm: 19.247 ± 2.9e-5 degrees. The rainbow in water of n = 1.3330:
  42.0781 ± 7.4e-6 and 50.8908 ± 4.3e-5 degrees, as the docstring says.
- SCHOTT's Sellmeier formula against SCHOTT's 20 printed indices of N-BK7: the worst difference 1.45e-5 (334.1 nm),
  then 1.31e-5 (312.6 nm), 8.1e-6 (435.8 nm), 5.6e-6 (404.7 nm); the printed figures carry five decimals. The engine's
  n_d is 1.8e-15 wide (D7).
- The group index of N-BK7 at 400, 589.3, 1000 and 2000 nm against the 110-digit derivative of the formula: all four
  inside the engine's range, whose radius (9.9e-6 at 400 nm) is about three times the true error (3.3e-6) and rests
  on no proof (D8).
- Fresnel's coefficients with an absorbing medium (n₂ = 0.2 + 3i at 0.3 rad) and a stack with an absorbing layer (n =
  1.5 + 0.01i): both raise `TypeError` (D1).
- A bare interface from glass into air at the critical angle ± 1e-3 rad by `layers.stack`: T = [0, 0]; Fresnel's T at
  1e-3 rad short of the critical angle is 0.155592 ± 7.4e-9 (D2).
- A thin lens with the object at f ± 1e-6 m: refused by `IndeterminateError` from Tier 0's division, its message
  without A11.72 (D16).
- A ray between two facing mirrors: the path stops at 65 points, `ended` False, its last event "reflected at left"
  (D12).
- sinc(0 ± 0.1) gives [0.99833249980, 1.00166750020], holding the true [0.99833416647, 1]; the airy pattern at θ =
  0 ± 0.1 is refused by A0.11 (G2).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken), gap (the result holds and is wider than it need be, or a piece the theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | functions.py:46-75 | e^x by halving, the series' tail within twice its first omitted term, the radius by e^r − 1 ≤ r/(1 − r) (A11.67) | holds | for \|r\| ≤ 1/2 each term is at most a quarter of the one before, so the tail is within 4/3 of its first term; e^r − 1 = Σrᵏ/k! ≤ Σrᵏ; `elementary_functions_audit.md`'s row; the refusal at 71-72 is D3, the cap at 700 its D6 |
| H2 | functions.py:91-114 | sin, cos, tan of any angle, the turn count from `math.pi` and 2π's range counted k times | holds | the functions audit's row; width D9 of that audit |
| H3 | functions.py:125-195 | asin, acos, atan by a float guess bracketed until the proven forward function crosses y | holds | a float a with sin([a]).upper ≤ y and a ≥ −π/2's lower end gives asin(y) ≥ a since sin rises on [−π/2, π/2]; the fallback to the ends always holds; width D11 and the cut at ±1 (D8) of the functions audit |
| H4 | functions.py:206-224 | atan2 in (−π, π], refused across the negative x axis | holds | π/2 − atan(x/y) for y > 0 and −π/2 − atan(x/y) for y < 0 are identities; the `TypeError` with no id is D3 |
| H5 | functions.py:230-255 | J0 and J1 from the series, the first omitted term bounding the rest once the terms fall | holds | the ratio of terms is (x/2)²/(k(k + m)); once k(k + m) > (x/2)² every later ratio is below 1 and the series alternates; \|J_m'\| ≤ 1 for m = 0, 1 (J0' = −J1, J1' = (J0 − J2)/2) covers x's radius; 300 checks, 0 failures |
| H6 | functions.py:258-279 | a zero of J_m as a proven range by bisection on decided signs | holds | the signs at both ends are proven opposite, so a zero lies between; the zeros of J0 and J1 lie more than π apart, so a window of width 1 holds one |
| H7 | diffraction.py:32-100 | C(u) and S(u) by the power series to \|u\| = 3 and by DLMF 7.12.2-3 beyond, each remainder bounded (A11.70) | holds | the series alternates once 2k > πu²/2 (term ratios (πu²/2)²(4k + 1)/((2k + 1)(2k + 2)(4k + 5)) < 1); DLMF 7.12(ii) bounds each remainder of f and g by its first omitted term for real positive u, so C and S lie within \|f_m\| + \|g_m\|; 300 checks, 0 failures |
| H8 | complex_numbers.py:24-206 | a complex number as two quantities, +, −, ×, ÷, conjugate, norm and the principal root enclosing the exact result (A11.58) | holds as a rectangle | each part's formula is Tier 0's outward arithmetic on intervals, so the rectangle holds every product and quotient of members; the real-axis branch of sqrt covers both roots where a's range holds zero (re in [0, √a.upper], im in [0, √(−a.lower)]), which item 89 asks for at the critical angle. The disc of `mathematics_advanced.md` 2.1 is G1 |
| H9 | fresnel.py:36-67 | Snell's law, total reflection, the critical and Brewster angles decided by the ranges (A11.57) | holds | \|s\|.lower > 1 decides total reflection, \|s\|.upper ≤ 1 a refracted wave; between, undecided (D4); 19.247 ± 2.9e-5° at 30° into N-BK7 |
| H10 | fresnel.py:79-110 | Fresnel's r_s, r_p, t_s, t_p with μ₁ and μ₂ | holds | derived from the tangential E and H in section 4.1; 300 checks, 0 failures; past the critical angle R holds 1 (100 checks) |
| H11 | fresnel.py:112-162 | R, T = 1 − R for lossless media, the evanescent depth, frustrated transmission of s-light | holds | for s-light the field obeys the Helmholtz equation with E and dE/dz continuous, the rectangular barrier of quantum mechanics, so T = 1/(1 + ((k₁² + κ²)/(2k₁κ))² sinh²(κd)) is exact; the test against the stack agrees |
| H12 | layers.py:63-117 | the characteristic matrix of each layer, r = (Y₀B − C)/(Y₀B + C), t = 2Y₀/(Y₀B + C), T = Re(Y_s)/Re(Y₀)\|t\|²; Airy's sum (A11.68) | holds for real indices, except D1, D2 | Born and Wolf, Principles of Optics, section 1.6, with e^(−iωt); with Y = cos θ/n for p-light t is the ratio of the magnetic amplitudes and T comes out as 4n₁n₂c₁c₂/(n₂c₁ + n₁c₂)², Fresnel's T_p (D14) |
| H13 | rays.py:33-301 | rays in vector notation: hits by ranges, the mirror d + 2cos i n, Snell's t = ηd + (η cos i − cos t)n, Fresnel's unpolarized share (A11.59) | holds, except D4, D12, D13 | the hit's range holds the exact hit, so (at − centre)/R holds the exact unit normal; the refracted direction is the vector form of Snell's law, its tangential part ηd's and its normal part cos t |
| H14 | rays.py:325-360 | the crossing of stationary optical length, by bisection on decided signs | holds for n₁, n₂ > 0 | the slope's derivative n₁h₁²/L₁³ + n₂h₂²/L₂³ is positive for positive n, so one zero; the hypothesis is unchecked (D16) |
| H15 | graded.py:49-163 | in strata with n² linear in height the ray is y = y₀ + x tan θ₀ + αx²/(4β²), β = n cos θ kept; the lowest point y₀ − n₀² sin² θ₀/α; Störmer-Verlet exact for a uniform gradient (A11.61) | holds, except D4 | with ds = n dτ, d²r/dτ² = ∇(n²)/2 = (0, α/2) and dx/dτ = β; Verlet integrates a constant force exactly, its rounding counted by Tier 0 |
| H16 | paraxial.py:35-146 | the ray matrices, the thin-lens and thick-lens (lensmaker's) equations, f = R/2, the telescope (A11.72) | holds as the paraxial model, except D11, D14, D16 | 1/f = (n − 1)(1/R₁ − 1/R₂ + (n − 1)d/(nR₁R₂)), n relative to the medium |
| H17 | deviation.py:29-109 | D(i) = 2(i − r) + k(π − 2r), cos² i = (n² − 1)/(k(k + 2)) at the least, dD/di, the prism's D and Fraunhofer's inversion (A11.73) | holds, except D4 | dr/di = cos i/(n cos r) gives dD/di = 2 − 2(k + 1) cos i/(n cos r); the bows 42.0781 ± 7.4e-6° and 50.8908 ± 4.3e-5°; the bisection's bracket proven by signs |
| H18 | guides.py:33-112 | NA, the acceptance angle, V, one mode below J0's proven first zero, the plates' cutoff mc/(2a), the group speed c√(1 − (f_c/f)²), the decay length (A11.76) | holds, except D16 | κ² = (mπ/a)² − (ω/c)² = (2π/c)²(f_c² − f²); the bend radius from (R − a)/(R + a) ≥ n₂/n₁ |
| H19 | interference.py:27-214 | the phasor sum, sinc by its series with the next term bounding, the grating by its array factor or term by term, Michelson's cos², the ether's (4L/λ)(γ² − γ), Cherenkov's cos θ = 1/(nβ) (A11.69) | holds, except D4, D11 | \|Σe^(2ijψ)\|² = sin²(Nψ)/sin²ψ; turning swaps the arms' round trips 2L/(c(1 − β²)) and 2L/(cγ⁻¹) |
| H20 | diffraction.py:103-185 | the edge and the slit by Fresnel's integrals, 2J1(x)/x by its series near 0, the first dark ring by J1's proven zero, the disc's and the hole's fields on the axis (A11.70) | holds within the scalar theory, except D11, D14 | on the axis the Rayleigh-Sommerfeld integral of the first kind integrates in closed form, since (ik − 1/R)e^(ikR)/R = d/dR(e^(ikR)/R) and R dR = ρ dρ: U_hole = e^(ikz) − (z/R_a)e^(ikR_a), and the disc is the open wave less it |
| H21 | diffraction.py:258-292 | Fresnel's approximation's gap to the Rayleigh-Sommerfeld integral, bounded by three terms (A11.70) | holds as a bound in exact arithmetic | the phase's next term k s⁴/(8z³) over the disc's area with the kernel k/(2πz) gives k²a²s⁴/(16z⁴); 1 − z²/R² ≤ s²/z² gives ka²s²/(2z³); the 1/(ikR) term gives a²/(2z²). The range it is added to is D9 |
| H22 | polarization.py:16-96 | Jones vectors, the polarizer's projection, the wave plate f fᵀ + e^(iφ)g gᵀ, Malus's law, unpolarized light as two crossed states added in intensity (A11.75) | holds | (1, −i)/√2 is right-handed for e^(i(kz − ωt)) seen facing the beam (Hecht, Optics, chapter 8) |
| H23 | scattering.py:29-63 | σ = 24π³((n² − 1)/(n² + 2))²F/(λ⁴N²), τ = σ times the column, e^(−τm), the air mass of a uniform shell (A11.74) | holds as Rayleigh's model, except D6, D11 | Bates (1984), Bodhaine and others (1999); m = √((R cos z/H)² + 2R/H + 1) − R cos z/H from the chord through the shell |
| H24 | indices.py:23-87 | Sellmeier's and Cauchy's formulas evaluated with their ranges; a wavelength outside the fitted span refused (A11.62); Abbe's number | holds as the formula's value, except D7 | a resonance inside the range would divide by a range holding zero, refused by A0.11 |
| D1 | fresnel.py:70-76, 91-98; layers.py:30-31, 87 | an absorbing medium (n a `Complex`) at a boundary and in a stack | defect | `Complex(1.0 - s * s)` wraps a `Complex` in a `Complex`, and `_quantity` raises `TypeError`: `coefficients(1, 0.2 + 3i, 0.3)` and `stack` with a layer of 1.5 + 0.01i both fail (run). `_index`, `Layer` and the docstrings accept a complex index. The branch of the root for an absorbing medium is proven in section 4.2 |
| D2 | layers.py:105 | the transmitted share T = Re(Y_s)/Re(Y₀)\|t\|² | defect | `passing = ys.re if ys.re.lower > 0.0 else 0`: where Re(Y_s)'s range holds zero, at the critical angle within the ranges, T is set to 0. Run: T = [0, 0] at θ_c ± 1e-3, where Fresnel's T is 0.1556 at θ_c − 1e-3. The result does not enclose the truth (items 76, 89) |
| D3 | complex_numbers.py:33, 75, 101, 197; functions.py:72, 158, 212, 239, 241, 264; fresnel.py:53, 61, 127, 145, 174; rays.py:37, 57, 86, 107, 113, 147, 206, 311, 348; graded.py:110, 126; paraxial.py:31; deviation.py:42, 70, 98; guides.py:39, 50, 100, 111; interference.py:45, 94, 161, 185, 199, 213; layers.py:34, 60, 104; diffraction.py:237, 273 | each refusal names its assumption and goes through one named check (items 81, 88) | defect | these raise with no id in the message; the rest of Tier 11d's raises name their id; none goes through `enforce` |
| D4 | rays.py:126-127, 275; fresnel.py:52; deviation.py:55, 97; interference.py:117; graded.py:81-96, 107 | undecided branches decided by the ranges and covered (items 76, 89) | defect | `Round._on_cap` with no aperture returns `along.lower > 0.0`, so a point whose `along` range holds zero is called off the cap: an undecided branch taken silently. At the critical angle the tracer and `snell` refuse where a covering outcome has meaning (the ray splits, its two shares covering R in [R(θ_c⁻), 1]). The prism's second face lumps the undecided band with total reflection in one `ValueError`. `orders` drops an order whose \|mλ/d\| straddles 1 without a word. `bow_radius` negates a range that straddles zero. `graded._at` decides a wall on the nominal floats with an underived `1e-12`, `_holding` and the ground and top on `.value`; `_exit` drops a root whose range straddles 0 |
| D5 | rays.py:1-8, 197-214, 316-322; assumptions.py:46-50; diffraction.py:133-137 | rays as the wave's limit of short wavelengths, named with its criterion and model error (item 86) | defect | A11.60 lists `rays.blur` and `fresnel_number` as its enforcement, and its statement says each ray's lateral range carries the blur λL/a; `rays.trace` computes neither, and no ray on an optical table carries a blur. `blur` returns a bare `Quantity` labelled nowhere. The criterion is computed in one bench sheet (`wave_bench_sheets.py:249, 267, 287`). For graded air the criterion, the wavelength against the scale n/\|∇n\| on which the index changes, is named nowhere (section 4.5) |
| D6 | scattering.py; indices.py; simulation/datasets/optics.py:299-320 | a medium's molecules as a continuous index (item 86) | defect | no assumption names the passage. Its criterion is the molecules in a cubed wavelength, Nλ³ (air at 550 nm: about 4 × 10⁶); its model error is the extinction the discrete molecules cause, Im n = Nσλ/(4π), computed from Rayleigh's own σ (section 4.6). The index is carried as real with no such term |
| D7 | indices.py:27-41; simulation/datasets/optics.py:180-185, 201, 215-216, 253-269, 296, 320; simulation/optics.py:44-45, 160-170 | a dispersion formula carries its model error as a labelled standard uncertainty (item 72) | defect | N-BK7's Sellmeier formula carries none: it differs from SCHOTT's printed indices by up to 1.45e-5 (run) while its n_d range is 1.8e-15 wide. MgF2's accuracy is unread, and its ranges look proven. Water's 1.5e-5 and air's 1.9e-7 are floats with no convention (a bound or one σ), merged into the proven range by `widened_by` as if bounds; the tracer then drops them (`Medium.traced`), and the hot road's strata take the Edlén value without its error, so no ray carries the index's model error |
| D8 | indices.py:90-98 | the group index n − λ dn/dλ | defect | a central difference whose error is "estimated" by a second difference at half the step and added to the range as if proven (rules 1, 7). Sellmeier's and Cauchy's derivatives are closed forms (section 4.4); Tier 1's named derivative (A1.24, M₃h²/6) is unused (`operators_inventory.md`). Run: the estimate covers the true error by a factor near 3, by the asymptotic ratio of the two steps' errors (h²/6 against h²/24), with no proof |
| D9 | diffraction.py:202-219, 222-255, 258-308 | the integral over an aperture with its error | defect | floats and Python's `complex` throughout; the inputs' ranges dropped (`.value`); the error a refinement estimate plus `1e-15 * (abs(fine) + 1.0)`, placed as the radius of a `Quantity` or `Complex` as if proven (rules 1, 7, 8); a Gauss-Legendre rule of 8 typed nodes, one more quadrature beside those `operators_inventory.md` lists; `_j0` in floats to x = 25, where the terms reach 10⁹ and the rounding about 10⁻⁷ is uncounted; `round_obstacle` adds H21's proven bound to that estimate |
| D10 | diffraction.py:236, 272; functions.py:240; simulation/wave_bench.py:28-29, 165-170, 182-186, 196 | each regime's limit derived from a model error (`docs/guides/data.md`; item 72) | defect | three fixed thresholds by taste: kz ≥ 50 for Hankel's far form, J0's argument ≤ 25, the Fraunhofer phase ≤ 0.1 rad, each decided on nominal floats. Hankel's form carries the first omitted term, 1/(8kr) of the amplitude (section 4.8); the Fraunhofer passage carries its phase πF, which bounds the amplitude's error by \|e^(iφ) − 1\| ≤ φ; the 25 is a computing limit of the series, lifted by the asymptotic form (G3) |
| D11 | paraxial.py:35-42, 77-146; interference.py:172-200; diffraction.py:109-130; guides.py:71-73; indices.py:78-82; scattering.py:29-35; graded.py:1-8, 138-153 | each truncated model carries its model error (rule 7, item 72) | defect | the paraxial limit (sin θ = θ within θ³/6, A11.72) carries none on any image; `chromatic_spread` is first order and `newtons_ring` first order in t/R, both with exact closed forms (section 4.7); the edge and the slit drop Fresnel's phase term k x⁴/(8z³); Rayleigh's dipole drops the size parameter's terms; `mode_count` (V²/2) and `coherence_length` (λ²/Δλ, a convention that varies by factors 0.44 to 1 between texts) are unlabelled estimates; `cauchy_through` is a fit with no label; the module docstring of `graded` promises Verlet's error from a run at half the step, and `verlet_ray` returns none |
| D12 | rays.py:197-214, 279-284 | a traced ray ends with an event, and its power is accounted | defect | at `corners = 64` the loop stops with `ended` False and no event (run: 65 points, last event "reflected at left"); with `split`, a partial reflection below `least = 1e-3` is dropped and its power leaves the account unrecorded |
| D13 | rays.py:26, 110-113 | a hit at the start | defect | `SKIN = 1e-9` of the radius, underived: any hit nearer than 1e-9 R on any round surface is skipped, the surface left or another one. `leaving` already removes the root of the surface left, so `SKIN` serves no proven purpose and loses true hits |
| D14 | paraxial.py:132-139; scattering.py:66-74; diffraction.py:163-172; layers.py:40-42, 101 | the docstrings state the physics | defect | (a) the microscope's M = −(L/f_o)(N/f_e) is the eye relaxed, the final image at infinity; with the image at the near point the eyepiece gives 1 + N/f_e (Hecht, Optics, chapter 5, the compound microscope). (b) `scattered_pattern` returns (1 + cos²θ)/2, "over its mean", and the mean of that over the sphere is 2/3 (run: 1 at θ = 0). (c) `disc_on_axis` is "exact" within the scalar Rayleigh-Sommerfeld integral with Kirchhoff's values on the screen, a model of A11.70. (d) a stack's `t` for p-light is the ratio of the magnetic amplitudes, n₂/n₁ times Fresnel's t_p |
| D15 | rays.py:291-301; assumptions.py:87-93 | a negative index's Fresnel weights are those of \|n\| (A11.71) | defect | the weights depend on the impedance √(μ/ε); with ε and μ both negative they equal those of \|n\| only where μ = −1 (relative to the neighbour), as Veselago's slab n = −1, ε = μ = −1 has. The statement and the check need the impedance named |
| D16 | paraxial.py:42; guides.py:76-91; rays.py:325-331; graded.py:131-135; indices.py:68-73; scattering.py:29-35 | each hypothesis checked on its line | defect | the object at the focal point is refused by Tier 0's division through A0.11, with no A11.72 (run); `least_bend_radius` takes n₁ ≤ n₂ and returns a negative radius; `plate_cutoff` takes order 0; `fermat_crossing` assumes positive n; `lowest_point` assumes α > 0; Cauchy's A and the scattering n are not checked as pure numbers |
| D17 | simulation/datasets/optics.py:140-216, 233-245, 323-345, 345-460 | the historical figures with source, least count, convention, verdicts in σ (`docs/guides/data.md`) | defect | Ptolemy's two tables have constant second differences of 0.5° (water 7.5, 7, 6.5, ... 4.5; glass 6.5, 6, ... 3.5): the tables are computed, and eight values read as independent measurements overstate the evidence (section 4.9). Newton's rings and spectrum, Young's undulations, Descartes's angles and Arago's disc are `stated`, σ unknown, so every comparison with them is undecided; no record holds Fresnel's own measurements (the 1818 memoir's fringes), which the brief names. `ptolemy_fitted_index` is a float grid search returned bare. IAPWS's and Edlén's accuracies are floats without their convention; SCHOTT's melt tolerance is unread |
| D18 | simulation/wave_bench_sheets.py:74-91, 124, 360; layers.py:120-129 | a figure read from a curve is a range from the engine (A11.85) | defect | the golden-section search compares floats and assumes one maximum in its bracket unchecked; the bracket's half-width enters the figure's range as if proven. Its curves come from `airy_intensity`, floats with `math.cos`, so a ring's or a fringe's place read by it rests on floats |
| D19 | assumptions.py:1-3; simulation/optics_assumptions.py:1-2 | the registry is current and its ids free | defect | the docstring reserves A11.54 to A11.56 and A11.63 for the grid's materials and A11.64 to A11.66 for the simulation; the simulation's ids start at A11.77, and the Tier 11c audit's Sprint 11a registers A11.54 for its grid passage: two meanings for one id. A11.60's enforcing functions enforce nothing (D5); A11.70's statement calls the refinement estimate part of the method's ranges (D9) |
| D20 | simulation/optics_readings.py:73-79, 94-98; simulation/optics.py:97-99, 197-198 | the readings carry ranges | defect | headings by `math.atan2` on floats, the front's place by float interpolation, the elapsed time by float subtraction, each with no radius; `_celsius_text` rounds a typed temperature to six decimals uncounted |
| G1 | complex_numbers.py | a complex number as the disc of `mathematics_advanced.md` 2.1 | gap | the rectangle is sound (H8). Multiplication by e^(iφ) turns the rectangle, and its hull grows by up to √2 per turn (the wrapping effect); a stack's matrix product turns it at each layer. Gargantini and Henrici's disc keeps a phasor's width under rotation. The dead branch of `magnitude` (the norm is already cut at zero) and the dependence between \|z\| and a in `sqrt` widen it further |
| G2 | fresnel.py:96-97; interference.py:62-65; diffraction.py:147-152 | ranges as narrow as the mathematics allows | gap | past the critical angle \|r\| = 1 exactly (r = (a − b)/(a + b) with a real and b imaginary), and the engine's R is 2.1e-14 wide about 1; sinc and 2J1(x)/x across zero square x by interval product (upper end 1.0017 for sinc(0 ± 0.1)); the airy pattern across zero is refused by A0.11 where the function is continuous |
| G3 | functions.py:230-255 | J0 and J1 for x > 25 | gap | the airy pattern beyond about eight rings and the disc's screen far off the axis are refused; Hankel's asymptotic expansion with DLMF 10.17(iii)'s remainder bound covers them |
| G4 | paraxial.py:77-122; polarization.py:48-57 | the 2 × 2 matrices as operators | gap | four quantities or four complex numbers each, with private products; the operator type of `mathematics_advanced.md` 2.2 |
| G5 | paraxial.py:22 | the near point 0.25 m | gap | a convention (the least distance of distinct vision), to enter through `decimal()` with its source named |

### The tool's 172 findings

`docs/notes/RIGOR_AUDIT.md` lists 172 findings for `physics/electromagnetism/optics`. Ruled: 99 defects, 0 gaps, 73 false positives.

R1, bare floats (58): 17 defects, 41 false positives.

- Defects: diffraction.py 204, 209, 219, 238, 241, 242 (twice), 244, 278, 280, 308 (three times), the quadrature in
  floats (D9); guides.py:73, `mode_count` unlabelled (D11); indices.py:82, `cauchy_through` unlabelled (D11);
  layers.py:127, 129, `airy_intensity` feeding figures (D18).
- False positives: quantity arithmetic with exact integer factors or ranges, each result a `Quantity` or `Complex`:
  deviation.py 32, 62, 104; diffraction.py 117, 130, 152; fresnel.py 118, 131, 162; functions.py 75, 80, 85, 119,
  160, 220, 255; graded.py:57; guides.py:91; indices.py:87; interference.py 107, 108, 163, 169; layers.py 117, 134;
  paraxial.py 32, 42, 63, 69, 74; polarization.py:93; rays.py 38, 301; scattering.py 35, 74 (its statement is D14
  b). functions.py 165, 166, 193, 194 are float guesses checked by proven brackets (H3); 174 is a correctly rounded
  `math.sqrt` moved up by one `nextafter`. rays.py:133 reads the `Round`'s radius, a `Quantity`.

R2, tolerances (16): 4 defects, 12 false positives. Defects: diffraction.py:302, `_j0`'s float stop (D9);
functions.py:71, the refusal of a radius of 1/2 or more, which the bound r/(1 − r) does not need below 1, with no id
(D3; the functions audit's D6); functions.py:130, the absolute margin 2e-15 (the functions audit's D11, its S16 and
S17); graded.py:89, the `1e-12` (D4). False positives: deviation.py:71 and rays.py:349 (twice), loop stops of
bisections whose brackets are proven by signs; diffraction.py:66 and 91 (twice each), series stops whose remainders
are added (H7); diffraction.py:147 and interference.py:62, the reach of an alternating series (any reach at which the
terms fall from the first omitted one serves: \|x\| below √72 for sinc and √80 for 2J1(x)/x); functions.py:56, the
halving to \|r\| ≤ 1/2, the series' hypothesis (H1); functions.py:159, 161, the switch to the half angle, which holds
at any point of (0, 1).

R3, figures in code (33): 23 defects, 10 false positives. Defects: diffraction.py:191-198 (16), the typed
Gauss-Legendre nodes and weights of the float quadrature (D9); diffraction.py:216 and 249 (10.0, 50.0), panels by
taste (D9); diffraction.py:236 and 272 (50.0, 25.0), and functions.py:240 (25.0), thresholds by taste (D10, G3);
functions.py:30 (700.0), the functions audit's D6 (S12); functions.py:130 (2e-15), its D11. False positives:
diffraction.py:149 (192, 9216) and interference.py:64 (120, 5040), the series' integers; diffraction.py:158 (3.83)
and guides.py:63 (2.4), starting guesses of proven bisections (H6); diffraction.py:286 (16.0), the integer of H21's
bound; functions.py:119 (180), the degree's definition; rays.py:349 (4e-16), a loop stop; scattering.py:35 (24.0),
the formula's integer.

R4, assumption citations (45): 39 defects, 6 false positives.

- Defects, a raise on the line or the next that lacks its id (D3): complex_numbers.py 32, 74, 100, 197;
  deviation.py 41, 69, 97; diffraction.py 236, 272; fresnel.py 52, 60, 126, 144, 173; functions.py 157, 263;
  graded.py 109, 125; guides.py 38, 49, 99, 110; interference.py 44, 160, 212; layers.py 33, 60, 103; paraxial.py:30;
  rays.py 36, 56, 85, 106, 112, 146, 205, 310, 347. paraxial.py:42 cites A11.72 where Tier 0's division refuses
  through A0.11 (D16).
- False positives: diffraction.py:283 and functions.py:66 and graded.py:70 (derivations); fresnel.py:129 (past the
  critical angle T = 0 is returned, an outcome); functions.py:30 (the raise at 54 names A0.2); rays.py:105 (the
  branch's description; the raise at 107 is D3).

R5, duplicated operations (18): 16 defects, 2 false positives. Defects: functions.py's exp, sinh, cosh, sin, cos,
tan, asin, atan, atan2 (9), which `elementary_functions_audit.md` S12, S15, S17, S18 and S19 make imports;
complex_numbers.py's exp, cos, sin, sqrt (4), which belong to the Complex type of `mathematics_advanced.md` 2.1 (G1);
deviation.py:65, a bisection in place of a named root-finder (`operators_inventory.md`); graded.py:138, a Störmer-
Verlet in place of Tier 5's integrator with its error bound (D11); rays.py:291, Fresnel's equations written a second
time beside `fresnel.Coefficients` (rule 5: one law, one named function). False positives: graded.py:156, the closed
form of one field's gradient; scattering.py:29, a name match with the cross product.

R6, units (2): 2 false positives. `reduced` sends `angle.value` to `round` for the turn count alone, the range kept
in the subtraction; `grating` tests the width's exact zero.

## 3. Dimensions, vector notation and named laws

Lengths, wavelengths, frequencies and speeds are `Quantity`s checked by `require` at entry; indices, angles and
shares are pure numbers. `Complex` keeps one dimension for both parts (A11.58). `rays.py` and `graded.py` are written
in vector notation on Tier 1's `Vector` (scalar times vector, `dot`, `magnitude`); `axis_crossing` builds the line's
normal from components, a rotation by a right angle in the plane, which is fair use. The diffraction integrals drop
units with their ranges (D9). `guided_speed` and `decay_length` take `light_speed` unchecked (D16).

The named laws: Snell's law, Fresnel's equations, the critical and Brewster angles, the evanescent depth, frustrated
transmission, Sellmeier's and Cauchy's formulas, the ray equation's parabola, the thin-lens, lensmaker's and mirror
equations, Descartes's deviation, the grating equation, Malus's law, the Jones matrices, Rayleigh's cross-section,
Cherenkov's angle and the ether's fringe shift are each a named function. Fresnel's equations are written twice
(R5). The group index's derivative is a difference where the law has a closed form (D8).

## 4. The proofs the sprints rest on

### 4.1 Fresnel's coefficients with permeabilities (H10)

Write Y_j = n_j/μ_j, the admittance in units of the vacuum's, and c_j = cos θ_j. For s-light the tangential E is
continuous, E_i + E_r = E_t, and the tangential H, Y₁c₁(E_i − E_r) = Y₂c₂E_t. So r_s = (Y₁c₁ − Y₂c₂)/(Y₁c₁ + Y₂c₂)
= (μ₂n₁c₁ − μ₁n₂c₂)/(μ₂n₁c₁ + μ₁n₂c₂) and t_s = 2Y₁c₁/(Y₁c₁ + Y₂c₂). For p-light the tangential E is (E_i − E_r)c₁
= E_t c₂ and the tangential H is Y₁(E_i + E_r) = Y₂E_t, so r_p = (Y₂c₁ − Y₁c₂)/(Y₂c₁ + Y₁c₂) = (μ₁n₂c₁ −
μ₂n₁c₂)/(μ₁n₂c₁ + μ₂n₁c₂) and t_p = 2Y₁c₁/(Y₂c₁ + Y₁c₂) = 2μ₂n₁c₁/(μ₁n₂c₁ + μ₂n₁c₂). These are the code's four.

### 4.2 The absorbing medium's root (D1)

The quantity a boundary needs is q = n₂ cos θ₂ = √(n₂² − (n₁ sin θ₁)²), the normal wavenumber over k₀. In a passive
medium written with e^(−iωt), n₂ = n + iκ with n ≥ 0 and κ ≥ 0, so w = n₂² − (n₁ sin θ₁)² has Im w = 2nκ ≥ 0. The
principal root of a w with arg w in [0, π] has arg √w in [0, π/2]: Re q ≥ 0 and Im q ≥ 0, the transmitted wave
e^(ik₀qz) decays into the medium. On the negative real axis (κ = 0 past the critical angle) the principal root is
+i√\|w\|, the root `cosine_refracted` chooses. So `complex_sqrt` of w, with w a `Complex`, gives the physical root
for every passive medium, and the coefficients take q in place of n₂c₂ (and q/n₂² in place of c₂/n₂ for p-light in
the stack). A negative-index medium (A11.71) has Re q ≤ 0 with Im q ≥ 0, the other root, chosen by the bend's code.
The check on the line: Im w's range at or above zero, A11.57, a passive medium.

### 4.3 The stack's transmitted share across the critical angle (D2)

With the principal root, Re(Y_s) ≥ 0 at every angle in the range, and T = Re(Y_s)\|t\|²/Re(Y₀) lies in [0,
Re(Y_s).upper \|t\|².upper/Re(Y₀).lower] where Re(Y_s)'s range holds zero. The code's 0 is the lower end alone. The
covering range is the item 89 answer; it narrows as the angle's range shrinks.

### 4.4 The group index in closed form (D8)

From n² = 1 + Σ B_j λ²/(λ² − C_j), 2n dn/dλ = Σ B_j(2λ(λ² − C_j) − 2λ³)/(λ² − C_j)² = −2λ Σ B_j C_j/(λ² − C_j)². So
n_g = n − λ dn/dλ = n + (λ²/n) Σ B_j C_j/(λ² − C_j)². For Cauchy's n = A + B/λ², n_g = A + 3B/λ². At 589.3 nm the
110-digit n_g of N-BK7 is 1.5411606789628136; the engine's estimate is 1.541161902521237 ± 3.7e-6.

### 4.5 The ray limit (D5)

Geometrical optics is the leading term of the field's expansion in powers of 1/k (Born and Wolf, section 3.1); the
first omitted term is of relative order 1/(k ℓ), ℓ the shortest length on which the aperture or the index changes.
For an aperture of half-width a at a distance L, the diffraction angle λ/a (the first dark fringe of a slit of width a,
exactly; 1.22λ/D for a round one) spreads a ray's lateral place by λL/a, and the ratio of that blur to the aperture is
1/F, F = a²/(λL) the Fresnel number. The criterion is F, computed for each piece of a path from its wavelength, the
surface's `size()` and the piece's length; the model error is the blur λL/a on the lateral place, a labelled estimate
of order one. The expansion stops decreasing near F = 1 (Arago's disc at 1 m: F = 1.8, `docs/notes/tier_notes/tier11d.md`),
where `docs/guides/data.md` places the refusal (question 2). In graded air the scale is ℓ = n/\|∇n\|, and for n² linear in
height \|∇n\| = \|α\|/(2n): the criterion λ\|α\|/(4πn²) ≪ 1 (the eikonal's), about 10⁻¹⁰ over a hot road.

### 4.6 The continuous index and its first omitted term (D6)

N independent dipoles per unit volume, each of polarizability α, scatter forward in phase and build the index:
(n² − 1)/(n² + 2) = Nα/(3ε₀) (Lorentz and Lorenz), so the index stands for the molecules' average. The molecules'
random places scatter the rest out of the beam incoherently, each with Rayleigh's σ, so the beam's power falls as
e^(−Nσz) and its field as e^(−Nσz/2) = e^(−k₀ Im(n) z): Im n = Nσ/(2k₀) = Nσλ/(4π). That is the continuous model's
first omitted term, and `scattering.cross_section` computes σ from the same n. The criterion is Nλ³, the molecules in
a cubed wavelength (air at 550 nm: about 4 × 10⁶), which sets how far the medium averages; for air at 550 nm Im n is
near 5 × 10⁻¹³.

### 4.7 Newton's rings and the chromatic spread in closed form (D11)

The gap under a lens of radius R at distance r is t = R − √(R² − r²), exactly. Dark rings in reflected light have 2t
= mλ, so r_m² = mλR − (mλ/2)², exact for the two surfaces; the code's mλR drops the second term, a relative model
error mλ/(4R). For a thin lens 1/f = (n − 1)K, so f_C − f_F = (1/K)(1/(n_C − 1) − 1/(n_F − 1)) = f_d(n_d − 1)(n_F −
n_C)/((n_C − 1)(n_F − 1)), exact; the code's f_d/ν_d is its first order, off by the factor (n_d − 1)²/((n_C −
1)(n_F − 1)).

### 4.8 Hankel's far form (D10)

H₀⁽¹⁾(x) = √(2/(πx)) e^(i(x − π/4))(1 − i/(8x) + ...) (DLMF 10.17.5, a₁(0) = −1/8), and H₁⁽¹⁾ the same with the
phase x − 3π/4 and the first correction 3i/(8x). `line_aperture` keeps the leading term; its relative model error is
the first omitted term, 3/(8kr) for the kernel's H₁, bounded through DLMF 10.17(iii)'s remainder bound (the sprint
quotes its condition on the number of terms from the source). The same expansions with P and Q (DLMF 10.17.3) give
J0 and J1 for x > 25 (G3).

### 4.9 Ptolemy's tables (D17)

The water table's refractions 8, 15.5, 22.5, 29, 35, 40.5, 45.5, 50 have first differences 7.5, 7, 6.5, 6, 5.5, 5,
4.5 and second differences 0.5 throughout; the glass table's 7, 13.5, 19.5, 25, 30, 34.5, 38.5, 42 likewise (6.5 down
to 3.5). Each table is a quadratic in the incidence fitted to a few readings, as Smith's commentary discusses; its eight
entries carry the information of about three. A comparison with Snell's law counts the table as one quadratic, its
residuals' pattern judged against the sine law.

### 4.10 The microscope (D14 a)

The objective forms a real image L/f_o times the object beyond its back focus; the eyepiece of focal length f_e
seen with the eye relaxed (image at infinity) gives the angular magnification N/f_e, N = 0.25 m; with the image at
the near point it gives 1 + N/f_e. The code's −(L/f_o)(N/f_e) is the former.

## 5. The simulation's checks

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A11.57 | fresnel.py; simulation/optics.py through `rays.trace` | decided by the ranges at each surface | holds; undecided branches D4; ids D3 |
| A11.59 | rays.py; simulation/optics.py:225-230 | the tracer's checks; the table's axes | holds, except D4, D12, D13 |
| A11.60 | wave_bench_sheets.py:249-297 | the Fresnel number and the blur in one sheet | D5: the optical table's rays carry neither |
| A11.61 | graded.py; simulation/optics.py:152-180 | the hot road traced by strata | holds; the walls on nominal floats D4 |
| A11.62 | indices.py:35-39; datasets/optics.py:299-320 | the fitted span refused | holds; the model error D7 |
| A11.71 | rays.py:152-161; simulation/optics.py:240 | a negative index refused unless the surface allows it | holds; the statement D15 |
| A11.77 | simulation/optics.py:94-99; optics_readings.py:70-80 | the paths stand, the front moves at c/n | holds; the front's floats D20 |
| A11.78 | simulation/optics.py:36-62 | a dataset medium or a typed one labelled chosen | holds; the traced index drops the formula's error (D7) |
| A11.79 | simulation/optics.py:249-256 | overlap refused when the gap's upper end is at or below zero | holds |
| A11.80 | simulation/optics.py:152-180 | strata from Edlén's equation | the equation's error declared and carried by no ray (D7); the 7e-4 share is a ratio of 1.9e-7 to a refractivity of 2.7e-4, written on the line |
| A11.82 | simulation/wave_bench.py:53-63 | patterns kept until the bench changes | holds |
| A11.83 | simulation/wave_bench.py:28-29, 144-199 | regimes refused by fixed thresholds | D10 |
| A11.84 | simulation/wave_bench.py:103-110 | the flip's what-if flagged | holds |
| A11.85 | simulation/wave_bench_sheets.py:74-110 | golden-section maxima, the bracket's half-width as the range | D18 |
| A11.86 | simulation/optics.py:325-350 | speeds surely positive, ends on opposite sides by `fermat_crossing` | holds |
| A11.87 | simulation/wave_bench.py; wave_bench_sheets.py | a speed at or above c refused | holds |

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
6fef1932. Each refusal is written in the form `enforce("A11.n", holds, message, Error, lift=KIND)` of
`creative_mode.md` section 1. Until `enforcement.py` lands, a sprint writes the same check as a raise naming the id,
with a `# enforce: KIND` comment, so the routing sprint (Sprint 6c) converts it line for line. None touches
`quantity.py` or the shared registries beyond Tier 11d's rows.

### Sprint 1a: the absorbing medium at a boundary (D1, A11.57)

In `fresnel.py`, add `normal_index(n1, n2, theta1)` returning q = `complex_sqrt(_complex(n2) * n2 - s1 * s1)` with
s1 = n1 sin θ₁ (section 4.2); before the root, `enforce("A11.57", decide(w.im, ">=", 0) ..., "a passive medium has
Im(n²) at or above zero", ValueError, lift=PRECONDITION)`, written now as a raise naming A11.57 where Im w's upper end
is below zero. `Coefficients` uses q for n₂c₂ (s) and q/n₂² · n₁ for the p terms, with μ as before; `cosine_refracted`
stays for real media. Test: `coefficients(1, Complex(0.2, 3.0), 0.3)` runs, and at θ = 0 its r_s holds (1 −
n₂)/(1 + n₂) computed by `Complex` division; the real case's 300-angle agreement is unchanged.

### Sprint 1b: the absorbing layer (D1, A11.68)

In `layers.stack`, take each layer's and the substrate's q from Sprint 1a's `normal_index`, the phase b = k₀ d q, and
the admittances Y = q (s) and Y = q/n² (p). Test: a stack with one layer of 1.5 + 0.01i and zero thickness gives the
bare interface's r; a layer of 1.5 + 0i gives the real layer's r within both ranges.

### Sprint 2: the stack's share across the critical angle (D2, item 89)

At layers.py:105, `passing = ys.re if ys.re.lower >= 0.0 else between(Quantity(0.0), Quantity(ys.re.upper))`
(section 4.3). Test: `stack(1.5, [], 1.0, θ_c ± 1e-3, 500 nm, "s").transmittance` holds 0.1556 and 0.

### Sprint 3: the cap's rim decided (D4, A11.59)

At rays.py:126-127, return True only where `along.lower > 0.0`, False where `along.upper < 0.0` (already at 122),
and where `along` holds zero with no aperture raise naming A11.59 ("a ray meets the round surface's equator within
its ranges"), `# enforce: UNDECIDED` until Sprint 7a covers it. Test: a hemisphere without aperture hit at its equator
within the ranges raises naming A11.59.

### Sprint 4: a traced ray ends with an event, and its power is kept (D12)

In `trace`, after the inner loop, a path stopped by `corners` gets `ended = True` and the event "stopped after 64
corners"; `Path` gains `dropped`, a power summed from each partial reflection below `least`, so `power + dropped +
the split paths' powers` holds 1. Test: two facing mirrors give a last event naming the stop; a split trace through a
glass slab keeps the power account within its ranges.

### Sprint 5: the skin removed (D13, A11.59)

Delete `SKIN`; at rays.py:110-113 use `t.upper <= 0.0` to skip and `t.lower <= 0.0` to raise naming A11.59. The
surface left is handled by `leaving` (its root at zero is removed by construction). Test: two flat surfaces 1e-10 R
apart are both met; the existing lens traces are unchanged.

### Sprint 6a, 6b: the refusals with their ids (D3)

6a: complex_numbers.py, functions.py, fresnel.py, layers.py, interference.py, diffraction.py; 6b: rays.py, graded.py,
paraxial.py, deviation.py, guides.py. Each raise of D3's list gains its id in the message and a `# enforce: KIND`
comment. The kinds: HELD for a dimension (complex_numbers.py:33, `DimensionError`; functions.py:212, `DimensionError`
in place of `TypeError`), a divisor that may be zero (complex_numbers.py:75, paraxial.py:31), a value outside the
function's domain or a call with no meaning (functions.py:158; complex_numbers.py:101; interference.py:185); INPUT for
a choice outside a listed set (fresnel.py:174; functions.py:239; interference.py:45, 94, 199; layers.py:60;
rays.py:147); PRECONDITION for a model's regime (diffraction.py:237, 273; functions.py:241; deviation.py:42;
guides.py:39, 100, 111; interference.py:161, 213; fresnel.py:61, 127, 145; layers.py:34, 104); and UNDECIDED for the
undecided branches that Sprint 7 does not cover (rays.py:37, 57, 86, 107, 113, 206, 311, 348 where a range decides
them; graded.py:110, 126; functions.py:264; deviation.py:70; complex_numbers.py:197; guides.py:50). functions.py:72
goes with the functions audit's S12. paraxial.py:42 gains its own check, `1/f − 1/s` holding zero, raising A11.72
(D16). Test, one per module: each refusal's message names its id.

### Sprint 6c: the refusals through `enforce` (after creative mode C1 and C2)

Each line of 6a and 6b becomes one `enforce(...)` call with `decide(...)` where a range decides it; `TotalReflection`
follows the answer to question 1. Test: under `lifting(ledger)` a PRECONDITION refusal of 11d is
recorded and a HELD one still raises.

### Sprint 7a: the critical angle covered in the tracer (D4, item 89)

At rays.py:275, where k's range holds zero, the path splits into a reflected path whose power is
`path.power * between(share_low, 1)` and a refracted one with `path.power * between(0, 1 − share_low)`, each with the
event "at the critical angle within the ranges", share_low Fresnel's share at the angle's range end short of θ_c
(the share rises toward 1 there). Test: a ray at θ_c ± 1e-6 into the glass-to-air face gives two paths whose powers
cover 1.

### Sprint 7b: the strata's walls by the ranges (D4, A11.61)

`graded._at(y, wall)` becomes "y's range holds the wall" (the exit root's range holds the exact crossing, so the
exact y equals the wall); `_holding` and the ground and top tests read the heading by `decide(tan_theta, "<", 0)`, an
undecided heading raising A11.61; the `1e-12` goes. Test: the hot road's preset traces the same corners, and a ray
started on a wall heading level within its range raises naming A11.61.

### Sprint 7c: the prism's face, the orders, the bow (D4)

deviation.py:97 splits into total reflection (`abs(leaving).lower >= 1`, ValueError A11.73, EVENT) and the undecided
band (A11.73, UNDECIDED); `orders` returns, beside the decided orders, the orders whose \|mλ/d\| straddles 1, flagged;
`bow_radius` returns the hull of the range and its negation's positive part where D_min − π straddles zero. Test: a
prism at its total-reflection edge raises each kind; `orders(1 µm, 500 nm ± 1e-9)` flags order 2.

### Sprint 8a: a formula's model error (D7, item 72)

`Dispersion` gains `model_error`, a labelled standard uncertainty (value, convention, source text) in place of
`spread`; `__call__` returns the formula's range and `model_error(wavelength)` gives the label beside it. Water's
1.5e-5 and air's 1.9e-7 move into the dataset as decimal texts with their conventions read from IAPWS R9-97, Table 2,
and Ciddor's comparison (question 3). Test: `air()(589.3 nm)` is narrow and its model error names the Edlén equation.

### Sprint 8b: N-BK7's residual, MgF2 unread (D7)

The model error of N-BK7's formula is the residual standard deviation of the formula against SCHOTT's 20 printed
indices, with n − p degrees of freedom (`scatter_estimated`'s rule), labelled "scatter about SCHOTT's printed
indices"; MgF2's is labelled unread, and a comparison with an MgF2 index reads undecided. Test: N-BK7's model error
lies between 5e-6 and 1.5e-5.

### Sprint 8c: rays carry the index's model error (D7)

`OpticalTable._trace` traces each ray again at n ± its model error for every dataset medium and records the spread of
each corner as the path's labelled model error; the hot road's strata likewise at Edlén's ±. Test: a ray through an
N-BK7 prism carries a model error on its exit angle within a factor 2 of dD/dn times the index's model error.

### Sprint 9: the group index in closed form (D8)

`sellmeier` and `cauchy` return formulas with a `derivative`; `group_index(dispersion, wavelength)` computes n +
(λ²/n) Σ B_j C_j/(λ² − C_j)² or A + 3B/λ² (section 4.4), and the `step` argument goes. Test: N-BK7's n_g at 589.3 nm
holds 1.5411606789628136 with a width below 1e-13.

### Sprint 10a: the ray limit on every path (D5, item 86, A11.60)

`Path` gains `fresnel_numbers` and `blur`, one per piece: F = a²/(λL) with a the surface's `size()` and L the piece's
length, and the blur λL/a as a labelled estimate (order one, the first dark fringe); `trace` fills them when a
wavelength is given, and A11.60's registry row names `rays.trace`. The refusal waits on question 2. Test: a ray
through an aperture of half-width 1 mm to a screen 1 m away at 589.3 nm reads F = 1.7 and a blur of 0.59 mm.

### Sprint 10b: the eikonal's criterion in graded air (D5, item 86)

`trace_strata` returns, beside the corners, the largest λ\|α\|/(4πn²) over the strata crossed, labelled the
eikonal's criterion (section 4.5). Test: the hot road's preset reads a criterion below 1e-8.

### Sprint 11: the continuous index's model error (D6, item 86)

Register the next free A11 number after the Tier 11a audit's new ids (which begin at A11.90), "A medium's
molecules as a continuous index": criterion Nλ³, model error Im n = Nσλ/(4π) from
`scattering.cross_section` (section 4.6). `scattering.index_model_error(wavelength, n, density, king)` computes it.
Test: air from the dataset at 550 nm and 2.547e25 m⁻³ gives Im n between 4e-13 and 6e-13.

### Sprint 12a: the aperture integrals labelled (D9)

`line_aperture` and `round_obstacle` return labelled estimates in the A0.27 form, the label naming Gauss-Legendre at
two panel counts; H21's proven bound is returned beside the estimate as a proven model error, apart from it; `_j0`
goes, the integrand calling `functions.bessel_j` on the float's exact value. Test: the label names the refinement, and
the paraxial bound appears as its own term.

### Sprint 12b: the aperture integrals proven (D9, after Tier 5's quadrature with its remainder)

The panels move to the named Gauss-Legendre operator of `operators_inventory.md` with its remainder bound (the
integrand's derivatives bounded by Cauchy's estimate on a strip), on quantities; the typed nodes go. Test: Poisson's
spot on the axis by the integral holds the closed form z²/(z² + a²).

### Sprint 13a, 13b, 13c: thresholds to model errors (D10, item 72)

13a: `line_aperture` and `add_slit` carry Hankel's first omitted term 3/(8kz) as a relative model error on the field
(section 4.8) in place of the refusal below kz = 50; the refusal (PRECONDITION) stays only where the asymptotic terms
stop decreasing. 13b: `add_double_slit` carries the Fraunhofer phase πF of the far edge as a model error on the
pattern's amplitude, |e^(iφ) − 1| ≤ φ, and refuses where that bound πF reaches 1, the size of the amplitude itself
(question 6). 13c: the 25 caps go with Sprint 14. Tests: a slit at kz = 40 runs with a model error of 3/320 on the
field; a double slit at πF = 0.2 runs with that model error.

### Sprint 14: J0 and J1 past 25 (G3)

`bessel_j` for \|x\| > 25 by DLMF 10.17.3, P and Q summed while their terms fall, each remainder bounded by DLMF
10.17(iii), quoted on the line. Test: J0(30) and J1(40) hold their 110-digit values from the series.

### Sprint 15a to 15f: the truncated models' errors (D11)

15a: `newtons_ring` takes r_m² = mλR − (mλ/2)² (bright: m − 1/2), exact (section 4.7). 15b: `chromatic_spread` takes
n_d, n_F, n_C and returns f_d(n_d − 1)(n_F − n_C)/((n_C − 1)(n_F − 1)), exact. 15c: `thin_lens_image` and `System.act`
take the ray's largest angle and return θ³/6 as the paraxial model error on the slope, labelled. 15d: `edge` and `slit`
return k x_max⁴/(8z³) as the Fresnel approximation's phase error, x_max the farthest edge from the point. 15e:
`mode_count`, `coherence_length` and `cauchy_through` return labelled estimates naming their orders and conventions.
15f: `cross_section` takes the molecule's size and returns the size parameter (2πa/λ)² as Rayleigh's model error,
labelled; `verlet_ray` returns its half-step estimate as its module promises. Tests: one per function, each reading
its model error or its exact closed form against the 110-digit value.

### Sprint 16: the statements (D14, D15)

Fix the docstrings of D14 (a) to (d): the microscope's final image at infinity; `scattered_pattern` relative to the
forward value; `disc_on_axis` exact within the scalar Rayleigh-Sommerfeld integral; a stack's t for p-light the ratio
of the magnetic amplitudes. A11.71's statement and `reflected_share` name the impedance: \|n\|'s weights where μ = −1.
Test: `reflected_share` with n = −2 and μ = −1 equals that of 2; the A11.71 statement names μ.

### Sprint 17: the unchecked hypotheses (D16)

Raises naming the id, with their kinds: `least_bend_radius` (A11.76, n₁ surely above n₂, PRECONDITION),
`plate_cutoff` (A11.76, order a positive integer, INPUT), `fermat_crossing` (A11.59, n₁ and n₂ surely positive,
PRECONDITION), `lowest_point` (A11.61, α surely positive, PRECONDITION), `cauchy` and `cross_section` (`require` of a
pure number, HELD), `guided_speed` and `decay_length` (`require` of a speed, HELD). Test: each refused naming its id.

### Sprint 18a, 18b: the data (D17)

18a: IAPWS's and Edlén's accuracies as records with their conventions (Sprint 8a reads them); `ptolemy_fitted_index`
returns a labelled estimate; Ptolemy's tables gain a note of their constant second differences, and the comparison
treats each table as one quadratic (section 4.9; question 4). 18b: the reading list (`docs/project/sources/TO_READ.md`) gains
SCHOTT's statement of the Sellmeier formula's accuracy and its melt tolerance for N-BK7, Fresnel's 1818 memoir's
measured fringes, and any statement of precision by Newton and Young (DATA.md's order: their own statement, their
instrument, the scatter of repeated readings). Test: the dataset's Ptolemy rows carry the note; the fitted index is
a labelled estimate.

### Sprint 19: maxima by the ranges (D18, A11.85)

`maxima` brackets each maximum of the closed form with ranges: the derivative's sign decided at both ends of a
bracket (a difference of the closed form's ranges at two places a known step apart decides its sign where the ranges
separate), then bisection on decided signs; the curves for figures come from `airy_sum` with ranges, and
`airy_intensity` stays for drawing, labelled. Test: Newton's third dark ring read from the bench holds √(3λR −
(3λ/2)²).

### Sprint 20: the readings' ranges (D20)

Headings by `functions.atan2` on the direction's ranges, the front's time as a `Quantity`, the elapsed time as
quantity subtraction, the road's temperatures as decimal texts of the typed value. Test: a reading's heading carries
a radius.

### Sprint 21: the registry (D19)

The docstring's reservations go; A11.54 to A11.56 and A11.63 to A11.66 are released, and the coordinator gives the
Tier 11c audit's grid passage its free number (question 7); A11.60's and A11.70's rows follow Sprints 10a and 12a.
Test: `tests/test_architecture.py`'s registry check finds each 11d id once.

### Later: the disc and the unification (G1, G4, R5)

When `mathematics_advanced.md` 2.1 lands, `complex_numbers.Complex` maps to the disc type with a test that a stack of
20 quarter-wave layers reads a narrower R; the functions follow `elementary_functions_audit.md` S12, S15, S17, S18,
S19; the 2 × 2 systems follow 2.2.

## 7. For the owner

Tier 11d's mathematics is sound where it is built on ranges: the functions and their inverses, Bessel's series and
zeros, Fresnel's integrals with DLMF's remainders, Fresnel's equations derived with both permeabilities, Snell's law
and total reflection decided by the ranges, the exact parabola of graded air, the drop's and the prism's deviations
(1000 checks against 110-digit values, 0 failures). The defects are an absorbing medium that cannot run (D1), a
stack whose transmitted share is lost at the critical angle (D2), refusals without ids or one check (D3), undecided
branches taken silently or refused where a covering range has meaning (D4), the two passages from discrete to
continuous unnamed (D5, D6), the dispersion formulas' model errors missing or merged into proven ranges (D7), the
diffraction integrals in floats with estimates posing as ranges (D9), fixed thresholds in place of model errors
(D10), first-order forms where exact ones exist (D11), and data whose σ is unknown or whose entries are computed
(D17).

Seven questions.

1. Total internal reflection. `snell` raises `TotalReflection`, an outcome of the physics, through the refusal
   machinery. Options: (a) keep the exception, routed through `enforce` as kind EVENT; (b) return a typed outcome
   ("reflected wholly") with no exception. Recommended: (b), since creative mode should never lift a physical
   outcome, with the tracer and the readings reading the outcome.
2. The ray limit's refusal. Every ray will carry its Fresnel number and blur (Sprint 10a). Options: (a) refuse rays
   where F < 1, where the expansion in 1/F stops decreasing; (b) never refuse, the blur shown as a model error on the
   table. Recommended: (a) as kind PRECONDITION, so creative mode records a ray below F = 1 and draws it with its
   blur, and our universe sends that table to the wave bench.
3. The conventions of IAPWS's 1.5e-5 and Edlén's 1.9e-7. Read as bounds today, merged into proven ranges.
   Recommended: read IAPWS R9-97's Table 2 and Ciddor (1996) for whether each is a standard uncertainty or a bound,
   enter each as a labelled model error with that convention, and combine it in quadrature in every comparison
   (Sprint 8a).
4. Ptolemy's tables. Their constant second differences show computed entries. Options: (a) keep eight comparisons
   with Smith's half degree; (b) one comparison per table, the table's quadratic against Snell's law at the
   incidences Ptolemy is thought to have measured, with Smith's half degree. Recommended: (b), with the lesson telling
   the arithmetic of the table, a historical finding worth showing.
5. Plotted curves in floats. `airy_intensity` and the bench's samples are floats for drawing. Recommended: allow them
   as drawing only, under a named label type that no figure, reading or comparison accepts (Sprint 19), so every
   figure stays a range.
6. The Fraunhofer and Hankel regimes (D10). Recommended: each carried as a model error on the pattern (Sprints 13a,
   13b), the refusal only where the expansion's terms stop decreasing (πF near 1 rad, kz near the size where Hankel's
   terms grow), with creative mode recording a pattern outside its regime.
7. The id A11.54. Tier 11d's docstring reserves A11.54 to A11.56 for the grid's materials and the Tier 11c audit's
   Sprint 11a registers A11.54 for the grid as a field. Recommended: the Tier 11c passage takes A11.54 as planned;
   Tier 11d's reservations are released (Sprint 21) and the grid's materials, when built, take the next free numbers
   after the Tier 11a audit's new ids.
