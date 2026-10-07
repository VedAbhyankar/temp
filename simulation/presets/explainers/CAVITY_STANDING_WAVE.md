**The question.** A metal box 245 mm across has conducting walls at both ends. A current sheet inside is driven at 2.447285 GHz. Where is the field large, where is it zero, and what does their spacing say about c?

**The calculator's answer.** Between two conducting walls E must vanish at the walls, so the box holds standing waves of whole numbers of half-wavelengths, L = n λ / 2. Driven at ω = 4π c / L = 1.5376747 × 10¹⁰ rad/s, f = 2.447285 GHz, the sheet drives the mode n = 4, with λ / 2 = L / 4 = **61.25 mm**: hot spots of E at 30.625, 91.875, 153.125 and 214.375 mm, alternating in sign, cold spots at 61.25, 122.5 and 183.75 mm. The speed follows from the spacing and the frequency, c = 2 × 0.06125 m × 2.447285 × 10⁹ Hz = **2.997924 × 10⁸ m/s**, c to the seven figures of the frequency. The drive was set from c, so the run does not measure c: it shows that the field is largest and zero where the closed form puts its hot and cold spots. A chocolate bar in a microwave oven turns this around: the melted spots are the hot ones, and their spacing gives c from the oven's known 2.45 GHz.

**In the scene.** A line of 490 cells of 0.5 mm, S = 1, so that dt = 1.66782 ps and every wave moves one cell a step with no dispersion (A11.37); both ends conducting (A11.41). The sheet stands at 30.75 mm, half-way between the nodes at 30.5 and 31 mm, which share it equally, and a quarter of a cell from the first hot spot. Seven probes read E and c B: **hot 1** to **hot 4** at the hot spots and **cold 1** to **cold 3** at the cold ones. The scene stops at 5 ns, 2997 grid steps.

**Look.**

*t = 2 ns, step 1198.* The hot spots read E_y = 724.256, −600.294, 480.978 and −480.978 V/m: the sign already alternates, the wave still building. Poynting's field energy is 5.12 × 10⁻⁷ J, all of it given by the sheet.

*t = 5 ns, step 2997.* The hot spots read −2433.75, 2246.78, −2246.78 and 2246.78 V/m, each ± 1.2 × 10⁻⁴ V/m. The cold spots read E_y = 3.2 × 10⁻⁷, −2.2 × 10⁻⁷ and 1.1 × 10⁻⁷ V/m: zero to the grid's rounding. Where E is zero, c B is large, 274.666, −274.644 and 274.666 V/m: the two fields of a standing wave are a quarter period apart in time as well as a quarter wavelength in space. The first hot spot reads 8% larger than the others.

*The moment is a clean one.* The cold spots are not zero at every step. Run on past 5 ns and they read up to about 380 V/m at other moments (cold 1 reads 373.6 V/m at step 2701 and 374.7 V/m at step 3182), and the hot spots differ from one another by as much again. The sheet's switch-on at t = 0 set every mode of the box ringing, and a box with no loss never damps them; driven off their resonances they stay bounded, while the mode n = 4, driven at its own, grows in step with the time. So the pattern of four hot spots grows cleaner as the run goes on, in share and not to zero, and at 5 ns the ringing modes happen to pass through zero at all three cold spots at once.

*Energy.* The grid's field energy reads 0.506 μJ at 2 ns, 1.064 μJ at 3 ns and 2.886 μJ at 5 ns, growing about as the square of the time: a lossless box driven at its resonance takes energy from the sheet every period, and its fields grow in step. Poynting's remainder is −5.3 × 10⁻²² J within 1.1 × 10⁻¹¹ J at 5 ns: the books close.

**What it shows.** A standing wave is two travelling waves of speed c, one in each direction, and their interference fixes where its field is zero for good. Their spacing, half a wavelength, and the frequency give the speed. The line at S = 1 gives c to the grid's rounding because its dispersion is zero.

**Try.** Set S to 0.5: the grid's phase speed at 245 cells a wavelength is −0.00206% off, which moves the box's resonance by 50 kHz, far inside the width a run of 5 ns can resolve, and the hot spots keep their places. Drive at 2.2 GHz, far from the resonance: no mode is driven at its own frequency, so the field in the box stays bounded, with no steady pattern of four hot spots. Move the sheet to a cold spot, 61.25 mm: it stands where the mode's E is zero, and the mode stays dark.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.0000000000016678", SECOND))
scene.add_field_grid(
    "line", cells=(490,), cell=decimal("0.0005", METRE), courant=1.0, boundary="conducting"
)
scene.add_field_source(
    "magnetron", "line", "oscillating", (0.03075,), 1, decimal("1", AMPERE / METRE),
    angular_frequency=decimal("15376747488", SECOND**-1),
)
for j in range(4):
    scene.add_probe(f"hot {j + 1}", "line", (0.030625 + 0.06125 * j,))
for j in range(3):
    scene.add_probe(f"cold {j + 1}", "line", (0.06125 * (j + 1),))
```

**Sources.** J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), chapter 8 (waves between conducting walls, resonant cavities); H. Hertz, "Ueber elektrodynamische Wellen im Luftraume und deren Reflexion", *Annalen der Physik* 270, 609 (1888) (standing waves before a wall); K. S. Yee, *IEEE Trans. Antennas Propag.* 14, 302 (1966).
