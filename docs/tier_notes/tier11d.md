# Tier 11d: optics, light in matter and where rays come from

A plane wave of light falls straight onto a slab of glass of index 1.5. Four parts in a hundred come back; the rest go on, slower, and bend if the wave came in aslant. Tier 11c's grid carries Maxwell's waves through empty space at c, cell by cell, and in its plan its last test sends that wave at that slab: the grid holds vacuum alone, `grid.set_permittivity(region, 2.25)` raises an AttributeError, and the wave passes the slab's place untouched (`docs/plans/tier11d.md`, the trigger). Glass is made of charges, and Tier 11a and 11b know how a charge answers a field. What they cannot say is how billions of shaken electrons add up to a wave that runs slower, turns at a surface and sends back a few percent.

The question is old. In the second century Ptolemy set a disc marked in degrees upright in a basin, half under water, and read where a sight line through the water met the rim for incidences of 10° to 80°. His table (D11d.1) is the first measurement of refraction that survives, and this tier sets it beside the law that took fifteen centuries to find. The modern figure for the slab is N-BK7, the commonest optical glass: its catalogue index n_d = 1.51680 at 587.6 nm (D11d.6) gives a reflection of 4.2165% at normal incidence, computed below, and `tests/test_tier11d_light_at_a_boundary.py::test_a_plane_wave_meets_glass_and_four_percent_reflects` passes on it.

This tier adds light in matter. Every law is a closed form in complex arithmetic with proven ranges, and rays are earned as the short-wavelength limit of the wave: traced exactly through glass, water and air whose indices come from measured formulas. The measurements of its history, from Ptolemy to Foucault and Michelson, stand beside the predictions, each with its source and its uncertainty.

## Why light slows in glass

### Shaken electrons and a late wave

A light wave passing through glass shakes each electron in it. Model an electron as a charge q of mass m bound by a spring of natural angular frequency ω₀, and drive it with the wave's field E₀ e^(iωt), in Feynman's sign convention for this section. Its steady displacement is

    x = (q E₀ / m) / (ω₀² − ω²) e^(iωt).

Take a thin sheet of such electrons, N per cubic metre, thickness Δz, across the wave's path. Each electron radiates, and summed over the sheet their waves add, far from it, to a plane wave proportional to the electrons' velocity iωx (Feynman, Vol. I, §30-7):

    E_sheet = −q N Δz (iω x) / (2 ε₀ c).

Below the resonance, ω < ω₀, x is in step with the passing field, and the factor −i puts the sheet's wave a quarter cycle late against it (Feynman, Vol. I, ch. 31). The wave beyond the sheet is the passing wave plus the sheet's:

    E₀ (1 − i ω (N q² / (2 ε₀ m (ω₀² − ω²))) Δz / c) ≈ E₀ e^(−i ω (n − 1) Δz / c),

with n − 1 = N q²/(2 ε₀ m (ω₀² − ω²)). A delay of (n − 1) Δz/c per sheet is the delay of a wave that crosses the sheet at c/n. Through many sheets the delays add: light in the glass runs at c/n. Where the field each electron feels is the wave's mean field, the sum through a thick medium gives

    n² = 1 + N q² / (ε₀ m (ω₀² − ω²)),

and its first-order term, for n close to 1, is the thin-sheet result: √(1 + x) and 1 + x/2 differ by at most x²/8, so the simplified formula agrees with the general one within (n − 1)²/2, 3.7 × 10⁻⁸ for air at n − 1 = 2.7 × 10⁻⁴. In a dense medium the neighbours' near fields add Lorentz's correction, and the law becomes (n² − 1)/(n² + 2) = N α/(3 ε₀), α the polarizability of one molecule (Feynman, Vol. II, ch. 32): the Lorentz–Lorenz form, which IAPWS fits for water.

The response stays in proportion to the field while the light's field is small beside the atoms' own, about 10¹¹ V/m; past that is nonlinear optics, left out. Glass and water are not magnetic in light's fields, μ_r = 1, and n = √ε_r.

### Sellmeier's formula, earned

Write the frequencies as vacuum wavelengths, ω = 2πc/λ and ω₀ = 2πc/λ₀. Then ω₀² − ω² = (2πc)² (λ² − λ₀²)/(λ² λ₀²), and each kind j of bound electron adds

    n² − 1 = Σ_j B_j λ² / (λ² − C_j),   B_j = N_j q² λ_j² / (4π² ε₀ m c²),   C_j = λ_j².

This is Sellmeier's formula (A11.62), with its constants fitted to a glass's measured indices. SCHOTT's N-BK7 has three terms (D11d.6): B = 1.039612120, 0.231792344, 1.010469450 and C = 0.006000699, 0.0200179144, 103.56065300 μm². The resonances lie at √C: 77.46 nm and 141.5 nm in the ultraviolet, 10.18 μm in the infrared. Visible light lies between them, so n falls as λ rises: 1.53085 at 400 nm, 1.51673 at 589.3 nm, 1.51306 at 700 nm, each with a range of 7 × 10⁻¹⁶ from the arithmetic. The formula reproduces all twenty indices SCHOTT prints, from 312.6 nm to 2325.4 nm, within 1.5 × 10⁻⁵ (`tests/test_tier11d_data.py`), and the engine refuses a wavelength outside that span (A11.62). The datasheet states no tolerance for a melt, so the catalogue's digits carry no uncertainty here and no comparison is drawn from them. Nor does it say whether its indices are taken against air or against vacuum; the engine reads them against vacuum. Read against air, every N-BK7 index would rise by n (n_air − 1) = 4.1 × 10⁻⁴, the critical angle in air would fall by 0.014° and the 64° prism's least deviation would rise by 0.042°, shifts larger than the ranges quoted for them below, which are ranges on the reading against vacuum.

Far from every resonance, λ² ≫ C for the ultraviolet terms, λ²/(λ² − C) = 1 + C/λ² + C²/λ⁴ + …, and n falls to Cauchy's two-term formula n = A + B/λ², a labelled fit that `indices.cauchy_through` puts exactly through two measured lines.

Water's index comes from the IAPWS formulation of 1997 (D11d.7), a Lorentz–Lorenz form in density, temperature and wavelength: at 20 °C and 589.3 nm it gives 1.333349 against vacuum and, divided by air's index, 1.33299 against air, the tabulated 1.3330. The release states 1.5 × 10⁻⁵ as the largest departure of the validated data from 400 to 700 nm, and the engine carries it as the range of every water index. Air's index comes from the modified Edlén equation (D11d.9): 1.000272 at 20 °C, 101 325 Pa and 589.3 nm, with a range of 1.9 × 10⁻⁷, Edlén against Ciddor (1.6 × 10⁻⁷) plus Birch and Downs's 3 × 10⁻⁸. Each figure keeps the uncertainty its source gives.

### Two speeds

A crest runs at the phase speed c/n. A pulse is a sum of waves of nearby colours, and its envelope runs where their phases agree, at the group speed dω/dk. With k = n ω/c,

    dk/dω = (n + ω dn/dω)/c,   and since dλ/dω = −λ/ω,   n_g = n − λ dn/dλ.

For N-BK7 at 589.3 nm, `indices.group_index` gives n_g = 1.54116 ± 3.7 × 10⁻⁶: a pulse runs 1.6% slower than a crest. The derivative is a central difference whose error is estimated from the same difference at half the step, and that estimate is the range.

### Light slower in water: Foucault, 1850

The two theories of light disagreed on one plain fact. Newton's corpuscles are pulled into the denser medium at its surface: their speed along the surface is kept and their speed across it grows, so v₁ sin θ₁ = v₂ sin θ₂, and Snell's law sin θ₁/sin θ₂ = n then requires v₂ = n v₁: light faster in water. The wave theory (below) requires v₂ = v₁/n: slower.

Foucault sent light from a turning mirror along two paths, one through a tube of water at most 3 m long, and compared the deviations of the two returned images (D11d.10, Comptes rendus 30, 551). The image whose light had crossed the water was deviated more: the water's light took longer. He states the deviations "nearly in proportion to the indices" and that a deviation over his 4 m path was observable to a thirtieth of its size. The deviation grows with the light's time on the path. If the water filled 3 m of a 4 m path (an estimate of the arrangement; the memoir gives the two lengths separately), the wave theory puts the water image's deviation at (3 n + 1)/4 = 1.25 times the air image's and the corpuscles at (3/n + 1)/4 = 0.81 times: on opposite sides, each more than five times his resolution of a thirtieth from equality. The sign is decided. The size he gives in words alone, with no figure and no uncertainty, so a comparison of sizes is undecided.

[Foucault's water: light slower than in air](preset:LIGHT_SLOWER_IN_WATER) sends two rays 3 m: one through water, one through air beside it. Their fronts stand where each path's optical length Σ n L reaches c t (A11.77). At the stop, 15 ns, the air ray's path has optical length 3.898788 m and the water ray's 4.898018 m: the water's front falls behind by (1.333349 − 1.000272) × 3 m / c = 3.333 ns, the readings' 16.338 ns against 13.005 ns. Newton's corpuscles would have put it about 2.50 ns ahead.

### Light's speed in space: Foucault, 1862

Twelve years later Foucault turned the same mirror on light's speed itself, "la vitesse absolue de la lumière dans l'espace" (C. R. 55, 501, 1862; the LIGHT_SPEED dataset). His line was folded to 20 m, and the returned image's displacement gave the time of the round trip. He gave "en nombre rond, 298 millions" of metres a second, against the 308 million "suivant les données reçues", and bounded the corrections it might need at 500 000 m/s. Read as a maximum, that bound gives σ = 500 000/√3 = 288 675 m/s (DATA.md). His figure is a speed in vacuum, so the prediction beside it is the exact c that defines the metre, 299 792 458 m/s: the gap is 1 792 458 m/s, 0.598% of c, and 6.21σ: it disagrees. His figure lay 4.6 times nearer c than the 308 million it replaced, and his bound was too small.

[Foucault's turning mirror: the speed of light in space](preset:FOUCAULT_SPEED_OF_LIGHT_1862) runs a ray of 589.3 nm out 20 m of air to a mirror and back. Its front stands at x = 11.988 m at 40 ns, has turned at the mirror by 80 ns and stands at 16.023 m, and at 130 ns is 1.038 m short of home. The round trip takes 40 m × 1.000272/c = 133.46 ns, 0.04 ns more than in space. At Foucault's speed the same trip would take 134.23 ns. The evidence row sets c beside his 2.98 × 10⁸ ± 2.89 × 10⁵ m/s: 6.21σ, disagrees.

## Angles from sines

Optics asks for angles: asin for Snell's law, atan for Brewster's angle, acos for the bow. Tier 1 holds sine and cosine as series with proven ranges (A1.8). The inverse functions come from them without a series of their own (A11.67). Where sin rises on an interval, the angle whose sine is y lies between two angles a and b whose proven sines satisfy sin a ≤ y ≤ sin b; `functions._bracket` starts from the float estimate and widens until both checks pass. Beyond |y| = ½ the sine is flat near the top and a bracket is wide, so the half angle is used:

    asin(y) = π/2 − 2 asin(√((1 − y)/2)).

An argument whose range reaches past 1 is held at the end, since every sine lies within [−1, 1]; one wholly past 1 is refused, and Snell's law turns that refusal into total reflection (below). The exponential is summed after its argument is halved k times to |x/2^k| ≤ ½ and squared back; sinh and cosh follow. Bessel's J₀ and J₁ are summed from their alternating series, the first term left out bounding the rest, for the round aperture and the fibre.

### Phasors

A steady wave of one colour is a phasor: its field at a point is the real part of a e^(−iωt), and a carries the amplitude and the phase in one complex number. Two waves meeting at a point add as phasors; reflection multiplies by a complex coefficient. A `Complex` is a pair of quantities of one dimension, each with its own range (A11.58), and e^(iθ) = cos θ + i sin θ comes from Tier 1's series. The check is Euler's: the engine's e^(iπ) is (−1 ± 2.2 × 10⁻¹⁵) + i (2.3 × 10⁻¹⁶ ± 1.1 × 10⁻¹⁵), which holds −1. A square root whose range reaches across the negative real axis, the cut where the root jumps sign, is undecided and refused.

## Crests that keep in step

### The boundary conditions

Maxwell's laws in integral form, applied to a thin loop and a thin box that straddle a boundary between two media, fix what passes across it. Shrink the loop until its short sides vanish: the circulation of E equals minus the rate of change of the flux through a loop of no area, zero, so the tangential E is the same on both sides. The same loop for H gives the tangential H continuous where no surface current flows. The box gives the normal D = ε E and the normal B continuous. Every law of reflection and refraction below follows from these four.

### Snell's law

A plane wave meets a flat boundary. Along the boundary, the incident, the reflected and the transmitted waves must rise and fall together at every point and moment, or the tangential E would match at one point and fail at the next. Each wave varies along the surface as e^(i k_x x), so their wavenumbers along the surface agree:

    k₁ sin θ₁ = k₁ sin θ_r = k₂ sin θ₂,   k = 2π n / λ,

with λ the vacuum wavelength and each angle measured from the normal. The first equality gives the law of reflection, θ_r = θ₁. The second gives Snell's law,

    n₁ sin θ₁ = n₂ sin θ₂.

A plane wave at 30° into N-BK7 (n_d = 1.51680) turns to asin(sin 30°/1.51680) = 19.247°, and at n = 1.5 to 19.471° (`fresnel.snell`, its range 1.4 × 10⁻¹³ degrees).

### Ptolemy's table against the sine law

Ptolemy's pairs for air into water (D11d.1, A. M. Smith's translation of the Optics, Book V, Table V.1) stand below beside Snell's law with water's index against air, 1.33299 ± 1.5 × 10⁻⁵ at 20 °C and 589.3 nm (D11d.7). Smith states the table's accuracy as "to within around half a degree"; read as a bound a on a rectangular distribution, it gives σ = a/√3 = 0.289° (DATA.md). The predictions are read from [Ptolemy's table of refraction](preset:PTOLEMY_AGAINST_SNELL), whose eight rays enter water at Ptolemy's incidences:

| Incidence | Ptolemy | Snell, n = 1.33299 | Ptolemy − Snell | Separation | Verdict | Each pair's own index |
|---|---|---|---|---|---|---|
| 10° | 8° | 7.4852° | +0.51° | 1.78σ | agrees | 1.2477 |
| 20° | 15½° | 14.8673° | +0.63° | 2.19σ | agrees | 1.2798 |
| 30° | 22½° | 22.0304° | +0.47° | 1.63σ | agrees | 1.3066 |
| 40° | 29° | 28.8303° | +0.17° | 0.59σ | agrees | 1.3259 |
| 50° | 35° | 35.0774° | −0.08° | 0.27σ | agrees | 1.3356 |
| 60° | 40½° | 40.5181° | −0.02° | 0.06σ | agrees | 1.3335 |
| 70° | 45½° | 44.8258° | +0.67° | 2.34σ | agrees | 1.3175 |
| 80° | 50° | 47.6291° | +2.37° | 8.21σ | disagrees | 1.2856 |

The sine law agrees with every entry to 70° and disagrees at 80°, where Ptolemy's 50° lies 2.37° above it, 8.21σ. The scan of Table V.1 is unclear at 40°; the text reads 29°, used here.

The table hides a second finding. Its first differences are 7½°, 7°, 6½°, 6°, 5½°, 5°, 4½°: the second differences are −½° at every step, exactly, a property no set of independent readings has (`tests/test_tier11d_data.py`). Solve r = a i + b i² through the first two pairs: 10a + 100b = 8 and 20a + 400b = 15½ give b = −0.0025 and a = 0.825, and

    r = 0.825 i − 0.0025 i²

reproduces all eight entries. His glass table (Table V.2) follows r = 0.725 i − 0.0025 i², with the same second difference. Ptolemy read some angles and filled the rest by an arithmetic rule, as Smith's notes 8 and 9 observe. The residuals against the sine law show it: an S, positive at small angles, near zero at 50° and 60°, then rising, a systematic curve far from random scatter. Each pair's own index, sin i/sin r, runs from 1.248 up to 1.336 and back to 1.286, where a law of sines would give one number. The index fitted to the whole table, least squares in ln(table/Snell), is 1.3057 (`ptolemy_fitted_index`), and its residuals keep the S: +0.36° at 10°, −1.05° at 60°, +1.04° at 80°. A σ estimated from that scatter would be circular, so no verdict comes from it (DATA.md, rule 3); the verdicts above use Smith's stated half degree.

The sine law had to wait. Ibn Sahl drew it for burning lenses in Baghdad around 984; Thomas Harriot found it in 1602 and Willebrord Snell around 1621, neither publishing; Descartes printed it in 1637, and Fermat derived it from least time in 1662 (below).

### Fresnel's coefficients

Take s-light, its E across the plane of incidence along y, and let E_i, E_r and E_t be the incident, reflected and transmitted amplitudes at the surface. In a medium of index n a plane wave's H is (n/Z₀) k̂ × E, Z₀ the impedance of vacuum. Tangential E continuous:

    E_i + E_r = E_t.

Tangential H continuous, its component along the surface carrying cos θ:

    n₁ cos θ₁ (E_i − E_r) = n₂ cos θ₂ E_t.

Put the first into the second and solve. With c₁ = cos θ₁ and c₂ = cos θ₂,

    r_s = E_r/E_i = (n₁ c₁ − n₂ c₂)/(n₁ c₁ + n₂ c₂),   t_s = 1 + r_s = 2 n₁ c₁/(n₁ c₁ + n₂ c₂).

For p-light, E in the plane of incidence, H lies along y and is wholly tangential: n₁ (E_i + E_r) = n₂ E_t, and the tangential E gives c₁ (E_i − E_r) = c₂ E_t. Eliminate E_t:

    r_p = (n₂ c₁ − n₁ c₂)/(n₂ c₁ + n₁ c₂),   t_p = 2 n₁ c₁/(n₂ c₁ + n₁ c₂).

`fresnel.Coefficients` holds the general form with the permeabilities μ₁ and μ₂, which reduces to these at μ = 1 (A11.57). The power reflected is R = |r|². The power transmitted per unit area of surface carries the second medium's impedance and the beam's change of width: T = (n₂ c₂/(n₁ c₁)) |t|². For s, with a = n₁c₁ and b = n₂c₂, R + T = ((a − b)² + 4ab)/(a + b)² = 1: no power is lost at a boundary between two lossless media. The engine computes T as 1 − R, refuses it for an absorbing medium, and checks R + T against 1 within 10⁻¹⁴ at five angles for both polarizations.

At normal incidence c₁ = c₂ = 1, r_s becomes (n₁ − n₂)/(n₁ + n₂) and r_p its negative, a sign of the convention that takes p-light's E in the plane of incidence; both give

    r = (n₁ − n₂)/(n₁ + n₂),   R = ((n₁ − n₂)/(n₁ + n₂))²:

0.04 exactly for n = 1.5, and (0.51680/2.51680)² = 4.21646% for N-BK7 at n_d, the trigger's figure, its range 4 × 10⁻¹⁷. The simplified formula agrees with the general one near normal incidence, and the engine measures how near. Unpolarized light's reflection, the mean of R_s and R_p, departs from 4.21646% by 9.4 × 10⁻⁷ at 5°, 1.58 × 10⁻⁵ at 10°, 2.7 × 10⁻⁴ at 20° and 1.56 × 10⁻³ at 30°. Doubling the angle from 5° to 10° multiplies the departure by 16.9: the mean departs as θ⁴, since R_s rises and R_p falls by equal amounts at order θ². Within 10° of the normal, the normal formula holds to 4 × 10⁻⁴ of itself.

| Incidence on N-BK7, n = 1.51680 | R_s | R_p | Unpolarized |
|---|---|---|---|
| 0° | 4.2165% | 4.2165% | 4.2165% |
| 30° | 6.0661% | 2.6783% | 4.3722% |
| 45° | 9.5978% | 0.9212% | 5.2595% |
| 56.6038°, Brewster's angle | 15.5287% | 1.1 × 10⁻²⁷ % | 7.7644% |
| 60° | 18.2347% | 0.1570% | 9.1959% |
| 80° | 54.5142% | 23.5751% | 39.0447% |

Each figure carries a range below 10⁻¹⁴ from the arithmetic; N-BK7's catalogue index carries no stated tolerance, so the table is the law's, for that index.

Going from a lower index to a higher, r is negative at normal incidence: the reflected wave is flipped by half a wave. From glass to air it is positive. That flip makes the thinnest part of a soap film black and the centre of Newton's rings dark (below).

## Where rays come from

### Fermat's principle from waves

Huygens drew every point of a wavefront as a source of wavelets; Fresnel gave each wavelet its phase, 2π L/λ along an optical path of length L = ∫ n ds. Light arriving at a point is the sum of the wavelets over every path from the source. Along most paths a small change of route changes L by many wavelengths, and neighbouring paths arrive with every phase and cancel. Near a path where L is stationary, its first variation zero, neighbours arrive within a fraction of a wavelength of one another and add. The ray is that path (Feynman, Vol. I, ch. 26; his QED (1985) draws the same sum as arrows). Fermat's principle is the rule that survives as λ → 0:

    δ ∫ n ds = 0.

The paths that add lie within a band where L differs from the stationary path's by less than about λ/2. At a distance L from an aperture that band has a half-width near √(λ L), Fresnel's first zone. A ray describes the light where the aperture's half-width a is many zones across: where the Fresnel number a²/(λ L) is large (A11.60). Each ray then carries a lateral blur λ L/a, the first dark fringe of the aperture's far-field pattern: an estimate, its bound unproven (`rays.blur`).

### Snell's law from least time

A ray runs from A, a height a above a flat boundary, to B, a depth b below it and a horizontal distance d further on, and crosses the boundary at x. Its optical length is

    L(x) = n₁ √(a² + x²) + n₂ √(b² + (d − x)²),
    dL/dx = n₁ x/√(a² + x²) − n₂ (d − x)/√(b² + (d − x)²) = n₁ sin θ₁ − n₂ sin θ₂.

The derivative is zero at Snell's law, and since d²L/dx² = n₁ a²/(a² + x²)^(3/2) + n₂ b²/(b² + (d − x)²)^(3/2) > 0, the path is the least. `rays.fermat_crossing` finds the crossing by bisection on the sign of dL/dx, its range proven, with no use of Snell's law. Speeds work as well as indices, with 1/v in place of n. A lifeguard 20 m up the beach runs at 7 m/s on sand and swims at 2 m/s to a swimmer 10 m out and 30 m along: the quickest path bends at the waterline with sin θ₁/sin θ₂ = 7/2 = 3.5, and the engine's crossing gives 3.5 within its range (`tests/test_tier11d_rays.py`).

[The lifeguard's quickest path: Snell's law from least time](preset:LIFEGUARD_FERMAT) lays the beach out on an optical table. The path of least time crosses the waterline at 27.6212 m along and takes 10.0112 s; the straight line takes 11.1117 s, 1.1005 s longer. On the sand sin θ₁ = 0.809964 and in the water sin θ₂ = 0.231418, and their ratio reads 3.5 ± 9 × 10⁻¹⁵, the ratio of the speeds. By hand: √(20² + 27.6212²)/7 + √(10² + 2.3788²)/2 = 4.8717 + 5.1395 = 10.0112 s.

### A ray traced exactly

A ray is a point and a unit direction, each with proven ranges. It runs straight in a uniform medium, and its next surface is the nearest proven hit among flat pieces (segments in a plane, discs in space) and round ones (circles and spheres, or a lens's cap). For a sphere of radius R the hits lie at t = b ∓ √(b² − q), with b = (centre − start) · d and q = |start − centre|² − R². At the hit, with N the unit normal facing the ray, cos i = −d · N and η = n₁/n₂, Snell's law in vector form follows from the two parts of the direction. The part along the surface scales by η, since n₁ sin i = n₂ sin t, and the part along the normal becomes cos t:

    t̂ = η d + (η cos i − cos t) N,   cos t = √(1 − η² (1 − cos² i)),

and the reflected direction is d + (2 cos i) N. Where 1 − η²(1 − cos² i) is surely negative the ray reflects wholly; where its range holds zero the ray is at the critical angle within its ranges, and the trace is refused (A11.59). So is a hit within the ranges of an edge, a graze along a surface, two surfaces met at one place within their ranges, and a ray whose medium does not match the side of the surface it meets. At each partial reflection the ray's power splits by Fresnel's unpolarized share (R_s + R_p)/2; with split on, every reflected share above a thousandth of the starting power is traced as its own path. The same code traces in space, through discs and spheres, since the vectors' axis count is their own.

The optical length Σ n L of each piece is kept with the path. The scene places each ray's front where that length reaches c t (A11.77): light leaves its sources at time zero and runs at c/n. The paths themselves are traced once through the elements as they stand, and an element moved by hand is re-traced at once. That is the idealization of a steady state: it holds while the elements move slowly beside light, which crosses a metre of air in 3.336 ns. The elements are rigid, as Tier 6's bodies are, and their shapes are exact.

## Polarization and Malus's law

### Brewster's angle, why it must be so

The reflected wave is radiated by the electrons of the glass, shaken by the transmitted wave along its E. A dipole radiates nothing along its own axis. For p-light the transmitted E lies in the plane of incidence, across the transmitted ray. When the reflected ray is at right angles to the transmitted one, the electrons swing along the reflected direction itself, and no p-light can leave that way. Fresnel's r_p says the same. It vanishes where n₂ c₁ = n₁ c₂. With Snell's law n₁ s₁ = n₂ s₂ (s for the sines), multiply the two: n₁ n₂ s₁ c₁ = n₁ n₂ s₂ c₂, so sin 2θ₁ = sin 2θ₂. The two angles differ, so 2θ₁ = π − 2θ₂:

    θ₁ + θ₂ = 90°,   and then s₂ = c₁, so   tan θ_B = n₂/n₁.

For N-BK7 at n_d, θ_B = 56.6038°, where R_p falls below 10⁻²⁷ within its range and R_s is 15.53%; for water against air at 589.3 nm, 53.1229° ± 0.0003°. The s-light reflects at every angle. Unpolarized light reflected at θ_B is wholly s-polarized: a sheet of glass at that angle is a polarizer.

[Brewster's angle at water](preset:BREWSTERS_ANGLE) sends unpolarized light into a pool at 40°, 53.12° and 70°, each ray split by Fresnel's weights. At 53.12° the refracted ray runs at 36.8754° from the normal, and 53.12° + 36.8754° = 89.995°: reflected and refracted stand at right angles, within the 0.003° by which 53.12° falls short of 53.1229°. The reflected share is 3.913% of the power, half of R_s = sin²(θ₁ − θ₂)/sin²(θ₁ + θ₂) = sin² 16.245° = 7.83%, since half the unpolarized light is p and none of that reflects. At 40° the reflection is 2.450% and at 70°, 13.35%.

### Brewster's table, 1815

Brewster measured the polarizing angle of eighteen bodies and stated the law in his own words: "the index of refraction is the tangent of the angle of polarisation" (D11d.8, Phil. Trans. 105, 125). His table sets an angle calculated from each body's index beside the angle he observed (air, observed "45 or 47", is left out):

| Body | Calculated by tan θ = n | Observed | Observed − calculated |
|---|---|---|---|
| water | 53°11′ | 52°45′ | −26′ |
| fluor spar | 55°9′ | 54°50′ | −19′ |
| obsidian | 56°6′ | 56°3′ | −3′ |
| rock crystal | 56°58′ | 57°22′ | +24′ |
| Iceland spar | 58°51′ | 58°23′ | −28′ |
| zircon | 63°0′ | 63°8′ | +8′ |
| diamond | 68°1′ | 68°2′ | +1′ |
| chromate of lead | 68°3′ | 67°42′ | −21′ |

Over all seventeen bodies the observed angles fall below the calculated by 174′ in sum and rise above by 85′ (`tests/test_tier11d_data.py`). Brewster prints no uncertainty. The scatter of his observed angles about his calculated ones, in logarithmic residuals over seventeen bodies, is 0.51%: 16.2′ at water's 52°45′. That σ is estimated from scatter, labelled so, and measures his instrument and his indices together; it cannot test the tangent law with his own indices, which it was drawn from (DATA.md, rule 3).

Set beside a different prediction, the tangent law with water's modern index against air (IAPWS, 1.33299 ± 1.5 × 10⁻⁵), it gives a verdict. The prediction is 53.1229°, 3187.38′, and his observation 52°45′ = 3165′ ± 16.2′: 1.38σ, agrees (the preset's evidence row). His own calculated 53°11′ is the tangent of his index for water, tan 53°11′ = 1.3359.

### Malus's law, by Jones's vectors

A steady beam's polarization is the pair of phasors (E_x, E_y) across it, Jones's vector (A11.75). An ideal polarizer with its axis at angle α keeps the part along the axis: the projection

    P(α) = [[cos² α, cos α sin α], [cos α sin α, sin² α]].

On light polarized along x, P(θ) leaves (cos² θ, cos θ sin θ), of intensity cos⁴ θ + cos² θ sin² θ = cos² θ. That is Malus's law, I = I₀ cos² θ, which he found in 1808 looking through a crystal at sunlight reflected from the Luxembourg palace's windows. Unpolarized light is an even, incoherent mix of two crossed states, each passing on its own, so one polarizer passes half. Two crossed polarizers pass nothing. Put a third between them at 45°: ½ × cos² 45° × cos² 45° = 1/8, and the engine's product of matrices gives 0.125 within its range (`tests/test_tier11d_polarized_and_guided.py`). A plate that delays one axis by a quarter wave, set at 45° to linear light, gives (1, −i)/√2 up to a phase, circular light, of which every polarizer passes half.

## Light where no ray can go

### Total reflection

From glass into air, sin θ₂ = n₁ sin θ₁/n₂ reaches 1 at the critical angle θ_c = asin(n₂/n₁): 41.2452° for N-BK7 at n_d against vacuum, and 41.2613° ± 2 × 10⁻⁵° against air at 589.3 nm. Past it no transmitted wave can keep in step along the surface: its wavenumber along the surface would exceed its whole wavenumber. Snell's law raises TotalReflection, and a ray reflects wholly (A11.57, A11.59). In complex arithmetic the law keeps going. cos θ₂ = √(1 − sin² θ₂) becomes i q with q = √(sin² θ₂ − 1), the root whose wave dies away from the surface. Then

    r_s = (n₁ c₁ − i n₂ q)/(n₁ c₁ + i n₂ q),

a complex number over its conjugate: |r_s| = 1 exactly, and so for r_p. Every bit reflects. The phases differ: for n = 1.5 at 45°, the engine gives −36.870° for s and −73.740° for p, that is −2 atan(1/3) and −2 atan(¾). Two reflections inside a glass block, at the angle where each shifts s against p by an eighth of a wave, make a quarter-wave difference: Fresnel's rhomb, which turns linear light circular.

### The evanescent wave

Past the critical angle the field beyond the surface varies as e^(i k₂ z cos θ₂) = e^(−κ z), with

    κ = (2π/λ) √(n₁² sin² θ₁ − n₂²).

For n₁ = 1.5 at 45° into air at 500 nm, n₁² sin² θ₁ = 1.125 and the field falls e-fold in 1/κ = 500 nm/(2π × 0.35355) = 225.08 nm. It carries no power across on average: a wave that only dies away has a real admittance of zero.

### Light that tunnels

Bring a second block within that distance and the dying field reaches it and starts a wave again: light crosses a gap where no ray can. For s-light through a gap d of index n₂ between blocks of index n₁, the closed form is the barrier transmission of a particle that tunnels,

    T = 1 / (1 + ((k₁² + κ²)/(2 k₁ κ))² sinh²(κ d)),   k₁ = (2π/λ) n₁ cos θ₁.

The engine reaches the same light by a second road, the gap as a layer of the stack below, and the two agree within their ranges:

| Gap, at 45° and 500 nm, n = 1.5 | T, closed form | T, the layer's matrix |
|---|---|---|
| 100 nm | 0.630775 | 0.630775 |
| 200 nm | 0.260770 | 0.260770 |
| 500 nm | 0.0170472 | 0.0170472 |

The gap of 500 nm is 2.2 decay lengths, and T falls as e^(−2κd) once κd ≫ 1. This is frustrated total reflection, which Newton saw (Opticks, Book II, Part I, Observation 1) as light passing between two prisms pressed nearly together, over a spot wider than where they touched.

[Light across a gap where no ray can go](preset:LIGHT_TUNNELS) sets two blocks of N-BK7 apart by an air gap and sends s-light of 500 nm at 45° inside the glass, past the critical angle of 41.1067° at that wavelength. The field in the gap falls e-fold in 200.96 nm, 1/κ with κ = (2π/λ) √(n² sin² 45° − 1), n the glass's index against the air. The closed form and the stack of layers agree to their last digit: 0.6100 of the light crosses a gap of 100 nm, 0.2356 one of 200 nm and 0.01163 one of 500 nm, and the ray model gives 0 for each.

### Light trapped in a glass rod

[Light trapped in a glass rod](preset:OPTICAL_FIBRE) sends rays into the end of an N-BK7 rod 4 mm thick at 20° and 45°, once in air and once in water. In air the 20° ray refracts to 13.036° and meets each wall at 76.96°, the 45° ray to 27.797° and meets the walls at 62.20°; both exceed the critical angle 41.26°, and the readings show 7 and 16 total reflections before each leaves the far end at its starting angle. In water the glass's index against the water is 1.137532 ± 10⁻⁵ and the critical angle 61.534° ± 0.002°. The 20° ray, refracted to 17.498°, meets the walls at 72.50° and is kept, 10 reflections; the 45° ray refracts to 38.434°, meets its first wall at 51.57°, short of 61.53°, and leaves into the water at 63.0° from the wall's normal.

A fibre's core of index n₁ clad in n₂ keeps every ray entering from a medium n₀ within asin(NA/n₀) of the axis, NA = √(n₁² − n₂²) (A11.76): for a core of 1.4475 in a cladding of 1.4440, NA = 0.1006 and the half-angle is 5.774°. Bent, a guide 2a wide keeps every ray along it while its middle's radius R satisfies R ≥ a (n₁ + n₂)/(n₁ − n₂): the ray hugging the inner wall meets the outer at sin i = (R − a)/(R + a), least of all, so five half-widths for glass of 1.5 in air. The waves a round core holds are counted by V = (2π a/λ) NA; below 2.405, the first zero of J₀, it holds one. A core of radius 4.1 μm at 1.55 μm has V = 1.67: one mode.

## Thin films

### Airy's sum

A film of index n₂ and thickness d lies between media n₁ and n₃. Light reflects at its top with r₁₂, and what enters bounces between its faces, gathering a phase δ = (2π/λ) n₂ d cos θ₂ each way across. Each bounce adds a wave, and the reflected field is the sum of a geometric series:

    r = r₁₂ + t₁₂ t₂₁ r₂₃ e^(2iδ) Σ_k (r₂₁ r₂₃ e^(2iδ))^k = r₁₂ + t₁₂ t₂₁ r₂₃ e^(2iδ)/(1 − r₂₁ r₂₃ e^(2iδ)).

Stokes's relations from reversing the rays, r₂₁ = −r₁₂ and t₁₂ t₂₁ = 1 − r₁₂², put it over one denominator:

    r = (r₁₂ + r₂₃ e^(2iδ)) / (1 + r₁₂ r₂₃ e^(2iδ)),

exact for one layer (A11.68). For many layers the engine multiplies each layer's characteristic matrix, [[cos β, −i sin β/Y], [−i Y sin β, cos β]] with β = δ and Y = n cos θ for s-light, which carries the tangential E and H across the layer exactly for one plane wave. For a film of index 1.33 and 300 nm in air at 550 nm, Airy's sum and the matrix give one reflection within their ranges (`tests/test_tier11d_light_at_a_boundary.py`).

### A soap film's black top

A soap film, n = 1.33 in air: the top face flips the reflection (air to water, r₁₂ < 0) and the bottom face does not (r₂₃ > 0). A film far thinner than a wavelength reflects its two waves nearly opposite, and they cancel: at 550 nm a film 5 nm thick reflects 0.048%, the black film at the top of a draining soap bubble. At a quarter wave, d = λ/(4n) = 103 nm, the path difference 2nd = λ/2 and the flip together put the two in step: 7.71%. At a half wave, 206 nm, they cancel again: 0.0011%. Without the half-wave flip the thinnest film would reflect most and the top of the film would shine.

[A soap film: bands by thickness, a black top](preset:SOAP_FILM_COLOURS) reads the film of water in air at three colours. A quarter wave, λ/4n, is 83.98 nm thick for 450 nm, 103.02 nm for 550 nm and 122.03 nm for 650 nm, and there each colour reflects most, 0.0807, 0.0788 and 0.0776: by hand, at 550 nm, ((1 − n²)/(1 + n²))² with n = 1.3343 against the air gives 0.0788. A tenth of a quarter wave reflects 0.0021, and zero thickness 1.8 × 10⁻¹⁴ ± 2 × 10⁻¹⁴, zero within its range: the black top. Its what-if, the half-wave flip removed, makes the top reflect 0.0788.

### A coating that cancels the reflection

A layer of index n_c and thickness λ/(4 n_c) on glass n_s in air: at its wavelength δ = π/2, e^(2iδ) = −1, and

    r = (r₁₂ − r₂₃)/(1 − r₁₂ r₂₃),   R = ((n₀ n_s − n_c²)/(n₀ n_s + n_c²))².

It is zero when n_c = √(n₀ n_s): 1.2316 on N-BK7, where the engine's stack gives 7 × 10⁻³¹ at 550 nm, against 4.2165% for the bare glass. Magnesium fluoride, the usual coating, has an index near 1.38 whose source this tier has not traced (D11d.11, left out); at 1.38, a chosen index, a quarter-wave layer leaves 1.284%.

[A quarter-wave coating on glass](preset:ANTI_REFLECTION_COATING) coats N-BK7 with two layers a quarter wave thick at 589.3 nm. The ideal one, of the chosen index 1.2316, 119.62 nm thick, reflects 9.9 × 10⁻⁹ against the bare glass's 0.042102; it is not quite zero because √(n_air n_glass) is 1.231723 at that wavelength. Away from its wavelength it reflects 0.0206 at 400 nm and 0.0026 at 700 nm. The second layer takes magnesium fluoride's index from its formula, 1.377712, an index whose source this tier has not traced (D11d.11), and leaves 0.01244 at 589.3 nm.

## Two slits

### Waves that add

Light that interferes comes from one source and is coherent: its parts keep a fixed phase to one another, and the field at a point is the sum of their phasors (A11.69). Two slits a distance d apart, lit by one plane wave, send waves of equal amplitude to a point at distances r₁ and r₂. Their sum is e^(ikr₁) + e^(ikr₂), of squared size

    |e^(ikr₁) + e^(ikr₂)|² = 2 + 2 cos(k Δ) = 4 cos²(k Δ/2),   Δ = r₂ − r₁,

four times one slit's intensity where Δ is a whole number of wavelengths, zero where it is a half number. Far away, Δ = d sin θ and

    I/I₀ = cos²(π d sin θ/λ),   bright at d sin θ = m λ.

The far-field form agrees with the exact path difference within a bound found in two lines. For slits at (0, ±d/2) and a point at distance ρ from their midpoint, r₂² − r₁² = 2 y d, so Δ = 2 y d/(r₁ + r₂). A triangle's median is at most half the sum of its two sides, and the sides' squares sum to 2ρ² + d²/2, so 2ρ ≤ r₁ + r₂ ≤ √(4ρ² + d²). With sin θ = y/ρ,

    d sin θ / √(1 + d²/(4ρ²)) ≤ Δ ≤ d sin θ:

the far-field Δ is high by at most d²/(8ρ²) of itself, 5 × 10⁻⁹ for slits 0.2 mm apart seen from 1 m.

Slits 1.5 λ apart give bright fringes at 0° and asin(1/1.5) = 41.8103°, and dark ones at asin(1/3) = 19.4712° and at 90°. The engine's phasor sum of two sources 10⁶ wavelengths away agrees with the closed form within 10⁻⁵ at five angles (`tests/test_tier11d_waves_that_add.py`). Slits of width a multiply the pattern by one slit's sinc²(π a sin θ/λ), the sum of Huygens's wavelets across the opening. N slits give

    I/I₀ = (sin(N ψ)/(N sin ψ))² sinc²(π a sin θ/λ),   ψ = π d sin θ/λ,

the sum of N phasors in a geometric series. The bright orders stay at d sin θ = m λ and sharpen as N grows, with N − 1 zeros between them, so a grating separates two wavelengths whose difference is λ/(m N) (Rayleigh's criterion).

[Young's two slits: a wavelength from a screen](preset:YOUNGS_DOUBLE_SLIT) puts Young's yellow, 576.58 nm, through two slits 10 μm wide and 0.2 mm apart onto a screen 1 m away. The closed form's spacing λL/d is 2.8829 mm; the bright fringes stand at 2.8805, 5.7611, 8.6417 and 11.5225 mm. Read back from the fourth, d sin θ/4 gives 576.09 nm, 0.49 nm short. The slits' own width does it: each slit's pattern sinc²(π a sin θ/λ) falls across the fringe and pulls its peak toward the centre by (a/d)(λ/(π d))(cot β − 1/β) in sin θ, with β = π a sin θ/λ = 0.628, a shift of 8.6 × 10⁻⁴ of itself, the read-back's.

### Young's wavelengths, 1802

Young passed sunlight through two slits and saw the fringes; in his Bakerian Lecture he gave the first table of the length of an undulation (D11d.3, Phil. Trans. 92, 12), drawn from Newton's rings. Converted at the exact 25.4 mm to the inch:

| Young's colour | Inch, as printed | nm |
|---|---|---|
| extreme red | 0.0000266 | 675.6 |
| red | 0.0000256 | 650.2 |
| yellow | 0.0000227 | 576.6 |
| green | 0.0000211 | 535.9 |
| blue | 0.0000196 | 497.8 |
| violet | 0.0000174 | 442.0 |
| extreme violet | 0.0000167 | 424.2 |

Fifteen entries in all. His yellow lies 1.0% above four times the air's thickness at the brightest part of Newton's first ring, 570.8 nm (below), the source he drew it from. Colour names have no defined wavelengths and Young prints no uncertainty, so a comparison with a modern figure is undecided: the table stands as the first measurement of a wavelength. Turned around, it predicts a fringe spacing. With his yellow through slits 0.2 mm apart onto a screen 1 m away, y_m = L tan(asin(m λ/d)) puts the first bright fringe 2.883 mm from the centre; the small-angle form m λ L/d agrees within 4 × 10⁻⁶ of itself, since tan(asin x) = x (1 + x²/2 + …) and x = 2.9 × 10⁻³.

### Michelson's interferometer, and the moving Earth

A half-silvered mirror splits a beam into two arms at right angles; mirrors return each, and the halves meet again. With equal beams whose round trips differ by δ, the light toward the detector is

    I/I_max = (1 + cos(2π δ/λ))/2 = cos²(π δ/λ).

Moving one mirror by a quarter wave turns bright to dark; each fringe that passes is half a wavelength of mirror travel.

In 1887 light was a wave, and every wave known moved through something: the ether. If the ether stood still while the Earth ran through it at v, light along an arm of length L would go out at c − v and back at c + v:

    T_along = L/(c − v) + L/(c + v) = (2L/c) / (1 − β²),   β = v/c.

Across the motion, light must aim upstream, and its speed across is c√(1 − β²):

    T_across = (2L/c) / √(1 − β²).

Turning the instrument through a right angle swaps the arms, so the fringes move by twice c (T_along − T_across)/λ:

    ΔN = (4L/λ) (1/(1 − β²) − 1/√(1 − β²)) ≈ (4L/λ)(β²/2) = 2 L β²/λ,

the next term of order β⁴, smaller by a factor near β², 10⁻⁸. Michelson and Morley's arms were folded to a light path of about 11 m, 2 × 10⁷ wavelengths of yellow light, and the Earth's orbital speed gives β = 10⁻⁴: ΔN = 0.400 fringe, their own figure (`interference.ether_fringe_shift`, its range 3 × 10⁻⁸ fringe).

They found "the actual displacement was certainly less than the twentieth part of this, and probably less than the fortieth part" (Am. J. Sci. 34, 333 (1887), the RELATIVITY dataset). Each is an upper limit with its confidence in the source's words: below 0.02 fringe "certainly", below 0.01 "probably". An upper limit is no standard uncertainty, and the comparison follows DATA.md's rule for bounds: the still ether's 0.400 fringe lies 20 times above the certain bound, every value it allows above it: excluded.

[Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH) sets two arms of 11 m in air on a still table, a mirror at the end of each, and a ray of 550 nm along each. At 80 ns each has returned: optical length 33.50915 m and 111.77 ns for both, equal to the last digit. On the table light runs at c/n in every direction, and turning it changes nothing. The evidence row reads the still ether's 0.4 fringe beside the bound of 0.02, excluded. The same team measured Fresnel's drag in moving water as 0.434 "with a possible error of ±.02" (1886), beside Fresnel's (n² − 1)/n² = 0.437; the kind of error a "possible error" is, the paper leaves unstated, so that comparison is undecided.

## Newton's rings

A convex lens of radius of curvature R rests on a flat glass. At a distance r from the point of contact the air between them is

    t = R − √(R² − r²) = r²/(2R) + r⁴/(8R³) + …,

and the first term holds within t/(2R) of itself, 7 × 10⁻⁸ for the first ring under a lens of R = 1 m. Light reflects from the bottom of the lens (glass to air, no flip) and from the top of the flat (air to glass, a half-wave flip). The two waves meet with a path difference 2t, and the flip adds half a wave:

    bright where 2t = (m − ½) λ,   dark where 2t = m λ,   m = 1, 2, 3, … ;

and the centre, t = 0, is dark. The brightest parts sit where the air is 1, 3, 5, 7, … quarter wavelengths thick, at radii r_m = √((m − ½) λ R).

Newton measured them in the Opticks (D11d.2). He found the brightest parts of the first six rings where the air was 1, 3, 5, 7, 9 and 11 parts of 1/178 000 of an inch thick, and the first dark ring at 1/88 739 and 1/88 850 of an inch with two object glasses, rays about 4° from the perpendicular, which he reduced to 1/89 000 for perpendicular rays. The odd sequence is the flip's. The first bright thickness is a quarter wave, so

    λ = 4 × (1/178 000) inch = 570.8 nm,

and the dark ring's 1/89 000 inch is half a wave, the same 570.8 nm: a yellow near where white light's rings look brightest. Newton prints his figures without an uncertainty, so no verdict is drawn; the engine finds the gap under each bright ring at 1, 3, 5, 7, 9 and 11 of his units within 10⁻⁴ (`tests/test_tier11d_waves_that_add.py`). Newton explained the same sequence by "fits of easy reflection and of easy transmission" that his corpuscles took on and lost as they went, a periodicity of the light itself. Young read the period as a wavelength and the dark centre as the flip.

[Newton's rings: a dark centre](preset:NEWTONS_RINGS) lays a lens of 1 m radius on a flat of N-BK7 in light of 570.95 nm. Where the glasses touch the reflection reads 2 × 10⁻³¹, dark. The bright rings stand at radii 0.534226, 0.925306, 1.194565, 1.413428, 1.602677 and 1.771826 mm, where the air's gap is 1.00001, 3.00004, 5.00007, 7.0001, 9.00012 and 11.0002 of Newton's 1/178 000 inch; the first ring by the closed form √(λR/2), λ the wavelength in air, is 0.5342258 mm. Each evidence row reads undecided, Newton's figures having no uncertainty. Its what-if without the half-wave flip makes the centre bright.

## The spot that should not be there

### Wavelets behind an obstacle

Every point of a wavefront is a source of wavelets (Huygens), and the field beyond an aperture is the sum of the wavelets from its open parts with their phases (Fresnel). Light is treated as one scalar wave, its polarization set aside (A11.70). In 1818 Fresnel sent the theory to the Academy's prize competition. Poisson, a judge, drew from it a consequence he took for an absurdity: in the shadow of an opaque disc, at its very centre, the theory gives a bright spot. Arago looked, with a disc 2 mm across stuck to a glass plate with soft wax, and saw it (D11d.4; Fresnel, Mémoire couronné, Note I §7, Œuvres vol. 1, p. 369). The figure is an observation with no number beyond the disc's size, so it enters as a statement, and the comparison it makes is between a bright spot and darkness.

### The disc's axis, exactly

On the axis a distance z behind a disc of radius a lit by a plane wave of amplitude U₀, the Rayleigh–Sommerfeld integral sums the wavelets from the open plane outside the disc:

    U = −(U₀/2π) ∫ ∂/∂z (e^(ikR)/R) dA,   R = √(z² + ρ²).

Take the plane in rings, dA = 2π ρ dρ, and since ρ dρ = R dR and ∂R/∂z = z/R,

    U = −U₀ z ∫ from R_a to ∞ of d/dR (e^(ikR)/R) dR = U₀ z e^(ikR_a)/R_a,

the term at infinity removed by the usual convergence factor. Against the open wave U₀ e^(ikz),

    I/I₀ = z²/(z² + a²),

bright at every distance, and independent of the wavelength (`diffraction.disc_on_axis`). Behind Arago's disc, a = 1 mm, at 1 m it is 0.999999; at 5 mm it is 0.9615. The full pattern off the axis comes from Fresnel's integral summed by Gauss–Legendre panels, its error estimated from a run with twice the panels and the gap of Fresnel's approximation to the exact integral bounded term by term; on the axis at 1 m and 500 nm it gives 1 ± 3.3 × 10⁻⁵, which holds the closed form. A round hole is the disc's complement: on its axis U/U₀ = 1 − (z/R_a) e^(ik(R_a − z)), swinging between nearly 0 and nearly 4 as the hole holds an even or odd number of Fresnel zones. A hole of 1 mm radius seen from 1 m at 500 nm holds two zones, a²/(λz) = 2, and its centre is dark: 2.7 × 10⁻¹².

Ray optics puts the disc's shadow wholly dark. The Fresnel number of Arago's disc at 1 m in yellow light, a²/(λL) = 1.8, is far from the large values where rays hold, and the ray model's failure there is the wave theory's first spectacular success.

[Poisson's refutation: the bright spot in a shadow](preset:POISSONS_SPOT) sets Arago's disc, 1 mm in radius, in light of 589.3 nm, the screen 1 m behind. Fresnel's integral on the axis reads 1 ± 3 × 10⁻⁵ of the open wave's intensity, the closed form z²/(z² + a²) 0.999999, the ray model 0. At the shadow's edge the integral gives 0.298. The Fresnel number is 1.6969.

[A slit narrowed to a few wavelengths](preset:SLIT_NARROWED) reads a slit of 60, 20 and 3 wavelengths of 500 nm, 100 wavelengths behind it, where the Fresnel number (a/2)²/(λz) is 9, 1 and 0.0225. The share of the slit's power inside its geometric image is 0.94 ± 0.01, 0.87 ± 0.05 and 0.090 ± 0.0003, each error an estimate. Widened by the blur the rays declare, λz/a (0.83, 2.5 and 16.7 μm), the image holds 0.95, 0.94 and 0.90: the ray model holds where the Fresnel number is large and says how far it may be trusted where it is not (A11.60).

### An edge, and a round lens

Beside a straight edge the intensity is ((C(v) + ½)² + (S(v) + ½)²)/2, with C and S Fresnel's integrals and v = x √(2/(λz)) the distance from the geometric shadow in Fresnel's units. On the shadow's line v = 0 and C = S = 0: a quarter of the open intensity reaches it. Deep in the shadow the light falls as 1/(2π² v²), and on the lit side it rings with fringes. A round lens of diameter D in the far field gives Airy's pattern (2 J₁(x)/x)², x = k a sin θ, whose first dark ring sits where J₁ has its first zero, 3.8317:

    sin θ₁ = 3.8317 λ/(π D) = 1.2197 λ/D,

Rayleigh's limit of a lens's resolution. The engine finds J₁'s zero by bisection on the series's proven signs, 3.8317, and at 550 nm a lens 0.1 m across resolves 6.71 × 10⁻⁶ rad, 1.38 seconds of arc.

## Newton's prism

A ray crosses a prism of apex angle A in its principal section. It refracts at the first face from incidence i₁ to r₁, crosses, meets the second face at r₂ = A − r₁ and leaves at i₂. Its turning is

    D = i₁ + i₂ − A,   i₂ = asin(n sin(A − asin(sin i₁/n))),

refused where n sin r₂ reaches 1 and the ray reflects wholly at the second face (A11.73). D has one least value. If it were least on an unsymmetric path, the reversed path, equally possible, would be a second least; so the least lies where the ray crosses symmetrically, r₁ = r₂ = A/2 and i₁ = i₂ = (A + D)/2:

    D_min = 2 asin(n sin(A/2)) − A,   n = sin((A + D_min)/2) / sin(A/2).

The second form is Fraunhofer's way of measuring an index: set the prism at least deviation, read D_min, and the index follows with no other measurement. The engine inverts its own D_min = 42.93596° for a 64° prism of n = 1.516315 back to 1.51631.

In 1666 Newton let sunlight through a hole into a dark room and through a prism of refracting angle 64°, turned until the image stood still, the posture in which "the Refractions of the Light at the two Sides of the refracting Angle, that is, at the Entrance of the Rays into the Prism, and at their going out of it, were equal to one another", and cast the image on paper 18½ feet away (D11d.2, Opticks, Book I, Part I, Experiment 3). The image was about 2⅛ inches broad and 10¼ inches long, its sides straight for about 8 inches. The breadth less the hole's quarter inch subtends 1.875/222 = 0.0084 rad, 0.48°, which Newton reads as the Sun's own disc, half a degree: the round Sun drawn out into a spectrum. The length less the breadth spreads the colours over 8.125/222 rad = 2.10°. Near least deviation dD/dn = 2 sin(A/2)/cos((A + D)/2), 1.80 at A = 64° and D = 44°, so Newton's glass spread its index by about 2.10° × (π/180)/1.80 = 0.020 between his red and his violet ends. N-BK7 spreads by 0.0178 from 700 to 400 nm. Newton's glass is unknown and his figures are "about", with no uncertainty, so the comparison is undecided.

[Newton's prism](preset:NEWTONS_PRISM) sends sunlight of seven wavelengths into a 64° prism of N-BK7, aimed at 21.47° so that yellow, 589.3 nm, crosses symmetrically: its path inside runs at 0.0009° to the base, and it leaves turned 42.9360°, the closed form's least deviation for its index 1.516315 against air. Each colour turns by its own index, from SCHOTT's Sellmeier formula:

| Wavelength | n against air | Least deviation | Turned in the run |
|---|---|---|---|
| 400 nm | 1.530423 | 44.38764° | 44.3979° |
| 500 nm | 1.520997 | 43.41501° | 43.4161° |
| 589.3 nm | 1.516315 | 42.93596° | 42.9360° |
| 700 nm | 1.512654 | 42.56335° | 42.5640° |

Violet is turned 1.82° more than red at least deviation, 1.83° in the run. Every turning in the run lies at or above its colour's least deviation, by at most 0.010° for violet, which meets the prism a little off its own symmetric path. The deviation's ranges, 6 × 10⁻⁵°, come from the air's index, the glass's catalogue figures carrying none. A glass's spread is summed up by its Abbe number ν_d = (n_d − 1)/(n_F − n_C), 64.17 for N-BK7 by the formula and the catalogue alike; a thin lens's focus moves by f/ν_d from the red C line to the blue F line, 7.81 mm for the telescope's objective below (A11.72).

## The bow in the drop

### The least deviation

A ray enters a spherical drop of index n at incidence i, refracts to r with sin i = n sin r, reflects k times inside, and leaves. Each refraction turns it by i − r and each reflection by π − 2r:

    D(i) = 2(i − r) + k(π − 2r).

Rays fall on the drop at every incidence, and they leave bunched where D changes least with i: at the least deviation, where dD/di = 0. Since dr/di = cos i/(n cos r),

    dD/di = 2 − 2(k + 1) cos i/(n cos r) = 0   ⟹   (k + 1) cos i = n cos r.

Square, and write n² cos² r = n² − sin² i = n² − 1 + cos² i:

    (k + 1)² cos² i = n² − 1 + cos² i,   cos² i = (n² − 1)/(k (k + 2)).

The bow's radius about the point opposite the Sun is |D_min − π| (A11.73). `deviation.least_incidence_by_bisection` finds the same incidence again by bisecting on the proven sign of dD/di, a second road with no use of the closed form, and the two agree: 59.4113° for water.

With water's index against air at 589.3 nm, 1.33299 ± 1.5 × 10⁻⁵ (IAPWS), the primary bow (k = 1) lies at 42.0801° ± 0.039° and the secondary (k = 2) at 50.8871° ± 0.023°. Between them, no ray reflected once or twice inside can leave: the sky between the bows is darker, Alexander's dark band (Alexander of Aphrodisias, around 200).

### Descartes's bow, 1637

Descartes took water's refraction "as 187 to 250", n = 250/187 = 1.33690, and computed by hand the turning of rays entering a drop at many heights (D11d.5, Les Météores, Discourse VIII). He found the greatest angle of the primary 41°30′ and the least of the secondary 51°54′. The engine's closed form with his own index gives 41°30.87′ and 51°54.44′. His figures are computations from his index, and they agree with the formula to a minute: a check of his arithmetic. Adding 17′ for the Sun's half-width, he gave 41°47′ and 51°37′ for the bows' edges. He prints no uncertainty, so the evidence rows read undecided; with water's modern index the bow moves to 42°04.8′ ± 2.3′.

### The colours, and a universe without them

[The rainbow's 42 degrees](preset:RAINBOW_FROM_A_DROP) sends three rays of sunlight at 400, 589.3 and 700 nm into a water drop of 1 mm radius at heights 0.80, 0.86 and 0.92 of its radius, each split by Fresnel's weights. Each ray's once-reflected path leaves turned back, and its angle from the antisolar point is 180° less its turning:

| Height of entry | Turned, 589.3 nm | Angle from the antisolar point | Share of the power |
|---|---|---|---|
| 0.80 R | 138.7358° | 41.264° | 3.614% |
| 0.86 R | 137.9201° | 42.080° | 5.063% |
| 0.92 R | 139.2748° | 40.725° | 8.235% |

The ray at 0.86 R enters at sin i = 0.86, the least incidence's sine 0.8608, and leaves at the bow's 42.080°; its neighbours either side leave inside it. That bunching is the bow. Each colour has its own index: 1.343187 at 400 nm, 1.330159 at 700 nm, so the primary bow lies at 40.620° for violet and 42.493° for red, red outside; the secondary at 53.525° for violet and 50.143° for red, red inside, the order reversed. Most of the power passes straight through, 92.3% for the ray at 0.80 R, and a few percent reflects from the front.

[A universe where light has no colours](preset:COLOURLESS_RAINBOW) runs the same drop with every index held at its value for 589.3 nm (A11.78, a flagged what-if). Every wavelength turns alike, and the readings give 42.0801° for the primary and 50.8871° for the secondary at 400, 589.3 and 700 nm alike: a white ring, and a prism with no spectrum. Our rainbow is coloured because a bound electron's response depends on how near the light's frequency lies to its resonance.

The ray model also predicts a sharp outer edge to the bow, its intensity infinite at the least deviation. Nature adds faint supernumerary bows just inside the primary, which waves alone explain: two rays on either side of the least deviation leave in one direction with different paths, and they interfere (G. B. Airy, 1838). No ray in this tier can make them.

## A road that looks wet

### The ray equation

Where n varies smoothly, Fermat's principle δ ∫ n |dr/ds| ds = 0 has Euler and Lagrange's equation (Tier 10) in the arc length s:

    d/ds (n dr/ds) = ∇n.

A ray bends toward the higher index (A11.61). Where n depends on the height y alone, the x-component reads d/ds(n dx/ds) = 0, so n cos θ = β is kept along the ray, θ its angle to the horizontal: the symmetry along x gives a conserved quantity, as Noether's link promises. Take the parameter τ with ds = n dτ. Then dr/dτ = n dr/ds and

    d²r/dτ² = n d/ds (n dr/ds) = n ∇n = ∇(n²)/2,

the motion of a body in a force field. Where n² = n₀² + α y the force is constant, dx/dτ = β, d²y/dτ² = α/2, and the ray is a parabola, exactly:

    y(x) = y₀ + tan θ₀ x + α x²/(4 β²).

Where n² is linear in height the engine traces this parabola in closed form; any other profile is stepped by Störmer–Verlet in τ, its error estimated from a run at half the step. For n² linear the Verlet ray and the parabola agree within 10⁻¹² m over 40 m, since Verlet integrates a constant force exactly (`tests/test_tier11d_bent_and_spread.py`). A downward ray turns flat where n² cos² θ = β², and its lowest point is

    y_low = y₀ − n₀² sin² θ₀/α.

### The mirage

Air over a sunlit road is hottest, thinnest and of lowest index at the ground. [A road that looks wet](preset:MIRAGE_ON_A_HOT_ROAD) holds air at 50 °C at the road rising linearly to 30 °C at 10 cm and uniform above, in eight strata each with n² linear in height between the modified Edlén equation's indices at its edges, for dry air at 101 325 Pa and 589.3 nm (A11.80). The equation gives 1.000247 at the road and 1.000263 above: a rise of 1.63503 × 10⁻⁵ across the layer. The equation's own error, 1.9 × 10⁻⁷, is common to the two temperatures and scales their difference by at most 7 × 10⁻⁴ of itself, so the rise carries a range of 10⁻¹⁶ from the arithmetic and that scale beside it. A ray grazing the layer curves with radius n/(dn/dy) = 6117.7 m.

A ray from the uniform air heading down at θ₀ turns back if its turning point n_top cos θ₀ lies above the road's index. The steepest ray turned back has cos θ₀ = n_road/n_top, θ₀ = √(2 Δn/n) to first order: 0.3276°. From an eye 1.5 m up, a ray at that angle would meet the road 1.5 m/tan 0.3276° = 262.3 m ahead. The run sends four rays from the eye:

| Slope | Angle down | What the run shows | Lowest point, closed form for n² linear across the layer |
|---|---|---|---|
| −0.0050 | 0.2865° | turned back; at 400 m it is 0.682 m up, rising at 0.849° | 2.35 cm |
| −0.0054 | 0.3094° | turned back; at 400 m 0.945 m up, rising at 1.004° | 1.08 cm |
| −0.0058 | 0.3323° | meets the road at 271.35 m | the road |
| −0.0060 | 0.3438° | meets the road at 259.20 m | the road |

The two shallow rays cross no stratum boundary below 2.5 cm and 1.25 cm, the lowest the readings name, which brackets the closed form's 2.35 cm and 1.08 cm. Run backwards, each turned ray is light from the sky reaching the eye from the direction of the road beyond about 260 m: the sky lies on the road there, and a car beyond stands in it upside down. The steeper rays reach the road itself. The temperature profile is a chosen one, labelled so; air's index at each temperature is the dataset's.

## Lenses, mirrors and instruments

### The paraxial limit

Near the axis sin θ = θ within θ³/6, a relative error of θ²/6: 0.13% at 5°, 0.0013% at 0.5°. In that limit every surface acts on a ray's height h and slope u linearly (A11.72). At a spherical surface of radius R between indices n₁ and n₂, Snell's law n₁ (u + h/R) = n₂ (u' + h/R), the angles measured from the surface's normal at height h, gives

    n₂ u' = n₁ u − (n₂ − n₁) h/R,

and for an object at distance s imaged at s', with u = h/s and u' = −h/s',

    n₁/s + n₂/s' = (n₂ − n₁)/R.

Two surfaces with no gap between them, glass of index n in air, add their powers: the thin lens, 1/s + 1/s' = 1/f with

    1/f = (n − 1)(1/R₁ − 1/R₂),

R positive for a surface whose centre lies behind it. A thickness d between the surfaces adds a term: 1/f = (n − 1)(1/R₁ − 1/R₂ + (n − 1) d/(n R₁ R₂)), the lensmaker's formula `paraxial.lensmaker` computes. In matrix form a gap of length d is [[1, d], [0, 1]] and a thin lens [[1, 0], [−1/f, 1]]; a system is their product, and its focal length is −1/C, refused where C may be zero, an afocal system (A11.72). A spherical mirror focuses at R/2; the engine's traced rays near the axis of a concave mirror of R = 1 m cross it at 0.5 m within 10⁻⁶ m (`tests/test_tier11d_rays.py`).

### Kepler's telescope

[Kepler's telescope](preset:KEPLERS_TELESCOPE) holds two biconvex lenses of N-BK7. The objective has radii 0.5168 m, thickness 4 mm and aperture 30 mm: the lensmaker's formula gives 0.50113 m, beside 0.50047 m for the same lens taken thin. The eyepiece, radii 51.68 mm and 6 mm thick, gives 0.0510562 m. They stand 0.5522 m apart, the sum of the focal lengths, so the system is afocal: parallel light in, parallel light out, its angles magnified by the matrix's

    D = −f_o/f_e = −9.8153.

Five rays of starlight 30 mm wide at 0.5° to the axis are traced exactly through the four surfaces. They leave between 4.9431° and 4.9697° on the other side of the axis, turned over, within 0.027° of one another: the system is afocal to that width. Their magnification, tan θ_out/tan θ_in, runs from 9.911 to 9.964: the exact trace exceeds the paraxial matrix's 9.815 by 1.0% to 1.5%. That gap is the paraxial limit's error, made visible: the third-order terms (Seidel's aberrations) the limit leaves out, chiefly the eyepiece's, where the rays cross at near 5°. The paraxial formula holds within the gap the trace measures, an estimate for this system. Each ray keeps 84.19% of its power through four surfaces, Fresnel's losses at near-normal incidence, (1 − 0.042)⁴ = 0.842.

### The compound microscope

[The compound microscope](preset:COMPOUND_MICROSCOPE) holds an objective of radii 10.336 mm and 4 mm thick, 10.715 mm focal length by the lensmaker's formula, and an eyepiece of radii 25.84 mm, 26.053 mm focal length, 101.1 mm apart. A specimen 12.5 mm before the objective images at 1/(1/10.715 − 1/12.5) mm = 75.0 mm, enlarged 6.00 times and inverted, at the eyepiece's focus. The eyepiece adds N/f_e = 250/26.053 = 9.60 for an eye whose nearest distinct vision is N = 0.25 m (a convention), and the magnification is M = −57.6. Four rays leave one point of the specimen, 0.2 mm above the axis, at −2°, −1°, 1° and 2°; they leave the eyepiece between 2.339° and 2.874°, within 0.53° of one another: nearly parallel, an image at infinity for a relaxed eye. Their spread is the system's aberrations, which the paraxial matrix leaves out, for rays leaving the specimen at up to 2°.

## Metal, cages and guides

### Plates that cut a wave off

Between two flat perfect conductors a distance a apart, a wave whose E lies along the plates must vanish at both (A11.76). Across the gap it is a standing wave sin(m π y/a), so its wavenumber across is m π/a, and along the guide

    k_z² = (ω/c)² − (m π/a)².

k_z is real only above the cutoff f_m = m c/(2a): 1.49896 GHz for plates 10 cm apart, m = 1. Above it the wave's envelope runs at c √(1 − (f_c/f)²), 0.866 c at twice the cutoff. Below it k_z is imaginary and the wave dies along the guide, falling e-fold in c/(2π √(f_c² − f²)): 3.68 cm at half the cutoff. The perfect conductor is the limit of a metal whose conductivity grows without end; a real metal lets the field into a skin of depth √(2/(μ₀ σ ω)), which this tier leaves out with the grid.

[Two metal plates: waves above a cutoff travel, below it they die](preset:WAVEGUIDE_CUTOFF) reads plates 10 cm apart: cutoffs at 1.498962 and 2.997925 GHz. At 1 GHz the wave dies e-fold in 4.2729 cm, c/(2π √(f_c² − f²)); at 2 GHz its envelope runs at 0.66203 c, √(1 − (1.498962/2)²), and at 2.5 GHz at 0.80031 c.

### Cherenkov's cone

A charge moving through a medium faster than light there, v > c/n, leaves light behind it on a cone. In a time t it runs v t; the wavelet it left at the start has spread c t/n. The wavelets from every point of its path add in phase on their common tangent, Huygens's construction, at an angle to the path with

    cos θ = (c t/n)/(v t) = 1/(n β):

51.32° for β = 0.8 in a medium of n = 2 (`interference.cherenkov_angle`), refused where n β ≤ 1, below the medium's speed of light. It is the optical twin of a supersonic boom.

[The optical sonic boom: a charge faster than light in its medium](preset:CHERENKOV_CONE) runs a charge at 0.8 c through a medium of index 2: n β = 1.6, the light leaves the path at acos(1/1.6) = 51.31781°, the cone's half angle at the charge is 38.68219°, and every wavelet touches the cone, the largest gap between a wavelet's radius and its distance to the cone 0 ± 4 × 10⁻¹⁵ m. At 0.4 c, n β = 0.8 and no cone forms.

## The blue sky and the red Sun

A molecule of air is far smaller than the wavelength, and the passing field shakes it as a dipole whose acceleration is −ω² times its displacement. A dipole radiates in proportion to the square of its acceleration, so the scattered power rises as ω⁴, as 1/λ⁴ (Rayleigh, 1871). Blue at 450 nm scatters (650/450)⁴ = 4.353 times as strongly as red at 650 nm, and the sky is blue. The cross-section of one molecule follows from the gas's index measured at a number density N (A11.74):

    σ = (24 π³/(λ⁴ N²)) ((n² − 1)/(n² + 2))² F,

F King's factor for molecules that are not spheres. Unpolarized sunlight scattered at θ from its beam has intensity in proportion to (1 + cos² θ)/2 and is polarized by the share sin² θ/(1 + cos² θ): wholly at 90°, the band of sky a polarizer darkens.

Sunlight crossing an air mass m keeps e^(−τ m) of each colour. For a uniform shell of thickness H on a sphere of radius R, a ray at zenith angle z travels s through it, with (R + H)² = R² + s² + 2 R s cos z:

    m = s/H = √((R cos z/H)² + 2R/H + 1) − R cos z/H,

1 overhead and, for H = 8 km and R = 6371 km, 39.92 at the horizon. At sunset the blue has been scattered out of the beam forty times over, and the Sun is red. No measurement of the sky is traced in this tier's datasets, so these figures stand without a comparison.

## A universe of negative index

Every natural medium has n > 0 (A11.71). In 1968 Veselago asked what a medium with ε and μ both negative would do: its index is −√(εμ), and Snell's law n₁ sin θ₁ = n₂ sin θ₂ with n₂ = −1 sends the refracted ray to the same side of the normal as the incident one, θ₂ = −θ₁. Its impedance √(μ/ε) equals vacuum's, so nothing reflects.

[A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE) sets two slabs 2 m thick in vacuum, one of N-BK7 and one of index −1, a flagged what-if that the surface itself must allow (A11.71, A11.78). Rays leave a point 1 m before each at 10°, 25° and 40°. Through N-BK7 they bend toward the normal, to 6.574° and 16.179°, and spread on; the 40° ray refracts to 25.075°, meets the slab's top at 64.9°, past the critical angle, and reflects wholly. Through the what-if slab each ray bends back across the normal, crosses the axis at the slab's middle and again 1 m beyond it: the readings put every crossing at x = 2 m, and every ray keeps all its power. The optical length inside is negative, n L with n = −1, and it cancels the path outside: every ray reaches the image with the same phase, a perfect image of a point. No natural matter does this. Its absence is a fact about matter, whose electrons respond with a positive ε below their resonances and whose magnetism at light's frequencies is negligible: μ = 1.

## What breaks without each law

- Light made of rays alone: no fringes, no bright spot behind a disc, no light across a gap, no supernumerary bows, and a slit's shadow sharp at any width. Poisson's spot and the tunnelling table are the measure of what rays miss.
- An index the same for every colour: a white rainbow and a prism with no spectrum ([A universe where light has no colours](preset:COLOURLESS_RAINBOW)).
- No half-wave flip at a denser medium: a soap film's top bright, and Newton's centre bright.
- A negative index: perfect lenses from flat slabs, and refraction to the wrong side ([A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE)).
- Galileo's addition of velocities for light: a fringe shift of 0.4 that Michelson and Morley did not see ([Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH)).

## The trigger to leave

Michelson and Morley's arms carry the question this tier cannot answer. A still ether and Galileo's rule for adding speeds predict 0.400 fringe; the experiment bounds the shift below 0.02, "certainly". Maxwell's equations fix the speed of light at c with no reference to any frame, and Galileo's change of frame gives c − v and c + v. One of them must give way. `simulation/presets/tier11d.py`'s evidence row reads "excluded", and Tier 13b takes it up: Einstein's two postulates, the Lorentz transformation, and clocks and rods that depend on the frame. Beyond the planned tiers, the light this tier holds is a classical wave: the photoelectric effect and the spectrum of a hot body wait for the quantum tiers.

## The simulation

A wave bench is the other system, for the wave experiments a ray cannot show (`add_wave_bench`): `add_double_slit`, `add_slit`, `add_disc`, `add_newtons_rings`, `add_film_wedge`, `add_coating`, `add_gap`, `add_plates` and `add_charge`, each read in its closed form and, where the engine has one, a second computation beside it; `add_fermat_path` sets a path of least time on an optical table. An optical table is a system the Scene holds by name, in a plane of two axes, in air, water or vacuum (`simulation/optics.py`). Its elements are shapes of a medium: `add_slab`, `add_prism`, `add_drop`, `add_lens`, `add_mirror`, `add_screen` and `add_hot_road`. A medium is "air", "water" or "N-BK7" from the OPTICS dataset with its range, "vacuum", or a typed index labelled chosen (A11.78). Rays are added with `add_ray` (one or several wavelengths, split by Fresnel's weights on request) and `add_beam` (parallel rays across a width); `move_element`, `set_element_medium`, `move_ray`, `set_ray_direction` and `set_ray_wavelengths` change a table at any moment, and its paths are traced again. `set_optics_what_if(table, "negative index" | "colourless")` bends a law, flagged in every reading. Two elements whose circles may meet are refused, since the medium where they overlap would be ambiguous (A11.79). The readings (`simulation/optics_readings.py`) give each element's closed forms (critical and Brewster angles, a drop's bows, a prism's least deviation, a lens's focal length) and each ray's events, power, headings, optical length, travel time and front.

### Every scenario, and the preset that shows it

| Preset | What it shows |
|---|---|
| [Newton's prism](preset:NEWTONS_PRISM) | dispersion: violet turned 1.82° more than red by a 64° prism of N-BK7 at least deviation |
| [The rainbow's 42 degrees](preset:RAINBOW_FROM_A_DROP) | the least deviation in a drop: 42.08° and 50.89°, colours reversed between them; Descartes's index beside |
| [A universe where light has no colours](preset:COLOURLESS_RAINBOW) | the same drop with one index for every colour: a white bow |
| [A road that looks wet](preset:MIRAGE_ON_A_HOT_ROAD) | the ray equation in hot air: rays shallower than 0.3276° turned back, the sky on the road from about 260 m |
| [Kepler's telescope](preset:KEPLERS_TELESCOPE) | an afocal pair, magnifying angles 9.9 times; the exact trace against the paraxial matrix |
| [The compound microscope](preset:COMPOUND_MICROSCOPE) | a real image six times larger, looked at through an eyepiece: M = −57.6 |
| [Light trapped in a glass rod](preset:OPTICAL_FIBRE) | total reflection in air; in water the critical angle rises to 61.53° and the steeper ray leaks |
| [Brewster's angle at water](preset:BREWSTERS_ANGLE) | reflected and refracted at right angles at 53.12°, p-light not reflected; Brewster's 52°45′ beside |
| [Ptolemy's table of refraction](preset:PTOLEMY_AGAINST_SNELL) | the sine law against Ptolemy's eight pairs: agrees to 70°, disagrees at 80° |
| [A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE) | a slab of index −1 images a point perfectly; N-BK7 beside it spreads the rays |
| [Foucault's water: light slower than in air](preset:LIGHT_SLOWER_IN_WATER) | the water's front 3.333 ns behind the air's after 3 m |
| [Foucault's turning mirror: the speed of light in space](preset:FOUCAULT_SPEED_OF_LIGHT_1862) | a round trip of 40 m in 133.46 ns; Foucault's 298 million m/s 6.21σ below the exact c |
| [The lifeguard's quickest path: Snell's law from least time](preset:LIFEGUARD_FERMAT) | the quickest path crosses at 27.62 m; sin θ₁/sin θ₂ = 3.5, the ratio of the speeds |
| [Light across a gap where no ray can go](preset:LIGHT_TUNNELS) | 0.610, 0.236 and 0.0116 of s-light across gaps of 100, 200 and 500 nm; the rays give 0 |
| [A soap film: bands by thickness, a black top](preset:SOAP_FILM_COLOURS) | each colour brightest at its quarter wave; zero thickness reflects nothing |
| [A quarter-wave coating on glass](preset:ANTI_REFLECTION_COATING) | 9.9 × 10⁻⁹ reflected by the ideal layer against 0.0421 bare |
| [Young's two slits: a wavelength from a screen](preset:YOUNGS_DOUBLE_SLIT) | fringes 2.883 mm apart; the wavelength read back 576.09 nm, the slits' width pulling the peaks in |
| [Newton's rings: a dark centre](preset:NEWTONS_RINGS) | the bright rings' gaps at 1, 3, 5, … of Newton's 1/178 000 inch |
| [Poisson's refutation: the bright spot in a shadow](preset:POISSONS_SPOT) | the open wave's intensity on the axis behind a disc; the rays give 0 |
| [A slit narrowed to a few wavelengths](preset:SLIT_NARROWED) | the rays' share of the light 0.94, 0.87, 0.090 as the Fresnel number falls from 9 to 0.0225 |
| [Two metal plates: waves above a cutoff travel, below it they die](preset:WAVEGUIDE_CUTOFF) | cutoff 1.499 GHz; 4.27 cm decay at 1 GHz, 0.662 c at 2 GHz |
| [The optical sonic boom: a charge faster than light in its medium](preset:CHERENKOV_CONE) | the cone at 51.32° for 0.8 c in n = 2; none at 0.4 c |
| [Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH) | the still ether's 0.4 fringe excluded by the bound of 0.02: Tier 13b's trigger |

### Read from the runs

Every figure is read with `python tools/run_preset.py KEY --at …`, which prints what the sandbox shows.

| Preset | At | Reading | The closed form |
|---|---|---|---|
| LIGHT_SLOWER_IN_WATER | 5 ns | air front at x = −0.20145 m, water front at −0.52583 m | 1.49896 m/1.000272 from −1.7 m; 0.2 m of air, then (1.49896 − 0.20005) m/1.333349 |
| LIGHT_SLOWER_IN_WATER | 15 ns | travel times 13.005 ns and 16.338 ns | 3 m × (1.333349 − 1.000272)/c = 3.333 ns apart |
| FOUCAULT_SPEED_OF_LIGHT_1862 | 40, 80, 130 ns | front at x = 11.988 m, 16.023 m (returning), 1.0376 m | 40 m × 1.000272/c = 133.46 ns for the round trip |
| PTOLEMY_AGAINST_SNELL | 0.5 ns | refracted at 7.4852° … 47.6291° | asin(sin i/1.33299) |
| BREWSTERS_ANGLE | 0.6 ns | at 53.12°: refracted 36.8754°, reflected 3.913% | θ₁ + θ₂ = 90°; sin²(16.245°)/2 = 3.91% |
| OPTICAL_FIBRE | 1.4 ns | in water the 45° ray refracts out at its first wall | wall at 51.57°, critical angle 61.53° |
| NEWTONS_PRISM | 0.6 ns | 589.3 nm turned 42.9360° | D_min = 2 asin(1.516315 sin 32°) − 64° = 42.93596° |
| RAINBOW_FROM_A_DROP | 30 ps | the ray at 0.86 R leaves at 42.080° | bow radius 42.0801° ± 0.039° |
| COLOURLESS_RAINBOW | 30 ps | primary 42.0801° at 400, 589.3 and 700 nm | one index, one bow |
| MIRAGE_ON_A_HOT_ROAD | 1.4 μs | slopes −0.0058 and −0.0060 meet the road at 271.35 m and 259.20 m | steeper than 0.3276° |
| KEPLERS_TELESCOPE | 2.6 ns | out at 4.9431° to 4.9697° for 0.5° in | −f_o/f_e = −9.8153, paraxial |
| COMPOUND_MICROSCOPE | 1 ns | out at 2.339° to 2.874° | an image at infinity, paraxial |
| NEGATIVE_INDEX_UNIVERSE | 16 ns | each what-if ray crosses the axis at x = 2 m, power 1 | θ₂ = −θ₁, matched impedance |
| MICHELSON_ON_A_MOVING_EARTH | 80 ns | both arms 33.50915 m of optical length, 111.77 ns | 33.5 m of path each, at air's 1.000273 for 550 nm: equal |

## Assumptions

The engine's (`engine/tier11d_optics/assumptions.py`) and the simulation's (`simulation/optics_assumptions.py`), each enforced in the code that cites its id on the line of the check and named with the tests that check it:

| Id | Assumption | Its limit |
|---|---|---|
| A11.57 | Light at a flat boundary is a closed form: Snell, Fresnel, the critical and Brewster angles, the evanescent depth, the frustrated transmission | a flat, sharp boundary between lossless media; a surface rough on the scale of λ scatters |
| A11.58 | Complex numbers carry a range on each part | a square root across the cut is refused |
| A11.59 | Rays run straight, refract by Snell's law and split by Fresnel's weights | hits at an edge, a graze or the critical angle within the ranges are refused |
| A11.60 | The ray model holds where the Fresnel number is large; each ray carries the blur λ L/a | the blur is an estimate; near a²/(λL) = 1 the rays fail (Arago's disc at 1 m: 1.8) |
| A11.61 | Rays in graded air follow d/ds(n dr/ds) = ∇n | exact for n² linear in height; stepped elsewhere, its error estimated at half the step |
| A11.62 | An index follows its material's dispersion formula within its fitted range | N-BK7 from 312.6 to 2325.4 nm; water from 400 to 700 nm; air from 300 to 1700 nm |
| A11.67 | Inverse functions are enclosed through the forward ones | J₀ and J₁ summed for arguments up to 25 |
| A11.68 | A stack of layers is exact for one plane wave | parallel faces, one wavelength, coherent bounces |
| A11.69 | Light that interferes is coherent and monochromatic | fringes last over a path difference near λ²/Δλ, about 1 μm for white sunlight (an estimate) |
| A11.70 | Diffraction is computed by the scalar theory | polarization set aside; apertures many wavelengths across |
| A11.71 | Matter's index is positive; a negative index is a what-if | a surface must allow it |
| A11.72 | Lenses and mirrors in the paraxial limit | sin θ = θ within θ³/6; the telescope's trace departs by 1.0% to 1.5% |
| A11.73 | A drop and a prism turn rays by Snell's law at each face | a sphere exactly; a real drop flattens as it falls |
| A11.74 | Air scatters as independent dipoles far smaller than the wavelength | molecules, far below λ; dust and droplets scatter otherwise |
| A11.75 | Polarization is Jones's vector | ideal elements; partial polarization as an incoherent mix |
| A11.76 | Guides keep light by total reflection or by conducting walls | perfect conductors; a real metal has a skin depth |
| A11.77 | Light leaves at time zero; its paths stand and its front moves at c/n | a steady state; an element moved by hand is re-traced at once, 3.336 ns per metre of air |
| A11.78 | A medium is a dataset's or a typed index labelled chosen | two what-ifs flagged in every reading |
| A11.79 | Elements on a table do not overlap | overlapping media are ambiguous |
| A11.80 | Air over a hot road is layered, linear in temperature, dry | dry air at 101 325 Pa; the Edlén error common to the strata |

The idealizations under them, each with its limit:

- Forces act at a distance at once (spec A5). In this tier light itself is the signal, and its front moves at c/n (A11.77); what stands at once is each path, the steady state of a table whose elements move slowly beside 3.336 ns per metre.
- A rigid element: a lens or a prism keeps its shape exactly, an infinite speed of sound in the glass, as for Tier 6's bodies.
- A linear medium: n is independent of the light's strength while its field is small beside the atoms' own, about 10¹¹ V/m.
- A medium the same in every direction: birefringent crystals such as Iceland spar, in Brewster's table, are treated by one index.
- Rays carry power and no phase: the bow's sharp edge and a lens's perfect focus are the ray model's, and waves soften both.

The plan's A11.54 to A11.56 and A11.63, the grid's materials and its reading of a reflected fraction, wait for materials in Tier 11c's grid and are unregistered (below).

## Measured results and their verdicts

| Measurement, with its source | Its uncertainty | Prediction | Verdict |
|---|---|---|---|
| Ptolemy's refraction into water, 10° to 70° (Smith 1996, D11d.1) | "to within around half a degree", read as a bound: σ = 0.289° | Snell, n = 1.33299 ± 1.5 × 10⁻⁵ | agrees, 0.06σ to 2.34σ |
| Ptolemy's refraction into water at 80° | the same | 47.6291° | disagrees, 8.21σ |
| Brewster's polarizing angle of water, 52°45′ (Phil. Trans. 105, 125, 1815; D11d.8) | 16.2′, estimated from his table's scatter (0.51%), labelled | 53°7.38′ | agrees, 1.38σ, on an estimated σ |
| Michelson and Morley's fringe shift (Am. J. Sci. 34, 333, 1887) | an upper limit, 0.02 "certainly", 0.01 "probably" | a still ether: 0.400 | excluded, 20 times the bound |
| Fresnel's drag in water, 0.434 (Michelson and Morley 1886) | ± 0.02, "possible error", its kind unstated | (n² − 1)/n² = 0.437 | undecided |
| Descartes's bows, 41°30′ and 51°54′ (Les Météores 1637; D11d.5) | none printed | 41°30.87′ and 51°54.44′ with his index 250/187 | undecided; a computation from his index |
| Newton's rings, 1, 3, 5, … × 1/178 000 inch (Opticks; D11d.2) | none printed | odd quarter waves; λ = 570.8 nm | undecided |
| Newton's spectrum, 10¼ by 2⅛ inches at 18½ feet (Opticks; D11d.2) | "about"; none printed | the spread of an unknown glass | undecided |
| Young's undulations, 15 colours (Phil. Trans. 92, 12, 1802; D11d.3) | none printed | colour names have no defined wavelength | undecided; the table stands as history |
| Arago's spot behind a 2 mm disc (Fresnel's Œuvres, vol. 1, p. 369; D11d.4) | an observation | bright, I/I₀ = 0.999999 at 1 m; rays: dark | the wave theory's sign; no figure to compare |
| Foucault's speed of light in space, 298 × 10⁶ m/s (C. R. 55, 501, 1862; LIGHT_SPEED) | his bound on the corrections, 500 000 m/s, read as a maximum: σ = 288 675 m/s | the exact c, 299 792 458 m/s | disagrees, 6.21σ |
| Foucault's water (C. R. 30, 551, 1850; D11d.10) | a thirtieth of a deviation, his resolution | waves: slower by c/n; corpuscles: faster | the sign decided for the wave theory; the size undecided |
| N-BK7's catalogue indices (SCHOTT 2022; D11d.6) | a melt's tolerance unstated | Sellmeier's formula reproduces all twenty within 1.5 × 10⁻⁵ | no verdict: the formula is fitted to them |
| Water's index (IAPWS R9-97; D11d.7), air's (modified Edlén; D11d.9) | 1.5 × 10⁻⁵ and 1.9 × 10⁻⁷, carried as ranges | used as inputs | none: they are the inputs |

## Left out

- The grid's optics: materials painted into Tier 11c's grid, a plane wave injected across a line, the reflected fraction read from the scattered field, the skin depth and a lossy cell, the Faraday cage. Tier 11c's grid reached main after this tier was built, and it holds vacuum alone.
- Presets the plan names and this tier has not built: GLASS_SLAB_REFLECTS, SNELL_AT_30_DEGREES, DOUBLE_SLIT_FRINGES, RAYS_AGREE_WITH_WAVES and FARADAY_CAGE. Their physics is in the engine and checked by the tests quoted above.
- Magnesium fluoride's index (D11d.11), untraced; a measured rainbow radius and any measurement of the sky's colour, untraced.
- Supernumerary bows, birefringence, nonlinear optics, dispersive media on a grid, partial coherence and the photon.

## Departures from the plan

1. The plan built 11d on Tier 11c's grid. Tier 11c was not on main when this tier was built, and its grid still has no materials, so the trigger is met in closed form (`fresnel.reflectance`), and the grid's assumptions A11.54 to A11.56 and A11.63 are unregistered. The plan's simulation ids A11.64 to A11.66 are taken by the engine's later additions; the Scene's optical tables use A11.77 to A11.80.
2. The tier holds more than the plan named: polarization by Jones's vectors, guides, scattering, paraxial instruments, the prism and the negative index (A11.67 to A11.76), and its presets are optical tables of rays.
3. The index fitted to Ptolemy's water table, least squares in the logarithmic residuals DATA.md uses, is 1.3057; the plan's 1.3116 came from another fit. The gaps against Snell's law here use 1.33299 from the IAPWS formula, where the plan used the rounded 1.3330, and differ from the plan's by at most 0.01°.
4. Two presets' descriptions disagreed with their builds, and were set to the builds at review. NEWTONS_PRISM's gave violet 39.85° and red 38.28° for an equilateral prism, the least deviations of a 60° prism (39.8516° at 400 nm by the closed form); the build uses Newton's 64°, which turns violet 44.40° and red 42.56° in the run. OPTICAL_FIBRE's named rays at 20° and 50°; the build sends 20° and 45°.
5. Two readings were set right at review. Newton's breadth of 2⅛ inches is the Sun's half degree only once the hole's quarter inch is taken off, as his text does: 0.48°, where 0.55° had been given. And SCHOTT's datasheet does not say whether its indices are against air or vacuum; the engine's reading against vacuum is now named, with the shifts the other reading would bring, under Sellmeier's formula above. Settling it belongs to a re-opening of the dataset, with SCHOTT's own statement of its convention read and traced.

## Re-openings

1. One result on every interpreter (2026-10-07, with Tier 0's re-opening 11). The trapezoid sum of `simulation/wave_bench_sheets.py`, the slit's share of power, now goes through Tier 0's `compensated_sum`, as every float sum does (A0.44). On CPython `compensated_sum` is the builtin itself, so no CPython result changed; on PyPy it is CPython 3.13's sum written out, and the two interpreters give the same bits.

## Concept to code

| Concept | Code |
|---|---|
| inverse functions, exp, Bessel's J₀ and J₁ | `engine/tier11d_optics/functions.py` |
| phasors | `complex_numbers.Complex`, `expi`, `sqrt` |
| Snell, Fresnel, Brewster, the critical angle, the evanescent depth, tunnelling | `fresnel.snell`, `Coefficients`, `reflectance`, `brewster_angle`, `critical_angle`, `evanescent_depth`, `frustrated_transmission` |
| thin films and stacks | `layers.stack`, `layers.airy_sum`, `layers.quarter_wave` |
| two slits, gratings, Michelson, Newton's rings, Cherenkov | `interference.double_slit`, `grating`, `orders`, `fringe_positions`, `michelson`, `ether_fringe_shift`, `newtons_ring`, `cherenkov_angle` |
| scalar diffraction | `diffraction.disc_on_axis`, `hole_on_axis`, `round_obstacle`, `edge`, `slit`, `airy_pattern`, `first_dark_ring`, `fresnel_number` |
| rays | `rays.trace`, `Flat`, `Round`, `Surface`, `reflected_share`, `fermat_crossing`, `blur` |
| graded media | `graded.trace_strata`, `parabola`, `lowest_point`, `verlet_ray` |
| the drop and the prism | `deviation.deviation`, `least_incidence`, `bow_radius`, `least_incidence_by_bisection`, `prism_least_deviation`, `index_from_prism` |
| dispersion | `indices.Dispersion`, `sellmeier`, `cauchy`, `abbe_number`, `group_index` |
| paraxial optics | `paraxial.thin_lens_image`, `lensmaker`, `System`, `telescope`, `microscope_magnification`, `chromatic_spread` |
| polarization | `polarization.Jones`, `polarizer`, `wave_plate`, `through`, `malus` |
| guides | `guides.numerical_aperture`, `acceptance_angle`, `v_number`, `single_mode`, `least_bend_radius`, `plate_cutoff`, `guided_speed`, `decay_length` |
| scattering | `scattering.cross_section`, `colour_ratio`, `air_mass`, `scattered_pattern` |
| the measured data | `simulation/datasets/optics.py` (OPTICS, `water`, `air`, `n_bk7`); the RELATIVITY dataset for Michelson and Morley |
| optical tables in the Scene | `simulation/optics.py`, `simulation/optics_readings.py`, `simulation/presets/tier11d.py` |

## Literature

The spec names no sub-tier 11d. Its Tier 11 section gives MIT 8.02 Spring 2002 (W. Lewin) as the primary reference, and its Literature Map lists Susskind's Theoretical Minimum (Special Relativity and EM, Classical Field Theory) for Tiers 10 to 13. For this tier:

- MIT 8.02, Electricity and Magnetism, Walter Lewin, Spring 2002: Lecture 28 (the index of refraction and the Poynting vector), Lecture 29 (Snell's law, refraction and total internal reflection), Lecture 30 (polarizers and Malus's law), Lecture 31 (rainbows), Lecture 33 (double-slit interference and interferometers), Lecture 34 (gratings and resolving power). Each was confirmed when the Tier 11d plan was written.
- MIT 8.03, Vibrations and Waves, Walter Lewin, Fall 2004: Lectures 18 (boundary conditions, Snell, Fresnel, Brewster), 20 (Huygens, interference, thin films), 21 (diffraction) and 22 (rainbows), as the Tier 11 plan's overview lists them; unconfirmed here.
- L. Susskind and A. Friedman, The Theoretical Minimum: Special Relativity and Classical Field Theory (Stanford lectures), for Maxwell's waves and the frame question Michelson's null opens.
- R. P. Feynman, R. B. Leighton and M. Sands, The Feynman Lectures on Physics, Vol. I: ch. 26 (the principle of least time), 27 (geometrical optics), 29 (interference), 30 (diffraction), 31 (the origin of the refractive index), 32 (light scattering), 33 (polarization); Vol. II: ch. 24 (waveguides), 32 (the refractive index of dense materials), 33 (reflection from surfaces). R. P. Feynman, QED (1985), ch. 2.
- D. J. Griffiths, Introduction to Electrodynamics, 4th ed. (2017), ch. 9. J. D. Jackson, Classical Electrodynamics, 3rd ed. (1999), ch. 7 (Fresnel's equations), 8 (waveguides), 10 (scattering and diffraction). M. Born and E. Wolf, Principles of Optics, 7th ed. (1999), ch. 1 (the characteristic matrix), 3 (geometrical optics), 8 (diffraction). NIST DLMF, §7.12 (Fresnel's integrals).
- The history and its data: Ptolemy, Optics, Book V, tr. A. M. Smith, Trans. Am. Phil. Soc. 86(2) (1996); R. Descartes, Les Météores (1637), Discourse VIII, Adam and Tannery vol. 6; I. Newton, Opticks, 4th ed. (1730); T. Young, Phil. Trans. 92, 12 (1802); D. Brewster, Phil. Trans. 105, 125 (1815); A. Fresnel, Mémoire couronné (1819), Œuvres vol. 1 (1866), with Arago's report, Ann. chim. phys. 11, 5 (1819); G. B. Airy, Trans. Camb. Phil. Soc. 6, 379 (1838); L. Foucault, C. R. 30, 551 (1850) and C. R. 55, 501 and 792 (1862); A. A. Michelson and E. W. Morley, Am. J. Sci. 31, 377 (1886) and 34, 333 (1887); V. G. Veselago, Sov. Phys. Usp. 10, 509 (1968); SCHOTT, Optical Glass Datasheet Collection (2022); IAPWS R9-97 (1997); J. A. Stone and J. H. Zimmerman, NIST, the modified Edlén equation.
