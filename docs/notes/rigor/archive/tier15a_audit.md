# Tier 15a's clocks in gravity: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tiers 15a to 15d). It audits the branch `wip/tier15a` at 5ee98845: `physics/relativity/general/` (`metric.py`,
`clocks.py`, `schwarzschild.py`, `assumptions.py`), the presets `simulation/presets/tier15a.py` with their two
explainers, the dataset `simulation/datasets/gravity_clocks.py` and the rows of `simulation/datasets/relativity.py`
the presets read (Ashby 2003), the tests `tests/test_tier15a_*.py` and the lesson `docs/notes/tier_notes/tier15a.md`.
`Quantity` belongs to the Tier 0 audit, `Vector` to the Tier 1 audit, Tier 5's constants (`EARTH_GM`, `EARTH_J2`,
`SIDEREAL_RATES`) to the Tier 5 audits, and the proper time and 4-vectors 15a builds on to `docs/notes/rigor/tier13b_audit.md`.

The branch stands 320 commits behind `main`: `enforcement.py` is on neither, so the refusals below are written in the
form the 13b audit gives for the wait (a raise naming the id, with a `# enforce: KIND` comment), and Sprint 0 merges
`main` first. Line numbers are those of 5ee98845.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals name their assumption on the line of the check
and in the `enforce` form (items 81, 88); whether each comparison decides by the ranges (item 76) and what it does with
an undecided branch (item 89); whether its dimensions are checked; whether the law it computes is a named function;
whether a truncated model carries its model error (`docs/guides/data.md`, "A model's own error", item 72); whether each
tolerance names its derivation; and whether each measured figure is a dataset record with source, uncertainty and
convention.

The runs, each against the same quantity worked to 60 digits in `decimal` at the input range's two ends and midpoint:

- `rate_at_rest` at 400 potentials with |Φ|/c² from 10⁻¹² to 0.49, both signs, radii 0, 10⁻¹² and 10⁻⁶ of the value:
  3600 checks, 0 failures.
- `rate_truncation` against |√(1 + 2u) − (1 + u)| at 400 potentials: 1200 checks, 0 failures.
- `clock_rate_ratio_bound` and `clock_rate_ratio` at 397 pairs (u₁ in (−0.45, 0.45), |Δu| from 10⁻¹⁵ to 0.3): the
  exact ratio within the bound of 1 + Δu, and within the bound of the returned range: 794 checks, 0 failures. The
  bound exceeds the true remainder by a median factor of 1.9 × 10⁸ (G2).
- The tower's shift with G M at its three points: 3 checks, 0 failures. Its range is 0.34 % of itself wide (G1).
- `schwarzschild_rate` at 200 radii from 10⁻² m to 10⁷ m with the Earth's G M: 600 checks, 0 failures. A radius whose
  range holds r_s raises Tier 0's IndeterminateError with no id (D4).
- `proper_time_along` for a clock rising at 8 km/s for 800 s, at 2 to 1024 panels, with the proven bound and with the
  estimate: 42 checks, 0 failures. A clock whose speed 3 × 10⁷ |sin(16πt/T)| vanishes on every node of both grids:
  the estimate's range [999.999999304, 999.999999305] s against a true 997.49 s, 1 failure (D2).
- Both presets run to their stops. The GPS scene's satellite ends the day at 361 261 km from the Earth's centre
  (D7). The flat row of the tower reads 0 ± 1.7 × 10⁻¹⁵, least separation 6.64σ (D8).
- `tools/rigor_audit.py` (main's copy, run over the branch and deleted): 18 findings in the engine package (R1 6, R3
  2, R4 9, R5 1) and 2 in the presets (R4). Their readings are in section 2's last part.

In all, 6239 enclosure checks with 1 failure, on the path labelled an estimate.

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken), gap (the result holds and is wider than it need be, or a piece the theory or the brief asks for is
missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | metric.py:19-29 | Φ = −G M / r of a point mass (A15a.2) | holds | quantity arithmetic, outward rounded; G M and r required by dimension; r refused unless its range lies above zero, the id in the message |
| H2 | metric.py:32-41 | Φ/c² refused unless its range lies inside (−1/2, 1/2) (A15a.1) | holds | the refusal takes the conservative side: any member outside refuses; c is Tier 13b's exact integer |
| H3 | metric.py:44-50 | g_tt = −(1 + 2u), g_xx = 1 − 2u for the given u | holds | quantity arithmetic; the tool's R1 row on line 50 is a false reading (u is a `Quantity`); the components are exact for the stated metric, whose own truncation is D3 |
| H4 | clocks.py:24-27 | dτ/dt = √(1 + 2Φ/c²) at rest | holds | 3600 checks, 0 failures |
| H5 | clocks.py:30-53 | \|√(1 + 2u) − (1 + u)\| ≤ (u²/2)(1 − 2\|u\|)^(−3/2) (A15a.3) | holds | Taylor's remainder with \|f''(ξ)\| = (1 + 2ξ)^(−3/2) ≤ (1 − 2\|u\|)^(−3/2) for ξ between 0 and u; 1200 checks, 0 failures; the bound is a bare float rounded to nearest (D1) |
| H6 | clocks.py:73-85 | the ratio's remainder bound (A15a.3) | holds | derived in section 4.2 from the two rates' remainders; 794 checks, 0 failures; loose (G2), a bare float (D1) |
| H7 | clocks.py:56-70 | the first-order shift (Φ₂ − Φ₁)/c² and ratio 1 + shift | holds | quantity arithmetic; the shift is kept apart from the 1 that would round it, as the docstring says; 3 checks at the tower, 0 failures; wide (G1) |
| H8 | clocks.py:102-129 | \|τ − S\| ≤ (2/9)(t₁ − t₀) h² M given \|f''\| ≤ M (A15a.4) | holds | Simpson as (2/3) midpoint + (1/3) trapezoid on the doubled step, section 4.3; 21 checks, 0 failures; M is the caller's claim (G4) |
| H9 | schwarzschild.py:15-31 | r_s = 2 G M/c², √(1 − r_s/r) | holds | 600 checks, 0 failures; the refusal decides on the wrong end (D4); the claim that it is the weak-field rate is D3 |
| H10 | presets/tier15a.py:95-121; notes, "The presets" | the GPS decomposition: height 5.28378 × 10⁻¹⁰, speed 8.34845 × 10⁻¹¹, the ground's turning 1.2034 × 10⁻¹², net 4.46096 × 10⁻¹⁰ | holds | each reworked to 60 digits from G M, a₀, a₁ and ω_E; 45.652 − 7.213 + 0.104 = 38.543 μs a day; the constant integrand makes M = 0 a theorem for a circular orbit and a clock on a turning equator |
| H11 | presets/tier15a.py:56-79 | the tower's two-way prediction 2 G M h/(R(R + h)c²) = 4.9169 × 10⁻¹⁵ | holds | against the 4.92 × 10⁻¹⁵ the secondary sources print for the paper's own prediction; least separation 0.38σ from (5.13 ± 0.51) × 10⁻¹⁵ |
| D1 | clocks.py:37, 84-85 | the truncation bounds are proven | defect | both are bare floats from `**` rounded to nearest, so the last place of a bound can fall below the formula's value (rule 1; the tool's two true R1 rows) |
| D2 | clocks.py:130-134 | without M, "Richardson's estimate, an estimate and not a bound" | defect | the estimate is returned as a `Quantity` built by `between`, the type of a proven enclosure; nothing downstream can tell it from one. The aliased clock's range misses the true τ by 2.5 s (rule 1) |
| D3 | metric.py:1-8; schwarzschild.py:1-8; notes, "The weak-field metric" and "The exact form beside the weak field"; test_tier15a_clocks.py, the last test | the weak-field metric as a truncation in Φ/c², with its first omitted term (item 72) | defect | the notes write the metric in isotropic coordinates, where the exact Schwarzschild field is g_tt = −(1 + 2u + 2u² + O(u³)) and g_xx = 1 − 2u + (3/2)u² + O(u³) (section 4.1); neither omitted term is carried. `schwarzschild.py` calls √(1 − r_s/r) and √(1 + 2u) "the same function of r", true only with r the areal radius, a different coordinate. In isotropic r the exact static rate is (1 + u/2)/(1 − u/2) = 1 + u + u²/2 + ..., against √(1 + 2u) = 1 + u − u²/2 + ...: they differ by u², and at u = −0.4, which A15a.1 admits, by 49 %. The test asserting the two agree within 1e-15 compares a formula with itself, and 1e-15 is underived |
| D4 | schwarzschild.py:29-31 | a static clock refused inside r_s (A15a.1) | defect | the check refuses only when the whole range of r_s/r lies at or above 1; a range that holds 1 passes, and `sqrt` raises Tier 0's IndeterminateError with no id (item 76: refuse unless the range lies surely below 1) |
| D5 | metric.py:27-28, 39-40; clocks.py:51-52, 82-83, 119-120, 126-127; schwarzschild.py:29-30 | each refusal names its id and goes through `enforce` (items 81, 88) | defect | seven bare `raise ValueError` lines; each message names its id, none is in the `enforce` form or names its kind |
| D6 | metric.py:19-29 (A15a.2); presets/tier15a.py:56-79, 95-121 | the source's model error (item 72) | defect | the Earth as a point mass leaves out its J2 and its turning, which Tier 5 already carries (`EARTH_J2`, `OBLATENESS`, A5.46; `SIDEREAL_RATES`, A5.45). At Harvard (42.4° N) normal gravity is 9.8038 m/s² against G M/R² = 9.8203, so the tower's prediction carries a 0.17 % model error, 8.3 × 10⁻¹⁸ both ways, outside its range (the range holds 2 × 1.5 × 10⁻¹⁸ of truncation and 1.97 × 10⁻¹⁷ of the G M dependency, G1). At the equator the left-out quadrupole is Ashby's 3.764 × 10⁻¹³, the whole of the GPS row's gap, which the notes name and the range leaves out |
| D7 | presets/tier15a.py:82-92 | "a GPS satellite's clock on its circular orbit" | defect | the satellite starts at (0, a₀) with velocity (0, √(G M/a₀)), along its own radius, and with `NO_ACCELERATION` the planet does not pull it: it flies straight out and ends the day at 361 261 km. The 13b clock reads only \|v\|, so the "speed alone" figure is right, and the world on the screen is no orbit |
| D8 | presets/tier15a.py:65; notes, "The question" and "The presets"; explainer POUND_REBKA_1960.md:21, 23; test_tier15a_trigger.py:5, test_tier15a_presets.py docstring | the flat clocks' shift and its distance from the data | defect | τ_top/τ_bottom − 1 cancels two ranges near 1 and returns 0 ± 1.7 × 10⁻¹⁵, a third of the measured shift; the verdict's least separation is 6.64σ, while the notes, the explainer and the tests write 10.1σ, the nominal separation, and 0.42σ for the weak field, whose least is 0.38σ. Figures in prose not read from the run |
| D9 | simulation/ (no 15a code); presets/tier15a.py:56-121 | every choice a Scene call; worlds first (owner's directives, item 69) | defect | the scene has no weak-field clock: its clocks are 13b's, set by speed alone, and every 15a figure is computed inside an evidence function beside the run. No Scene call or sandbox control turns gravity's clock rate on, and no reading shows A15a.1 to A15a.4 failing in a run |
| D10 | datasets/gravity_clocks.py:18-68; presets/tier15a.py:32; test_tier15a_clocks.py:11, test_tier15a_trigger.py:16-17; datasets/relativity.py:266-301 | measured figures with source, least count and convention (`docs/guides/data.md`) | defect | Pound and Rebka's figures come through two secondary sources, the page unread; the ± convention of each is assumed "standard". The 1960 ratio 1.05 ± 0.10 is the same measurement as (5.13 ± 0.51) × 10⁻¹⁵ divided by the printed prediction, entered and judged twice. Pound and Snider's systematic limit 0.010 is left out of σ. The tower's 22.5 m has no least count, and the 75 ft (22.86 m) of the 1965 abstract, 1.6 % longer, stands in a note unresolved. The preset and two tests write 22.5 and (5.13, 0.51) as literals in place of reading the record. Ashby's a₀ = 2.656175 × 10⁷ m is `stated` with no least count (half its last digit is 25 m); a₁ and ω_E are WGS-84's defining values, exact, and the records leave that unstated |
| D11 | presets/tier15a.py:77-78, 117-121 | each evidence row compares a 15a prediction with a measurement | defect | the two ratio rows set the exact 1 beside measured-over-predicted ratios whose "predicted" is the authors' g h/c², so 15a computes nothing in them. Ashby's −4.4647 × 10⁻¹⁰ is a prediction and no measurement: the two GPS rows set predictions beside a prediction and return "undecided"; the 13b row sets a partial term (the speed alone, of the other sign) beside the total |
| D12 | assumptions.py:13-68; notes, "Assumptions" | each id registered, enforced or stated unenforceable, tested | defect | A15a.3 has no enforcing line and its entry does not say why (a bound carried, no refusal possible); its statement says the bound stands "beside each value", while `clock_rate_shift` and `clock_rate_ratio` return none and the caller must fold it in. A15a.1's title, the weak field, is also the domain of the exact Schwarzschild rate (r > r_s), which is not a weak-field condition. Seven lines cite an id with no check on them (the tool's R4 rows on metric.py:15-16, clocks.py:20-21, 124, 131, 140 and presets 36, 69). The point source's model error (D6) and the metric's coordinates (D3) are assumptions with no id |
| D13 | test_tier15a_metric.py (g_tt + 0.2 < 1e-15; 1e-12 relative; 1e-9 relative); test_tier15a_clocks.py (< 0.01e-15; < 1e-9 twice; 1.01 ×; ≤ 1e-15); test_tier15a_presets.py (< 1e-19; ≥ 2 × 1.4e-18; < 0.01; < 0.001; < 0.1e-13) | every tolerance derived (rule 8) | defect | thirteen tolerances with no derivation on their lines; the 1.01 factor on the curvature bound stands for the rounding of a bound computed in floats. `test_a_falling_clock_...` moves its clock upward at a constant velocity: it neither falls nor follows a geodesic |
| G1 | clocks.py:56-63; presets/tier15a.py:66-70 | the shift's range | gap | Φ_top and Φ_bottom each carry G M's 3σ range, and their difference forgets that the two share it: the tower's shift is 0.34 % wide (8.4 × 10⁻¹⁸ of 2.458 × 10⁻¹⁵). G M (r₂ − r₁)/(r₁ r₂ c²), a named potential difference, is 6 × 10⁻⁹ wide, 5.7 × 10⁵ times narrower |
| G2 | clocks.py:73-85 | the ratio's remainder bound | gap | the bound's 2m² term takes \|Δu\| ≤ 2m; at the tower it states 1.45 × 10⁻¹⁸ against a true remainder of 3.42 × 10⁻²⁴. Section 4.2 gives \|Δu\| m (1 + k(1 + m/2))/√(1 − 2m), which states 3.42 × 10⁻²⁴ |
| G3 | the brief; notes, "The presets" | GPS's corrections, each a named function with its model error | gap | the gravitational and the velocity terms exist only inside `proper_time_along`; there is no named function for either, for the Sagnac delay 2ω · A/c² (the notes say rightly that it acts on signals and not on rates, and it is still a correction the brief names), for the eccentricity's periodic term 2√(G M a) e sin E/c² (23 ns at e = 0.01, 2.7 × 10⁻¹³ of a day's mean when a day is not a whole count of orbits) or for the geoid potential (Ashby's equation 18) |
| G4 | clocks.py:94-134 | the path integral proven without a caller's M | gap | the proven path rests on M, which the engine cannot check; a panel-by-panel enclosure, Σ hᵢ f([tᵢ, tᵢ₊₁]) with the integrand evaluated on each panel's range, is proven from the motion alone at first order, and covers the aliased clock. `_simpson` duplicates Tier 10's (the tool's R5 row): one named integral operator after Tier 5's calculus sprints |
| G5 | the brief; presets/tier15a.py:129-149 | the tier's worlds (item 69) | gap | two presets. The data the repository already holds give more: NTS-2's measured +442.5 × 10⁻¹² at 4.2 Earth radii (datasets/relativity.py, Buisson et al. 1978 to read), Hafele and Keating's gravitational part; Gravity Probe A (Vessot et al. 1980) needs a record. No sweep of height, no breakdown near u → −1/2 (a neutron star's surface clock), no alternate universe (g_tt = −(1 + 2αΦ/c²) with α ≠ 1, the equivalence principle bent) |
| G6 | clocks.py:56-85, 137-143 | dimensions at entry | gap | `clock_rate_shift`, `clock_rate_ratio`, `clock_rate_ratio_bound` and `_ratio` do not require a potential; a velocity of the wrong dimension in `motion` raises from Tier 0 without an id |
| G7 | metric.py, A15a.2 | the idealizations named with their sizes | gap | a static field: the Earth turns, and its gravitomagnetic term on a ground clock is of order 10⁻²¹ (an order estimate, to be computed); the Sun's and the Moon's potentials: their common part cancels between two clocks, the tidal part over the tower is below 10⁻²¹, and their periodic terms on a GPS clock are to be sized from Ashby's section on secondary effects when read; the orbit's speed √(G M/a) is Newton's, its relativistic correction of relative order u, 3 × 10⁻²⁰ of the rate |

### The tool's 20 findings

| rule | rows | reading |
|---|---|---|
| R1 | clocks.py:37, 85 | true: D1 |
| R1 | metric.py:50; clocks.py:70, 99; schwarzschild.py:20 | false: each is `Quantity` arithmetic |
| R3 | clocks.py:20 (`PANELS = 256`) | a count chosen as a setting and no figure: its comment states this, and the default goes with G4 |
| R3 | clocks.py:131 (`1.0 / 15.0`) | Richardson's 2⁴ − 1 for Simpson's order 4: the comment names it and goes with D2 |
| R4 | assumptions.py:39 (A15a.3) | true: D12 |
| R4 | assumptions.py:55 (A15a.4) | the check exists (clocks.py:119-120, the id in the message); the tool reads a `# A15a.4` on the line: Sprint 5 writes it |
| R4 | metric.py:15-16; clocks.py:20-21, 124, 131, 140; presets/tier15a.py:36, 69 | lines that cite an id with no check: D12 |
| R5 | clocks.py:94 | `_simpson` beside Tier 10's: G4 |

## 3. Dimensions, vector notation and named laws

Every engine function takes and returns `Quantity` values with dimensions, and `POTENTIAL` and `CURVATURE` are named
dimensions; G6 lists the entries left unchecked. The path integral reads a place and a velocity as `Vector`s and uses
`magnitude` and `dot`, so the integrand is written in vector notation and holds for any count of axes. The named laws
are the potential, the metric's components, the rate at rest, the first-order shift and ratio with their bounds, the
Schwarzschild radius and rate, and the proper time along a path. Missing as named laws: the potential difference
(G1), the geoid potential and GPS's terms (G3), the metric's model error and the coordinate map between isotropic and
areal radii (D3).

## 4. The proofs the sprints rest on

### 4.1 The weak field's first omitted terms (D3)

Schwarzschild's field in isotropic coordinates, with k = G M/c² and u = −k/r:

    g_tt = −((1 − k/2r)/(1 + k/2r))²,   g_xx = (1 + k/2r)⁴.

With x = k/2r = −u/2, (1 − x)/(1 + x) = 1 − 2x + 2x² − 2x³ + ..., so (1 − x)²/(1 + x)² = 1 − 4x + 8x² − ... =
1 + 2u + 2u² + O(u³), and (1 + x)⁴ = 1 + 4x + 6x² + ... = 1 − 2u + (3/2)u² + O(u³). The weak-field metric keeps the
first two terms of each, and its first omitted terms are 2u² in g_tt and (3/2)u² in g_xx. The static clock's exact
rate in isotropic r is (1 − x)/(1 + x) = 1 + u + u²/2 + O(u³); the weak-field metric's √(1 + 2u) is 1 + u − u²/2 +
O(u³); their difference is u² + O(u³). Both series converge for |x| < 1, that is |u| < 2, and their terms stop
decreasing as |u| nears 1, past A15a.1's 1/2; A15a.1 stays the refusal, as the edge where √(1 + 2u) has no value.

In areal coordinates, r_areal = r (1 + x)², the exact static rate is √(1 − 2k/r_areal), and the two rates are one
function of r_areal. For the Earth the radii differ by k ≈ 4.4 mm, and the two readings of the rate differ by u² =
4.8 × 10⁻¹⁹ at the surface, 3.4 × 10⁻²⁴ on the tower's shift (2u Δu), 4.6 × 10⁻¹⁹ on the GPS net: far below every σ,
and still to be carried and named.

### 4.2 The ratio's remainder (G2)

Write each rate as rᵢ = 1 + uᵢ + Rᵢ, |uᵢ| ≤ m, k = (1 − 2m)^(−3/2). Then r₂/r₁ − (1 + Δu) = (R₂ − R₁ − Δu u₁ −
Δu R₁)/r₁. The branch bounds the numerator by m²k + 2m² + m³k with |Δu| ≤ 2m, and the formula of clocks.py:78 is
that sum over r₁ ≥ √(1 − 2m): correct. A bound that keeps |Δu|: R(s) = √(1 + 2s) − (1 + s) has R'(s) = (1 + 2s)^(−1/2)
− 1, and by the mean value theorem on (1 + 2s)^(−1/2), whose slope is −(1 + 2s)^(−3/2), |R'(s)| ≤ |s| k ≤ m k for
|s| ≤ m. So |R₂ − R₁| ≤ |Δu| m k, |Δu u₁| ≤ |Δu| m, |Δu R₁| ≤ |Δu| m² k/2, and

    |r₂/r₁ − (1 + Δu)| ≤ |Δu| m (1 + k (1 + m/2)) / √(1 − 2m).

At the tower: 2.4584 × 10⁻¹⁵ × 6.961 × 10⁻¹⁰ × 2.0000 = 3.42 × 10⁻²⁴, the true remainder to three figures.

### 4.3 Simpson's rule from the midpoint and trapezoid rules (H8)

On a pair of panels of width h, with H = 2h: (h/3)(f₀ + 4f₁ + f₂) = (2/3)(H f₁) + (1/3)(H/2)(f₀ + f₂). The midpoint
rule's error on [a, b] is at most (b − a)H²M/24 and the trapezoid rule's (b − a)H²M/12 for |f''| ≤ M, so Simpson's is
at most (2/3)/24 + (1/3)/12 = 1/18 of (b − a)H²M, which is (2/9)(b − a)h²M. The branch's bound and its proof in the
notes are correct. The rounding of the sum is carried by the quantity arithmetic of `_simpson`.

### 4.4 The model errors of the Earth's shape and turning (D6)

Tier 5's degree-2 potential with the planet's turning, in the frame that turns with it:
Φ = −(G M/r)[1 − J₂ (a_E/r)² P₂(sin φ)] − ½ ω² r² cos² φ (Heiskanen and Moritz, Physical Geodesy, 1967, section 2-9;
A5.45, A5.46). Its difference from −G M/r at a clock's place is the model error of A15a.2, computed and not
estimated. At the equator the J₂ term is −G M J₂/(2 a₁ c²) = −3.764 × 10⁻¹³ (Ashby's equation 18), the rotation's
−ω² a₁²/(2c²) = −1.203 × 10⁻¹², and the sum reproduces Ashby's Φ₀/c² = −6.96927 × 10⁻¹⁰. Over the tower the
difference of the vertical gradients, normal gravity 9.8038 m/s² at 42.4° N (GRS 80's formula, Moritz, Journal of
Geodesy 74, 128, 2000) against G M/R² = 9.8203 m/s², is 0.17 % of the shift, 8.3 × 10⁻¹⁸ both ways.

## 5. The simulation's checks

The presets' build functions call the Scene's public methods (the test checks it) and both runs end with every
event validated. The simulation layer does not yet hold 15a's physics (D9): the clocks the scene integrates are 13b's
dτ = dt/γ, no Scene call sets a clock's potential, and the Assumptions panel shows no 15a id. A15a.1 to A15a.4 are
enforced only in the engine functions the evidence calls. The GPS world is wrong on screen (D7). The tower's flat row
loses its digits to a cancellation that a difference of proper times avoids (D8).

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, lands on `wip/tier15a` with a test that would have caught the defect,
and is committed and pushed at its end. Each new or changed refusal is written in the form `enforce("A15a.n", holds,
message, Error, lift=KIND)` of `creative_mode.md` section 1; until `enforcement.py` reaches `main`, it is written as a
raise naming the id in its message with a `# enforce: KIND` comment on its line, and Sprint 5b routes each one. None
touches `quantity.py`; Sprints 9 and 17 touch shared files (`simulation/data.py`, `simulation/scene.py`) and wait
for their owners' slots.

### Sprint 0: main into the branch

Merge `origin/main` into `wip/tier15a` (320 commits behind); resolve the generated tables by re-running their scripts;
run `tests/test_tier15a_*.py`, `tests/test_architecture.py` and `tests/test_style.py`.

### Sprint 1: the bounds as proven quantities (D1)

`rate_truncation` and `clock_rate_ratio_bound` compute in `Quantity` arithmetic (outward rounded) and return a
dimensionless `Quantity` whose upper end is the bound. Test: at 50 values of m in (10⁻¹², 0.45), the returned upper end
is at least the formula worked to 60 digits.

### Sprint 2: the tight ratio bound, carried in the shift (G2, D12)

`clock_rate_ratio_bound` returns |Δu| m (1 + k(1 + m/2))/√(1 − 2m) (section 4.2, the proof in its docstring);
`clock_rate_shift` and `clock_rate_ratio` return their first-order value with that bound folded into the range, a
proven remainder of the square root's expansion. Test: at the tower the bound is below 10⁻²³ and the range holds the
exact √(1 + 2u₂)/√(1 + 2u₁) − 1 worked to 60 digits; the 397 random pairs of section 1 hold.

### Sprint 3: the potential difference without the dependency (G1)

`potential_difference(gm, r_1, r_2) = gm (r_2 − r_1)/(r_1 r_2)`, named in `metric.py` (A15a.2); `clock_rate_shift`
takes it when both places share one source; the preset uses it. Test: the tower's shift has a relative width below
10⁻⁸ and holds the 60-digit value at G M's two ends.

### Sprint 4: Schwarzschild's refusal on the right end (D4)

`schwarzschild_rate` refuses unless (r_s/r).upper < 1: `raise ValueError(... (A15a.1))  # enforce: HELD` (the square
root has no value past it). Test: r = r_s ± 10⁻³ r_s raises ValueError naming A15a.1.

### Sprint 5: the ids on the refusals (D5)

Each of the seven raises carries `# A15a.n` and `# enforce: KIND` on its line: metric.py:27 HELD (a division by a range
holding zero), :39 HELD (no square root past it), clocks.py:51 and :82 HELD (the bound has no value), :119 INPUT (an odd
count of panels), :126 INPUT (a negative bound on a magnitude), schwarzschild.py:29 HELD. Test: each refusal's message
names its id (one parametrized test). Sprint 5b, once `enforcement.py` is on `main`: each line becomes one `enforce`
call of its kind.

### Sprint 6: the estimate labelled (D2)

Without M, `proper_time_along` returns a labelled estimate (Tier 12's `Estimate` type, or the sweep's labelled type
when it lands) holding the extrapolated sum, its size and the label "Richardson's estimate, (fine − coarse)/15", which states no bound; it is not a `Quantity`. Test: the aliased clock of section 1 returns no `Quantity`; its label names Richardson.

### Sprint 7: a proven enclosure without M (G4, item 89)

`proper_time_along` with `motion` able to take a time range: each panel's integrand evaluated on [tᵢ, tᵢ₊₁] and the
sum of hᵢ times each range, a proven enclosure at first order; this becomes the default when no M is given, and the
estimate of Sprint 6 stays as a reading beside it. Test: the rising clock and the aliased clock are each held against
60 digits at 16 and 256 panels.

### Sprint 8a: the metric's model error (D3, item 72)

`metric_model_error(phi)` returns the first omitted terms of section 4.1, 2u² for g_tt and (3/2)u² for g_xx, as a
labelled standard uncertainty; `rate_at_rest` and the path integrand carry u² beside their ranges. A new id, A15a.5
(the metric is the isotropic weak field, first order in Φ/c², its next term carried), registered and tested. Test: at
u = −0.1, the isotropic exact rate (1 + u/2)/(1 − u/2) lies within √(1 + 2u) ± (u² + the u³ term's bound).

### Sprint 8b: the coordinates named (D3)

`areal_radius(gm, r_isotropic) = r (1 + k/2r)²`, named; `schwarzschild_rate` states that it takes the areal radius;
the notes and `schwarzschild.py`'s docstring say which radius each formula takes. The last test of
`test_tier15a_clocks.py` compares the exact rate at the areal radius with the weak rate at the isotropic radius, its
tolerance the bound of section 4.1. Test: at u = −0.4 the two readings at one coordinate differ by about 49 %, and after
the map they agree within the bound.

### Sprint 9: the model error in the comparison (item 72, shared)

After the coordinator's decision 3 below: `compare` takes a labelled model error and combines it with σ in quadrature
(`docs/guides/data.md`). Tier 15a's evidence rows pass theirs. Test: a prediction 3.5σ from a measurement with a model error of
σ agrees.

### Sprint 10: the Earth's shape and turning (D6)

`geoid_potential(gm, j2, a_e, omega, r, latitude)`, section 4.4's formula, named in `metric.py`, reading Tier 5's
`EARTH_J2`, `OBLATENESS` and `SIDEREAL_RATES`; a new id A15a.6 (the point source, with the geoid's terms as its
computed model error). The tower's row carries the difference at Harvard's latitude (a dataset record with its source)
as model error. Test: the equator's Φ₀/c² is Ashby's −6.96927 × 10⁻¹⁰ within half its last printed digit.

### Sprint 11: GPS against the geoid (D6, D11)

The GPS evidence's ground clock stands on the geoid by `geoid_potential`; the row becomes a check and gives no verdict: the
15a net with its model error holds Ashby's −4.4647 × 10⁻¹⁰ ± 5 × 10⁻¹⁵ (half the last printed digit). The 13b row
names itself the speed's term and is set beside Ashby's own speed term, G M/(2 a₀ c²). Test: the check passes; the
range is below 10⁻¹⁴ wide.

### Sprint 12: GPS's terms named (G3)

In `clocks.py`: `gravitational_rate_term(phi_1, phi_2)`, `velocity_rate_term(v)` = −v²/(2c²) with the next term
(3/8)β⁴ carried, `sagnac_delay(omega, r_from, r_to)` = (ω · (r_from × r_to))/c² with its next order (|v|/c) Δt carried
(three axes, vector operations), `eccentricity_term(gm, a, e, anomaly)` = 2√(G M a) e sin E/c². Test: Ashby's equation
(35)'s two terms from the first two; the Sagnac delay of a receiver at the equator and a satellite at 55° worked to 60
digits.

### Sprint 13: the GPS world (D7)

The satellite starts at (0, a₀) with velocity (√(G M/a₀), 0) and is pulled by the planet (a test body that falls; no
`NO_ACCELERATION`). Test: after one day its distance from the centre is a₀ within the integrator's stated bound and
it has turned 2.0055 orbits within that bound.

### Sprint 14: the tower's flat row and the prose (D8)

The flat row computes (τ_top − τ_bottom)/τ_bottom, 0 with no cancellation; the notes, the explainer and the tests'
docstrings give the least and nominal separations as read from the run (6.64σ and 10.1σ before this sprint, the new
least after it). Test: the flat row's range radius is below 10⁻²⁰ and its least separation is above 10σ.

### Sprint 15: the data (D10, D11)

A reading sprint with web access (item 98 (5)): Pound and Rebka (Phys. Rev. Lett. 4, 337, 1960) and Pound and Snider
(Phys. Rev. 140, B788, 1965) read from the page: each ±'s convention, the height and its least count (22.5 m or 75 ft),
the printed prediction 4.92 × 10⁻¹⁵ as a `stated` record, Pound and Snider's systematic limit combined with the
statistical σ by DATA.md's rule. The 1960 ratio row is removed (it repeats the shift); the 1965 ratio row compares
15a's prediction over the printed prediction with the measured ratio. The preset and the tests read the tower and the
measurement from `GRAVITY_CLOCKS`. a₀'s least count (25 m, half its last digit) and a₁'s and ω_E's exactness by
WGS-84's definition written in their records; Ashby's offset marked a prediction. Test: every figure the 15a presets
read has a source and a σ, or the note that its source gives none.

### Sprint 16: the registry and the comments (D12)

A15a.3 states that it is carried without refusal, and why; A15a.1's title and statement cover both the weak field and the
exact rate's r > r_s; the comment lines of the tool's R4 rows reworded so they cite no id without a check, or name
their check. Test: `tests/test_tier15a_assumptions.py` with the new ids; the tool reports no R4 row for 15a.

### Sprint 17: the dimensions at entry (G6)

`require(phi, POTENTIAL, ...)` in `clock_rate_shift`, `clock_rate_ratio`, `clock_rate_ratio_bound`; the velocity in
`_rate_on_path` required as m/s. Test: a potential in metres raises naming the dimension.

### Sprint 18: the tests' tolerances (D13)

Each of the thirteen tolerances names its derivation on its line or is replaced by a range check; the 1.01 factor
replaced by the curvature bound computed in `Quantity` arithmetic; the rising clock's test renamed; the trigger and the
clock tests read Pound and Rebka's figures from `GRAVITY_CLOCKS`. Test: the tool reports no R2 row for the 15a tests.

### Sprint 19a and 19b: the scene's clocks in gravity (D9)

19a: a Scene call, `set_clock_gravity(True)`, with which each clock's proper time is integrated by the 15a integrand
from the planet's potential at its place, A15a.1 to A15a.5 enforced on the scene's lines and shown in the Assumptions
panel. 19b: the sandbox control, and the two presets read their 15a figures from the run. Test: the tower's clocks
after 1 s differ by the weak field's shift within its range; the GPS clocks after a day by the path integral's.

### Sprints 20 to 25: the worlds (G5, item 69)

One preset a sprint, each with its explainer and evidence: NTS-2 at 4.2 Earth radii against its measured rate (after
Buisson et al. 1978 is read); Hafele and Keating's gravitational part; Gravity Probe A (Vessot et al. 1980, recorded
first); a sweep of height from the ground to a₀; the breakdown, a neutron star's surface clock near u = −0.2 with its
model error shown growing; the alternate universe g_tt = −(1 + 2αΦ/c²), α ≠ 1, a Scene switch on the equivalence
principle.

### Sprint 26: one integral operator (G4, R5)

After Tier 5's calculus sprints: `_simpson` gives way to the named integral operator with its proven bound, here and in
Tier 10.

## 7. For the owner

Written as recommended decisions for the coordinator under item 94.

The core of Tier 15a holds: the potential, the metric's components, the rate at rest, the first-order shift and its two
remainder bounds, Simpson's proven bound and the Schwarzschild rate enclose the 60-digit values in 6239 checks, with
one failure, on the path the code calls an estimate. The GPS decomposition and the tower's prediction rework to the
last printed digit. The defects: bounds as bare floats and an estimate typed as an enclosure (D1, D2); the weak field's
own truncation and its coordinates (D3); a refusal on the wrong end and refusals outside the `enforce` form (D4, D5);
the Earth's shape and turning left out of the model error (D6); a GPS world that flies away and a flat row that loses
its digits (D7, D8); 15a's physics absent from the scene (D9); the data and the evidence rows (D10, D11); the
registry and the tests' tolerances (D12, D13).

Recommended decisions:

1. The weak field's coordinates (D3). Recommended: the weak-field metric stays the isotropic first-order form, with its
   first omitted terms (2u², (3/2)u²) carried as model error by item 72 under a new A15a.5; Schwarzschild's exact static
   rate stays a named law of the areal radius, with the map between the radii named; A15a.1's 1/2 stays the refusal,
   kind HELD. The alternative, the areal radius throughout, makes the static rate exact and puts an error of order u
   into the tangential g_xx, worse for moving clocks.
2. The Earth as a point mass (D6). Recommended: the geoid potential from Tier 5's J2 and turning becomes the default for
   clocks on the ground (Sprint 10), the point mass stays the base case with the difference carried as computed model
   error under a new A15a.6. The GPS row then meets Ashby's figure to its printed digit.
3. Where the model error meets σ (item 72). `compare` on `main` has no slot for it. Recommended: one shared sprint on
   `simulation/data.py` (Sprint 9) adding a labelled model error combined in quadrature, run once for every tier the
   audits name, before 15a's verdicts change.
4. Ashby's figure is a prediction (D11). Recommended: the GPS rows become a check of 15a against Ashby (an enclosure,
   no verdict), and the data verdict for a satellite clock comes from NTS-2 (after Buisson et al. 1978 is read) and
   Gravity Probe A as new presets.
5. The path integral (D2, G4). Recommended: the panel enclosure proven from the motion alone as the default (Sprint 7),
   Simpson with a caller's M kept for smooth motions, Richardson's figure only as a labelled estimate beside them.
6. Pound and Rebka, Pound and Snider (D10). Recommended, by item 98 (5)'s precedent: a reading sprint with web access
   reads both papers; the rows stay labelled "through secondary sources" until then; the duplicate 1960 ratio row goes.
7. The scene's clocks (D9). Recommended: Sprints 19a and 19b land on this branch before it merges, since a tier's
   physics belongs in the simulation.
8. The merge. Recommended, by item 97 (5)'s precedent: `wip/tier15a` merges after Sprints 0 to 19b; the worlds
   (Sprints 20 to 25) and the integral operator (Sprint 26) follow on `main`.

## 8. The merge into `main` (2026-10-17, owner item 110)

`prep/tier15a` (96651f04: `wip/tier15a`, this partial audit and 13b's re-opening of A13.16 under item 112) merged by
the branch gate of item 110, reviewed by the merge lane. Done at the merge: D1, the two truncation bounds raised by
`BOUND_MARGIN` (32 u, its derivation on its line) and one step up, so a bound's last place cannot fall below the
formula; D7, the GPS satellite named in the preset's docstring as a massless clock on a straight line at the orbit's
speed, as the explainer already says, with no orbit drawn; D8, the flat row's "agrees" at 1.2σ named undecidable by
its range in the explainer and the notes, and Tier 13b's audit given Sprint 20 to narrow the clocks' width.

Open, as sprints on `main`: D2 (an estimate returned in the type of an enclosure), D3 to D6, D7's orbit (the
relativistic scene pulling bodies), D9 (a weak-field clock in the Scene), D10 (Pound and Rebka's page read), D11 (the
ratio rows and Ashby's prediction as a statement), D12, D13, and this audit's unwritten remainder.

