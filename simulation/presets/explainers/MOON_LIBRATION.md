### The question

The Moon keeps one face to the Earth. Its long axis is held near the line to the Earth by the pull that differs across it, and it can swing about that line. Lunar laser ranging finds such a free swing in longitude: N. Rambaux and J. G. Williams read a period of 1056.13 days and an amplitude of 1.296 arcseconds in the librations of the DE421 ephemeris. Does a rigid Moon of the measured moments swing at that period?

### The calculator's answer

A point mass M at r turns a body with MacCullagh's torque, (3 G M / r⁵) r × (I r) (A6.19). For a Moon turned by φ from the line to the Earth, about its axis of greatest moment C, the torque is −(3/2)(G M / r³)(B − A) sin 2φ, so C φ̈ = −3 (G M / r³)(B − A) φ for small φ, and the swing's period is

T = 2π / (√(G M / r³) √(3γ)),  γ = (B − A)/C = (227.7317 ± 0.0042) × 10⁻⁶ (A6.20).

The Earth and the Moon circle their common centre: n² r³ = G (M + m), with n = 2π / 27.3217 days. The pull on the Moon is the Earth's alone, so G M / r³ = n² / (1 + m/M), and m/M = 0.0123000371. The calculator gives T = 90866482.3 s, 1051.6954 days. With n² for G M / r³, as the textbook form writes it, T = 90312754.7 s, 1045.2865 days.

### In the scene

The Moon is a body in space whose moments are C (1 − 2γ), C (1 − γ) and C, with C = 8.7 × 10³⁴ kg m² chosen: the swing depends on γ alone. The Earth circles it at the sidereal month, on the radius Kepler's third law gives, with the IERS GM. The Moon starts turning at n with its long axis 1.296″ from the line to the Earth. It is stepped every 0.1 day and sampled every 2 days for 1600 days.

At t = 1600 days, the swing angle, read from the run, has crossed zero three times; their spacing gives the period 90866475.7 ± 170000 s, 1051.695 ± 2 days, beside the calculator's 1051.6954. The greatest swing is 6.28322 × 10⁻⁶ rad, 1.2960″, as it started.

### What it shows

The run agrees with the calculator, and the calculator's 1051.70 days lies 4.43 days short of the laser data's 1056.13. The textbook form, with n² for the Earth's pull, lies 10.84 days short, and 6.41 of those days are the Moon's own mass, which shortens the month for a given distance and leaves the Earth's pull alone. The rest comes from what the model leaves out: the orbit's eccentricity, 0.0549, which changes the mean torque by terms of order e², and the Sun's pull on the orbit. The laser data print no uncertainty for the period, so the Evidence panel's verdict is undecided; γ's σ of 0.0042 × 10⁻⁶ moves the prediction by 0.0097 days.

### Try

Start the swing at 1000 times 1.296″: the period grows as a pendulum's does with its amplitude, here in 2φ.

### Build it yourself

```python
def moon_libration(scene):
    scene.set_step_size(DAY * 2.0)
    gamma = DATA["The Moon's gamma = (B - A)/C"].value
    c = decimal("8.7e34", KILOGRAM_METRE_SQUARED)
    moments = (c * (1.0 - gamma * 2.0), c * (1.0 - gamma), c)
    n, earth = _moon_orbit()
    swing = DATA["The Moon's free libration in longitude, the amplitude"].value
    scene.add_body_in_space(
        "Moon", decimal("7.35e22", KILOGRAM), moments, Vector3(0.0 * n, 0.0 * n, n),
        DAY * 0.1, orientation=Quaternion.about(UNIT_Z, swing), orbiters=[earth],
        watch="swing")
    scene.stop_at_time(DAY * 1600.0)
```

### Sources

N. Rambaux and J. G. Williams, *Celest. Mech. Dyn. Astron.* 109, 85-100 (2011); J. G. Williams et al., *J. Geophys. Res. Planets* 119, 1546-1578 (2014), Table 3; IERS Conventions (2010), Table 1.1; NASA's Moon Fact Sheet for the sidereal month. The mass 7.35 × 10²² kg and C are chosen and enter nothing the swing depends on.
