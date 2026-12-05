# Tier 11c's fields that move: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 11c). It audits `physics/electromagnetism/fields_that_move/` on `main` at c9734071: `yee.py`, `grid_rounding.py`,
`dispersion.py`, `refinement.py`, `layer_reflection.py`, `field_momentum.py`, `retarded.py`, `radiation.py`,
`propagation.py`, `galilean.py`, `units.py` and `assumptions.py`, with the simulation code that enforces Tier 11c's
assumptions: `simulation/fields_that_move.py`, `simulation/propagation.py` and the `TIER11C_ASSUMPTIONS` of
`simulation/assumptions.py`. `simulation/grid_field.py` holds Tier 13a's dye grid and cites no 11c id; it goes to the
Tier 13a audit (its `CFL_TOLERANCE` and the `+ 1e-9` of `advance_to` are recorded there). `Quantity` belongs to the
Tier 0 audit, vectors to the Tier 1 audit; 11c's asin belongs to `elementary_functions_audit.md` (its D3, sprint S3,
merged: the caps at 0 and at the upper end of π/2 stand at `dispersion.py:50-66`), cited here and audited there. μ0
and Coulomb's constant are Tier 11a's (`physics/electromagnetism/charge/units.py`) and belong to its audit; 11c reads them.

Line numbers are those of c9734071. The runs are two scratch scripts: every closed form against the same quantity
worked to 60 digits in `decimal` (sine from its series, arcsine by bisection on it), the grid against the same grid
stepped in `fractions.Fraction`, which is exact for the scheme's rational coefficients.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the
check, and whether they go through one named `enforce` (owner items 81 and 88, `docs/project/plans/creative_mode.md`
section 1); whether each comparison decides by the ranges (item 76) and what it does with an undecided branch (item
89); whether it is written in vector notation with dimensions; whether the law it computes is a named function;
whether a truncated model carries its model error (`docs/guides/data.md`, "A model's own error"), the grid as a field above
all (item 86, `docs/project/plans/discrete_to_continuous.md`, row "A grid of field values as a field"); and whether each
tolerance names its derivation.

The runs:

- κ = (1 + r)/√(1 − r²), r = S√d, as `GridRounding` builds it, against the 60-digit value at the float S's exact
  rational value: 1499 Courant numbers on one, two and three axes (400 random in each, and the 100 floats just below
  each limit): 0 failures. κ one float under 1/√2 is 1.502e8, as the docstring says. The review of 2026-10-07 stands.
- `courant_limit` returns 1.0, 0.7071067811865475 and 0.5773502691896257; at each, the float is accepted and the
  next float up is refused, by the exact test n²d against m²: 0 mismatches.
- The grid against exact rational arithmetic, every value at every step: a line of 64 cells, periodic, at S = 0.5
  and S = 1; 60 cells between conducting walls; 48 cells with absorbing ends (layer of 4); 60 steps each; and a line
  at S = 0.5 with Faraday's law switched off, 200 steps. 0 failures. The worst error is 5.9e-4 of the radius at S = 1
  and 3.4e-5 of it in the absorbing grid: the radius is sound and wide.
- `asin` at 300 random x in [0, 1) against the 60-digit arcsine: 0 failures; `asin(1 − 2⁻⁵³)` returns
  [1.5707962920, 1.5707963268] in 3 ms, holding 1.5707963118937354.
- `phase_error` at N = 2.5, 4, 10, 20 and 37.3 cells a wavelength and S = 0.25, 0.5, 0.9 and 1 along an axis: 20
  checks, 0 failures; the range at N = 10, S = 0.5 is 2.0e-15 wide about −0.0124120197. At N = 2, S = 1 the call
  is refused (G2).
- The exact value of each float the code takes as exact: 1.0/c differs from 1/299792458 by 2.07e-17 of itself; 1e7/c
  is no exact quotient (D2). The diagonal directions on a plane and in space have |n|² − 1 = −1.8e-16 and 2.7e-16
  (D8). Eight units in the last place of 1.0 are 1.78e-15; `pulse_error_bound` allows 8.9e-16 (D4).
- A `Stopping` charge (1e7 m/s to rest in 1 ns) asked its acceleration at t = 1e-12 ± 1e-11 s returns −1e16 m/s²
  alone; at t = −1e-12 ± 1e-11 s it returns 0 alone. The range of t holds both instants, so the true set is {0,
  −1e16} (D1).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken), gap (the result holds and is wider than it need be, or a piece the theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | grid_rounding.py:32-52 | S²d against 1 judged exactly on the float S = n/m; S√d rounded up and 1 − S²d rounded down (A11.36) | holds | n²d against m² in integers; Python's integer quotient is correctly rounded, so one `nextafter` outward bounds it; the gap is positive for every float below the limit |
| H2 | grid_rounding.py:84-92 | κ = (1 + r)/√(1 − r²) from the exact gap, rounded up (A11.39) | holds | κ rises in r; the numerator takes r rounded up and the divisor √gap rounded down; 1 + r and the quotient are two roundings, covered by `_up`'s factor 1 + 2⁻⁵⁰ (8u against 2u); 1499 checks, 0 failures |
| H3 | yee.py:47-94 | the largest stable float and the check of a float or a range (A11.36) | holds | every float at or below 1/√d accepted, one above refused; a range straddling the limit refused with the id |
| H4 | yee.py:315-368; grid_rounding.py:109-160 | one radius holds every value's accumulated rounding (A11.39, A11.37) | holds in both laws' universe | x + S(a − b) + S(c − d) takes six roundings, each value within γ₆(1 + 4S)L, L the largest value; γ₇ covers the kick's subtraction; the layer's four operations and the rounding of keep and scale lie within γ₂₁·3(1 + 4S)L. The energy norm W lies within (1 ∓ S√d) of the plain one, since the discrete curl's norm is at most 2√d, so an error's plain norm grows by at most κ; a lone half-step by 1 + 2S√d. At S√d = 1 (a line at S = 1) d'Alembert's scheme spreads a unit error to values of size at most 1. Runs: 0 failures. Under a bend of A11.33 the argument fails (D5) |
| H5 | yee.py:266-300, 593-629 | a loss alpha per half-step, F' = aF + b dF, a = (1 − α)/(1 + α), b = 1/(1 + α); the energy falls by α(F' + F)² (A11.39, A11.41, A11.44) | holds | F'(1 + α) = (1 − α)F + dF gives F'² − F² = dF(F' + F) − α(F' + F)²; the dF terms cancel against the other field's as in the lossless scheme. `Absorbed.bound`: (2r + u\|s\|)² ≤ 8r² + 2u²s² and 2\|s\|(2r + u\|s\|), summed with α, then γ₄ for the product and the sums; checked term by term |
| H6 | field_momentum.py:14-23, 202-316 | W^(n+1) − W^n = −k·(E^(n+1) + E^n) in exact arithmetic; the account's remainder within a bound from the radius (A11.44) | holds | Faraday's curl is the transpose of Ampère–Maxwell's on a periodic grid and between walls, so the cross terms cancel; the bound carries the state's error δ through the pending half-step (`grid.rounding.half`) and adds the half-step's own rounding; with a law switched off `holds` is None, the theorem withdrawn (item 88, rule 1) |
| H7 | dispersion.py:39-66 | asin on [0, 1) as a proven range (A11.38) | holds | S3 of `elementary_functions_audit.md`, merged; 300 checks, 0 failures; near 1 it stops in 3 ms |
| H8 | dispersion.py:69-85 | ω/(c\|k\|) − 1 from sin(ωdt/2) = Sσ, σ² = Σ sin²(πn_i/N) (A11.38) | holds along an axis | the scheme's own relation, Taflove and Hagness, *Computational Electrodynamics*, 3rd ed., chapter 4; 20 checks, 0 failures. Off an axis, D8 |
| H9 | dispersion.py:93-107 | a float at or above e^(−y) | holds | partial sums of positive terms, each rounded down, are lower bounds of e^y wherever the loop stops; 1e-300 lies above e^(−700) = 9.86e-305 |
| H10 | dispersion.py:110-178 | the error of a Gaussian released from rest on a periodic grid, bounded (A11.38) | holds, except D4 | the coefficients A(w√(2π))^d/ΠN e^(−a\|j\|²) by Poisson's summation; \|cos a − cos b\| ≤ min(2, \|a − b\|); asin x ≥ x + x³/6 on [0, 1]; Σ_j e^(−aj²) ≤ 1 + √(π/a); every float rounded outward (`math.pi` below π, times 1 − 2⁻⁵⁰ for a lower bound of 2π) |
| H11 | retarded.py:220-252 | the retarded time, the root of c(t − t_r) − \|x − r(t_r)\|, bracketed with proven signs (A11.43, A11.34) | holds | g falls with slope at most −(c − \|v\|) < 0, so a bracket with g(a) ≥ 0 ≥ g(b) proven by ranges holds the one root. The float bisection only places the bracket; the `1e-30` and the widths are guesses, each checked; failure raises with the id |
| H12 | retarded.py:255-288 | E = kq[(n − β)(1 − β²)/(κ³R²) + n × ((n − β) × β')/(κ³Rc)], B = n × E/c (A11.43) | holds, except D1 and D2 | Jackson, *Classical Electrodynamics*, 3rd ed., eq. 14.14, with 1/γ² = 1 − β²; R = 0 refused at the present and the retarded place |
| H13 | retarded.py:291-315 | Heaviside's field kq(1 − β²)R/(R³(1 − β² sin²ψ)^(3/2)); Coulomb's as β = 0 | holds, except D2 and D9 | Jackson, eq. 11.154; β² sin²ψ = \|R × β\|²/R² |
| H14 | propagation.py:31-39 | Coulomb's field errs by at most β²/(1 − β²) of Heaviside's (A11.48) | holds as mathematics | the ratio runs from 1 − β² (ψ = 0) to γ (ψ = π/2); γ − 1 = β²/(√(1 − β²)(1 + √(1 − β²))) ≤ β²/(1 − β²), and β² ≤ β²/(1 − β²). The floats are D13 |
| H15 | radiation.py:26-64 | Larmor's P = q²a²/(6πε₀c³); ⟨P⟩ = p₀²ω⁴/(12πε₀c³); ⟨S⟩ = μ₀p₀²ω⁴ sin²θ/(32π²cR²); τ₀ = q²/(6πε₀mc³) (A11.46) | holds, except D11 | the constants 6, 12, 32 are exact floats and PI a range. For a point dipole the mean radial flux equals the far-zone form at every R (the near-zone terms carry reactive power whose mean is zero), so `dipole_intensity` is exact for its input; its docstring's "far zone" understates it. Larmor's formula is the low-speed limit (D11) |
| H16 | galilean.py:14-23 | the Galilean-moved wave keeps Faraday's law and breaks Ampère–Maxwell's by (c² − (c − v)²)E₀f'/c | holds as mathematics | E' = E + v × B gives E'_y = E₀(1 − v/c)f, the argument x' − (c − v)t'; substituted, Faraday's residual is E₀f'[(1 − v/c) − (c − v)/c] = 0 and Ampère's −E₀f'(c² − (c − v)²)/c. The floats are D14 |
| H17 | yee.py:388-430 | linear weights worked exactly from the floats, rounded once each (A11.33) | holds | the place, origin and cell as integer ratios; the weights sum to 1 exactly before rounding |
| H18 | field_momentum.py:54-66 | u = (ε₀/2)(E² + c²B²), S = E × B/μ₀, g = ε₀E × B (A11.44) | holds | named functions on quantities; Jackson section 6.7. Tuples in place of vectors (D3) |
| H19 | units.py:34-44 | (c, ε₀, μ₀) of a universe whose light travels at `speed`, ε₀ = 1/(μ₀c²) (A11.51) | holds | `speed` surely positive, our c returns the registered constants; the raise lacks the id in its message (D9) |
| D1 | retarded.py:156-213 | a stopping or starting charge's place, velocity and acceleration on a range of t | defect | `_part` decides the piece on `_value(t)`, the nominal value: a range of t across 0 or across `duration` takes one branch (run: −1e16 m/s² alone where {0, −1e16} is true). `lienard_wiechert` evaluates the path on the retarded time's range, which straddles the kink for a watcher on Thomson's kink front; the radiation term jumps there. Item 76 asks for a decision by the ranges; item 89 asks the run to carry every outcome the range allows |
| D2 | retarded.py:144, 166, 174, 179, 201, 208, 212, 280-281, 287, 301 | quantities of the field from the path's floats | defect | rounded float quotients and products taken as exact by `Quantity.__mul__` (A0.10): 1.0/c (off by 2.07e-17 of itself), u/c in `heaviside_field`, ω·ω, 1/duration, t/duration on float paths, the velocity and acceleration scaled by 1.0/c. The Tier 6 audit's D1 in a seventh tier |
| D3 | retarded.py:20, 34-62; field_momentum.py:39-51, 147-160 | E, B, x, v, a as vectors with units | defect | 3-tuples with private `_dot`, `_cross`, `_scale`, `_add` (the tool's R5 rows) in place of Tier 1's `Vector`; "every number is in SI units, as plain dimensionless quantities; the caller names the unit": rule 2 and the owner's vector-notation directive. A wrong unit passes unrefused |
| D4 | dispersion.py:177; assumptions.py:83-97 | the painted floats lie within 8 units of the last place of the Gaussian (A11.38) | defect | 8·2⁻⁵³\|A\| is four units of the last place of a value just above a power of two (one unit there is 2⁻⁵²\|x\|): the bound covers half the hypothesis. The hypothesis is checked on no line: a caller who paints with `math.exp` (no error bound in IEEE 754) or with another profile receives the proven-looking bound unrefused |
| D5 | grid_rounding.py:78-160; yee.py:330; grid_rounding.py:123 | the radius carried by κ when a law is switched off (A11.39 under A11.33's bend, A11.51) | defect | κ comes from the discrete energy, which exists only with both laws. With Faraday's law off, E^n = E^0 + nS C cB, so an error δ in c B (from `start_at_rest`'s rounding) reaches E as 2nS√d\|δ\|, growing with n; the radius still reports half²κ times the injected norms. The run stays within the radius (worst 3.5e-4 of it at 200 steps), with no proof. And with kicks and no values written (`ampere_on` off) `norm = √0 · each = 0`: the kicks' rounding drops out of the 2-norm |
| D6 | yee.py:419-430, 495-504; simulation/fields_that_move.py:49-54 | each kick (dt/ε₀)J, and a field made by sources alone carrying μ₀'s share | defect | the kick takes about twelve roundings (dt, ε₀, the quotient, ds^d, the weight, the two products); `injected` counts seven of them through γ₇ times the largest kick. A field made by sources alone takes `MU0_SHARE` times its value, μ₀'s relative radius times 1 + 2⁻⁴⁸, and the extra 2⁻⁴⁸ covers 3.6e-15 of 4.5e-10, below the five uncounted roundings. The source's strength comes from `math.sin` and `math.exp`, which carry no error bound |
| D7 | simulation/fields_that_move.py:225 | the grid steps while a whole step fits before the scene's time (A11.49) | defect | `time * (1.0 + 1e-12)` names no derivation (rule 8), and decides on floats: `grid.time` is `amperes * dt`, a float product whose own rounding grows with the steps (G6) |
| D8 | dispersion.py:81-85, 88-90 | the phase error of a plane wave along a direction, exact (A11.38) | defect | the direction is checked to `1e-12` (an underived tolerance) and then taken as exact: `diagonal(2)` and `diagonal(3)` are off the unit sphere by −1.8e-16 and 2.7e-16, so the angles π n_i/N belong to a slightly different wave, and c\|k\|dt/2 = Sπ/N assumes \|n\| = 1 |
| D9 | yee.py:116-117, 123-124, 143-144, 320-321; units.py:40-41; dispersion.py:82-83, 96-97; propagation.py:56-57; retarded.py:307-308; and every 11c raise | each refusal names its assumption and goes through one named check (items 81, 88) | defect | these raise with no id in the message; `heaviside_field` with \|v\| ≥ c reaches `numbers.sqrt` of a negative and raises from Tier 10 without A11.43. No 11c refusal goes through `enforce`, which `creative_mode.md` section 1 places in `mathematics/enforcement.py` (not yet on main) |
| D10 | assumptions.py; yee.py:390, 512; simulation/fields_that_move.py:422 | the registry says where each assumption is checked, or why it cannot be | defect | A11.40 and A11.47 are cited and registered nowhere (`docs/notes/tier_notes/tier11c.md`:557 calls them open work). A11.37 is a theorem (`GridRounding.radius`), A11.46 an omission with no check possible, A11.48 a bound read by the simulation's flags (A11.52): their entries say neither. A11.42 is enforced by the choice at yee.py:143-146, whose raise lacks the id. `Path.fastest = 0.0` on the base class (retarded.py:85) passes A11.43's check for any path that does not set it |
| D11 | dispersion.py; refinement.py; layer_reflection.py; radiation.py:26-29; simulation/fields_that_move.py:335-375 | each truncated model carries its model error (rule 7; items 72, 86) | defect | (a) the grid as a field: no assumption names the passage, and no run computes its criterion (points per wavelength N, the Courant number S, the order 2) or carries its model error on a reading; `grid_reading` shows N and one wave's phase error for an oscillating source, and probes carry the rounding radius alone. Lax's equivalence theorem (consistency of order 2 and the stability of H2 give convergence) is named nowhere. (b) the absorbing layer's measured reflection is a flag and enters no reading as an error. (c) Larmor's power is the β → 0 limit of Liénard's q²γ⁶(a² − \|β × a\|²)/(6πε₀c³), with no model error. (d) A11.46's share τ₀ω is computed and carried by no reading. (e) `refinement.estimate` returns a bare float with no label, and Richardson's 4/3 assumes the asymptotic regime |
| D12 | field_momentum.py:69-199; simulation/fields_that_move.py:300-333 | the rate of the field's interaction momentum and the account of A11.45 | defect | floats throughout: Gauss–Legendre nodes by Newton's method stopped at `1e-16` with no error bound (a fourth quadrature in `operators_inventory.md`), `h = 1e-4 * gap / fastest` underived, the centred difference's truncation uncounted, the quadrature's error estimated by refinement and returned as a float; `holds` when the gap is within `3.0 * estimate` plus the forces' radius, a factor by taste, decided on nominal values |
| D13 | propagation.py:25-105 | the crossing ratio, Coulomb's bound, the push across a body, the delayed binary | defect | bare floats: no range, no units. `delayed_binary` finds each retarded time by 40 fixed-point steps of contraction factor 1/ratio, with no bound on the remainder (at ratio = 1.1 the factor (1/1.1)⁴⁰ = 0.022); the history is read by linear interpolation and the orbit by Verlet, neither error counted; "about 4πv/c_g of itself each orbit" is an estimate with no label |
| D14 | galilean.py:14-23 | Faraday's residual is zero, Ampère's is not | defect | floats: (1 − v/c) − (c − v)/c rounds to a value that need not be 0, so the trigger's zero is shown, unproven; on quantities the residual's range holds 0 |
| D15 | layer_reflection.py:36-41, 216-220; simulation/fields_that_move.py:413-416 | a layer returning more than 1 % is shown failing (A11.41) | defect | `TARGET = 0.01` is a fixed percentage threshold, which `docs/guides/data.md` excludes as a rule, decided on the upper end alone; `energy ± energy_bound` rounded to nearest (a half-unit hole at each end of "returned"); "left" a bare float |
| D16 | simulation/propagation.py:54-75, 200-245 | each interaction acting at once flagged past the model tolerance (A11.52) | defect | the crossing ratio is worked from the nominal places and speeds in floats and compared with `>`: a midpoint decision with no A0.27 label (item 76) |
| D17 | simulation/presets/tier11c.py:58-73; simulation/datasets/light_speed.py:183-187; simulation/datasets/induction.py:35-44 | Maxwell's 1/√(μ₀ε₀) set beside the measurements of light's speed | defect | no named function computes 1/√(μ₀ε₀); the preset reads the scene's c, and since ε₀ is defined as 1/(μ₀c²) the comparison is circular. The bench's prediction is Weber and Kohlrausch's ratio of units, whose row was taken from search summaries of Longair's commentary, its uncertainty "unread" (their 1857 paper not read): the source's own statement or scatter is the first choice of `docs/guides/data.md`, and "the source prints none" is not yet established. Foucault's bound (σ = 500 000/√3 m/s, a maximum) and Evenson's 299 792 456.2(1.1) m/s are recorded with source and convention and hold |
| D18 | physics/electromagnetism/charge/units.py (read by yee.py:32-33) | μ₀ as a dataset record | defect, Tier 11a's | CODATA 2018's 1.25663706212(19) × 10⁻⁶ N/A² is written in code; CODATA 2022 gives 1.25663706127(20) × 10⁻⁶. The record and the update belong to the Tier 11a audit; 11c's `MU0_SHARE` follows |
| D19 | yee.py:569-572; field_momentum.py:290-316 | the field's energy and the account in joules | defect | `energy()` returns a bare float in joules; the account's `scale = ½ε₀ds^d` is a float product whose rounding is said to be covered by "eps0's measured share, generously twice it", with no line of proof; "residual" and "bound" are returned as bare floats |
| G1 | grid_rounding.py:143-160 | the radius at S√d = 1 | gap | sound and quadratic in the steps: Σ each·(H − h) summed over half-steps. Along d'Alembert's two characteristics a value gathers at most two contributions of weight at most 1 from each earlier half-step, a bound linear in the steps; the run shows the error at 5.9e-4 of the radius after 60 steps |
| G2 | dispersion.py:48, 84-85 | the phase error at N = 2 and S√d = 1 | gap | the Nyquist wave at the magic step has Sσ = 1 exactly and ωdt/2 = π/2; the range of sin(π/2) reaches past 1 and the call is refused. asin's hull at 1 is π/2, so an argument whose range reaches 1 and no further can be taken |
| G3 | dispersion.py:173-176 | the painted image's share carried by ΠN | gap | the energy argument bounds the 2-norm, so the largest value grows by at most √(ΠN) |
| G4 | yee.py:230-264, 533-590 | the grid's operators | gap | the curl as index lists inside `YeeGrid`, the divergence as a method; Tier 5 and Tier 13a hold their own grid operators (`operators_inventory.md`, item 8). One field type over a grid with named gradient, divergence, curl and Laplacian waits on `mathematics_advanced.md` 2.5 |
| G5 | radiation.py:26-64 | dimensions at entry | gap | `require` on the charge or dipole alone; a, ω, R and m pass unchecked, refused only where a sum meets them |
| G6 | yee.py:150, 376-379 | dt and the grid's time | gap | dt = S ds/c is a float; the scheme steps the exact S ds/c for the float S, and `time` is a float product. A time as an exact rational of the run (or a range) removes D7's tolerance |
| G7 | assumptions.py:83-97 | a proven truncation bound beyond the released Gaussian | gap | with sources, walls, layers or matter the truncation is a refinement estimate; for a linear source of known spectrum each mode's phase error is exact, and a proven bound is in reach (a question for the owner) |
| G8 | dispersion.py:93-178; grid_rounding.py:143-160; yee.py:621-629 | one-sided bounds as floats | gap | `exp_negative_upper`, `pulse_error_bound`, `GridRounding.radius` and `Absorbed.bound` return floats that are upper bounds; each is proven, and rule 1 asks for a type that marks a bound (a `Quantity` [0, bound] or a named bound) |

### The tool's 125 findings

`docs/notes/RIGOR_AUDIT.md` lists 125 findings for `physics/electromagnetism/fields_that_move`, made at an earlier commit (some line
numbers moved with S3: `dispersion.py:44` is now 51). Ruled: 45 defects, 1 gap, 79 false positives.

R1, bare floats (70): 27 defects, 43 false positives.

- dispersion.py (9): line 73, `diagonal`, defect (D8). False positives: 35 (the rounding helper's zero), 44 (asin's
  float guess, then proven, H7), 68 (`phase_error` returns a `Quantity`), 82 (1e-300, a proven upper bound, H9),
  107, 129, 147, 148 (each rounded outward inside `pulse_error_bound`, H10; G8 for the float result).
- field_momentum.py (20): defects 90, 121, 125, 134, 137 (twice), 157 (twice), 177, 178, 181, 198, 199, the
  momentum rate's float pipeline (D12). False positives: 56 (quantity arithmetic, H18), 233, 246, 247, 248, 253, 273
  (each inside the account's outward-rounded bound, H6).
- galilean.py:23, defect (D14).
- grid_rounding.py (6): 123, defect (D5, the kicks without written values). False positives: 50, 91 (H1, H2), 107
  (an exact maximum), 125, 133 (rounded up).
- layer_reflection.py (3): false positives: 70 (the run's length, a count), 84 and 85 (the test pulse is the run's
  painted data).
- propagation.py (8): defects, all (D13).
- radiation.py (4): false positives (quantity arithmetic with exact integer factors, H15).
- refinement.py (2): defects (D11 e).
- retarded.py (12): false positives: 105, 108, 125, 175, 180, 207, 213 (a path's exact zeros), 116, 154, 189 (an
  upper bound of the speed, the sum rounded and multiplied by 1 + 2⁻⁵⁰, ample for two roundings), 134 (the same with
  2⁻⁴⁸), 233 (the bisection's start, checked by H11's bracket).
- units.py:44, false positive (quantity arithmetic).
- yee.py (4): 572, defect (D19). False positives: 53, 58 (the edge float, judged exactly, H3), 94 (the checked float).

R2, tolerances (5): 3 defects, 2 false positives. Defects: dispersion.py:65 now 82, `1e-12` (D8);
field_momentum.py:98, `1e-16` (D12); refinement.py:14, `TOLERANCE = 0.5` (D11 e). False positives:
dispersion.py:87 now 104, the series' stop (any stop is sound, H9); field_momentum.py:123, `0.9` picks a helper axis
whose cross product with e₃ has size at least √(1 − 0.81), and any such axis serves.

R3, figures in code (6): 1 gap, 5 false positives. False positives: 700.0 (a threshold with its reason, H9);
2⁻¹⁰⁷⁴ (the smallest subnormal, a property of binary64); 10.0 in the radius (2(2m + 3) with m ≤ H/2 + 1, written
in the docstring); 12.0 and 32.0 (the formulas' integers). Gap: `20.0 * TINY` at grid_rounding.py:122, the count of
products that may underflow in one value, written nowhere.

R4, assumption citations (35): 8 defects, 27 false positives.

- The registry's rows (6): A11.37, A11.42, A11.46, A11.48 defects (D10). A11.34 false positive (enforced by the
  bracket at retarded.py:245-252 and by the stencil's reach of one cell a half-step); A11.38 false positive
  (dispersion.py:48 raises with it).
- Lines (29): defects dispersion.py:160 now 177 (D4), layer_reflection.py:36 and 41 (D15), units.py:40 (the raise
  lacks the id, D9). False positives: field_momentum.py:268, 302, 306 (the account marked bent, `holds` None, and the
  check decided on a proven bound); grid_rounding.py:86 (the raise is at 81); layer_reflection.py:72, 92, 191
  (derivations, kept by construction); retarded.py:222 (the law stated), 269, 277, 304 (`_apart` raises with the id);
  yee.py:28, 29, 54, 118, 146, 150, 151, 156, 158, 201, 330, 354, 359, 363 (enumerations, constructions and the
  calls of checks that raise elsewhere; the raises at yee.py:123 and 143 that lack ids are D9).

R5, duplicated operations (7): 7 defects. `asin` and `exp_negative_upper` belong to the unification of the
elementary functions (`elementary_functions_audit.md`, S9 onward); `_dot` and `_cross` in field_momentum.py and
retarded.py are D3; `gamma` (five modules) belongs to Tier 0's rounding helpers.

R6, units (2): 2 false positives. `interaction_momentum`'s `fields_two` is a function; `constants`'s `speed` is a
`Quantity` compared for identity with our c.

## 3. Dimensions, vector notation and named laws

The grid holds floats in volts a metre for E and for c B (decision D11 of the tier notes): one dimension, stated once,
and the readings in joules are bare (D19). `field_momentum.py`'s densities and Poynting's vector are named functions
on quantities with units (H18). `retarded.py` drops dimensions by design and holds every vector as a tuple (D3);
`radiation.py` checks the charge alone (G5).

The named laws: Faraday's and Ampère–Maxwell's laws are the two half-steps of `YeeGrid.half_step`, chosen by name
(`LAWS`); the curl they share is an index list (G4). Poynting's theorem, Larmor's power, the dipole's power and
intensity, the radiation reaction's time, Liénard and Wiechert's field, Heaviside's field and the Lorentz force are
each a named function. 1/√(μ₀ε₀) is named nowhere (D17), and Liénard's power is missing beside Larmor's (D11 c).

## 4. The proofs the sprints rest on

### 4.1 The grid's energy and its rounding (H2, H4, D5)

Write the half-steps as c B^(n+1/2) = c B^(n−1/2) − S Cᵀ E^n and E^(n+1) = E^n + S C c B^(n+1/2) − k, with C the
discrete curl and Cᵀ its transpose (periodic or walled). The quantity W = \|E^n\|² + c B^(n−1/2)·c B^(n+1/2) changes in
a step by −k·(E^(n+1) + E^n), as `field_momentum.py`'s docstring derives. In one pair, W = \|E\|² + \|cB\|² + S cB·CE,
and \|S cB·CE\| ≤ 2S√d\|cB\|\|E\| ≤ S√d(\|E\|² + \|cB\|²), since \|C\| ≤ 2√d (its symbol's square is 4Σ sin²(k_i ds/2)). So
(1 − S√d)P ≤ W ≤ (1 + S√d)P, P the plain energy, and an error kept by the scheme grows in plain norm by at most κ.

Both laws enter the argument. With Faraday's law off, c B stays at c B^(1/2) and E^n = E^0 + nS C c B^(1/2): an error
δ in c B reaches E as nS C δ, of norm at most 2nS√d\|δ\|. The proven radius under that bend is

    r_n ≤ (1 + 2nS√d)·\|δ_B\| + Σ ρ_j,

ρ_j the half-steps' rounding norms, since an error in E stays where it is. With the displacement current off the
grid is not stepped (`FieldSpace.advance` returns), and the engine's `ampere_on = False` leaves c B growing as nS Cᵀ E:
the same bound with the roles exchanged.

### 4.2 The kick's roundings (D6)

The kick at a place is w·(dt/ε₀/ds^d)·K with dt = fl(fl(S·ds)/c), ε₀ = fl(1/fl(fl(μ₀c)c)), the quotient dt/ε₀,
ds^d (up to two products), the second quotient, the weight w (one rounding from its exact rational) and two products:
twelve roundings, so the float kick lies within γ₁₂ of the exact (dt/ε₀)J at μ₀'s midpoint. `injected` counts γ₇ of
the largest kick. A field made by sources alone is linear in the kicks, so its value's relative distance from the
field at any μ₀ in μ₀'s range is at most the relative radius of μ₀ plus γ₁₂ plus the rounding of the field itself:
`MU0_SHARE` must be μ₀'s relative radius plus γ₁₂, rounded up.

### 4.3 The phase error along a lattice direction (D8, G2)

For a wave of N cells a wavelength along a direction m = (m₁, ..., m_d) of integers, k_i ds/2 = π m_i/(N\|m\|), with \|m\|
= √(Σm_i²) a range from Tier 0's sqrt; c\|k\|dt/2 = Sπ/N exactly, and σ² = Σ sin²(π m_i/(N\|m\|)). The diagonal is m =
(1, 1) or (1, 1, 1). At N = 2 and S = 1 on a line σ = 1: asin of a range [1 − ε, 1 + ε] is the hull of asin on [1 − ε,
1] (asin is undefined past 1, and the exact Sσ is at most 1 since S√d ≤ 1 and σ ≤ √d), so the cap at π/2 holds.

### 4.4 Liénard's power and Larmor's model error (D11 c)

A point charge at velocity v and acceleration a radiates P = q²γ⁶(a² − \|β × a\|²)/(6πε₀c³) (Jackson, eq. 14.26).
Larmor's P_L = q²a²/(6πε₀c³) is its β → 0 limit, and P/P_L lies in [γ⁴, γ⁶] (the bracket is at least a²(1 − β²)
and at most a²). The model error of Larmor's form is P_L(γ⁶ − 1) at most, a proven bound, and Liénard's form is
exact for a point charge, so the law is Liénard's and Larmor's its limit.

### 4.5 The grid as a field (D11 a)

The Yee scheme is consistent of order 2 in ds and dt at fixed S, and stable for S√d ≤ 1 (H2's energy bound, which
holds uniformly in the step count); Lax's equivalence theorem (Lax and Richtmyer, Comm. Pure Appl. Math. 9, 267,
1956) gives convergence. The criterion is the points per wavelength N of the shortest wave the run holds (an
oscillating source's 2πc/(ω ds); for a painted pulse, the wave at which its spectrum's coefficients fall below the
grid's rounding radius); the Courant number S; and the order. Below N = 2 the grid cannot hold the wave at all: it
aliases onto a longer one (the sampling theorem), and the passage refuses. Above it the model error of a wave of
amplitude a after n steps is at most a·min(2, 2n\|asin(Sσ) − Sπ/N\|), exact per wave by H8. On a line its expansion
in x = π/N begins (S² − 1)x²/6 (from sin x = x − x³/6 + ... and asin y = y + y³/6 + ...); where the series' terms
stop decreasing, `docs/guides/data.md` would place a refusal earlier than N = 2 (question 7).

## 5. The simulation's checks

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A11.33 | fields_that_move.py:105-125, 599-664 | the bend sets each grid's `faraday_on`; without the displacement current the formulation is set to the instantaneous one and the grid stops; `set_formulation` refuses a travelling formulation with the id | holds; the radius under the bend is D5 |
| A11.36 | fields_that_move.py:522-540; yee.py:118 | the grid's constructor refuses with the id | holds |
| A11.41 | fields_that_move.py:377-416 | the layer measured with the scene's own width, S and polarization; `holds` from a 1 % target | the target is D15; the reflection enters no reading (D11 b) |
| A11.43 | fields_that_move.py:177-179, 241-279 | `path.check` at `add_charge`; a reading at a charge's place refused naming the charge | holds; a path without `fastest` passes (D10) |
| A11.44 | fields_that_move.py:136-166, 198-227, 362-363 | an account per grid, begun again after a lone half-step | holds |
| A11.45 | fields_that_move.py:300-333 | `holds` within three times the estimate | D12 |
| A11.49 | fields_that_move.py:215-227 | the grids step to the scene's clock | the `1e-12` is D7 |
| A11.50 | fields_that_move.py:145-159 | a bump of E along the axes refused with the id; a swirl kept | holds |
| A11.51 | fields_that_move.py:88-103 | every what if listed in the readings; light's speed surely positive | holds |
| A11.52 | simulation/propagation.py:54-75, 200-245 | each row's crossing ratio against the model tolerance | decided on nominal floats (D16) |
| A11.53 | fields_that_move.py:259-279, 300-333 | the drivers' forces booked opposite the forces' sum | holds |

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
c9734071. Each refusal is written in the form `enforce("A11.n", holds, message, Error, lift=KIND)` of
`creative_mode.md` section 1. Until `enforcement.py` lands, a sprint writes the same check as a raise naming the id,
with a `# enforce:` comment naming its kind, so the routing sprint (Sprint 8) converts it line for line. None touches
`quantity.py` or the shared registries beyond Tier 11c's rows, so the sprints run beside other tiers'.

### Sprint 1: the piecewise paths decided by the ranges (D1, A11.43, items 76 and 89)

In `retarded.py`, `Stopping._part` and `Starting._part` return the tuple of pieces the range of t meets: a float t
gives one; a `Quantity` gives every piece whose interval meets [t.lower, t.upper]. `position`, `velocity` and
`acceleration` evaluate each piece met on the range and return the hull (`between`) of the results, component by
component. Each piece's formula is valid on its closed interval, and the three pieces agree in position and velocity
at the joins, so the hull holds the true value for every t in the range. Test, in `tests/test_tier11c_retarded.py`:
`Stopping((0, 0, 0), (1e7, 0, 0), 1e-9).acceleration(Quantity(1e-12, radius=1e-11))[0]` holds both 0 and −1e16.

### Sprint 2: the quotients by c as ranges (D2, A0.10)

In `retarded.py`, replace `1.0 / c` at 280, 281 and 287 by division by `Quantity(c)` (Tier 0 rounds the quotient
outward); in `heaviside_field` (301), `Quantity(float(u)) / Quantity(c)`; in `Oscillating.acceleration` (144), `w2 =
Quantity(self.omega) * Quantity(self.omega)` when ω is a float; in `Stopping` and `Starting`, divide by
`Quantity(self.duration)`. A float path evaluated at a float t keeps returning floats (Tier 10's two arithmetics) for
the bisection. β = v/c becomes one function, `retarded.beta(velocity, c)`, used by both fields. Test: `beta((1e7, 0,
0))[0]` holds Fraction(10**7, 299792458), checked with `fractions.Fraction`.

### Sprint 3: the painted floats' units in the last place (D4, A11.38)

At `dispersion.py:177`, `8.0 * 2.0**-53` becomes `8.0 * 2.0**-52` (one unit in the last place of x is at most
2⁻⁵²\|x\|). Test: `pulse_error_bound`'s painted term at amplitude 1 and one cell is at least 8·ulp(1.0) = 1.78e-15.

### Sprint 4: the painted Gaussian checked (D4, A11.38)

Add `painted_within(grid, axis, amplitude, centre, width)` to `dispersion.py`: for each live place, Tier 0's proven
exp of −\|x − x₀\|²/(2w²) times the amplitude, and the painted float within 8 units of its last place of that range;
`pulse_error_bound` takes the grid and calls it first, refusing with `enforce("A11.38", ..., ValueError,
lift=PRECONDITION)`. Test: a grid painted with the Gaussian plus 1e-12 at one node is refused naming A11.38.

### Sprint 5: the radius under a bend (D5, A11.39, A11.51)

In `GridRounding`, add `bent` (set by `YeeGrid.half_step` when a law is off) and the start's error norm `start`
(from `start_at_rest` and `paint_swirl`). `radius()` returns, under the bend, `(1 + 2·n·S√d)·start + norms` rounded up,
n the half-steps taken (section 4.1), and κ's formula otherwise. At grid_rounding.py:123, `norm =
_up(math.sqrt(max(written, len(kicks))) * each)`. Test: on a line at S = 0.5 with Faraday's law off and a start error
injected by hand into c B, the exact rational run's error after 200 steps lies within the radius, and κ's radius
alone fails it.

### Sprint 6: the kick's twelve roundings (D6, A11.33)

In `GridRounding.injected`, the kicks' term becomes `gamma(19) * biggest` (the seven of the subtraction and the
twelve of section 4.2); `yee.py:33`'s `MU0_SHARE` becomes μ₀'s relative radius plus `gamma(12)`, rounded up, with
the derivation on its line. Test: a sourced line's every value, against the exact rational run whose kicks are
(dt/ε₀)J worked in fractions at both ends of μ₀'s range, lies within `grid.radius(value)`.

### Sprint 7: the source's strength proven (D6, simulation)

In `simulation/fields_that_move.py`, `Source.strength` takes Tier 0's sin and exp on a `Quantity` of t and returns a
range; `_kicks` passes the midpoint to the grid and adds the radius times the kick's scale to the kicks' error in
`injected` (a new `kick_errors` argument). Test: a source's kick radius is positive and holds amplitude·sin(ωt) worked
to 60 digits.

### Sprint 8: the refusals with their ids, then through `enforce` (D9, D10; items 81, 88)

Two stages. 8a, now: add the ids to the raises listed under D9 (A11.35 for the grid's shape and law, A11.41 for the
boundary, A11.42 for the polarization, A11.38 for the direction and exp's domain, A11.51 for `units.constants`), and
in `heaviside_field` refuse a speed whose β² range reaches 1 with A11.43 before the square root; `Path.fastest`
becomes `None` on the base class and `check` refuses a path that gives none. 8b, once `enforcement.py` is on main:
each refusal becomes one `enforce` call, with the kinds of item 88: the Courant limit, R = 0, light's speed and the
loss's sign `HELD` (each protects a proven range or a computation with meaning); the polarization, the boundary names
and the grid's shape `INPUT`; A11.43's speed below c `PRECONDITION`. Test: each raise's message names its id;
`heaviside_field` at v = c raises naming A11.43.

### Sprint 9: the registry (D10)

Register A11.40 (a current deposited by linear weights) and A11.47 (a reading by the same weights) with their
enforcing lines (`yee.py:388-430, 511-515`) and a test each, or remove the citations; A11.37's entry says it is a
theorem proven in `GridRounding.radius`, A11.46's that no check is possible and its share is carried by Sprint 13,
A11.48's that the simulation's A11.52 rows read it. Test: `tests/test_tier11c_assumptions.py` finds every A11 id cited
in `physics/electromagnetism/fields_that_move` and the 11c simulation registered.

### Sprint 10: the direction as a lattice vector (D8, G2, A11.38)

`phase_error(cells_per_wavelength, courant, direction=(1,))` takes integers, and builds θ_i = π m_i/(N\|m\|) with \|m\|
from Tier 0's sqrt (section 4.3); the `1e-12` check goes; `diagonal(axes)` returns `(1,) * axes`. In `asin`, accept
`x.upper` up to 1 when `x.lower` < 1, the cap at the upper end of π/2 holding asin on [x.lower, 1]. Test: the phase
error on the plane's diagonal at N = 10, S = 0.5 holds the 60-digit value, and N = 2, S = 1 on a line returns a range
holding 0 (asin(1) = π/2 = Sπ/N).

### Sprint 11a: the grid as a field, its criterion (D11 a, item 86)

Register A11.54, "A grid of values as a field": its criterion the points per wavelength N of the shortest wave the run
holds, the Courant number and the order 2; Lax and Richtmyer's theorem named (section 4.5). `FieldSpace.grid_reading`
computes N from the sources and paints and refuses below N = 2 with `enforce("A11.54", ..., lift=PRECONDITION)`.
Test: a source of wavelength 1.5 cells is refused naming A11.54, and one of 2.5 cells runs.

### Sprint 11b: the grid as a field, its model error (D11 a, item 72)

Each probe reading carries, beside its rounding radius, the model error a·min(2, 2n\|asin(Sσ) − Sπ/N\|) for the
shortest wave, a its largest amplitude at the probe so far, labelled as the dispersion's model error. Test: the
radio antenna preset's probe reading carries a model error that grows with the steps and halves its rate when the cell
halves at fixed S, within the order 2.

### Sprint 12: the layer's reflection as a model error (D11 b, D15, A11.41)

`layer_reading`'s returned share R enters each probe of the grid as a model error √(R_upper) times the largest value
the probe has read (the returned wave's amplitude in proportion to the incident one's); `TARGET` and `within_target`
go, and the flag compares that model error with the scene's model tolerance, as A11.52 does. At
layer_reflection.py:216, `low_energy = _down(energy - energy_bound)` and `high_energy = _up(energy + energy_bound)`;
"left" becomes a `Quantity`. Test: a scene with an absorbing grid and a probe reads a model error proportional to the
layer's measured √R.

### Sprint 13: Liénard's power, Larmor's model error, the reaction's share (D11 c, D11 d, A11.46)

Add `lienard_power(q, v, a)` to `radiation.py` (section 4.4), quantities and vectors; `larmor_power` returns its value
with the model error P_L(γ⁶ − 1) as a labelled model error when given v; the driven-charge readings carry τ₀ω as
A11.46's model error. Test: at β = 0.5 Liénard's power lies between γ⁴ and γ⁶ times Larmor's, and Larmor's model error
covers the difference.

### Sprint 14: the refinement labelled (D11 e, R2)

`refinement.estimate` returns the labelled estimate of the A0.27 form, its label naming Richardson's extrapolation at
order 2; `trusted` asks that the observed order's range, worked from three runs' rounding radii as quantities, hold 2,
and `TOLERANCE` goes. Test: three runs with gaps in the ratio 4 pass, and a ratio of 2 fails.

### Sprint 15: the momentum account's estimate (D12, A11.45)

`interaction_momentum_rate` returns its rate and estimate as labelled estimates; h is set where the centred
difference's error (h²/6 times the third derivative, bounded by a second difference at 2h) and the floats' rounding
(u over h) balance, with that derivation on the line; `momentum_account`'s `3.0` waits on the owner's answer
(question 4). Test: the estimate's label names the refinement, and h changes with the charges' gap as derived.

### Sprint 16: the engine's look back on quantities (D13, D14)

`crossing_ratio`, `instantaneous_field_bound` and `rigid_push_bound` take and return quantities with units; Galileo's
residuals take quantities and Faraday's residual is a range holding 0; `delayed_binary` returns labelled estimates and
stops its fixed point when the contraction's remainder (1/ratio)^k times the first step is below the step's rounding,
refusing ratios at or below 1 with A11.43. Test: Faraday's residual at v = 0.3c holds 0 as a range.

### Sprint 17: the clock and the flags by the ranges (D7, D16, G6)

`FieldSpace.advance` steps while (amperes + 1)·S·ds/c ≤ t in exact rationals (`fractions.Fraction` of the floats),
and the `1e-12` goes; `simulation/propagation.py` decides each row's flag on the ratio's range: flagged, kept, or
undecided and shown as such (item 76). Test: a grid whose dt divides the scene's time exactly steps that many times;
a ratio whose range straddles the tolerance reads undecided.

### Sprint 18: Maxwell's speed named (D17)

Add `maxwell_speed(mu0, eps0)` = 1/√(μ₀ε₀) to `units.py`; the evidence preset sets Weber and Kohlrausch's ratio of
units beside the optical measurements as the bench's prediction, and the scene's c beside them as the definition. The
reading of Weber and Kohlrausch's 1857 paper for their own statement of precision waits on the owner's answer
(question 5). Test: `maxwell_speed(MU0, EPSILON0)` holds c, and the preset's rows name the ratio of units as the
prediction.

### Sprint 19 onward: vectors, units and the gaps

19a: `retarded.py` on Tier 1's `Vector` (one function a sprint: `_g`, `lienard_wiechert`, `heaviside_field`,
`force`), its private `_dot`, `_cross`, `_scale`, `_add` removed (D3, R5). 19b: `field_momentum.py`'s densities on
`Vector` (D3). 19c: `require` at entry in `radiation.py` and `retarded.py` (G5, D3). 19d: the energy and the account
in joules as quantities, the scale's rounding counted (D19). 19e: the linear radius at S = 1 (G1). 19f: √(ΠN) for the
images (G3). 19g: one-sided bounds typed (G8). The grid's operators wait on `mathematics_advanced.md` 2.5 (G4); μ₀'s
record on the Tier 11a audit (D18).

## 7. For the owner

The grid's core is sound: the Courant check judged on the exact float, κ from the exact gap (the review of
2026-10-07 holds, 1499 checks), the rounding radius against exact rational runs (0 failures), the layer's energy
identity, the discrete Poynting account, the retarded time's proven bracket and the phase error along an axis. The
defects are a piecewise path decided on its midpoint (D1), rounded quotients taken as exact (D2), tuples without
units (D3), a hypothesis counted at half its size and checked nowhere (D4), a radius whose proof needs both laws
claimed under a bend (D5), a kick's roundings partly uncounted (D6), refusals without ids or a single check (D9,
D10), and above all the passages and truncations without their model errors: the grid as a field, the layer's
reflection, Larmor's limit, the radiation reaction (D11).

Seven questions.

1. Faraday's law switched off (D5). The radius can (a) grow linearly with the steps by the bound of section 4.1, the
   run going on with a proven range, or (b) be refused under the bend. Recommended: (a), which keeps the what if
   running with its rigour, as item 89 asks of an undecided branch.
2. The grid's truncation beyond a released Gaussian (G7). With sources, walls or layers it is now a refinement
   estimate. Options: (a) keep it, labelled; (b) prove it for linear sources of known spectrum, each mode's phase
   error exact (section 4.5), and keep the estimate for walls, layers and matter. Recommended: (b), after Sprint 11b.
3. The layer's reflection (D15). The 1 % target is a fixed percentage. Recommended: the measured √R carried as a model
   error on the grid's readings and judged against the scene's model tolerance (Sprint 12).
4. The momentum account's factor 3 (D12). The refinement's estimate can be (a) declared a standard uncertainty,
   labelled, so that the account agrees within 3σ and disagrees beyond 5σ by `docs/guides/data.md`'s rule; or (b) replaced
   by a proven quadrature bound, which needs bounds on the fields' derivatives over all space. Recommended: (a) now,
   (b) when Tier 5's quadratures carry their remainders.
5. Weber and Kohlrausch (D17). Their ratio of units entered through a quotation found in search summaries, its
   uncertainty unread. Recommended: read their 1857 paper (Abhandlungen der Königlich Sächsischen Gesellschaft der
   Wissenschaften, volume 3) for their own statement of precision or the scatter of their determinations, and add
   Rosa and Dorsey's ratio of units (Bulletin of the Bureau of Standards 3, 1907) as the bench's modern figure, each
   read from the page.
6. μ₀ (D18). CODATA 2018's value is written in Tier 11a's code. Recommended: a dataset record holding CODATA 2022's
   1.25663706127(20) × 10⁻⁶ N/A² as the value used, CODATA 2018's kept as history, done in the Tier 11a audit's
   sprints.
7. The passage's refusal (D11 a). Sprint 11a refuses below N = 2 cells a wavelength, where the grid aliases the
   wave. `docs/guides/data.md` asks for a refusal where the expansion breaks down, which for the phase error's series in
   (π/N)² may lie above 2 cells. Recommended: refuse at the point the series' computed terms stop decreasing, the
   model error carried above it, creative mode recording a run below it.
