### The question

In 1962 William Bertozzi at MIT pushed electrons through a Van de Graaff generator and a linear accelerator, gave them kinetic energies from 0.5 to 15 MeV, and timed each bunch over a flight path of 8.4 m. Thirty times the energy: how much faster do they fly?

### The calculator's answer

Newton's kinetic energy ½ m v² gives (v/c)² = 2K/(m c²). With m c² = 0.51099895 MeV that is 1.957 at 0.5 MeV and 58.71 at 15 MeV: speeds of 1.40 c and 7.66 c. Einstein's energy E = γ m c² gives γ = 1 + K/(m c²) and (v/c)² = 1 − 1/γ². At 0.5 MeV, γ = 1.97848 and (v/c)² = 0.744531; at 15 MeV, γ = 30.3543 and (v/c)² = 0.998915. The flight times over 8.4 m are 8.4 m / v:

| K | γ | v/c | flight time |
|---|---|---|---|
| 0.5 MeV | 1.97848 | 0.862862 | 32.473 ns |
| 1.0 MeV | 2.95695 | 0.941079 | 29.774 ns |
| 1.5 MeV | 3.93543 | 0.967177 | 28.970 ns |
| 4.5 MeV | 9.80628 | 0.994787 | 28.166 ns |
| 15 MeV | 30.3543 | 0.999457 | 28.035 ns |

### In the scene

A relativistic scene in a plane, stepped every 0.1 ns. Five electrons, each of CODATA's rest mass, start at x = 0 in lanes 0.1 m apart, each moving along x at the speed its kinetic energy gives. A watch on each asks when it reaches x = 8.4 m. The scene stops at 33 ns.

### Look

At t = 28.1 ns s, the 15 MeV electron reaches 8.4 m first; its event is validated against the calculator's 28.035 ns.

At t = 32.5 ns s, the 0.5 MeV electron arrives last, validated at 32.473 ns. All five arrive within 4.44 ns of each other.

At t = 33 ns s, the Relativity readings give each electron's β and γ, from 0.862862 and 1.97848 to 0.999457 ± 0.00012 and 30.3543 ± 0.0012. Each electron's own clock reads less than the scene's: the 15 MeV electron's 1.08716 ns against 33 ns.

The Evidence panel sets Einstein's (v/c)² and Newton's beside Bertozzi's five readings, 0.752, 0.828, 0.922, 0.974 and 1.0. Bertozzi's error bars are drawn in a figure of the paper and are not yet transcribed, so each verdict reads undecided. Newton's predictions lie 2.6 to 59 times above every reading; Einstein's lie within 0.06 of each.

### What it shows

Energy grows without bound and speed does not: from 0.5 to 15 MeV the energy grows thirty times and the speed 16%. The momentum p = γ m v carries the push; v levels at c.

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

W. Bertozzi, "Speed and kinetic energy of relativistic electrons", Am. J. Phys. 32, 551 (1964); MIT 8.20 (Introduction to Special Relativity), energy and momentum; Taylor and Wheeler, Spacetime Physics, chapter 7.
