**The question.** Kepler's problem, a body about a fixed sun pulling as r⁻², written in Hamilton's form: H(r, φ, p_r, p_φ) = p_r²/(2m) + p_φ²/(2 m r²) − k/r, with Hamilton's equations ṙ = ∂H/∂p_r, ṗ_r = −∂H/∂r and the rest. Stepped for fifty years at four days a step, which integrator keeps the Earth's orbit?

**The calculator's answer.** The orbit is the Earth's, from J2000 mean elements: a = 1.00000261 au, e = 0.01671123 (Standish, JPL). It starts at perihelion, r = a(1 − e) = 1.47098290201 × 10¹¹ m, at the vis-viva speed √(G M (1 + e)/r), G M the Sun's 1.32712440041279 × 10²⁰ m³/s² (DE440). Its period from Kepler's third law, 2π √(a³/G M), is 365.2583 days. p_φ is kept by the turn's symmetry, H by the shift in time, and the eccentricity vector by the inverse square's hidden symmetry (A10.16). Two integrators step it. The implicit midpoint rule is symplectic for any H (A10.7, A10.8), each step proven by Krawczyk's test: it keeps a shadow Hamiltonian, so H stays in a band that does not grow; the orbit's phase and its apse still drift by its error of order h². RK4 has an error of order h⁴, so its orbit is closer at each step, but it keeps no band and its H drifts steadily.

**In the scene.** Two catalogue central-power systems, each 1 kg about a centre pulling G M (1 kg)/au² = 5.93 × 10⁻³ N at 1 au: **Earth, implicit midpoint** and **Earth, RK4**. The scene steps every 4 days, 345 600 s, and stops after 50 years of 365 days.

**Look.**

*t = 0.* r = 1.4709829 × 10¹¹ m, φ̇ = 2.05893763 × 10⁻⁷ rad/s, p_φ = 4.45511008 × 10¹⁵ kg m²/s. H = −443 562 776.132 J for both. The eccentricity vector: 0.01671123, at 0°, pointing at the start.

*t = 1 year (368 days).* Implicit midpoint: H drifts 1.3 × 10⁻⁶ J, three parts in 10¹⁵; the eccentricity vector, still 0.01671123 long, has turned to 0.1433°. RK4: H has risen 0.034 J; the vector has turned 0.000068°. φ is 6.331875 rad for the first and 6.331957 rad for the second: the symplectic run lags 8.2 × 10⁻⁵ rad.

*t = 5 years.* Implicit midpoint: H within 1.2 × 10⁻⁶ J; the apse at 0.7116°; the step's symplectic check passes (A10.7). RK4: H up 0.169 J; apse at 0.000336°.

*t = 25 years.* Implicit midpoint: H within 1.3 × 10⁻⁶ J; apse at 3.554°. RK4: H up 0.842 J, growing in proportion to the time.

*t = 50 years.* Implicit midpoint: H reads 0.013 J below its start, 3 parts in 10¹¹, where every earlier report read about 1.3 × 10⁻⁶ J: the implicit step solves its equations to a tolerance, and this jump of ten thousand times the band belongs to the last steps, left for a finer run to explain. The apse is at 7.104°, 0.142° a year. RK4: H up 1.663 J, 3.7 parts in 10⁹, and still rising; the apse at 0.00335°.

**What it shows.** Hamilton's form is the form a symplectic integrator steps, and it buys one thing: H held in a band for any length of run, where RK4's energy climbs without end. It does not buy accuracy in everything. At four days a step the midpoint rule turns the Earth's perihelion 0.142° a year by its own error, 44 times the real turning, 0.00323° a year (the anomalistic year, 365.259636 days, outlasts the sidereal year, 365.256363 days, by that turn), which the other planets cause and this one-body model holds none of. The owner's rule is the guide: the step must be small enough that the integrator's error does not touch the result asked for. For the apse, under the midpoint rule's h² error, that is a step below 0.6 day to equal the real turning, and below 0.2 day to stay a tenth of it; for H, any step the midpoint rule can prove. The eccentricity vector, read every step, is the sharpest gauge of a Kepler integrator: its length is held by both; its direction separates them.

**Try.** Step every day: the midpoint rule's apse error falls sixteen-fold, to 0.0089° a year. Bend gravitation's power to 3 (A5.3): no closed orbit, and the eccentricity vector loses its promise in the Laws table ([A broken symmetry loses its law](preset:NOETHER_WITH_A_BENT_LAW)). Read the phase portrait (r, p_r): a closed loop for each integrator, the RK4 loop slowly widening.

**Build it yourself.**

```python
day = decimal("86400", SECOND)
au = decimal("149597870700", METRE)
kilogram = decimal("1", Dimension(mass=1))
pull = decimal("1.32712440041279e20", Dimension(length=3, time=-2)) * kilogram / (au * au)
scene.set_step_size(4 * day)
start = ([decimal("147098290201", METRE), 0.0 * DIMENSIONLESS],
         [0.0 * METRE_PER_SECOND, decimal("2.05893762634e-07", DIMENSIONLESS / SECOND)])
for name, method in (("Earth, implicit midpoint", "implicit-midpoint"), ("Earth, RK4", "rk4")):
    scene.add_lagrangian_system(name, "central power", start,
                                {"pull": pull, "scale": au, "mass": kilogram})
    scene.set_system_integrator(name, method)
scene.stop_at_time(50 * 365 * day)
```

**Sources.** W. R. Hamilton, "On a general method in dynamics", *Phil. Trans. R. Soc.* 124, 247 (1834); E. M. Standish, "Keplerian elements for approximate positions of the major planets", JPL (2006), Table 1; R. S. Park and co-workers, "The JPL planetary and lunar ephemerides DE440 and DE441", *Astron. J.* 161, 105 (2021); E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), chapters VI and X; MIT 8.09 (Fall 2014), Chapter 4, Hamiltonian mechanics; the anomalistic and sidereal years, *The Astronomical Almanac* (US Naval Observatory and HM Nautical Almanac Office), section K. Kepler's laws against the planets' measured orbits: [Kepler's telescope](preset:KEPLERS_TELESCOPE).
