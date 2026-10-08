**The question.** In 1908 Andrew Stephenson, at Manchester, showed that a pendulum whose point of support is moved up and down quickly enough can rest upside down. In 1951 Pyotr Kapitza built one and gave the condition in a form any reader can check: shake the pivot as a cos Ωt, with a far shorter than the rod l and Ω far above the pendulum's own rate, and the top is stable once a Ω > √(2 g l). How does a shaken pivot hold up a rod that gravitation pulls over?

**The calculator's answer.** The bob's place is (l sin θ, h + a cos Ωt − l cos θ), θ from straight down and h the pivot's mean height. The pivot's motion is a given function of time (A10.4), so L holds t and no energy is promised. Averaged over one period of the shaking, the fast jiggle of the bob adds a term to the potential (Landau and Lifshitz, *Mechanics*, §30):

U_eff(θ) = −m g l cos θ + (m a² Ω²/4) sin² θ.

About the top, θ = π + φ with φ small, U_eff ≈ const + ½ m l² (a² Ω²/(2 l²) − g/l) φ². The top is a minimum where a² Ω² > 2 g l, and the rod rocks about it at

ω_slow = √(a² Ω²/(2 l²) − g/l).

For l = 0.2 m, a = 0.02 m and the planet's pull at the ground, g = G M/R² = 9.82022 m/s² (A5.27): the threshold Ω = √(2 g l)/a = 99.097 rad/s, and at Ω = 150 rad/s, ω_slow = 7.9623 rad/s, a period of 0.789 s. The averaging is a limit (a ≪ l, Ω ≫ ω_slow); the exact linear equation, solved over one period of the shaking by Floquet's method for the plan of Tier 10, puts the threshold at 99.31 rad/s and ω_slow at 8.0117 rad/s.

**In the scene.** Three catalogue "shaken pendulum" systems, each a 0.1 kg bob on 0.2 m with its pivot 1 m above the ground, let go at rest 0.1 rad from the top. Their pivots are shaken 2 cm at 150 rad/s, at 80 rad/s, and not at all. Each is stepped by RK4 in substeps of 0.2 ms, 1/209 of the fast period at 150 rad/s; the scene steps every 1 ms and stops at 2 s.

**Look.**

*t = 0.* Each bob at θ = 3.04159265 rad, 0.1 rad past the top; the bob at (0.0199667, 1.219) m.

*t = 0.5 s.* The pendulum on the still pivot passes the horizontal, falling.

*t = 0.821 s.* The pendulum shaken at 80 rad/s passes the horizontal: below the threshold the shaking slows the fall and does not stop it. It swings round through the bottom and over, and by 2 s it has passed within 0.008 rad of the bottom.

*t = 2 s.* The pendulum shaken at 150 rad/s has stayed within 0.100 rad of the top the whole time: the start's tilt is its largest. Averaged over each period of the shaking, its angle crosses the top at 0.197, 0.592, 0.985, 1.377 and 1.772 s, half-swings of 0.394 s, so it rocks about the top at ω = 7.979 rad/s. Its energy function is not kept: the shaking pivot works on it, and H moves from 1.19709 J to 0.72999 J over the run. On the still pivot H is kept to 3.4 × 10⁻¹⁴ J.

**What it shows.** The run's 7.979 rad/s lies between the averaged 7.9623 rad/s and the exact linear 8.0117 rad/s; the swing of 0.09 rad and the averaging's own approximation account for both differences. The top is a hilltop of the gravitational potential and a valley of the averaged one: the fast jiggle of the bob carries a mean kinetic energy that grows with sin² θ, so the bob is pushed toward the line of the shaking, up or down. The same averaging holds an ion in a Paul trap, whose field reverses too fast for the ion to follow.

**Try.** Shake at 100 rad/s: both thresholds, 99.097 and 99.31 rad/s, lie below it, so the linear theory has the top hold with a slow rocking near 1 rad/s; a release 0.1 rad out tests how far that theory reaches. Shake at 99 rad/s, below both. Let go 0.5 rad from the top at 150 rad/s, where sin² θ is no longer θ² and the averaged valley is shallower.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
tilted = ([Quantity(3.041592653589793)], [0.0 * (DIMENSIONLESS / SECOND)])
for name, spin in (("Shaken at 150 rad/s", "150"), ("Shaken at 80 rad/s", "80"),
                   ("Pivot held still", "0")):
    scene.add_lagrangian_system(name, "shaken pendulum", tilted,
                                {"spin": decimal(spin, DIMENSIONLESS / SECOND)})
    scene.set_system_integrator(name, "rk4", decimal("0.0002", SECOND))
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** A. Stephenson, "On a new type of dynamical stability", *Memoirs and Proceedings of the Manchester Literary and Philosophical Society* 52 (1908), the volume number unread (D10.19); P. L. Kapitza, "Dynamic stability of a pendulum when its point of suspension vibrates", *Zh. Eksp. Teor. Fiz.* 21, 588–597 (1951); L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed., §30. Neither paper's apparatus figures are traced: the rod of 0.2 m and the 2 cm stroke are the plan's choice, and the preset reproduces the condition, not a bench.
