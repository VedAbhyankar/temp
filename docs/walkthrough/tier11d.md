# Walkthrough: Tier 11d, optics

Open the sandbox, `python3 -m viz`. A scene that holds optical tables shows them in the systems view, one panel for each table: its glass and water tinted, its rays drawn in the colour of their wavelength, each ray's front a dot that moves with the clock, and the element's closed forms listed beneath. Drag a ray's source or an element with the mouse; right-click a table for its what-ifs. Every number below is read with `python tools/run_preset.py KEY`.

## 1. Light slower in water

Load **Foucault's water: light slower than in air** (`LIGHT_SLOWER_IN_WATER`) and press Run. Two rays leave x = −1.7 m together, one through a tube of water 3 m long, one through the air beside it. The dots are their fronts, where the optical length Σ n L reaches c t (A11.77).

At t = 5 ns the air ray's dot stands at x = −0.201 m. The water ray entered the water at 0.2 m × 1.000272 / c = 0.667 ns and has run 4.333 ns at c/1.333349 since: 0.974 m, to x = −0.526 m. At 10 ns the dots are 0.699 m apart. The scene stops at 15 ns, and the readings give the travel times across the table: 16.338 ns in water, 13.005 ns in air, 3.333 ns apart, which is (1.333349 − 1.000272) × 3 m / c. Water's index is IAPWS R9-97's and air's the Edlén equation's (OPTICS, D11d.7 and D11d.9).

## 2. Ptolemy's basin

Load **Ptolemy's table of refraction** (`PTOLEMY_AGAINST_SNELL`). Eight rays meet one point of the water's surface at 10° to 80°. Inside the water each heads 7.4852°, 14.8673°, …, 47.6291° from the downward normal: sin i = 1.332986 sin r, worked here for 30°: sin r = 0.5/1.332986 = 0.375098, r = 22.030°. The Evidence panel lists Ptolemy's entries beside them, each with σ = 0.5°/√3 = 0.289° from his translator's half degree: seven agree, and at 80° his 50° lies 8.21σ from 47.63°.

## 3. Brewster's angle

Load **Brewster's angle at water** (`BREWSTERS_ANGLE`). Each ray is split at every surface, so each reflected part above a thousandth of the power is drawn faint. At 53.12° the reflected ray rises at 36.88° and the refracted one heads 36.87° from the downward normal: the two at right angles. Its reflected share, 0.03913, is half of R_s = 0.0782, since R_p is zero there. Brewster's 52°45′ for water agrees with tan θ = n at 1.38σ.

## 4. A fibre in air and in water

Load **Light trapped in a glass rod** (`OPTICAL_FIBRE`). Two panels. In air both rays zigzag the 12 cm rod to its far end: 7 and 16 total reflections, past the critical angle of 41.26°. In water the critical angle is asin(1.333349/1.516728) = 61.53°, and the 45° ray, meeting the wall at 51.57°, leaves at once. Drag the water table's 20° source upward a little to steepen it: past 32.8° from the axis it leaks too.

## 5. Newton's prism and the rainbow

Load **Newton's prism** (`NEWTONS_PRISM`). Seven colours enter a 64° prism of N-BK7 on one line and leave fanned: violet turned 44.398°, red 42.564°, a spectrum 1.834° long; the readings give each colour's least deviation, 2 asin(n sin 32°) − 64°. Right-click and choose "What if light had no colours": the fan closes to one line.

Load **The rainbow's 42 degrees** (`RAINBOW_FROM_A_DROP`). Three rays cross a drop 1 mm in radius. The once-reflected paths come back toward the Sun's side; the one entering at 0.86 of the radius leaves at 180° − 137.92° = 42.08° from the antisolar point in yellow, its colour's bow. The readings list the bows: 40.62° violet, 42.08° yellow, 42.49° red; the secondary 53.53°, 50.89°, 50.14°, its colours reversed. [A universe where light has no colours](preset:COLOURLESS_RAINBOW) holds all three at 42.08°.

## 6. The mirage

Load **A road that looks wet** (`MIRAGE_ON_A_HOT_ROAD`). Heights are drawn stretched; the shaded band is the hot layer, 10 cm. The readings give the layer's rise of index, 1.635 × 10⁻⁵, and the steepest ray it turns back, 0.3276°. The rays at slopes 0.0050 and 0.0054 (0.286°, 0.309°) turn back inside the band and rise again; those at 0.0058 and 0.0060 (0.332°, 0.344°) meet the road at 271.3 m and 259.2 m.

## 7. Instruments

Load **Kepler's telescope** (`KEPLERS_TELESCOPE`). Five parallel rays at 0.5° cross the objective, meet near its focus 0.50 m on, and leave the eyepiece at 4.94° to 4.97°: a magnification of 9.90 beside the paraxial 0.501130/0.051056 = 9.815. Load **The compound microscope** (`COMPOUND_MICROSCOPE`): rays from one point of the specimen leave the eyepiece within 0.53° of each other, at about 2.6°, 57 times the 0.046° the point subtends from 25 cm.

## 8. The limits: a negative index, and a moving Earth

Load **A universe of negative index** (`NEGATIVE_INDEX_UNIVERSE`). In the glass panel the rays from the point spread on; in the what-if panel, flagged in its title, each ray bends back across the normal and all three cross the axis at x = 2 m, 1 m beyond the slab, with no power reflected.

Load **Michelson's arms on a moving Earth** (`MICHELSON_ON_A_MOVING_EARTH`). Two rays run 11 m along and across, reflect, and return; their fronts stand side by side at 40 ns, and both paths take 111.77 ns. The Evidence panel sets the still ether's 0.400 fringe beside Michelson and Morley's bound of 0.02: excluded. Light's speed does not take the Earth's motion into account, and Tier 13b begins there.
