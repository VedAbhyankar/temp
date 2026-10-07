# Tier 11c in the sandbox: fields that move

Tiers 11a and 11b computed every electric and magnetic force at once, from where each charge is now. Asked when a sheet of current 1 m away first feels a switch, that engine answers at the first step. Light needs 1 m / c = 3.33564 ns. Tier 11c gives the engine light's answer: Maxwell's two curl laws on a Yee grid, and the field of a moving charge from where the charge was when its news left. This walkthrough takes the sheet, the lesson mode's half-steps, a pulse and its wake, a radiating antenna and a radiating dipole, a cavity's standing wave, the third law and the field that pays for it, and two worlds where light is slow or Maxwell's current is missing. At each moment it sets the number the sandbox prints beside the number worked by hand.

### Terms

The walkthroughs' fixed terms are defined in `docs/walkthrough/tier0.md` and used here as there. Tier 11c adds these. *A grid* holds E and c B, both in volts per metre, at staggered places; *a cell* is its side ds. *The Courant number* S = c dt / ds is the share of a cell light crosses in one step. *A half-step* moves one field by the other's curl; two make a step. *A probe* records E and c B at a place after each step. *A source* is a current on the grid. *The retarded field* of a charge is the field of its place, velocity and acceleration at the time its news left. *A driven charge* moves as the scene says, whatever the field's push on it. *A what if* changes a law and is named in the sandbox's text.

### Where it is shown

A scene that holds a grid reads, in the report the sandbox prints and `tools/run_preset.py` copies, the grid's cells, S, dt, the time and step count, the energy, the rounding, the largest value and the Gauss residual, each probe's E and c B with its radius, and Poynting's account of the field's energy. For driven charges the report gives the force on each, the forces' sum and the field's momentum. Every number below is read with `python tools/run_preset.py KEY`; the half-steps of section 2 are the Scene's `step_half` calls, read from the grid after each.

### The path

1. The trigger: [A sheet's field reaches 1 m away at 3.33564 ns](preset:SHEETS_IN_ONE_DIMENSION)
2. The grid, a half-step at a time: [Paint B, watch E](preset:PAINT_B_WATCH_E)
3. A pulse crosses the grid: [A pulse crosses the grid at c](preset:PULSE_CROSSES_THE_GRID)
4. A wake in two axes: [A flash in Flatland leaves a wake](preset:FLASH_IN_FLATLAND)
5. Radiation on a grid: [A line antenna radiates at 100 MHz](preset:RADIO_ANTENNA_RADIATES)
6. Radiation from charges: [A dipole radiates at 100 MHz](preset:DIPOLE_RADIATES)
7. A standing wave: [A cavity's standing wave at 2.447 GHz](preset:CAVITY_STANDING_WAVE)
8. The third law: [The third law fails and the field pays](preset:THIRD_LAW_FAILS_AND_THE_FIELD_PAYS)
9. Slow light: [What if light crawled at 10 m/s](preset:SLOW_LIGHT_UNIVERSE)
10. Without Maxwell's current: [What if Maxwell had not added his current](preset:WITHOUT_DISPLACEMENT_CURRENT)

## 1. The sheet

Load the first preset. A line of 1024 cells of 7.8125 mm holds a sheet of 1 A/m switched on at t = 0 half-way between two nodes, and a probe stands 1 m away at the Far sheet. S = 1, so dt = 26.0597 ps and 128 steps make 1 m / c. Maxwell's equations give the field on either side as −K / (2 ε₀ c) = −μ₀ c K / 2 = −1.25664 × 10⁻⁶ × 299 792 458 / 2 = −188.365 V/m. Run to 3.3 ns: the grid stands at 126 steps, 3.28352 ns, and the probe reads `E = (0, 0, 0) V/m, c B = (0, 0, 0) V/m`, the field's largest value `188.365 V/m` close to the sheet. At 3.4 ns, 130 steps, it reads `E = (0, -188.365, 0) V/m, c B = (0, 0, -188.365) V/m`, each ± 1.4 × 10⁻⁷ V/m. The front passed the probe at step 128, 3.33564 ns: the nearer of its two nodes, 127.5 cells from the sheet, turned on then. At 5 ns, 191 steps, the probe still reads −188.365 V/m, and Poynting's account reads `holds`: field energy 9.35115 × 10⁻⁷ J, all of it given by the sheet's current.

The evidence rows under the run set Maxwell's 1/√(μ₀ ε₀) beside every measurement of light's speed. Evenson's 1972 methane laser stands 1.64 σ off: it agrees. Foucault's 1862 value, 298 000 km/s with a maximum error of 500 km/s, stands 6.04 σ from c / n in air: it disagrees. The rest, Rømer's, Fizeau's and Weber and Kohlrausch's, were printed with no uncertainty and read undecided.

## 2. Paint B, watch E

The second preset is the lesson mode. A plane of 60 × 60 cells of 1 cm, S = 0.5, holds a bump of c B_z, 1 V/m at its centre and 3 cm wide, at (0.3, 0.3) m; `scene.step_half("plane", "faraday")` and `scene.step_half("plane", "ampere")` take one half-step each. At the start the largest value on the grid reads `0.972604 V/m`: the bump sampled at the nodes. Take a Faraday half-step: nothing changes, since E is zero and so is its curl. Take an Ampère–Maxwell half-step: a ring of E forms round the bump, E_y = 0.0987749 V/m at (0.33, 0.3) m, three cells from the centre where c B falls fastest, and E_x = −0.0987749 V/m at (0.3, 0.33) m: E turns round the bump. Take a Faraday half-step again: c B at the centre falls from 0.972604 to 0.921465 V/m and c B three cells out from 0.598127 to 0.581683 V/m. Each field is made by the other's curl.

Now run the scene. The scene stops at 1 ns, 59 grid steps, 0.984 ns. The probe at (0.45, 0.3) m reads `E = (7.44877e-19, -0.0094046, 0) V/m, c B = (0, 0, -0.0182333) V/m`, each ± 7.3 × 10⁻¹¹ V/m. The Gauss residual, the divergence of E that no charge accounts for, reads `2.2e-16 V/m`: the grid's geometry keeps Gauss's law, as each face's c B enters the divergence twice with opposite signs. Poynting's account reads `holds`.

## 3. A pulse crosses the grid

Load the third preset. A pulse of E, 1 V/m and 4 cm wide, is released from rest on a ring of 200 cells of 1 cm, S = 0.5, dt = 16.6782 ps. It splits into two halves of 0.5 V/m, one each way. The probe at 1.5 m is 0.5 m from the pulse's start: light covers it in 0.5 m / c = 1.66782 ns, 100 steps. At 100 steps the probe reads `E = (0, 0.49781, 0) V/m, c B = (0, 0, 0.490999) V/m`: the right-hand half is passing, its peak a step away. At 101 steps it reads 0.498441 V/m and at 102 steps 0.491447 V/m; a parabola through the three puts the peak at step 100.58, 9.7 ps after light's time, at 0.4991 V/m. At 199 steps, 3.31896 ns, the probe reads zero to 10⁻¹⁶ V/m and the largest value on the grid is `0.960852 V/m`: the halves overlap where they meet, 1 m from the start. At 300 steps, 5.00346 ns = 1.5 m / c, the other half passes: `E = (0, 0.483893, 0) V/m, c B = (0, 0, -0.474622) V/m`. Its c B has the other sign, the mark of a wave running the other way. Its readings peak near step 301.64, 27.4 ps late, at 0.4932 V/m, 1.4% below 0.5: over 1.5 m the half ran at about 0.9945 c. The parabolas are estimates; the readings agree to six figures with the line's 200 waves summed, each at its speed on the grid.

Poynting's account holds at every moment: 3.13265 × 10⁻¹³ J in the field and nothing given to any current. The delay and the loss in height are the grid's dispersion. For the 4-cell pulse it is the work of the slowest waves, those of few cells to a wavelength. [The guide to the Yee grid](../guide/tier11c_yee_grid.html) shows where the phase speed's error comes from and why S = 1 on a line has none.

## 4. A flash in Flatland

Load the fourth preset. A plane of 80 × 80 cells of 1 cm, S = 0.5, holds a flash of E across the plane, 1 V/m and 2 cm wide at (0.4, 0.4) m, released from rest. The grid holds fields that are the same all along the third axis, so the flash is a flash along a whole line. The probe stands at (0.6, 0.4) m, 0.2 m from it. The front reaches it at 0.2 m / c = 0.667 ns. At 41 steps, 0.684 ns, the probe reads `E = (0, 0, 0.0781869) V/m`. At 71 steps, 1.18415 ns, it reads `E = (0, 0, -0.00574503) V/m`, `c B = (-1.06455e-17, 0.00338416, 0) V/m`: the front has gone by and the field has not returned to zero, its small and slowly falling value the wake that H(t − r/c) / √(t² − r²/c²) gives in two dimensions. In space, a flash leaves nothing behind its front.

## 5. A line antenna

Load the fifth preset. A line of current across a plane of 140 × 140 cells of 6 cm, 1 A at 100 MHz, radiates a wave of wavelength c / f = 2.99792 m, which the absorbing edge drinks. The probe stands 2 m away. The wave of a line of current falls as 1/√r; for 1 A the field 2 m away is μ₀ ω I / 4 times the Hankel function's size at k r = 4.1917, 76.67 V/m. Run to 40 ns and read the probe, `E = (0, 0, 71.107) V/m`, at the last of the grid's 399 steps, 39.9276 ns, each ± 5.4 × 10⁻⁵ V/m. The largest of its 20 readings in the last period is 74.4 V/m, 3% below 76.67 V/m: a source a cell wide and an absorbing edge 1.5 m beyond the probe leave that gap, an estimate by refinement with no proven range.

## 6. A dipole radiates

Load the sixth preset, two driven charges of ±0.1 μC swinging ±5 mm at 100 MHz in opposite phases, 1 cm apart along y: a dipole of p₀ = 1 nC m. The field is retarded, and a charge of 1 nC, the Watcher, stands 10 m away across the dipole's axis. The calculator gives the mean flux ⟨S⟩ = μ₀ p₀² ω⁴ / (32 π² c R²) = 1.9585 × 10¹¹ / 9.4683 × 10¹² = 20.685 mW/m², a wave of E₀ = √(2 × 0.020685 × 376.730) = 3.948 V/m, a push of 3.948 nN on 1 nC. At t = 0 the Readings give the force on the watcher, `force on watcher: (-2.18029e-06, 1.79366e-08, 0.00000) mN`: 2.18029 nN along x. At 2.5 ns it reads 3.28551 nN and at 3.5 ns 3.93960 nN; at 5 ns it is +2.18029 nN, the opposite of its value at t = 0, since half a period (5 ns) turns it over. The 40 values of one period fit a sinusoid of amplitude 3.9431 nN, so E₀ = 3.9431 V/m, 0.12% below the far zone's 3.948 V/m: the dipole's full field across its axis, (k p₀ / R³) √((1 − x²)² + x²) with x = ωR / c = 20.9585, gives 3.9434 V/m by hand, smaller by about 1 / (2 x²). Read as a plane wave, E₀² / (2 μ₀ c) gives 20.64 mW/m²; the mean Poynting flux itself is 20.685 mW/m² at every R, since the near field carries no energy out on average. The radiation's field falls as 1/R: the energy leaves for good.

The two charges stand 1 cm apart along y because charges swinging through the same place have no finite field there: with both on the axis the reading would fail at the moment they meet. The `y` part of the force, 17.94 pN, is the constant pull of the offset, a static dipole.

## 7. A cavity's standing wave

Load the seventh preset. A line of 490 cells of 0.5 mm, S = 1 and so dt = 1.66782 ps, between two conducting walls 245 mm apart, holds a current sheet at 30.75 mm, half-way between two nodes, driven at ω = 4π c / L = 1.5376747 × 10¹⁰ rad/s, f = 2.447285 GHz. Between conducting walls E vanishes at the walls and the box holds whole numbers of half-wavelengths; this drive fits four of them, λ / 2 = L / 4 = 61.25 mm. Seven probes stand at the hot spots, 30.625, 91.875, 153.125 and 214.375 mm, and at the cold spots between, 61.25, 122.5 and 183.75 mm. Run to 5 ns, 2997 steps, 4.99846 ns. The hot spots read E_y = −2433.75, 2246.78, −2246.78 and 2246.78 V/m: the signs alternate, 61.25 mm apart. The cold spots read E_y = 3.2 × 10⁻⁷, −2.2 × 10⁻⁷ and 1.1 × 10⁻⁷ V/m, zero to rounding, and c B there reads 274.666, −274.644 and 274.666 V/m: the magnetic field is largest where the electric field is zero. The speed follows as c = 2 × spacing × f = 2 × 0.06125 m × 2.447285 × 10⁹ Hz = 2.997924 × 10⁸ m/s, the measurement a chocolate bar makes in a microwave oven; here the drive was set from c, and the run shows the hot and cold spots where the closed form puts them. The moment is a clean one: run on and the cold spots read up to about 380 V/m (374.7 V/m at step 3182), the box's other modes, set ringing by the switch-on with no loss to damp them, while the mode at resonance grows with the time.

The field's energy reads 0.506 μJ at 2 ns, 1.064 μJ at 3 ns and 2.886 μJ at 5 ns, about as the square of the time: a lossless box driven at its resonance takes energy from the sheet each period. Poynting's remainder reads −5.3 × 10⁻²² J within 1.1 × 10⁻¹¹ J: `holds`.

## 8. The third law, and the field that pays

Load the eighth preset. Two charges of 1 μC are driven at c / 2 at right angles, q₂ at the origin moving along y and q₁ at (−1 m, 0) moving along x, in the retarded formulation. At the start the Readings give `force on one: (-10.37793, -2.59448, 0.00000) mN` and `force on two: (6.74066, 0.00000, 0.00000) mN`, a sum of `(-3.63727, -2.59448, 0.00000) mN`: the third law in its strong form fails. By hand, F₀ = k q² / r² = 8.98755 mN; on q₁ the electric force γ F₀ = 1.1547 × 8.98755 = 10.3779 mN along −x and the magnetic one β² γ F₀ = 2.5945 mN along −y; on q₂, (1 − β²) F₀ = 6.7407 mN. The drivers hold the velocities, so they supply `(3.63727, 2.59448, 0)` mN from outside. The field's interaction momentum changes at `(3.63729, 2.59450, -5.37825e-14) mN`, estimated within 0.0001 mN, and the line reads `momentum counting the field's holds`. At 1 ns, the charges closer, the sum is (−4.10402, −4.17158) mN and the field's rate (4.10404, 4.17160) mN, estimated within 0.00014 mN. The pair's momentum is not conserved on its own; the field's makes up the difference.

## 9. Slow light

Load the ninth preset, a what if. The line reads `what if: light slowed to 10 m/s (A11.51)`; a sheet switched on at t = 0 sends its field 5 m in 5 m / c = 0.5 s, the grid's dt = 0.0025 s. At 0.4 s, 160 steps, the probe at 5 m reads `E = (0, -9.81888e-17, 0) V/m`: nothing yet. At 0.6 s it reads E_y = −5.87235 × 10⁻⁶ V/m and c B_z = −5.8775 × 10⁻⁶ V/m. At 1 s, 400 steps, E_y = −6.22774 × 10⁻⁶ V/m, settling toward −μ₀ c K / 2 = −1.25664 × 10⁻⁶ × 10 / 2 = −6.2832 × 10⁻⁶ V/m behind a front smeared by S = 0.5. In our universe the same metre takes 3.3 ns, far below a hand's time, which is why Coulomb's and Ampère's laws passed for instantaneous for a century.

## 10. Without Maxwell's current

Load the tenth preset, a what if. The line reads `what if: no displacement current: B fixed by the currents at once (A11.51)`; the field is the instantaneous one, since nothing can travel. A charge of 1 nC starts to move at t = 0, speeding up to 0.1 c along y within 1 ns, and the watcher, another nC, stands 1 m away along x. At 0.5 ns the force on the watcher reads `(8.98736e-06, -3.36793e-08, 0.00000) mN`; at 1 ns, `(8.98452e-06, -1.34675e-07, 0.00000) mN`: its y part, −134.675 pN, is Coulomb's push from the mover's present place, 1.49896 cm along y, since ½ (0.1 c / 1 ns) (1 ns)² = 1.49896 cm and 8.98755 nN × 0.0149896 = 134.7 pN. The forces' sum reads zero: with no field momentum, the third law returns. Light would need until 3.33564 ns.

Build the same scene in our universe by taking out the bend and choosing the retarded formulation. The same moments then read, along y, 0 at 1 ns and 3.3 ns, and −3.05632 nN at 3.4 ns: the news of the start arrives at 3.33564 ns as radiation, since the start's acceleration sends a field that falls only as 1/r.

## What Tier 11c cannot do

`tests/test_tier11c_triggers.py` holds the two triggers that leave the tier as strict expected failures. A plane wave at normal incidence on glass of index 1.5 should reflect (n − 1)² / (n + 1)² = 4% of its energy; the grid holds vacuum alone, its `set_permittivity` does not exist, and the test fails as expected. Tier 11d adds matter, and with it reflection, refraction and the lens. Carried to a frame moving at c / 2 by Galileo's rules, a plane wave satisfies Faraday's law and fails Ampère–Maxwell's by 0.75 c² ∂B′/∂x′: Tier 13b replaces Galileo's rules.
