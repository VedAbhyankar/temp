**The question.** The Moon goes round the Earth once in a sidereal month at a distance of about 60 Earth radii. Taking its path as a circle, how fast does it move and how large is its acceleration toward the Earth?

**The calculator's answer.** With a = 384 399 km and T = 27.321661 d = 2 360 591.5 s, the rate is ω = 2π/T = **2.66170 × 10⁻⁶ rad/s**, the speed v = ωa = **1023.15 m/s**, and the normal acceleration v²/a = ω²a = 4π²a/T² = **2.72333 mm/s²**, toward the Earth. This is the figure Newton set beside the fall of bodies at the Earth's surface (Principia, Book III, Prop. 4); that comparison needs a law of gravitation, which Tier 1 does not have.

The circle is an idealization. The Moon's orbit has an eccentricity of about 0.055, so its distance runs from about 363 000 km to 406 000 km and its acceleration toward the Earth varies by about ±11 % over a month. The figure here is the circular path's.

**In the scene.** A flat scene with one prescribed path, the **Moon**, on a circle of 384 399 km about the Earth at the origin, read every hour. The pole is the Earth. The scene stops at 656 h, just past one sidereal month.

**Look.** Zoom out to see the whole circle; show N and the normal part.

*t = 0.* The Moon is at (3.84399 × 10⁸, 0) m moving at (0, 1023.15) m/s. v²/ρ = 0.00272333 m/s², dv/dt = 0 within 5e-19 m/s². About the Earth, a_r = −rθ̇² = −0.00272333 m/s² and a_θ = 0.

*t = 604800.* One week on, the Moon is at (−1.4988 × 10⁷, 3.84107 × 10⁸) m, a quarter of a turn and 0.039 rad more. Its acceleration is (0.000106, −0.002721) m/s²: the same size, turned with it.

*t = 2361600.* After one month and 1008.5 s more, the Moon is 1.0318 × 10⁶ m past its start.

**What it shows.** The Moon falls toward the Earth by 2.72 mm/s² while moving sideways at 1 km/s: in one second it falls ½ × 2.72 mm = 1.36 mm from the straight line, and that fall is what keeps it on the circle.

**Try.** Put the Moon at 384 000 km, about 60.27 Earth radii of 6371 km: the acceleration changes in proportion, to 2.7205 mm/s².

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
earth = Vector2(0.0 * METRE, 0.0 * METRE)
month = decimal("27.321661", SECOND) * 86400.0
moon = curvilinear.circle(earth, decimal("384399000", METRE), Quantity(0.0), 2.0 * PI / month)
scene.add_path("Moon", moon, pole=earth)
scene.stop_at_time(decimal("2361600", SECOND))
```

**Sources.** The sidereal month, 27.321661 d, from the mean motion of the Moon's longitude in J. L. Simon, P. Bretagnon, J. Chapront, M. Chapront-Touzé, G. Francou and J. Laskar, "Numerical expressions for precession formulae and mean elements for the Moon and the planets", *Astronomy and Astrophysics* 282, 663–683 (1994); its uncertainty is far below the digits used. The semi-major axis, 384 399 km, as standard references quote it (Simon et al. give the Moon's mean longitude and its rate; whether they print this figure is unchecked); it is not traced to a primary source here and carries no uncertainty, so it is a stated value (docs/DATA.md). The semi-major axis of a perturbed orbit is a defined mean, and the eccentricity of 0.055, a distance that runs ±5.5 % about it, is the far larger limit on the circular model. Isaac Newton, *Philosophiæ Naturalis Principia Mathematica* (1687), Book III, Prop. 4. Neither figure was checked against the printed paper in this session.
