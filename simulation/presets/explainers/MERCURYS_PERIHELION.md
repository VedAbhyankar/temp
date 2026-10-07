### The question

Mercury's ellipse does not stay put: its perihelion creeps forward around the Sun. Seen from the Earth, counted from the moving equinox, it advances 5599.74 ± 0.41 arcseconds a century (Clemence's reduction of the observations of 1765 to 1937, as his table of 1947 gives it). Most of that is the equinox itself sliding backward, the general precession, 5025.645 ± 0.50. The rest is the planets' pull, which Newton's law can compute. Does it account for all of it?

### The calculator's answer

Under the Sun alone Kepler's ellipse closes on itself, and its perihelion does not move at all: the advance is zero, exactly. Every arcsecond of it in Newton's law comes from the other planets, and with them there is no closed form. Le Verrier in 1859 and Newcomb in the 1880s computed it by perturbation theory, term by term; Clemence's table of 1947 sums the planets to 531.5 arcseconds a century. Here it is a run.

### In the scene

The Sun, Venus, Jupiter and Mercury in three axes as DE441 has them at 1850 Jan 1.0 TDB, each mass its G M (Park et al. 2021) over G's middle, stepped every half day under velocity Verlet for 88 days, one turn of Mercury.

The century behind the figure is the long runs (`simulation/predictions.py`, A5.29), precomputed by `tools/long_runs.py mercury` and re-run by a slow test: the Sun, Mercury and each planet beyond it, alone and then all seven together, from 1850 Jan 1.0 for 36 525 days, at an eighth and a sixteenth of a day. Every five days the run reads Mercury's osculating ellipse about the Sun from its place d and velocity u: the Laplace-Runge-Lenz vector e = u × h / μ − d / |d|, h = d × u, μ = G (M_Sun + M_Mercury), points to the perihelion, and its longitude ϖ = Ω + ω, the node's longitude plus the angle from node to perihelion, is measured in the fixed ecliptic of J2000. A straight line fitted to a century of ϖ gives the rate.

### Look

At t = 0. Mercury is 0.4270 AU from the Sun.

At t = 44 days. Mercury is 0.376 AU from the Sun, moving at 49.3 km/s relative to it. The momentum and energy are kept within their ranges. The scene flags A5.1: light takes 50 minutes to cross the scene, 0.0027 of the time in which the bodies move; the flag is the pull's instant action, named where it is largest.

At t = 88 days. Mercury is back near where it began its turn, 0.4268 AU from the Sun, its place declared to ± 1.4 × 10⁸ m. One turn shows no advance a reader could see: 530 arcseconds a century is 1.28 arcseconds a turn.

The long runs. The run with the Sun alone is the integrator's own error: its perihelion turns backward, −12 334 arcseconds a century at an eighth of a day and −3083.9 at a sixteenth, a quarter of it at half the step, Verlet's h² error showing itself exactly. It is subtracted from every run with a planet, step by step, and what is left is the planet's pull:

| Pulled by | This run, h = 1/16 day | Estimated truncation | Clemence (1947) |
|---|---|---|---|
| Venus | 276.27 | 0.21 | 277.856 |
| the Earth and Moon | 90.18 | 0.06 | 90.038 |
| Mars | 2.467 | 0.001 | 2.536 |
| Jupiter | 153.55 | 0.03 | 153.584 |
| Saturn | 7.523 | 0.000 | 7.302 |
| Uranus | 0.136 | 0.000 | 0.141 |
| Neptune | 0.065 | 0.001 | 0.042 |
| every planet together | 530.12 | 0.29 | 531.5 (the sum) |

Each figure is arcseconds a century; each truncation is |r_h − r_(h/2)| / 3 (A5.29). The planets one at a time sum to 530.20, the seven together to 530.12: they pull one another, and that changes their pull on Mercury by a twelfth of an arcsecond.

The evidence. Take the equinox's motion out of the observations: 5599.74 ± 0.41 less 5025.645 ± 0.50 leaves 574.095 arcseconds a century, its standard uncertainty the two combined in quadrature, √(0.41² + 0.50²) = 0.65. Newton's law gives the planets' 530.12, its range the long runs' truncation, an estimate (A5.29). The two lie 68 σ apart: they disagree. The difference, 43.97 arcseconds a century, is what Newton's law leaves unexplained.

### What it shows

Newton's law accounts for 92 % of what the equinox does not: the planets' pull turns Mercury's perihelion 530 arcseconds a century, Venus over half of it, Jupiter most of the rest. The run reproduces Clemence's planet-by-planet figures to within 1.6 arcseconds for Venus and a fraction of one for the others, with masses known now far better than his and in a fixed frame where his moved; the totals differ by 1.4. What neither can remove is the 43 or 44 arcseconds a century left over, 68 times the uncertainty of the observations and the precession together.

Le Verrier found the excess in 1859 and, having found Neptune from Uranus's strays, sought another planet inside Mercury's orbit; none was there. The remainder is a failure of Newton's law itself, small and stubborn, and it is the trigger to leave this tier for gravitation as geometry, Tier 15b: general relativity's 43.03 arcseconds a century (Clemence's figure) closes it.

### Try

Step the scene at a whole day, 86 400 s, and run the 88 days again: Mercury ends 449 000 km from the half-day run's place, and the World declares its place to ± 5.0 × 10⁸ m, which holds the difference. In the long runs the same error appears as the Sun-alone run's backward turn, 197 000 arcseconds a century at half a day (a trial run), four hundred times the effect sought; only because it is the same in every run, and subtracted, and because it falls as h², does the planets' 530 stand clear of it at a sixteenth of a day.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("43200", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name in ("Sun", "Venus", "Jupiter", "Mercury"):
    x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1850.txt", "2396758.500000000")
    scene.add_body(name, x=x, v=v, mass=horizons.gm(name) / Quantity(G.value, G.dimension))
scene.stop_at_time(decimal("7603200", SECOND))
```

### Sources

G. M. Clemence, "The relativity effect in planetary motions", Rev. Mod. Phys. 19, 361 to 364 (1947), his table as reprinted by B. Berche and E. Medina, arXiv:2402.04643 (2024), Table 2; S. Pireaux, J.-P. Rozelot and S. Godier, arXiv:astro-ph/0109032 (2001), on Clemence's figures; JPL Horizons, DE441; R. S. Park et al., AJ 161, 105 (2021), Table 2; MIT 8.01 Fall 1999 (Lewin), Lecture 22 (Kepler's laws).
