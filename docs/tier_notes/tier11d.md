# Tier 11d: optics, light in matter and where rays come from

A plane wave of light falls straight onto a slab of glass of index 1.5. Four parts in a hundred come back; the rest go on, slower, and bend if the wave came in aslant. Tier 11c's grid carries Maxwell's waves through empty space at c, cell by cell, and in its plan its last test sends that wave at that slab: the grid holds vacuum alone, `grid.set_permittivity(region, 2.25)` raises an AttributeError, and the wave passes the slab's place untouched (`docs/plans/tier11d.md`, the trigger). Glass is made of charges, and Tier 11a and 11b know how a charge answers a field. What they cannot say is how billions of shaken electrons add up to a wave that runs slower, turns at a surface and sends back a few percent.

The question is old. In the second century Ptolemy set a disc marked in degrees upright in a basin, half under water, and read where a sight line through the water met the rim for incidences of 10° to 80°. His table (D11d.1) is the first measurement of refraction that survives, and this tier sets it beside the law that took fifteen centuries to find. The modern figure for the slab is N-BK7, the commonest optical glass: its catalogue index n_d = 1.51680 at 587.6 nm (D11d.6) gives a reflection of 4.2165% at normal incidence, computed below, and `tests/test_tier11d_light_at_a_boundary.py::test_a_plane_wave_meets_glass_and_four_percent_reflects` passes on it.

This tier adds light in matter. Every law is a closed form in complex arithmetic with proven ranges, and rays are earned as the short-wavelength limit of the wave: traced exactly through glass, water and air whose indices come from measured formulas. Eleven measurements from Ptolemy to Michelson stand beside the predictions.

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

This is Sellmeier's formula (A11.62), with its constants fitted to a glass's measured indices. SCHOTT's N-BK7 has three terms (D11d.6): B = 1.039612120, 0.231792344, 1.010469450 and C = 0.006000699, 0.0200179144, 103.56065300 μm². The resonances lie at √C: 77.46 nm and 141.5 nm in the ultraviolet, 10.18 μm in the infrared. Visible light lies between them, so n falls as λ rises: 1.53085 at 400 nm, 1.51673 at 589.3 nm, 1.51306 at 700 nm, each with a range of 7 × 10⁻¹⁶ from the arithmetic. The formula reproduces all twenty indices SCHOTT prints, from 312.6 nm to 2325.4 nm, within 1.5 × 10⁻⁵ (`tests/test_tier11d_data.py`), and the engine refuses a wavelength outside that span (A11.62). The datasheet states no tolerance for a melt, so the catalogue's digits carry no uncertainty here and no comparison is drawn from them.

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

## Angles from sines

Optics asks for angles: asin for Snell's law, atan for Brewster's angle, acos for the bow. Tier 1 holds sine and cosine as series with proven ranges (A1.8). The inverse functions come from them without a series of their own (A11.67). Where sin rises on an interval, the angle whose sine is y lies between two angles a and b whose proven sines satisfy sin a ≤ y ≤ sin b; `functions._bracket` starts from the float estimate and widens until both checks pass. Beyond |y| = ½ the sine is flat near the top and a bracket is wide, so the half angle is used:

    asin(y) = π/2 − 2 asin(√((1 − y)/2)).

An argument whose range reaches past 1 is held at the end, since every sine lies within [−1, 1]; one wholly past 1 is refused, and Snell's law turns that refusal into total reflection (below). The exponential is summed after its argument is halved k times to |x/2^k| ≤ ½ and squared back; sinh and cosh follow. Bessel's J₀ and J₁ are summed from their alternating series, the first term left out bounding the rest, for the round aperture and the fibre.

### Phasors

A steady wave of one colour is a phasor: its field at a point is the real part of a e^(−iωt), and a carries the amplitude and the phase in one complex number. Two waves meeting at a point add as phasors; reflection multiplies by a complex coefficient. A `Complex` is a pair of quantities of one dimension, each with its own range (A11.58), and e^(iθ) = cos θ + i sin θ comes from Tier 1's series. The check is Euler's: the engine's e^(iπ) is (−1 ± 2.2 × 10⁻¹⁵) + i (2.3 × 10⁻¹⁶ ± 1.1 × 10⁻¹⁵), which holds −1. A square root whose range reaches across the negative real axis, the cut where the root jumps sign, is undecided and refused.
