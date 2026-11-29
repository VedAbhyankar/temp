### The question

In his Bakerian Lecture of 1801 Thomas Young tabulated the length of an undulation of light in air for fifteen colours, from 0.0000266 inch for the extreme red to 0.0000167 inch for the extreme violet, his yellow being 0.0000227 inch (OPTICS, D11d.3). He drew the table from Newton's rings (NEWTONS_RINGS). Light that passes through two narrow slits makes the same measurement direct: how far apart are the bright fringes on a screen, and what wavelength do they give back?

### The calculator's answer

Light from two slits a distance d apart reaches a point of the screen at angle θ with a path difference d sin θ, and the waves add where d sin θ = m λ. On a flat screen a distance L away the bright fringes lie at y_m = L tan(asin(m λ/d)), spaced λL/d apart for small angles: with λ = 576.58 nm (Young's yellow, 0.0000227 inch × 25.4 mm), d = 0.2 mm and L = 1 m, 2.8829 mm. Each slit of width a = 0.01 mm sends light into a lobe sinc²(π a sin θ/λ), which multiplies the fringes and pulls each peak a little toward the axis. The pattern is Fraunhofer's (A11.83) while the path error at the slits' far edge, π ((d + a)/2)²/(λ L), is under 0.1 rad: here 0.060 rad. Young's reading runs the other way: from the measured fringe y_m, λ = d sin(atan(y_m/L))/m.

### In the scene

One wave bench, "Young's slits", with one experiment, "Two slits": slits 0.2 mm apart and 0.01 mm wide, light of 576.58 nm, a screen 1 m behind them reaching 15 mm either side of the axis. The pattern is steady (A11.82); the clock of 2 ms gives the scene its stop. The plot shows the intensity over its value on the axis, with the ray model's answer dashed: two bright bands, each as wide as a slit, at 0.1 mm either side.

### Look

At t = 0 s, the curve shows eleven bright fringes, one at the axis and five on each side, under a gentle fall of the single-slit lobe. The ray model's two bands are 0.01 mm wide, too narrow to see on this scale.

At t = 0.002 s, the scene stops. The spacing λL/d is 2.8829 mm ± 7 × 10⁻¹⁶. The search on the curve finds bright fringe 1 at 2.880507 mm and fringe 4 at 11.5225 mm, each ± 6 × 10⁻⁷ mm. Fringe 4 gives back a wavelength of 576.0868 nm ± 3 × 10⁻⁵, 0.086 percent under the 576.58 nm entered: the slits' width pulls the fringes in. The evidence row sets 2.26806 × 10⁻⁵ inch beside Young's 2.27 × 10⁻⁵ inch, the figure the scene put in: a round trip, which tests the reading and its bias and leaves the wave theory untested: Young drew his figure from Newton's rings, and his own slits' measurements are unread (docs/project/sources/TO_READ.md). His figure carries no uncertainty, so the verdict is undecided (DATA.md).

### What it shows

Fringes spaced λL/d turn a screen measured in millimetres into a wavelength in nanometres, the first measurement of a wavelength. Rays give two bands and no fringes; adding the phases of the two paths gives them. A wide slit biases the reading, by an amount the scene shows; the pull on a fringe grows as the square of the slit's width, so a slit of 0.005 mm would pull fringe 4 in by a quarter as much.

### Try

Click the plot to place the probe. At 2.8805 mm, the first fringe, it reads 0.991809; at 1.44 mm, half a spacing off the axis, it reads 2.49677 × 10⁻⁶, a dark fringe. Add a second experiment of another name on the same bench with a longer wavelength: its fringes lie farther out, so white light smears them into colours.

### Build it yourself

```python
from simulation.presets.tier11d_bench import m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Young's slits")
scene.add_double_slit("Young's slits", "Two slits", m("0.2e-3"), m("0.01e-3"),
                      (m("576.58e-9"),), m("1"), m("15e-3"))
```

### Sources

T. Young, Bakerian Lecture, *Phil. Trans.* 92, 12-48 (1802), Proposition VIII (OPTICS, D11d.3). MIT 8.02 (Lewin), Spring 2002, Lecture 33.
