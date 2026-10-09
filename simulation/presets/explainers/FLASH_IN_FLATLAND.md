**The question.** A flash: a short-lived bump of electric field, released from rest. In space its light passes a watcher as a shell and leaves darkness behind. Does it on a plane?

**The calculator's answer.** A plane's grid holds fields that are the same all along the third axis: its flash is a flash along a whole line. The wave equation's answer to a flash in two dimensions is proportional to H(t − r/c) / √(t² − r²/c²): it switches on when the front arrives and then fades without ever ending. In three dimensions the answer is a delta function on the sphere r = c t, and the field behind the front is zero: Huygens's principle. At r = 0.2 m the front arrives at 0.2 m / c = **0.667 ns**.

**In the scene.** A plane of 80 × 80 cells of 1 cm, periodic, holding E across it, E_z, with B in it. A Gaussian of E_z, 1 V/m at (0.4, 0.4) m and 2 cm wide, is painted and released from rest: c B is set half a step back so that E starts with no time derivative (A11.38). A probe reads the field at (0.6, 0.4) m, 0.2 m away, where the **Probe charge** marks the place. dt = 16.6782 ps; the scene stops at 1.2 ns.

**Look.**

*t = 0.2 ns.* 11 grid steps. At the probe E_z = 1.46186 × 10⁻¹⁰ V/m, the Gaussian's far tail, and c B_y = −1.3654 × 10⁻¹⁰ V/m.

*t = 0.6 ns.* 35 steps. The front is arriving: E_z = 0.0732404 V/m.

*t = 1.2 ns.* 71 steps, well past the front. The field has not returned to zero: E_z = −0.00574503 V/m, the wake, which falls slowly as the time since the front grows. The field's energy, 5.57212 × 10⁻¹⁵ J per metre of depth, stays within the start's 5.64752 × 10⁻¹⁵ J, the staggered E and B sharing it.

**What it shows.** In two dimensions every point behind the front keeps hearing the flash, more faintly with time: the line-flash's light reaches it from parts of the line ever farther away. Sound and light are crisp in our world because space has three axes.

**Try.** Put the probe 0.3 m away: the front arrives at 1 ns, and the wake behind it is weaker. Paint a line of E along the plane on a one-axis grid: there the flash's two halves leave a constant shelf behind them.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00000000005", SECOND))
scene.add_field_grid("plane", cells=(80, 80), cell=decimal("0.01", METRE), polarization="across")
scene.paint_field("plane", "E", 2, (0.4, 0.4), 0.02, decimal("1", VOLT_PER_METRE))
scene.release_field("plane")
scene.add_probe("probe", "plane", (0.6, 0.4))
```

**Sources.** J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), ch. 6 (the Green function of the wave equation); R. Courant and D. Hilbert, *Methods of Mathematical Physics*, Vol. II (1962), ch. VI (Huygens's principle in odd and even dimensions).
