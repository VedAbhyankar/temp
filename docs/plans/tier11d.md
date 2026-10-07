# Plan: Tier 11d, optics, the field in matter

Part of `docs/plans/tier11.md`, the index of Tier 11's four sub-tiers. Package `engine/tier11d_optics/`. Written on
2026-10-06 from the 11d section of the draft, in the form of the finished Tier 8 plan, against 11c's plan (its grid,
`docs/plans/tier11c.md`) and the measured-data convention of `docs/DATA.md` (A0.40). Assumption ids A11.54 to A11.66;
data ids D11d.n.

## In one paragraph

A plane wave meets a slab of glass and 11c's grid holds vacuum alone. 11d gives each cell a permittivity and a
conductivity, and makes some cells perfect conductors. Reflection and refraction then follow from Maxwell's equations
at the boundary, checked against Fresnel's equations and against measured indices of refraction: N-BK7 glass at
1.51680 reflects 4.2165% at normal incidence. Snell's law is set beside Ptolemy's table of refraction, whose columns
turn out to be an arithmetic progression; interference beside Young's wavelengths and Newton's rings, whose
brightest parts sit at odd multiples of 1/178 000 inch of air; diffraction beside the bright spot Arago found in the
shadow of a 2 mm disc, the prediction Poisson meant as a refutation. Ray optics returns as the short-wavelength limit,
earned from Fermat's principle and stationary phase, traced exactly through uniform regions and in closed form through
air whose index rises with height (the mirage); the rainbow is a ray's minimum deviation in a drop, set beside
Descartes's 41°47′. Every place the ray model should fail, the wave model shows it failing: fringes, the spot,
light tunnelling across a gap, the slit narrowed to a few wavelengths.

## The trigger, against what was measured

### What 11c does

`tests/test_tier11c_glass_slab.py::test_a_plane_wave_meets_glass_and_four_percent_reflects`, 11c's last commit. A plane
wave at normal incidence on a slab of refractive index 1.5: at a boundary between media of indices n₁ and n₂ a
fraction ((n₁ − n₂)/(n₁ + n₂))² of the energy reflects, 0.04 here. 11c's grid has no matter:
`grid.set_permittivity(region, 2.25)` raises `AttributeError`, and the wave passes the slab's place untouched.

The trigger keeps the chosen 1.5 for its round number; the acceptance preset uses a measured glass, N-BK7, whose
n_d = 1.51680 (D11d.6) gives ((0.51680)/(2.51680))² = 4.2165% at 587.6 nm.

### What nature does: the register of measured data

"Traced" says where each figure was read on 2026-10-06, the second pass: every row but the last two
was fetched and read on the source's own page or table (`simulation/datasets/optics.py` holds each
"where").

| Id | Figure, as the source gives it | Source | Uncertainty | Traced | Used by |
|---|---|---|---|---|---|
| D11d.1 | Air into water: 10°, 20°, …, 80° give 8°, 15½°, 22½°, 29°, 35°, 40½°, 45½°, 50°; air into glass: 7°, 13½°, 19½°, 25°, 30°, 34½°, 38½°, 42° | Ptolemy, *Optics*, Book V, tr. A. M. Smith, *Trans. Am. Phil. Soc.* 86(2) (1996) | Smith, n. 9: "to within around half a degree", read as a bound, σ = 0.5°/√3 | p. 233 ¶11 and Table V.1; p. 236 ¶18 and Table V.2, from the scan | PTOLEMY_AGAINST_SNELL |
| D11d.2 | First dark ring 1/88739 and 1/88850 inch (two object glasses), 1/89000 for perpendicular rays; brightest parts of the first six rings at 1, 3, 5, 7, 9, 11 / 178 000 inch | I. Newton, *Opticks*, 4th ed. (1730), Book II, Part I, Obs. 6, and Part II | none; two readings | the text | NEWTONS_RINGS |
| D11d.3 | The length of an undulation in air, fifteen entries, extreme red 0.0000266 to extreme violet 0.0000167 inch | T. Young, Bakerian Lecture, *Phil. Trans.* 92, 12–48 (1802), Prop. VIII | none | the table | YOUNGS_DOUBLE_SLIT |
| D11d.4 | Poisson's theorem verified by Arago on the shadow of a screen 2 mm across, stuck to glass with soft wax | Fresnel, *Mémoire couronné*, Note I §7, *Œuvres* vol. 1 (1866), p. 369; Arago's report, *Ann. chim. phys.* 11, 5 (1819) | none (an observation) | p. 369, from the scan | POISSONS_SPOT |
| D11d.5 | Water's refraction "as 187 to 250"; the greatest angle 41°30′ and the least 51°54′; with 17′ for the Sun, 41°47′ and 51°37′ | R. Descartes, *Les Météores* (1637), Discourse VIII, Adam and Tannery vol. 6, pp. 337, 340 | none | the text | RAINBOW_FROM_A_DROP |
| D11d.6 | N-BK7: 20 indices from 312.6 nm to 2325.4 nm, n_d = 1.51680, ν_d = 64.17, B1 to C3 | SCHOTT, Optical Glass Datasheet Collection (2022), N-BK7 | a melt's tolerance unstated | the datasheet | GLASS_SLAB_REFLECTS, SNELL_AT_30_DEGREES |
| D11d.7 | Water's index, Eq. (1) with Table 1; 1.33335 at 589.3 nm and 20 °C against vacuum, 1.33299 against air (the tabulated 1.3330) | IAPWS R9-97 (1997); density by IAPWS-95, NIST WebBook | 1.5 × 10⁻⁵, Table 2 | the release | RAINBOW_FROM_A_DROP, PTOLEMY_AGAINST_SNELL |
| D11d.8 | "The index of refraction is the tangent of the angle of polarisation"; seventeen bodies' calculated and observed angles, water 53°11′ and 52°45′ | D. Brewster, *Phil. Trans.* 105, 125 (1815) | σ from the scatter about his calculated angles, 0.51% (16′ for water) | the transcription of the scan | BREWSTER_TWO_WAYS |
| D11d.9 | Air's index, the modified Edlén equation (A42)–(A49) | Stone and Zimmerman, NIST; Birch and Downs, *Metrologia* 30, 155 (1993), 31, 315 (1994) | 1.9 × 10⁻⁷: Edlén against Ciddor 1.6 × 10⁻⁷, plus 3 × 10⁻⁸ | the NIST page | MIRAGE_ON_A_HOT_ROAD |
| D11d.10 | Light slower in water: the deviation after 3 m of water larger than after air, nearly in proportion to the indices; deviations observable to 1/30 | L. Foucault, *C. R.* 30, 551 (6 May 1850) | 1/30 of a deviation | pp. 555–557 | LIGHT_SLOWER_IN_WATER, which has no evidence row until a measured ratio of the speed in air to the speed in water is read (Michelson's figure for water is unread; his carbon disulphide of 1884, 1 to 1.75, is a group index timed by a pulse, with no uncertainty, held in docs/sources/TO_READ.md for a preset on group velocity). Foucault's 298 × 10⁶ m/s of 1862 is the speed in space, with his 500 000 m/s bound as a maximum; FOUCAULT_SPEED_OF_LIGHT_1862 sets it beside the exact c: 6.21σ, disagrees |
| D11d.11 | The index of magnesium fluoride for a quarter-wave coating: 1.37771 at 589.3 nm, from Dodge's three-term equation | M. J. Dodge, *Appl. Opt.* 23, 1980 (1984), Table I | accuracy unread, so no spread | the publisher's abstract page | ANTI_REFLECTION_COATING (`mgf2()`) |

### What each model predicts beside the data

#### Ptolemy's table against Snell's law

Snell's law, sin i = n sin r with water's n, gives the refraction angles
below. Ptolemy's columns have a property no set of readings has: their second differences are exactly −½° at every
step (the first differences 7½°, 7°, 6½°, …, 4½°), so the table is the quadratic r = 0.825 i − 0.0025 i², which
reproduces every entry. He measured some angles and filled the rest by a rule, a reading the lesson shows step by
step.

| Incidence | Ptolemy | Snell, n = 1.3330 (D11d.7, water against air) | Gap | Snell, n fitted to the table, 1.3116 |
|---|---|---|---|---|
| 10° | 8° | 7.485° | +0.52° | +0.39° |
| 20° | 15½° | 14.867° | +0.63° | +0.39° |
| 30° | 22½° | 22.030° | +0.47° | +0.09° |
| 40° | 29° | 28.830° | +0.17° | −0.35° |
| 50° | 35° | 35.077° | −0.08° | −0.74° |
| 60° | 40½° | 40.518° | −0.02° | −0.82° |
| 70° | 45½° | 44.825° | +0.68° | −0.26° |
| 80° | 50° | 47.628° | +2.37° | +1.34° |

The source prints no uncertainty, and half a unit of its last digit (±¼°) would set its own rule many σ from Snell's
law, a verdict on the printing. The plan estimates an uncertainty from the table's scatter about Snell's law with n
fitted (0.71°, six degrees of freedom), labelled so; the residuals' S-shaped pattern, systematic and far from random,
is the lesson's real finding: the table is a smooth rule, and Snell's sine law is a different curve. Each pair's own
index runs from 1.248 at 10° to 1.336 at 50°.

#### Newton's rings against the thin film

In reflection, a film of air between glass surfaces reflects twice: once
off the glass above it (no flip) and once off the glass below it (a half-wave flip, since the second medium is
denser). The two waves add where their path difference 2t makes up the flip: bright at t = (2m + 1) λ/4. So the
brightest parts sit at 1 : 3 : 5 : 7 : 9 : 11 times the first thickness, as Newton measured (D11d.2), and the first
thickness gives the wavelength: λ = 4 × (1/178 000) inch = 570.8 nm, the yellow at which white light's rings look
brightest. Without the flip the bright rings would sit at even multiples, 0 : 2 : 4 : …, and the centre where the
glasses touch would be bright; it is dark (NEWTONS_RINGS). Newton's own theory, "fits of easy reflection", was built
to reproduce the same odd sequence, and the lesson sets the two explanations side by side. The figures carry no
uncertainty and no verdict is given.

#### Young's wavelengths

Young computed his table from Newton's rings: his yellow, 0.0000227 inch = 576.6 nm, is
within 1% of λ = 4t from Newton's first ring, 570.8 nm; his extreme red is 675.6 nm and red 650.2 nm. Colour names
have no defined wavelengths, so the comparison with modern figures is no test; the conversion is exact
(1 inch = 25.4 mm), and the lesson shows the table as the first measurement of a wavelength.

#### Arago's spot

Ray optics predicts darkness at the centre of a disc's shadow. Scalar wave optics (Fresnel's
integral) predicts that on the axis behind an opaque disc lit by a plane wave the intensity equals the unobstructed
intensity, at every distance where the Fresnel approximation holds. Arago saw a bright spot (D11d.4): the wave theory's
prediction, the ray theory's failure. The engine computes the disc's on-axis intensity in closed form and the full
pattern by the scalar integral; on the two-axis grid a strip stands for the disc, and its shadow's central line is
bright too, though not equal to the open wave's: labelled.

#### The rainbow

A ray through a spherical drop with one internal reflection is turned through D(i) = 180° + 2i − 4r,
least where cos² i = (n² − 1)/3. Many rays bunch at that least deviation: the bow, 180° − D_min from the antisolar
point. With n = 1.3330 (D11d.7, water against air) the primary bow lies at 42.08° and the secondary (two reflections) at
50.89°. Descartes's 41°47′ is the bow of n = 1.3350 by the same formula: his figure is a computation from his index,
and the dataset says so once his index is read. The ray model also predicts a sharp outer edge; nature adds faint
supernumerary bows inside the primary, which waves alone explain (G. B. Airy, 1838, to source).

#### Light in water

Newton's emission theory explained refraction by a pull of the denser medium on light's corpuscles,
and so predicted light faster in water, by n; the wave theory predicts it slower, c/n. Foucault's mirror found it
slower (D11d.10, to read): LIGHT_SLOWER_IN_WATER. His turning mirror of 1862 measured the speed of light in space,
298 million m/s, 0.60 percent below c: FOUCAULT_SPEED_OF_LIGHT_1862.

### How the figures enter

`simulation/datasets/optics.py`: `PTOLEMY_REFRACTION`, `NEWTON_RINGS`, `YOUNG_WAVELENGTHS`, `DESCARTES_RAINBOW` as
historical statements, each with an uncertainty estimated from its scatter about the model where it has several
readings, labelled so (Ptolemy's table), and no verdict where it has one figure; `materials.py`: `N_BK7` (the
catalogue's indices and, once read, its Sellmeier coefficients), `WATER` (the IAPWS formulation, once read), `AIR`
(Edlén's formula, once read). A material whose index has no traced source is "chosen" and labelled in the Materials
brush. `quoted()` alone is used for none of them (the index, Q11.4).

## The physics, and why each law must be so

### Why light slows in glass

The passing wave shakes the glass's electrons. Each shaken electron radiates (11c), and
in a thin layer their waves add to the passing one a quarter cycle late; through many layers the phase lag grows with
depth, and the sum is a wave whose crests advance more slowly, at c/n (Feynman, *Lectures* Vol. I, ch. 31). In a
medium that responds in proportion to the field, n = √ε_r (μ_r = 1 for glass and water). The response stays in
proportion while the light's field is small beside the atoms' own, about 10¹¹ V/m; beyond that, nonlinear optics,
outside 11d.

### The boundary conditions

Maxwell's laws in integral form, applied to a thin loop and a thin box straddling a
boundary, give: the tangential E and the tangential B/μ continuous; the normal ε E and the normal B continuous. Every
law of reflection and refraction below follows from these.

### Snell's law from crests that keep in step

Along the interface the incoming, the reflected and the transmitted
waves must rise and fall together, or the boundary conditions fail somewhere along it. So their wavenumbers along the
surface agree: k₁ sin θ₁ = k₂ sin θ₂, that is n₁ sin θ₁ = n₂ sin θ₂, and the reflected angle equals the incident one.

### Fermat's principle from waves

Among the paths from a point to a point, those near the path of stationary optical
length ∫ n ds arrive in phase and add; paths elsewhere cancel their neighbours. A ray is the path that survives.
Snell's law is Fermat's least time at a boundary (the lifeguard who runs fast on sand and swims slowly bends her path
at the waterline by the ratio of her speeds, LIFEGUARD_FERMAT). Rays are the wave's limit as λ → 0, valid where the
apertures are many wavelengths across: the Fresnel number a²/(λ L) ≫ 1.

### Fresnel's coefficients

From the boundary conditions, for E across the plane of incidence (s) and in it (p):
r_s = (n₁ cos θ₁ − n₂ cos θ₂)/(n₁ cos θ₁ + n₂ cos θ₂), r_p = (n₂ cos θ₁ − n₁ cos θ₂)/(n₂ cos θ₁ + n₁ cos θ₂); the
reflected fraction R = |r|², the transmitted T = 1 − R for a lossless boundary. At normal incidence both give
((n₁ − n₂)/(n₁ + n₂))². r is negative from a lower to a higher index: the half-wave flip that makes a thin film's
thinnest part black.

### Brewster's angle

The reflected wave is radiated by the glass's shaken electrons, and a dipole does not radiate
along its own axis. When the reflected and refracted directions are at right angles, the electrons, shaken along the
refracted wave's E in the plane of incidence, point along the reflected direction: no p-light reflects. Then
tan θ_B = n₂/n₁: 56.60° for N-BK7, 53.12° for water. The s-polarization reflects at every angle (BREWSTER_TWO_WAYS;
D11d.8).

### Total internal reflection, and light that tunnels

From glass to air past the critical angle, asin(1/n) = 41.25° for
N-BK7, no transmitted wave can keep in step along the surface; a field decays into the air within about a wavelength,
its amplitude falling e-fold in λ/(2π √(n² sin² θ − 1)), 225.1 nm for n = 1.5 at 45° and λ = 500 nm. Bring a second
glass block within that distance and light crosses the gap where no ray can: 63.1% of s-light through a 100 nm gap,
26.1% through 200 nm, 1.70% through 500 nm (LIGHT_TUNNELS), the optical twin of a particle tunnelling through a
barrier.

### Interference and diffraction

Waves from one source split in two add with the phase of their path difference
(Young): bright where d sin θ = m λ. Every point of a wavefront is a source of wavelets (Huygens), whose sum, with
Fresnel's phases, gives every diffraction pattern: the single slit's minima at a sin θ = m λ, the grating's sharp
maxima, the disc's bright spot. Two slits 1.5 λ apart give bright fringes at 0° and asin(1/1.5) = 41.81° and dark ones
at asin(1/3) = 19.47° and at 90°.

### Thin films

A film of thickness t and index n between two media reflects at both faces; the two reflections
interfere, with a half-wave flip at each face where the index rises. A soap film in air has one flip, so a film far
thinner than a wavelength reflects nothing: its top, drained thinnest, turns black. A quarter-wave layer of index
√n_glass on glass cancels the reflection at one wavelength: the anti-reflection coating, 1.2316 ideal on N-BK7.

### Rays in graded media

Where n varies smoothly a ray bends toward the higher index: d/ds (n dr/ds) = ∇n. Over a hot
road the air is hottest, thinnest and of lowest index at the ground; rays from the sky grazing the road bend up into
the eye, and the sky is seen on the road. Where n² grows linearly with height the rays are parabolas in closed form.

### Conductors

In a perfect conductor E's tangential part is zero: a wave reflects entirely, and a closed conducting
box keeps the field outside from the inside (FARADAY_CAGE). In a conductor of conductivity σ a wave of angular
frequency ω dies within the skin depth √(2/(μ₀ σ ω)). Between parallel conducting plates a distance a apart, waves
with E across the plates travel only above the cutoff c/(2a), 1.49896 GHz for 10 cm (WAVEGUIDE_CUTOFF).

### Cherenkov light

A charge moving through a medium faster than light does there, v > c/n, leaves a cone of light at
cos θ = 1/(n β) to its path: the optical sonic boom, 51.32° for β = 0.8 in n = 2.

### What breaks without each law

Light made of rays alone: no fringes, no bright spot, no light across the gap, no
supernumerary bows, and a slit's shadow sharp at any width. An index independent of colour: a white rainbow. No
half-wave flip: a soap film's top bright, and Newton's centre bright.

## The mathematics

- Complex numbers with ranges (`Complex`, a pair of quantities), e^(iθ) by Tier 1's sines, phasors for steady
  waves.
- Fresnel's coefficients for both polarizations in complex arithmetic (past the critical angle cos θ₂ is
  imaginary, and |r| = 1 exactly); the critical and Brewster angles; the evanescent length; the frustrated
  transmission through a gap d for s-light, T = 1/(1 + ((k₁² + κ²)/(2 k₁ κ))² sinh²(κ d)), with k₁ the normal
  wavenumber in the glass and κ the decay constant in the gap.
- Airy's sum for a thin film: the reflected amplitude r = (r₁₂ + r₂₃ e^(2iδ))/(1 + r₁₂ r₂₃ e^(2iδ)),
  δ = (2π/λ) n₂ t cos θ₂, exact for one layer.
- The double slit: the exact path difference to each point of a screen at a finite distance; the Fraunhofer
  limit cos²(π d sin θ/λ) sinc²(π a sin θ/λ); a grating's maxima d sin θ = m λ.
- Scalar diffraction: the Fresnel–Kirchhoff integral over an aperture, computed by Gauss–Legendre quadrature with
  its error estimated by refinement; the disc's on-axis intensity in closed form.
- Rays: intersections of a line with segments and circles in the engine's arithmetic, proven; Snell's law and total
  reflection at each; Fresnel's weights for the split; the optical path ∫ n ds. In a medium with n² = n₀² + α y, the
  invariant n cos θ = β (the horizontal wavenumber, kept by the symmetry along x) gives y″ = α/(2β²): a parabola. The
  ray equation elsewhere, stepped by Verlet in the arc length.
- The drop: D(i) = 180° + 2i − 4r for one internal reflection, 2(i − r) + k(180° − 2r) for k; the least deviation
  at cos² i = (n² − 1)/(k(k + 2)), solved in closed form and checked by bisection with ranges.
- Indices: Sellmeier's formula n² − 1 = Σ B_j λ²/(λ² − C_j) for glass, IAPWS's for water, Edlén's for air, each with
  its dataset's range; Cauchy's two-term n = A + B/λ² as a labelled fit, the limit of Sellmeier's far from the
  absorption lines.
- Matter on the grid: the Ampère–Maxwell half-step with ε₀ ε_r per cell; a lossy cell's update exact for its
  conductivity over a step (an exponential factor e^(−σ dt/(ε₀ ε_r))); the Courant number fixed by vacuum's c, the
  fastest; an interface off the grid's axes staircased and ε averaged over each cell (A. Farjadpour et al., *Opt.
  Lett.* 31, 2972 (2006)); a plane wave injected by the total-field/scattered-field method (Taflove and Hagness, ch. 5),
  so the reflected wave is read in the scattered region alone.

## Numerical methods and their declared error

| What | Method | Error declared, in this engine's terms |
|---|---|---|
| A medium on the grid | Yee with ε_r and σ per cell, vacuum's Courant number | as 11c: estimated by refinement (A11.38); at an interface along the grid's faces, the reflection measured against Fresnel and the gap declared |
| An interface off the grid's axes | staircased, ε averaged over each cell | measured against Fresnel at several angles; the gap declared as the interface's error (A11.56) |
| A conductor | tangential E set to zero | exact |
| A lossy cell | the exact exponential update for σ | proven for the step; the rest as the grid's |
| A reflected fraction on the grid | the scattered field's Poynting flux through a line, the incident pulse injected by TF/SF | the boundary's measured reflection and the pulse's truncated tail added (A11.63) |
| Fresnel, Snell, Brewster, the critical angle, the evanescent length, the frustrated transmission, Airy's sum | closed forms in complex arithmetic | proven |
| Rays in uniform regions | exact geometry | proven |
| Rays where n² is linear in height | the parabola | proven |
| Rays in other graded media | Verlet on the ray equation | estimated from a run at half the step (A5.6) |
| The drop's least deviation | the closed form, bisection beside it | proven, given n with its range |
| Scalar diffraction | Gauss–Legendre over the aperture | estimated by refinement; the disc on the axis in closed form |
| The ray model against the wave | each ray's lateral range widened by the blur λ L/a | an estimate (the first dark fringe of the aperture's Fraunhofer pattern); a proven bound is out of reach in general |

## Engine additions

`engine/tier11d_optics/`, the `math` module alone; names may use 11d's words (`refract…`, `permittivity`, `fresnel`,
`snell`, `optic…`).

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `materials.py` | `Material(permittivity, conductivity)`, `Region` (polygons and discs), `set_material(grid, region, material)` with averaging, `Conductor` | the trigger (commit 2) |
| `complex_numbers.py` | `Complex`, a range on each part | Fresnel past the critical angle (commit 3) |
| `fresnel.py` | `reflectance`, `transmittance`, `snell`, `critical_angle`, `brewster_angle`, `evanescent_length`, `frustrated_transmission` | the slab's 4.2165% against the grid's (commit 4) |
| `measure.py` | `plane_wave_source` (TF/SF), `reflected_fraction`, `fringe_positions`, `intensity_along(line)` | the trigger's reading (commit 2) |
| `interference.py` | `double_slit_intensity`, `grating_maxima`, `thin_film_reflectance` (Airy's sum) | DOUBLE_SLIT_FRINGES; NEWTONS_RINGS (commit 5) |
| `diffraction.py` | `fresnel_kirchhoff(aperture, at, wavelength)`, `disc_on_axis` | POISSONS_SPOT (commit 6) |
| `rays.py` | `Ray`, `trace(ray, regions)`, `optical_path`, `fermat_path`, `blur(wavelength, distance, aperture)` | SNELL_AT_30_DEGREES's ray; RAYS_AGREE_WITH_WAVES (commit 7) |
| `graded.py` | `ray_in_linear_profile` (the parabola), `ray_equation_step` | MIRAGE_ON_A_HOT_ROAD (commit 8) |
| `drop.py` | `deviation(i, n, reflections)`, `least_deviation(n, reflections)` | RAINBOW_FROM_A_DROP (commit 9) |
| `indices.py` | `sellmeier`, `cauchy`, the IAPWS and Edlén formulas once sourced | dispersion in the drop and the prism (commit 9) |
| `assumptions.py` | A11.54 to A11.63 | commit 10 |

### Excluded, though tempting

dispersive media on the grid (Drude and Lorentz models: a wave packet's colours
separating in glass); nonlinear optics; negative index; anisotropic crystals and birefringence; partial coherence and
the van Cittert–Zernike theorem; the photon and quantum optics; three-axis grids (a disc's spot is computed by the
scalar integral, the grid holding a strip); lens design beyond single surfaces and thin lenses traced as surfaces.

## Re-openings this tier forces

| Earlier tier | File, class or assumption | Change | Why | Commit title |
|---|---|---|---|---|
| 11c | `YeePlane`, `YeeLine`; A11.35 | the Ampère–Maxwell half-step reads ε_r and σ per cell (vacuum's 1 and 0 by default) | glass on the grid | `tier11c: the grid holds a permittivity and a conductivity per cell` |
| 11c | `YeePlane` | a plane wave injected across a line, total field inside and scattered field outside | the reflected wave read alone | `tier11c: a plane wave injected across a line` |
| 11c (simulation) | `readings.field_layers` | a layer of ε_r, and an intensity screen | materials and fringes drawn | `tier11c: the layers show materials and intensity` |

## Older models kept as limits

- Ray optics is the short-wavelength limit of 11c's waves: each ray's lateral range carries the blur λ L/a, an
  estimate. SLIT_NARROWED narrows a slit from 100 λ to 3 λ at a fixed distance: the ray model's sharp shadow leaves its
  declared range once the Fresnel number a²/(λ L) falls near 1, and the run shows it failing.
- A perfect conductor is the limit σ → ∞ of a lossy one, the skin depth √(2/(μ₀ σ ω)) bounding the difference.
- Fraunhofer's far field is the limit of Fresnel's integral as the Fresnel number falls to zero.
- The paraxial thin lens is the limit of Snell's law at small angles: sin θ = θ within θ³/6, which bounds the lens's
  spherical aberration in the ray's range.
- Cauchy's formula is the two-term limit of Sellmeier's far from the absorption lines.

## Assumptions to register

Engine (`engine/tier11d_optics/assumptions.py`):

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A11.54 | A medium on the grid is linear, isotropic and the same at every frequency: n = √ε_r, μ_r = 1, at the scene's wavelength | `materials.Material` | |
| A11.55 | A perfect conductor's cells hold zero tangential E; a lossy cell has conductivity σ, updated exactly over a step | `materials.Conductor`, `materials.set_material` | |
| A11.56 | An interface off the grid's axes is staircased, ε averaged over each cell; its error is measured against Fresnel and declared | `materials.set_material` | |
| A11.57 | Fresnel's equations, Snell's law, the critical and Brewster angles, the evanescent length and the frustrated transmission are closed forms with proven ranges | `fresnel` | |
| A11.58 | Complex numbers carry a range on each part | `complex_numbers.Complex` | |
| A11.59 | Rays run straight in uniform regions, refract by Snell's law, reflect wholly past the critical angle, and split by Fresnel's weights | `rays.trace` | |
| A11.60 | The ray model is valid where the Fresnel number is large; each ray's lateral range carries the diffraction blur λ L/a, an estimate | `rays.blur` | |
| A11.61 | In a graded medium rays follow d/ds (n dr/ds) = ∇n: parabolas where n² is linear in height, stepped elsewhere | `graded` | |
| A11.62 | A ray's index follows its material's dispersion formula from the dataset, with its range | `indices` | |
| A11.63 | A reflected or transmitted fraction on the grid is read from the scattered field's flux through a line, the boundary's reflection and the pulse's tail added to its range | `measure.reflected_fraction` | |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A11.64 | Materials are painted into a grid by region and changed at any moment; each change starts a new stretch | `Scene.set_material` | A5.16 |
| A11.65 | Rays and waves run in one scene, each drawn, neither acting on the other | `Scene.add_ray` | |
| A11.66 | A wavelength is drawn as a colour by a perceptual table in `viz/`: drawing, no physics | `viz` | |

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `set_material(grid, region, material, conductivity=0)`, materials "N-BK7", "water", "air" from the datasets, or a typed ε_r labelled "chosen" | the Material brush | A11.54, A11.64 |
| `add_conductor(grid, region)` | the Conductor brush | A11.55 |
| `add_plane_wave(grid, direction, wavelength, polarization, envelope)` | the Plane wave tool | A11.63 |
| `add_screen(name, line)` | the Screen tool: intensity along a line, graphed | |
| `add_ray(name, start, direction, wavelength)`, `add_ray_fan(name, start, directions, wavelengths)` | the Ray tool (drag from a source) | A11.59, A11.65 |
| `set_rays_on(on)`, `fermat_path(start, end, regions)` | View menu; the Fermat tool (two clicks) | A11.59 |
| `set_index_profile(region, profile)` | Objects panel: a graded region | A11.61 |
| `set_flip_what_if(on)`, `set_colourless_what_if(on)` | What if group, each flagged | |

### Readings

`readings.optics(scene)`: each interface's incident, reflected and transmitted fractions from the grid
beside Fresnel's; each ray's path, its optical length and its blur; each screen's intensity and fringe positions;
the scene's Fresnel number.

### Views

Materials tinted by ε_r; rays drawn over the waves in one view, the two models seen separately and
together; the wavelength drawn as a colour; the screen's intensity graph beside the field; the ray's blur as a
widening band. Disturbing a field: launch a pulse at glass and watch it split; paint a block of glass into a
travelling wave; narrow a slit with a drag and watch the shadow's edge spread. Dark text on white.

## Presets

### The regime of each scene

The optics presets hold no free charges; their regime is set by the ratio of
wavelength to aperture and distance, the Fresnel number a²/(λ L), which each preset states: large where rays are
meant to hold (RAYS_AGREE_WITH_WAVES, the rainbow, the mirage), near 1 or below where waves are meant to show
(DOUBLE_SLIT_FRINGES, POISSONS_SPOT, SLIT_NARROWED). The grid's cells a wavelength, at least twenty, are stated beside.

### Acceptance (proposed), and the trigger

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| GLASS_SLAB_REFLECTS | the trigger made to pass; then N-BK7 at 587.6 nm | 4.00% at n = 1.5, 4.2165% at n_d = 1.51680, each within the grid's declared error (D11d.6) |
| SNELL_AT_30_DEGREES | a plane wave at 30° into N-BK7 | the transmitted crests at 19.247° (19.471° at n = 1.5); the ray drawn over the wave agrees |
| DOUBLE_SLIT_FRINGES | two slits 1.5 λ apart on the grid | bright fringes at 0° and 41.81°, dark at 19.47°; the ray model gives two bright bands and no fringes |
| RAYS_AGREE_WITH_WAVES | a lens 40 λ across focusing 40 λ away, Fresnel number (20 λ)²/(λ × 40 λ) = 10 | the rays' focus within the wave's focal spot, whose width λ f/a is the blur the rays declare |

### Inventive scenarios

| Key | One line, with its numbers |
|---|---|
| RAINBOW_FROM_A_DROP | Rays through a water drop bunch at the least deviation: the primary bow at 42.08° and the secondary at 50.89° for n = 1.3330, water against air (D11d.7), red outside violet in the first and inside in the second, Alexander's dark band between; Descartes's 41°30′ beside it, the bow of his own index 250/187, and his 41°47′ with 17′ added for the Sun (D11d.5). With the "colourless" what if, the bow turns white. |
| MIRAGE_ON_A_HOT_ROAD | Air over a road at 50 °C below and 30 °C at 0.1 m (a chosen profile; air's index by Edlén's formula once read, D11d.9): the index rises by 1.6 × 10⁻⁵ over the layer, rays curve with a radius of about 6.1 km, and rays grazing below 0.33° turn back within it; for an eye 1.5 m up the sky appears on the road from about 260 m ahead. |
| PTOLEMY_AGAINST_SNELL | Ptolemy's eight pairs (D11d.1) beside Snell's law: his second differences exactly −½°, his rule r = 0.825 i − 0.0025 i² reproducing every entry, Snell's curve differing by up to 2.37° at 80°. |
| NEWTONS_RINGS | A convex lens on a flat glass in yellow light: dark at the centre, bright rings where the air is 1, 3, 5, … quarter-wavelengths thick; with λ = 570.8 nm the first sits at 1/178 000 inch, Newton's figure (D11d.2). The no-flip what if makes the centre bright. |
| YOUNGS_DOUBLE_SLIT | Young's yellow, 576.6 nm (D11d.3), through two slits 0.2 mm apart onto a screen 1 m away: fringes 2.883 mm apart, measured on the screen and turned back into a wavelength, as Young did. |
| POISSONS_SPOT | Arago's 2 mm disc (D11d.4) by the scalar integral: on the axis behind it the intensity of the open wave; the ray model's shadow dark; the grid's strip with its bright central line, labelled. |
| LIGHT_TUNNELS | Two N-BK7 blocks with an air gap, light at 45° (past the 41.25° critical angle): 63.1%, 26.1% and 1.70% of s-light through gaps of 100, 200 and 500 nm at 500 nm, the grid against the closed form. |
| BREWSTER_TWO_WAYS | Both polarizations at an N-BK7 surface, on the grid's two polarizations: p's reflection vanishes at 56.60°, s's never does; Brewster's table beside it once read (D11d.8). |
| SOAP_FILM_COLOURS | A soap film thinning toward its top, run at several wavelengths and combined into colours by `viz/`'s table: bands by thickness, the top black where the film is far thinner than λ/4n, 103 nm at 550 nm. |
| ANTI_REFLECTION_COATING | A quarter-wave layer on N-BK7: the ideal index 1.2316 cancels the reflection at its wavelength; magnesium fluoride (its index to source, D11d.11) leaves about 1.3% at n = 1.38; colours at other wavelengths. |
| LIFEGUARD_FERMAT | A lifeguard runs at 7 m/s on sand and swims at 2 m/s: the quickest path to a swimmer bends at the waterline with sin θ₁/sin θ₂ = 3.5, Snell's law from least time. |
| LIGHT_SLOWER_IN_WATER | Foucault's 1850 question (D11d.10): a pulse through a tube of water and one through air; the water pulse arrives later by (n − 1) L/c, as the wave theory says and Newton's corpuscles deny. |
| FOUCAULT_SPEED_OF_LIGHT_1862 | Foucault's 1862 figure for the speed of light in space (`LIGHT_SPEED`): a ray out and back along 20 m, 133.5 ns, beside the exact c and his 298 × 10⁶ m/s with its 500 000 m/s bound read as a maximum: 6.21σ, disagrees. |
| OPTICAL_FIBRE | Light trapped in a glass strip by total reflection, bent round a curve; tightened past the critical angle, it leaks. |
| FARADAY_CAGE | A wave outside a closed conducting box: inside, the field agrees with zero. |
| WAVEGUIDE_CUTOFF | Two conducting plates 10 cm apart: waves above 1.49896 GHz travel along them, below it they die within a width. |
| CHERENKOV_CONE | A charge driven at 0.8 c through a medium of n = 2: a cone of light at 51.32° to its path. |
| SLIT_NARROWED | A slit narrowed from 100 λ to 3 λ: the ray model's sharp shadow leaves its declared blur near a Fresnel number of 1. |

## The lesson: a chapter of the book

### Chapter: Light in matter, and where rays come from

Figures from runs into `docs/guide/assets/tier11d/`.

1. "Light meets glass" covers the trigger; 4%; the question: why does light slow, bend, and partly come back?
2. "A table from Alexandria" covers Ptolemy's refraction, its arithmetic progression, Snell's sine law, Descartes and Fermat.
   Figure: Ptolemy's pairs and Snell's curve on one plot, the residuals beneath.
3. "Shaken electrons and late waves" covers why n; the quarter-cycle lag. Interactive: GLASS_SLAB_REFLECTS, the pulse
   splitting.
4. "Crests that keep in step" covers boundary conditions, Snell's law, Fresnel's coefficients. Interactive:
   SNELL_AT_30_DEGREES with rays over waves.
5. "The angle with no reflection" covers Brewster's dipoles. Interactive: BREWSTER_TWO_WAYS.
6. "Light where no ray can go" covers total reflection, the evanescent field, tunnelling. Interactive: LIGHT_TUNNELS.
7. "Newton's rings and Young's slits" covers the half-wave flip; 1/178 000 inch; the first wavelength. Interactive:
   NEWTONS_RINGS, YOUNGS_DOUBLE_SLIT.
8. "The spot that should not be there" covers Poisson, Fresnel, Arago. Interactive: POISSONS_SPOT.
9. "Where rays come from" covers stationary phase drawn as Feynman's arrows along many paths; Fermat; the lifeguard.
10. "The bow in the drop" covers least deviation, dispersion, the secondary bow, the dark band, the supernumeraries rays
    cannot make. Interactive: RAINBOW_FROM_A_DROP.
11. "A road that looks wet" covers graded media and the parabola. Interactive: MIRAGE_ON_A_HOT_ROAD.
12. "Metal, cages and guides" covers conductors, cutoff, Cherenkov's cone.
13. "Where the ray model ends" covers SLIT_NARROWED; the Fresnel number; what the electromagnetic track leaves open for
    13b (the frame of reference) and beyond (the photon).

### Guide page

`docs/guide/pages/tier11d_optics.html`, "Where rays come from": stationary phase drawn as Feynman's
arrows; Fresnel's coefficients against the grid's measurement at five angles; the ray's declared blur against the
wave's spread; Ptolemy's second differences worked by hand.

### Notes and walkthrough

`docs/tier_notes/tier11d.md`; `docs/walkthrough/tier11d.md`.

### Literature

† confirmed while this plan was written.

- MIT 8.02 Spring 2002 (W. Lewin): Lecture 28, index of refraction and the Poynting vector †; Lecture 29, Snell's
  law, refraction and total reflection †; Lecture 30, polarizers and Malus's law †; Lecture 31, rainbows †; Lecture 33,
  double-slit interference and interferometers †; Lecture 34, gratings and resolving power †.
- MIT 8.03 Fall 2004 (W. Lewin): Lecture 18, boundary conditions, Snell, Fresnel, Brewster; 20, Huygens,
  interference, thin films; 21, diffraction; 22, rainbows (the overview's confirmations).
- Feynman, *Lectures*, Vol. I: ch. 26 (optics, the principle of least time), 27 (geometrical optics), 29
  (interference), 30 (diffraction), 31 (the origin of the refractive index), 33 (polarization); Vol. II: ch. 32 (the
  refractive index of dense materials), 33 (reflection from surfaces). Chapter numbers from memory, to confirm.
- Griffiths, ch. 9. Jackson, ch. 7 (plane waves, Fresnel's equations), 8 (waveguides), 10 (scattering and
  diffraction). M. Born and E. Wolf, *Principles of Optics*, 7th ed. (1999), ch. 1, 3 (geometrical optics), 8
  (diffraction).
- A. Taflove and S. C. Hagness (2005), ch. 5 (the total-field/scattered-field source); A. Farjadpour et al., *Opt.
  Lett.* 31, 2972 (2006) (sub-pixel averaging).
- The history: Ptolemy (Smith's translation, 1996); Ibn Sahl and Snell (to source); R. Descartes, *Les Météores*
  (1637); P. de Fermat (1662); I. Newton, *Opticks* (1704); T. Young (1802); D. Brewster (1815); A. Fresnel's memoir and
  F. Arago's report (1818–19); G. B. Airy, "On the intensity of light in the neighbourhood of a caustic" (1838, to
  source); L. Foucault (1850). The register D11d.1 to D11d.11.

## Commits, in order

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | R | `tier11d: the optics and materials datasets` | D11d.1 to D11d.11 with sources; D11d.6's Sellmeier coefficients, D11d.7, D11d.9 traced first |
| 2 | E | `tier11c: the grid holds a permittivity and a conductivity per cell`; `tier11c: a plane wave injected across a line`; `tier11d: materials painted into the grid` | the trigger passes (marker removed): 4.00% within the declared error |
| 3 | E | `tier11d: complex numbers with ranges` | e^(iπ) agrees with −1 |
| 4 | E | `tier11d: Fresnel's equations` | the grid's N-BK7 reflection against 4.2165%; s and p at five angles |
| 5 | E | `tier11d: interference and thin films measured against closed forms` | DOUBLE_SLIT_FRINGES' fringes; NEWTONS_RINGS' odd multiples |
| 6 | E | `tier11d: scalar diffraction, and the disc's bright spot` | on the axis behind a disc, the open wave's intensity |
| 7 | E | `tier11d: rays by Fermat's principle, with their declared blur` | SNELL_AT_30_DEGREES' ray inside the wave's band |
| 8 | E | `tier11d: rays in graded media` | the mirage's parabola against the stepped ray |
| 9 | E | `tier11d: the drop's least deviation and the indices' formulas` | the primary bow at 42.08° for n = 1.3330 |
| 10 | E | `tier11d: the engine's assumptions A11.54 to A11.63` | `tests/test_tier11d_assumptions.py` |
| 11 | S | `tier11c: the layers show materials and intensity`; `tier11d: materials, rays, screens and plane waves in the Scene` | each call of the Scene table, A11.64 to A11.66 |
| 12 | V | `tier11d: the Material and Conductor brushes, the Ray, Screen and Plane wave tools, rays over waves` | screenshots of each acceptance preset |
| 13 | P | `tier11d: the acceptance presets`; then two or three inventive presets a commit | explainers from runs |
| 14 | D | `tier11d: the notes`, `tier11d: the walkthrough`, `tier11d: a guide to where rays come from` | `tools/style.py scan` |

## Risks

1. Wavelength against grid. Twenty cells a wavelength keep the phase speed within 0.31% along an axis at S = 0.5
   (11c's table); a double slit 10 λ from its screen needs about 400 × 200 cells, about 50 ms a step in floats.
2. Staircased interfaces. A curved lens on the grid reflects and scatters at its steps; sub-pixel averaging
   reduces it, and the gap against Fresnel is measured and declared.
3. Colour. A thin film's colours need runs at several wavelengths combined by a perceptual table in `viz/`, a
   drawing (A11.66).
4. Unverified indices. Water's and air's formulas wait for a reader; the rainbow and the mirage run on labelled
   placeholders until then.
5. A strip for a disc. The two-axis grid cannot hold Arago's disc; the scalar integral does, and the two are
   labelled.

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | Twenty cells a wavelength and 50 ms a step for the double slit | accept |
| Q2 | Colour as a perceptual table in `viz/` | accept, as drawing |
| Q3 | The scalar diffraction integral beside the grid, for apertures the grid cannot hold | accept, labelled as the scalar theory |
| Q4 | Ptolemy's table shown with an uncertainty from its scatter about Snell's law, labelled, and its arithmetic progression | accept (the index, Q11.4) |
| Q5 | Dispersive media on the grid left out; dispersion carried by rays | accept |

## The trigger to leave

11d closes the electromagnetic track. Its open question is 11c's second trigger, Maxwell's equations under Galileo's
change of frame, which 13b answers. Beyond the plan's tiers, the light the grid holds is a classical field: the
photoelectric effect and the spectrum of a hot body wait for the quantum tiers of `docs/plans/beyond_tier_13.md`.
