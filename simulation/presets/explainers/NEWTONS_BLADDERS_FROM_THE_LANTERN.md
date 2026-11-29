### The question

In July 1719 J. T. Desaguliers repeated Newton's drops from higher up: from the lantern on top of the cupola of St Paul's, 272 ft (82.906 m). He wetted hogs' bladders, blew them up inside a hollow wooden sphere, and dried them there, so that they kept its round shape. Each was let fall beside a leaden globe of "about 2 pounds troy". Observers on the ground timed how long each bladder came down after the lead, with machines beating four times a second; one at the top timed the whole fall. The lead took "about four seconds and ¼". Each bladder fell twice. Newton measured their diameters by a fine thread wound twice round them, and printed every time (*Principia*, Book II, Prop. 40, Scholium, Exper. 14):

| bladder | grains | inches | ground, first | ground, second | top, first | top, second |
|---|---|---|---|---|---|---|
| 1 | 128 | 5.28 | 19″ | 18¾″ | 19⅛″ | 19″ |
| 2 | 156 | 5.19 | 17″ | 18½″ | 17¾″ | 18⅝″ |
| 3 | 137½ | 5.3 | 18⅞″ | 18¼″ | 18¼″ | 18⅛″ |
| 4 | 97½ | 5.26 | 22″ | 23¼″ | 22⅛″ | 24″ |
| 5 | 99⅛ | 5 | 21⅛″ | 21″ | 21⅝″ | 21¼″ |

He adds that the bladders "fluttered a little in the air, and waved to and fro", which lengthened some falls by half a second and some by a whole one; the second and fourth fell most directly the first time, the first and third the second time; the fifth "was wrinkled, and by its wrinkles was a little retarded".

### Newton's reduction

Newton's table sets the first ground times, 19, 17, 18, 22 and 21⅛ s, beside the spaces his theory gives in them (C_d = ½, air 1/860 of rain water, as for the globes of 1710): 271 ft 11 in, 272 ft 0½ in, 272 ft 7 in, 277 ft 4 in and 282 ft, differences of −1 in, +½ in, +7 in, +5 ft 4 in and +10 ft. For the third bladder the text gives 18⅞ s and the table 18 s; in his theory 18 s gives 265.5 ft and 18⅞ s gives 278.7 ft, and his 272 ft 7 in lies near 18½ s. The engine's closed form with his constants reproduces the other four spaces to within a third of a foot.

### The calculator's answer

The law and its closed form are those of Newton's globes of 1710 (NEWTONS_DROPS_FROM_ST_PAULS): F = −½ ρ C_d A |v| v, v_t = √(W/κ), and the time to fall h from rest t = (v_t/a₀) arccosh(e^(κh/m)). A bladder of 128 grains and 5.28 inches has a mass of 9.81 g with the air it displaces, and in air of 1.2016 kg/m³ with Morrison's C_d of 0.403 its terminal speed is 4.88 m/s at Re = 4.3 × 10⁴. It reaches 99% of that speed after 1.56 s and 5.6 m, so nearly all of the 272 ft is fallen at the terminal speed, and the time is nearly h/v_t: the drop measures C_d A almost directly.

The leaden globe's diameter is not recorded. A solid lead sphere of 11520 grains (0.7465 kg) and 11340 kg/m³ is 1.972 inches across; its terminal speed is about 119 m/s, and it reaches the ground at 39 m/s, Re = 1.3 × 10⁵, where its drag is (39/119)² ≈ 0.11 of its weight.

### In the scene

A flat scene in the Earth's pull, stepped every 0.01 s; the five bladders and the leaden globe let go at rest from 82.906 m, each with its quadratic drag, Morrison's C_d at the greatest Reynolds number it reaches, and the air's lift as a named force. The arrows show each body's velocity and its drag: on a bladder the drag soon equals the weight less the lift, and the velocity stops growing.

### Look

At t = 4.155 ± 0.015 s, the lead lands, beside the observers' "about 4¼". The bladders land at 17.40, 15.605, 16.885, 19.71 and 18.62 s. Every one is flagged in its first 0.02 s, below Re = 10³, where its drag is below a thousandth of its weight.

### What it shows

The measured time is the mean of the four, its σ their scatter over √4: 18.97 ± 0.08, 17.97 ± 0.38, 18.38 ± 0.17, 22.84 ± 0.48 and 21.25 ± 0.14 s. Newton printed no σ; this one is from his stated times and leaves out the flutter, which only lengthens a fall and which no figure bounds, so the verdicts are read with caution.

| bladder | measured | Newton's theory | quadratic drag, Morrison's C_d | no drag, the lift alone |
|---|---|---|---|---|
| 1 | 18.97 ± 0.08 s | 19.01 s: 0.5σ, agrees | 17.28 ± 0.43 s: at least 16σ, disagrees | 4.47 s: 184σ, disagrees |
| 2 | 17.97 ± 0.38 s | 17.00 s: 2.6σ, agrees | 15.48 ± 0.40 s: at least 5.6σ, disagrees | 4.39 s: 36σ, disagrees |
| 3 | 18.38 ± 0.17 s | 18.43 s: 0.3σ, agrees | 16.76 ± 0.42 s: at least 7.1σ, disagrees | 4.45 s: 82σ, disagrees |
| 4 | 22.84 ± 0.48 s | 21.62 s: 2.6σ, agrees | 19.60 ± 0.46 s: at least 5.8σ, disagrees | 4.57 s: 38σ, disagrees |
| 5 | 21.25 ± 0.14 s | 20.41 s: 6.2σ, disagrees | 18.51 ± 0.43 s: at least 17σ, disagrees | 4.50 s: 124σ, disagrees |

Newton's theory agrees with four bladders and disagrees with the fifth, the wrinkled one he says was retarded. The smooth sphere's C_d disagrees with all five: dried bladders are rough, wrinkled and flutter, and a body that sways sheds more of its wake than a smooth sphere, so its C_d is larger. Their times ask a C_d of about 0.5 to 0.55, Newton's ½, in which his theory's agreement is the measure of how well a bladder stands for a globe. Without drag every bladder would land in about 4.5 s, a quarter of what was measured.

### Try

Set bladder 1's C_d to 0.5 on the Springs page (density 1.2, diameter 0.134): it lands at about 19.3 s, beside the measured 18.97 s. Take its drag away and it lands with the lead.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_planet("earth")
for n, (grains, inches, _) in enumerate(BLADDERS, 1):
    _drop(scene, f"Bladder {n}, {grains} grains", Globe(grains, inches),
          decimal(str(n), M), LANTERN)  # fmt: skip
_drop(scene, "Leaden globe, 2 lb troy", Globe("11520", LEAD_INCHES), decimal("0", M),
      LANTERN)  # fmt: skip
scene.stop_at_time(decimal("24", SECOND))
```

### Sources

I. Newton, *Principia*, tr. A. Motte (1729), Book II, Prop. XL, Scholium, Exper. 14, read in Chittenden's reprint (New York, 1846), pp. 353 to 354, and in the Wikisource transcription; the fractions of the bladders' weights are read from three OCR scans whose glyphs are unclear (docs/project/sources/TO_READ.md). Dataset `ST_PAULS`. Lead's density: CRC Handbook, about 11340 kg/m³ near 20 °C, a chosen figure; the leaden globe's size is not recorded.
