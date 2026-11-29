# Tier 11d in the sandbox: light in glass, water and air

Tier 11d traces light through matter. This walkthrough starts with the speed of light in water, which decides between two theories of light, then bends rays at a surface beside Ptolemy's table, finds the angle where water reflects no p-light, traps light in a rod, spreads it into colours with a prism and a drop, curves it over a hot road, builds two instruments, and ends at the tier's limits: a universe of negative index, and an Earth moving through an ether that is not there. At each moment it sets the number the sandbox prints beside the number worked by hand. The derivations are in `docs/notes/tier_notes/tier11d.md`.

Terms. The walkthroughs' fixed terms are defined in `docs/lab/walkthrough/tier0.md`. Tier 11d adds these. An optical table is a plane holding elements of glass, water or air and the rays traced through them. A ray's path is its corners from its source to where it escapes; its optical length is Σ n L along the path; its front is the point where that length reaches c t (A11.77). A ray split by Fresnel's weights sends each reflected share above a thousandth of its power on as a path of its own.

Where it is shown. Each preset opens on the systems view: one panel per optical table, its elements tinted by medium (water pale blue, N-BK7 grey, a chosen index lilac), its rays coloured by wavelength, each front a dot. Drag a ray's source or an element to move it; the paths are traced again at once. Right-click a table for its two what-ifs. The readings list each element's closed forms and each ray's events, power, headings, optical length, travel time and front; `python tools/run_preset.py KEY --at …` prints the same.

The path.

1. Two theories, and light's speed: [Foucault's water: light slower than in air](preset:LIGHT_SLOWER_IN_WATER), [Foucault's turning mirror: the speed of light in space](preset:FOUCAULT_SPEED_OF_LIGHT_1862)
2. The sine law: [Ptolemy's table of refraction](preset:PTOLEMY_AGAINST_SNELL)
3. No reflection: [Brewster's angle at water](preset:BREWSTERS_ANGLE)
4. Trapped light: [Light trapped in a glass rod](preset:OPTICAL_FIBRE)
5. Colours: [Newton's prism](preset:NEWTONS_PRISM), [The rainbow's 42 degrees](preset:RAINBOW_FROM_A_DROP), [A universe where light has no colours](preset:COLOURLESS_RAINBOW)
6. Air that bends light: [A road that looks wet](preset:MIRAGE_ON_A_HOT_ROAD)
7. Instruments: [Kepler's telescope](preset:KEPLERS_TELESCOPE), [The compound microscope](preset:COMPOUND_MICROSCOPE)
8. The limits: [A universe of negative index](preset:NEGATIVE_INDEX_UNIVERSE), [Michelson's arms on a moving Earth](preset:MICHELSON_ON_A_MOVING_EARTH)

## 1. Light's speed, in water and in space

Load the first preset. Two rays of 589.3 nm leave x = −1.7 m: the lower runs through a tank of water from x = −1.5 m to 1.5 m, the upper through air beside it. The water's reading is n = 1.333349 against vacuum, from the IAPWS formula, and its index against the air 1.332986 ± 2 × 10⁻⁵.

Run to 5 ns. Light in vacuum would cover c × 5 ns = 1.49896 m. The air front reads x = −0.20145 m: 1.49896 m/1.000272 = 1.49855 m from its start. The water front reads −0.52583 m. Work it by hand: 0.2 m of air costs 0.2 × 1.000272 = 0.20005 m of optical length, and the rest, 1.29891 m, carries 1.29891/1.333349 = 0.97417 m into the water, to x = −1.5 + 0.97417 = −0.52583 m. At 10 ns the two fronts stand at 0.59838 m and 1.2971 m, 0.699 m apart.

At the stop, 15 ns, the air ray's travel time reads 13.005 ns and the water ray's 16.338 ns: 3 m × (1.333349 − 1.000272)/c = 3.333 ns apart. Foucault saw the water's light arrive later in 1850. Newton's corpuscles, sped up by the water, would have put it 2.50 ns ahead.

Load FOUCAULT_SPEED_OF_LIGHT_1862. One ray of 589.3 nm leaves x = 0 for a mirror 20 m away in air, n = 1.000272, and comes back. Run to 40 ns: the front reads x = 11.988 m, and by hand c × 40 ns/1.000272 = 11.9917 m/1.000272 = 11.988 m. At 80 ns it has turned at the mirror and reads 16.023 m: 23.977 m travelled, 20 out and 3.977 back. At 130 ns it reads 1.0376 m, short of home. The round trip takes 40 m × 1.000272/c = 133.46 ns. The evidence row sets the exact c beside Foucault's 1862 figure for light's speed in space, 2.98 × 10⁸ ± 2.89 × 10⁵ m/s: 6.21σ, disagrees.

## 2. Ptolemy's basin

Load PTOLEMY_AGAINST_SNELL. Eight rays fall from the air onto water at 10°, 20°, … 80°, each aimed at one point of the surface. Each ray's second heading is its refracted direction: −82.5148° for the 10° ray, measured from the x axis, so 90° − 82.5148° = 7.4852° from the normal. By hand, asin(sin 10°/1.332986) = asin(0.130271) = 7.4852°.

The evidence rows set each refraction beside Ptolemy's entry, with σ = 0.5°/√3 = 0.289° from his translator's half degree. At 10° the gap is 8° − 7.4852° = 0.5148°, 1.78σ: agrees. At 60°, 40.5181° against his 40½°, 0.06σ. At 80°, 47.6291° against his 50°: 2.371°, 8.21σ, disagrees. Read the gaps down the column, +0.51°, +0.63°, +0.47°, +0.17°, −0.08°, −0.02°, +0.67°, +2.37°: a smooth S, the mark of a table filled in by a rule with second differences of −½°.

Watch the powers too. The 10° ray keeps 0.9597 of its power through the two faces of the water, the 80° ray 0.4252: Fresnel's reflection grows toward grazing.

## 3. Brewster's angle

Load BREWSTERS_ANGLE. Three unpolarized rays meet a pool at 40°, 53.12° and 70°, each split by Fresnel's weights. Find the 53.12° ray's transmitted path. Its pieces read −36.8800°, −53.1246° and −36.8800° from the x axis: in the air at 90° − 36.88° = 53.12° from the vertical normal, in the water at 90° − 53.1246° = 36.8754°, and out of the pool's parallel bottom at 53.12° again. By hand, sin 53.12° = 0.799894, and 0.799894/1.332986 = 0.600076, whose asin is 36.8754°. The sum 53.12° + 36.8754° = 89.995°: reflected and refracted at right angles, within the 0.003° by which 53.12° falls short of Brewster's 53.1229°.

The reflected path's power reads 0.03913. By hand, R_s = sin²(53.12° − 36.8754°) = sin² 16.245° = 0.07826, R_p = 0, and the unpolarized mean is 0.03913. At 40° the reflected power is 0.0245 and at 70° 0.1335: the reflection is least near Brewster's angle and grows toward grazing.

The table's facts read Brewster's angle 53.12294° ± 0.0003°, and the evidence row 3187.38′ against Brewster's 52°45′ = 3165′ ± 16.2′: 1.38σ, agrees, on a σ estimated from his table's scatter.

## 4. Light trapped in a glass rod

Load OPTICAL_FIBRE. Two tables, one in air and one in water, each hold an N-BK7 rod 4 mm thick and two rays entering its end at 20° and 45°. In air the rod's critical angle reads 41.26127°. The 20° ray refracts to asin(sin 20°/1.516315) = 13.0358° and meets each wall at 90° − 13.04° = 76.96°: the readings show "total reflection at Glass rod x 7" and an exit at 20°. The 45° ray, inside at 27.7965°, meets the walls at 62.20° and reflects 16 times.

In water the rod's index reads 1.137532 against the water and its critical angle 61.5335°. The 20° ray, inside at 17.4978°, meets the walls at 72.50°: kept, 10 reflections. The 45° ray, inside at 38.4341°, meets its first wall at 51.57°, short of 61.53°: "refracted at Glass rod x 2", and it leaves into the water. Drag the rod or a ray's source and the paths are traced again at once.

## 5. Colours

NEWTONS_PRISM aims sunlight of seven wavelengths at a 64° N-BK7 prism so that yellow crosses it symmetrically. Its readings list, for each wavelength, the index against air and the least deviation: 1.530423 and 44.38764° at 400 nm, 1.516315 and 42.93596° at 589.3 nm, 1.512654 and 42.56335° at 700 nm. Check the yellow: 2 asin(1.516315 × sin 32°) − 64° = 2 × 53.468° − 64° = 42.936°. The yellow ray's middle piece reads 0.0009°, nearly parallel to the base, and it leaves at −21.4660°: turned 21.47° + 21.466° = 42.936°. Violet leaves at −22.9279°, turned 44.398°, and red at −21.0940°, turned 42.564°: a spectrum 1.83° wide.

RAINBOW_FROM_A_DROP sends three rays of 400, 589.3 and 700 nm into a water drop of radius 1 mm at heights 0.80, 0.86 and 0.92 mm. The facts read the primary bow at 40.61958° for violet, 42.08014° for yellow and 42.49309° for red, each ± 0.04° from the water's index. Find each ray's path that was partly reflected once inside and then refracted out. For yellow at 0.86 mm it leaves heading −137.9201°, turned back to 180° − 137.92° = 42.08° from the point opposite the Sun: the bow. The yellow rays at 0.80 and 0.92 mm leave at 41.26° and 40.73°, both inside the bow. By hand, the least incidence has cos² i = (1.332986² − 1)/3, i = 59.411°, sin i = 0.8608: the ray at 0.86 of the radius.

Load COLOURLESS_RAINBOW, or right-click the table and tick "What if light had no colours". Every wavelength now reads the index 1.332986 and the primary bow 42.08014°: one white ring.

## 6. A road that looks wet

Load MIRAGE_ON_A_HOT_ROAD. The road's facts read n = 1.000247 at the road and 1.000263 above, a rise of 1.63503 × 10⁻⁵, a grazing ray's radius 6117.707 m and the steepest ray turned back 0.3276°. By hand, √(2 × 1.635 × 10⁻⁵) = 5.718 × 10⁻³ rad = 0.3276°. Heights are drawn stretched.

The four rays leave an eye 1.5 m up at slopes −0.0050, −0.0054, −0.0058 and −0.0060. The first two read "run": they turn back inside the layer and at 400 m are 0.682 m and 0.945 m up, rising at 0.849° and 1.004°. The lowest stratum boundary each crossed reads 2.5 cm and 1.25 cm; the closed form y₀ − n² sin² θ₀/α puts their lowest points at 2.35 cm and 1.08 cm. The two steeper rays read "ground", at 271.35 m and 259.20 m. Running each turned ray backwards, the eye sees sky where it looks down at the road beyond about 260 m.

## 7. Instruments

KEPLERS_TELESCOPE: the objective's focal length reads 0.5011304 m and the eyepiece's 0.05105619 m by the lensmaker's formula, their ratio 9.8153. Five parallel rays at 0.5° leave the eyepiece between −4.9697° and −4.9431°: turned over, and tan 4.95°/tan 0.5° = 9.92, within 1.0% to 1.5% of the ratio; the gap is the aberration the paraxial formula leaves out. Each keeps 0.8419 of its power through four surfaces.

COMPOUND_MICROSCOPE: the objective reads 10.71541 mm and the eyepiece 26.05346 mm. A specimen 12.5 mm before the objective images at 1/(1/10.71541 − 1/12.5) mm = 75.0 mm, six times larger; four rays from one of its points leave the eyepiece between 2.3393° and 2.8735°, nearly parallel, and M = −6.00 × 250/26.053 = −57.6.

## 8. The limits

NEGATIVE_INDEX_UNIVERSE holds two tables in vacuum. In the N-BK7 slab rays from a point 1 m before it bend toward the normal, the 10° ray to 6.5741°, and spread on; the 40° ray, inside at 25.0747°, meets the top face at 64.9° and reflects wholly. The table marked "what ifs: negative index" holds a slab of index −1: each ray's middle piece reads the negative of its angle, −10°, −25°, −40°, and each crosses the axis at x = 2 m, 1 m beyond the slab, with its power 1. Without the what-if, a surface refuses a negative index: matter's index is positive (A11.71, `tests/test_tier11d_polarized_and_guided.py`).

MICHELSON_ON_A_MOVING_EARTH sends 550 nm light along two arms of 11 m at right angles. At 40 ns the two fronts stand side by side; at 80 ns each has returned, both with optical length 33.50915 m and travel time 111.77 ns. The evidence row sets a still ether's 0.4 fringe, (4 × 11 m/550 nm)(10⁻⁸/2) = 0.400, beside Michelson and Morley's bound of 0.02: excluded. Galileo's addition of speeds fails for light, and Tier 13b begins there.
