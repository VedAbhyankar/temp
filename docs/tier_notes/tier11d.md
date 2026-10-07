# Tier 11d: optics, light in matter

A beam of light falls on a slab of N-BK7 glass. 4.2164 percent of it comes back from the first face, the rest goes on bent toward the normal, and it crosses the glass more slowly than it crossed the air. Tier 11a's charges make fields; Tier 11b's changing fields make each other and run off at c. Nothing so far says what happens when that running field meets matter: why it slows, why the bend follows a sine, why a little of it turns back, and why the turning back depends on how the field leans. This tier answers those questions and sets each answer beside what was measured, from Ptolemy's basin of water in the second century to Michelson's arms on a moving Earth in 1887.

The engine holds the closed forms of light at a boundary, in thin layers, through slits and round obstacles, and the rays that are their short-wavelength limit (`engine/tier11d_optics/`). The Scene holds optical tables: glass, water and air set out in a plane or in space, rays traced through them, each element beside its closed forms (`simulation/optics.py`). Light on a grid of cells, with its own boundary conditions, waits for Tier 11c's grid.

## Why light slows in glass

The field of a light wave drives the electrons of the glass, each bound to its atom like a mass on a spring with a resonance in the ultraviolet. Driven below resonance, each electron moves in step with the field and radiates a wave of its own. The light that crosses the glass is the sum of the incoming wave and all those small waves, and the sum's crests advance more slowly than the incoming wave's: the medium's index n, the factor by which the phase speed c/n falls below c. Each kind of bound electron adds a term; Sellmeier's formula is the sum of the driven springs,

  n² − 1 = Σ B_j λ² / (λ² − C_j),

where C_j is the square of a resonance's wavelength and B_j its strength. SCHOTT's constants for N-BK7 (OPTICS, D11d.6) reproduce all twenty of its printed indices within 1.5 × 10⁻⁵, from 312.6 nm to 2325.4 nm: n_d = 1.51680 at 587.6 nm. Water's index comes from the IAPWS formulation R9-97 (D11d.7), a Lorentz–Lorenz fit to the measured data good to 1.5 × 10⁻⁵ from 400 to 700 nm and 5 to 60 °C: 1.333349 at 589.3 nm and 20 °C against vacuum. Air's comes from the modified Edlén equation (D11d.9): 1.000272. The ratio, 1.332986, is the familiar 1.3330, which tables give against air.

**Why it must be so.** Newton explained refraction by a pull of the denser medium on light's particles; that pull speeds their motion into the water, so light would run faster in water by n. The wave picture needs light slower by n. The two theories predict opposite signs for one measurable thing. Foucault's rotating mirror settled it on 6 May 1850: light crossing 3 m of water twice was deflected more, so it took longer (D11d.10). [Foucault's water: light slower than in air](preset:LIGHT_SLOWER_IN_WATER) runs the race: over 3 m the water's front falls behind by (n_water − n_air) × 3 m / c = 3.333 ns, and the readings give travel times of 16.338 ns and 13.005 ns.

**What breaks without it.** A medium whose electrons answered every frequency alike would have one index for every colour. [A universe where light has no colours](preset:COLOURLESS_RAINBOW) holds every index at its value for 589.3 nm: the rainbow becomes a white ring at 42.08°, and a prism shows no spectrum.

## Angles from sines

A crest of the wave crosses the boundary between two media. Along the boundary, the crest's two halves must stay joined: the wave on each side has one frequency, and its crests meet the boundary at one rate. Spaced λ₁ = λ/n₁ apart in the first medium and λ₂ = λ/n₂ in the second, crests meeting the boundary at angle θ cut it every λ₁/sin θ₁ on one side and every λ₂/sin θ₂ on the other. Equating the two,

  n₁ sin θ₁ = n₂ sin θ₂,

Snell's law, found by Snell in 1621 and by Descartes in 1637, from a symmetry of the boundary: nothing changes along it, so the wave's rate along it is kept.

Ptolemy tabulated refraction from air into water at 10° steps in the second century (D11d.1). [Ptolemy's table of refraction](preset:PTOLEMY_AGAINST_SNELL) sends eight rays into a basin of water and reads their angles inside: 7.4852° for 10°, rising to 47.6291° for 80°. Ptolemy's translator, A. M. Smith, judges his readings good to about half a degree. Read as a bound, that is a standard uncertainty of 0.289°, and Snell's law agrees with his entries from 10° to 70°, within 2.34σ at worst. At 80° his 50° lies 2.37° above Snell's 47.63°, 8.21σ: it disagrees.

::: figure ptolemy
{{svg:tier11d.ptolemy_against_snell}}
Ptolemy's eight readings for water, each with Smith's half degree, beside Snell's law with water's index against air, 1.332986, and Ptolemy's own rule r = 0.825 i − 0.0025 i². The rule passes through every entry; Snell's curve flattens toward the critical angle of 48.6° and leaves his table at 80°.
:::

His table's first differences, 7½, 7, 6½, … 4½, fall by exactly half a degree at each step: the table is the quadratic r = 0.825 i − 0.0025 i², a rule of constant second differences of the kind Babylonian astronomers used for ephemerides. His table for glass has the same structure. He measured, then smoothed by a rule; the rule is a different curve from the sine law, and its index fitted by least squares, 1.3057, sits below water's.

## Where rays come from

A ray is a line along which a wave's crests advance, drawn where the wave's wavelength is small beside everything it meets. Fermat stated the rule in 1662: light goes from one point to another along the path whose optical length, the sum of n times each piece's length, is stationary. At a flat boundary between A in medium 1 and B in medium 2, the optical length n₁ L₁ + n₂ L₂ of the path through a point x on the boundary changes with x at the rate n₁ sin θ₁ − n₂ sin θ₂, and setting it to zero gives Snell's law again. The wave picture explains Fermat's rule: paths near the stationary one arrive with nearly the same phase and add; paths far from it arrive with phases that cancel.

The engine traces rays through flat and round surfaces in a plane or in space, refracting by Snell's law, reflecting wholly past the critical angle, and splitting the power by Fresnel's weights (A11.59). Every point and every direction carries a proven range. A ray's lateral range carries the diffraction blur λL/a, an estimate (A11.60): the ray model holds where the Fresnel number a²/(λL) is large.

In the Scene a table's rays leave their sources at time zero, and each path's front stands where its optical length reaches c t (A11.77). Rays are traced with each formula's own value of the index; the formula's stated accuracy is carried by the closed forms read beside them (A11.78), since an interval carried through twenty reflections grows past the size of the glass.

## Crests that keep in step

At a boundary the fields on the two sides must match: the components of E and H along the surface are continuous. Writing the incident, reflected and transmitted waves and matching them gives Fresnel's amplitudes, for s-light (E across the plane of incidence) and p-light (E in it):

  r_s = (n₁ cos θ₁ − n₂ cos θ₂)/(n₁ cos θ₁ + n₂ cos θ₂),  r_p = (n₂ cos θ₁ − n₁ cos θ₂)/(n₂ cos θ₁ + n₁ cos θ₂).

At normal incidence both give R = ((n − 1)/(n + 1))²: 4.00 percent for n = 1.5 and **4.2164 percent** for N-BK7's 1.51680, the engine's `fresnel.reflectance`. Energy is kept: R + T = 1 at every angle, with T weighted by n₂ cos θ₂ / (n₁ cos θ₁) for the transmitted beam's change of width and speed (A11.57).

## Polarization and Malus's law

r_p vanishes where n₂ cos θ₁ = n₁ cos θ₂; with Snell's law that is where θ₁ + θ₂ = 90° and tan θ_B = n₂/n₁. The electrons in the second medium, driven along the transmitted field, would have to radiate along their own line of motion to feed the reflected beam, and a dipole radiates nothing along its axis. Brewster found the law in 1815 from the polarizing angles of eighteen bodies: "the index of refraction is the tangent of the angle of polarisation" (D11d.8).

[Brewster's angle at water](preset:BREWSTERS_ANGLE) lets rays fall on water at 40°, 53.12° and 70°. At 53.12° the reflected and refracted rays stand at right angles, and the unpolarized reflected share, 0.03913, is half of R_s = 0.0782: all of it s-light. Brewster's water reads 52°45′. With σ estimated from the scatter of his seventeen observations about his own calculated angles, 0.51 percent, his angle lies 1.38σ from the law with water's modern index, 53.1229°: it agrees.

A polarizer passes the component of the field along its axis, so it passes cos θ of the amplitude and cos² θ of the power: Malus's law, I = I₀ cos² θ. The engine's Jones matrices give 0.75 at 30°; crossed polarizers pass nothing within 4.5 × 10⁻³²; a third polarizer at 45° between crossed ones passes **1/8**, since cos² 45° × cos² 45° = 1/4 of the light the first one lets through. No measurement of I(θ) from Malus's time has been traced; the law stands here on its derivation (docs/sources/TO_READ.md).

## Light where no ray can go

Past the critical angle, sin θ₁ > n₂/n₁, Snell's law has no real θ₂ and all the light reflects. The field across the boundary does not vanish: it decays as e^(−z/δ), an evanescent wave with no power flowing across. For N-BK7 against air at 45° and 500 nm the engine's `evanescent_depth` gives δ = 205.2 nm. Bring a second block within a few δ and light tunnels across the gap, frustrated total reflection: 61.4 percent of s-light crosses a gap of 100 nm, 24.1 percent crosses 200 nm and 1.26 percent crosses 500 nm.

[Light trapped in a glass rod](preset:OPTICAL_FIBRE) sends rays into a rod at 20° and 45°. In air the glass's critical angle is 41.26° and both rays are trapped, 7 and 16 total reflections before they leave the far end. In water the critical angle rises to 61.53° and the steeper ray leaves at its first wall: water plays a fibre's cladding, and its numerical aperture √(n_glass² − n_water²) = 0.7230 admits rays within 32.8° of the axis.

## Newton's prism

Every colour obeys Snell's law with its own index. A prism of apex A turns a ray least when it crosses symmetrically, D_min = 2 asin(n sin(A/2)) − A, and Fraunhofer measured indices by inverting this formula. [Newton's prism](preset:NEWTONS_PRISM) sets out Newton's own Experiment 3 in N-BK7: an apex of 64°, sunlight in seven colours at the least deviation for yellow. Violet is turned 44.3876° and red 42.5634°: a spectrum 1.824° long. Newton's prism threw a spectrum about 10¼ inches long and 2⅛ broad on a wall 18½ feet away (D11d.2); less the Sun's own width, that is 2.097°. His figures carry his "about" and no uncertainty, so no verdict is given; his glass, or the colours his eye counted beyond 400 to 700 nm, spread the light some 15 percent further.

## The bow in the drop

A ray through a spherical drop with k reflections inside is turned through D(i) = 2(i − r) + k(180° − 2r). The turning has a least where cos² i = (n² − 1)/(k(k + 2)); near it, a band of rays leaves in one direction, and the bunch is the bow (A11.73). With n = 1.332986 the primary bow stands at **42.0801°** from the antisolar point and the secondary at **50.8871°**. Violet's bow is 40.62° and red's 42.49°, so red is outside; in the secondary the order reverses.

::: figure drop
{{svg:tier11d.drop_turning}}
The angle a ray once reflected in a drop is turned through, against its incidence, for violet, yellow and red light. Each curve's least is its colour's bow, 180° minus the least. The curve is flat at its least: a band of incidences leaves in nearly one direction.
:::

Descartes measured water's refraction "as 187 to 250", n = 1.336898, and computed the greatest angle of the inner bow, 41°30′, and the least of the outer, 51°54′; adding and taking away 17′ for the Sun's half-width gave his 41°47′ and 51°37′ (D11d.5). The engine's least deviation with his index gives 41°30.9′ and 51°54.4′: his bows are a computation from his index, carried to the minute. [The rainbow's 42 degrees](preset:RAINBOW_FROM_A_DROP) traces three rays through a drop of 1 mm and finds the middle one, entering at 0.86 of the radius, leaving at 42.08° in yellow; the others leave inside the bow, which is why the sky inside a rainbow is brighter than outside it.

## A road that looks wet

Air's index falls as it warms, and a ray bends toward the higher index: d/ds(n dr/ds) = ∇n. Over a road nothing changes along the road, so n cos θ is kept along each ray. With n² linear in height the ray is a parabola, exactly (A11.61). [A road that looks wet](preset:MIRAGE_ON_A_HOT_ROAD) holds air at 50 °C at the road and 30 °C from 10 cm up: the Edlén equation gives an index rising by 1.635 × 10⁻⁵ across the layer (A11.80). A ray turns back before reaching the road if it heads down at less than acos(n_road/n_top) = 0.3276°; from an eye 1.5 m up, every ray aimed at the road beyond about 260 m turns back and came from the sky.

::: figure road
{{svg:tier11d.hot_road}}
Four rays from an eye 1.5 m up over a hot road, traced through the scene's strata. The two shallower turn back inside the hot layer and rise again; the two steeper reach the road. Below the dashed line the lowest 0.1 m is drawn ten times taller.
:::

## Lenses, mirrors and instruments

Near the axis every surface acts on a ray's height h and slope u by a matrix: a gap d takes (h, u) to (h + d u, u), a thin lens of focal length f to (h, u − h/f) (A11.72). A biconvex lens of radii R₁ and R₂ and thickness d has 1/f = (n − 1)(1/R₁ + 1/R₂ − (n − 1) d/(n R₁ R₂)), the lensmaker's formula. Kepler's telescope sets two lenses f_o + f_e apart, and parallel rays leave parallel, their angle multiplied by f_o/f_e. [Kepler's telescope](preset:KEPLERS_TELESCOPE) traces it: f_o = 0.501130 m and f_e = 0.051056 m give 9.815 by the paraxial formula; the traced rays leave at a mean of 4.951° for 0.5° in, a magnification of 9.90. The difference, 0.9 percent, is spherical aberration, which the paraxial formula leaves out. [The compound microscope](preset:COMPOUND_MICROSCOPE) multiplies an objective's real image, 6.0 times larger, by an eyepiece's 9.6: about 58.

## Two slits and Newton's rings

Two waves of one frequency add by their phases. Through two slits d apart, the paths to a point at angle θ differ by d sin θ, and the screen is bright where that is a whole number of wavelengths. Young's yellow, 0.0000227 inch = 576.6 nm (D11d.3), through slits 0.2 mm apart onto a screen 1 m away gives fringes 2.883 mm apart, the engine's `fringe_positions`.

Young took his wavelengths from Newton's rings. A convex lens on a flat glass leaves a film of air of thickness t = r²/(2R); light reflected from its top and from its bottom differs in path by 2t and, at the lower, denser glass, in phase by half a wave. The centre, where t = 0, is dark, and the brightest parts lie at t = λ/4, 3λ/4, 5λ/4, …: odd multiples, as Newton measured, 1, 3, 5, 7, 9 and 11 / 178 000 of an inch (D11d.2). His first figure gives λ = 4 × 0.0254 m / 178 000 = 570.8 nm. His Observation 6 measured the first dark ring with two lenses, 1/88 739 and 1/88 850 of an inch, giving λ = 2t = 572.5 nm and 571.7 nm. The ray model, with no phase, has no rings at all.

## Thin films

A layer of index n and thickness t on glass reflects two waves that differ in phase by 4π n t / λ. A quarter-wave layer, t = λ/(4n), sends them back half a wave apart, and with n = √n_glass they cancel: for N-BK7 the ideal coating has n = 1.2316 and is 111.6 nm thick at 550 nm. The engine's `layers.stack` sums any stack exactly by its characteristic matrices. Magnesium fluoride, the usual coating, waits for a traced index (D11d.11).

## The spot that should not be there

The French Academy's prize of 1818 went to Fresnel's wave theory of diffraction. Poisson, on the committee, drew from Fresnel's integrals that the centre of a round obstacle's shadow must be as bright as if the obstacle were absent, which he took for an absurdity. Arago looked, with a disc 2 mm across stuck to glass with wax, and saw the spot (D11d.4; Fresnel, *Œuvres*, vol. 1, p. 369). On the axis behind a disc of radius a, at distance z, the Rayleigh–Sommerfeld integral gives I/I₀ = z²/(z² + a²): 0.999999 at 1 m behind Arago's disc, independent of the wavelength. Its Fresnel number at 576.6 nm is 1.73, deep in the wave's regime, where rays predict a dark shadow.

## Metal, cages and guides

A perfect conductor holds zero tangential field at its surface, so between two plates a apart a wave of order m exists only above f_m = m c/(2a): 1.49896 GHz for plates 10 cm apart (A11.76). Below that frequency the field dies within a width. A charge moving through a medium faster than the light in it, v > c/n, leaves a cone of light at cos θ = 1/(nβ), Cherenkov's: 51.32° for n = 2 and β = 0.8.

## The blue sky and the red Sun

A molecule much smaller than the wavelength scatters as a driven dipole, and a dipole radiates in proportion to the fourth power of its frequency. Rayleigh's cross-section, from the gas's index (A11.74), scales as λ⁻⁴: light of 450 nm is scattered (650/450)⁴ = 4.35 times as strongly as light of 650 nm. The sky is the scattered light, blue; the Sun near the horizon is what remains after a long path of air, red.

## A universe of negative index

Snell's law with a negative n sends the refracted ray back across the normal. Veselago asked in 1967 what matter with ε and μ both negative would do; Pendry showed in 2000 that a slab of n = −1 would image a point perfectly. [A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE) sets a slab of N-BK7 beside a what-if slab of −1, flagged in its readings (A11.71, A11.78): rays from a point 1 m before the what-if slab cross the axis at its middle and again 1 m beyond it, all three at x = 2 m, with nothing reflected. The optical length from the point to its image is zero for every ray. Our universe's matter has positive ε and μ at optical frequencies, so a flat window forms no image.

## The trigger to leave

Light here is a wave in a medium at rest in the laboratory. If the ether that carries it stood still while the Earth runs through it at 10⁻⁴ c, light along the Earth's motion would take longer there and back than light across it, by a fraction β². [Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH) sets two arms of 11 m at right angles. Turning them through a right angle should move the fringes by (4L/λ)(1/(1 − β²) − 1/√(1 − β²)) = **0.400 fringe** with λ = 550 nm. Michelson and Morley found "certainly less than the twentieth part of this", under 0.02: the prediction lies 20 times above the bound, **excluded**. Light's speed does not add to the Earth's by Galileo's rule. Tier 13b answers why.

## Reference

### Assumptions

| Id | Statement | Enforced at |
|---|---|---|
| A11.57 | Fresnel's equations, Snell's law, the critical and Brewster angles, the evanescent depth and frustrated transmission are closed forms with proven ranges | `fresnel` |
| A11.58 | Complex numbers carry a range on each part | `complex_numbers.Complex` |
| A11.59 | Rays run straight, refract by Snell's law, reflect wholly past the critical angle and split by Fresnel's weights; a hit within the ranges of an edge or a graze is refused | `rays.trace`, `rays.Round.hits` |
| A11.60 | A ray's lateral range carries the diffraction blur λL/a, an estimate | `rays.blur` |
| A11.61 | In graded air rays follow d/ds(n dr/ds) = ∇n: parabolas where n² is linear in height | `graded` |
| A11.62 | A ray's index follows its material's dispersion formula, within its fitted range | `indices.Dispersion` |
| A11.67 to A11.76 | Interference, thin layers, diffraction, polarization, guides, the drop, scattering and Cherenkov's cone, as `engine/tier11d_optics/assumptions.py` states | the engine |
| A11.77 | Light leaves at time zero; its paths stand and its front moves at c/n | `OpticalTable.advance_to`, `optics_readings.front` |
| A11.78 | A medium is a dataset's or a typed index labelled chosen; the what-ifs are flagged | `optics.medium`, `set_optics_what_if` |
| A11.79 | Elements on a table do not overlap | `OpticsMixin._place` |
| A11.80 | Air over a hot road is layered, linear in temperature, dry, by the Edlén equation | `add_hot_road`, `HotRoad` |

### Measured results

| Measurement | Prediction | Verdict |
|---|---|---|
| Ptolemy, water, 10° to 70° (± 0.289°) | Snell, n = 1.332986 | agrees, 0.06σ to 2.34σ |
| Ptolemy, water, 80°: 50° | Snell: 47.6291° | disagrees, 8.21σ |
| Brewster, water: 52°45′ ± 16.2′ (scatter) | tan θ = n: 53°7.4′ | agrees, 1.38σ |
| Descartes: 41°30′ and 51°54′ (stated) | his index: 41°30.9′ and 51°54.4′ | undecided: no uncertainty |
| Newton's spectrum, 2.097° (stated) | N-BK7, 400 to 700 nm: 1.824° | undecided |
| Michelson and Morley: under 0.02 fringe | a still ether: 0.400 | excluded |

### What was left out

Light on a grid of cells and its boundaries (A11.54 to A11.56, A11.63) waits for Tier 11c. A beam splitter, a bent fibre, plano and concave lenses, and a ray's polarization carried along its path are left out of the Scene. Malus's data, magnesium fluoride's index and Fizeau and Breguet's experiment are untraced (docs/sources/TO_READ.md).

### Departures from the spec

The plan's grid presets (the glass slab on the grid, two slits on the grid, Arago's strip) wait for Tier 11c's grid; their physics stands here in closed form. Rays are traced with each index formula's own value, its stated accuracy carried by the closed forms beside them (A11.78): an interval carried through many reflections grows past the size of the element.

### Concept to code

| Concept | Code |
|---|---|
| Snell, Fresnel, Brewster, the evanescent wave | `engine/tier11d_optics/fresnel.py` |
| Rays and Fermat's principle | `engine/tier11d_optics/rays.py` |
| Graded air | `engine/tier11d_optics/graded.py` |
| The drop and the prism | `engine/tier11d_optics/deviation.py` |
| Sellmeier and Cauchy | `engine/tier11d_optics/indices.py`; the constants in `simulation/datasets/optics.py` |
| Optical tables in the Scene | `simulation/optics.py`, `simulation/optics_readings.py` |
| Drawing rays | `viz/optics_view.py` |

### Literature

MIT 8.02 Electricity and Magnetism (Walter Lewin), Spring 2002: Lecture 28, the index of refraction; Lecture 29, Snell's law, total reflection and dispersion; Lecture 30, polarizers, Malus and Brewster; Lecture 31, rainbows; Lecture 33, two slits. E. Hecht, *Optics*, 5th ed. (2017), Chapters 4 to 10. M. Born and E. Wolf, *Principles of Optics*, 7th ed. (1999), Chapters 1 and 3.
