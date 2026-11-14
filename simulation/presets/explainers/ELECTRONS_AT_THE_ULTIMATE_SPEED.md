### The question

In 1962 William Bertozzi at MIT pushed electrons through a Van de Graaff generator and a linear accelerator, gave them kinetic energies from 0.5 to 15 MeV, and timed each burst over a flight path of 8.4 m. An oscilloscope showed two pulses, one as the burst entered the flight path and one as it struck an aluminium disc at the end. Thirty times the energy: how much faster do they fly? And is the energy the field gave them the energy they carry?

### The calculator's answer

Newton's kinetic energy K = ½ m v² gives v = √(2K/m) and (v/c)² = 2K/(m c²). With m c² = 0.51099895 MeV that is 1.957 at 0.5 MeV and 58.71 at 15 MeV: speeds of 1.40 c and 7.66 c, and flight times of 20.03 ns and 3.66 ns. Einstein's energy E = γ m c² gives γ = 1 + K/(m c²) and (v/c)² = 1 − 1/γ². At 0.5 MeV, γ = 1.97848 and (v/c)² = 0.744531; at 15 MeV, γ = 30.3543 and (v/c)² = 0.998915. The flight time over 8.4 m is 8.4 m / v:

| K | γ | v/c | Einstein's flight time | Newton's flight time |
|---|---|---|---|---|
| 0.5 MeV | 1.97848 | 0.862862 | 32.473 ns | 20.029 ns |
| 1.0 MeV | 2.95695 | 0.941079 | 29.774 ns | 14.163 ns |
| 1.5 MeV | 3.93543 | 0.967177 | 28.970 ns | 11.564 ns |
| 4.5 MeV | 9.80628 | 0.994787 | 28.166 ns | 6.676 ns |
| 15 MeV | 30.3543 | 0.999457 | 28.035 ns | 3.657 ns |

The last two runs did not coast. In the 4.5 MeV run the Van de Graaff gave 1.5 MeV and the first metre of the linear accelerator the other 3 MeV, so the burst moved at least at the 1.5 MeV speed over that metre and at the 4.5 MeV speed after it. Its time lies between 8.4 m / v(4.5) and 1 m / v(1.5) + 7.4 m / v(4.5): from 28.166 to 28.262 ns for Einstein, from 6.676 to 7.259 ns for Newton. In the 15 MeV run the energy grew from 1.5 to 15 MeV over most of the path, so the time lies between 8.4 m / v(15) and 8.4 m / v(1.5): from 28.03 to 28.970 ns for Einstein, from 3.657 to 11.564 ns for Newton. Speed grows with energy in both mechanics, so each window holds its run's time.

### In the scene

A relativistic scene in a plane, stepped every 0.1 ns. Five electrons, each of CODATA's rest mass, start at x = 0 in lanes 0.1 m apart, each moving along x at the speed its kinetic energy gives. A watch on each asks when it reaches x = 8.4 m. The scene stops at 33 ns.

### Look

At t = 28.1 ns. The 15 MeV electron reaches 8.4 m first; its event is validated against the calculator's 28.035 ns.

At t = 32.5 ns. The 0.5 MeV electron arrives last, validated at 32.473 ns. All five arrive within 4.44 ns of each other.

At t = 33 ns. The Relativity readings give each electron's β and γ, from 0.862862 and 1.97848 to 0.999457 ± 0.00012 and 30.3543 ± 0.0012. Each electron's own clock reads less than the scene's: the 15 MeV electron's 1.08716 ns against 33 ns.

The Evidence panel sets each theory's flight time beside Bertozzi's Table I: 32.3, 30.8, 29.2, 28.4 and 28.0 ns. He states "an absolute error of less than 7 × 10⁻¹⁰ sec", a maximum, so each time carries σ = 0.7 ns/√3 = 0.404 ns. Einstein's times agree with all five, at 0.43σ, 2.54σ, 0.57σ, 0.34σ and 0.08σ (the last two the least separations their windows allow). Newton's disagree with all five, by 30σ to 53σ. The 1.0 MeV run is the farthest from Einstein's: the burst took 1.03 ns longer than 29.774 ns.

The calorimeter checks the energy. The burst stopped in the aluminium disc, which warmed; a thermocouple read the heat on a galvanometer, each division "about 0.80 joules", and the charge the disc collected counted the electrons, 80 counts of 7.6 × 10⁻⁸ C. At the 1.5 MeV setting the galvanometer moved 12½ divisions: 10.0 J over 6.08 × 10⁻⁶ C is 1.64 MeV an electron, printed as "about 1.6". At the 4.5 MeV setting 36½ divisions give 4.80 MeV, printed as 4.8. Bertozzi gives the error as "about 10%". The work e V of the field, 1.5 and 4.5 MeV, agrees with both at 0.63σ: the field gives an electron the same energy at 0.97 c as at rest. Newton's ½ m v² at the timed speed, 0.235 and 0.249 MeV, disagrees by 8.5σ and 9.5σ. The electrons carry six times the energy Newton's formula gives their speed.

### What it shows

Energy grows without bound and speed does not: from 0.5 to 15 MeV the energy grows thirty times and the speed 16%. The heat in the disc shows that the energy went in; the clock shows that the speed did not follow. The momentum p = γ m v carries the push, and v levels at c.

### Try

Open [Galileo's universe](preset:GALILEOS_UNIVERSE), where Newton's electron passes c. Change an electron's velocity in the Inspector to c: the scene refuses it (A13.4).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-10", SECOND))
scene.set_relativity(True)
for lane, energy in enumerate(BERTOZZI_ENERGIES_MEV):
    electron = scene.add_body(
        f"{energy} MeV",
        Vector2(ZERO, decimal(str(lane), METRE) * 0.1),
        velocity_of_kinetic_energy(decimal(energy, DIMENSIONLESS) * MEV, ELECTRON_MASS),
        ELECTRON_MASS,
    )
    scene.watch_position(electron.id, decimal("8.4", METRE), axis=0)
scene.stop_at_time(decimal("33e-9", SECOND))
```

### Sources

W. Bertozzi, "Speed and kinetic energy of relativistic electrons", Am. J. Phys. 32, 551 (1964): Table I, p. 552; the timing error, p. 553; the calorimetry, p. 555. MIT 8.20 (Introduction to Special Relativity), energy and momentum; Taylor and Wheeler, Spacetime Physics, chapter 7.
