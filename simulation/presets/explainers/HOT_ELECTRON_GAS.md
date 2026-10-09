**The question.** Tier 12's gas has worked for argon at room temperature, thallium in an oven and Perrin's grains. Heat a gas of electrons to 10⁹ K and ask Maxwell and Boltzmann how fast its electrons move.

**The calculator's answer.** In a plane the share of molecules faster than a speed V is e^(−mV²/2kT): the exponential of minus the kinetic energy at V over kT. The kinetic energy at the speed of light, ½ m c², over kT is

    m c² / 2kT = 9.1093837 × 10⁻³¹ × (299 792 458)² / (2 × 1.380649 × 10⁻²³ × 10⁹) = 2.96495,

so a share e^(−2.96495) = 5.157 percent of the electrons move faster than light: 515.6 of 10 000, give or take √(10 000 × 0.05157 × 0.94843) = 22.1. In space the share is erfc(√x) + 2√(x/π) e^(−x) with x = 2.96495, 11.5 percent. Nothing in Newton's mechanics forbids it: kinetic energy is ½ m v² without a bound on v.

**In the scene.** 10 000 electrons as hard discs, 1 fm across, in a square 1 nm a side at 10⁹ K, drawn from seed 1 (A12.23); the scene steps ten steps of 10⁻²⁰ s, long enough for the walls to be reached by the fastest and short enough for nothing else to change.

**Look.**

*t = 0 s.* 520 of 10 000 electrons move faster than light, beside Maxwell and Boltzmann's 515.6 ± 22.1; the fastest at 1.732 c.

*t = 10⁻¹⁹ s.* The same gas, its specular walls keeping every speed: 521 faster than light.

**What it shows.** The model is self-consistent and wrong. Bertozzi (1964) accelerated electrons at MIT to kinetic energies from 0.5 to 15 MeV and timed them over 8.4 m: every one moved slower than light, closer to c the more energy it had. At 15 MeV, ½ m v² = K would give 7.7 c. The test `tests/test_tier12_hot_electron_gas.py::test_no_electron_in_a_hot_gas_moves_faster_than_light` asks that none move faster than c, and fails, strictly. Tier 13b's relativity holds c as a limit, and its Maxwell and Jüttner distribution, which agrees with Maxwell and Boltzmann's when k T ≪ m c², puts no electron beyond c at any temperature.

**Try.** [One speed becomes a spread of speeds](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED), the same distribution where it holds.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-20", SECOND))
side = decimal("1e-9", METRE)
scene.add_gas("Electrons at 1e9 K", 10_000, Vector(side, side), decimal("1e9", KELVIN),
              ELECTRON_MASS, decimal("1e-15", METRE), seed=1)
scene.stop_at_time(decimal("1e-19", SECOND))
```

**Sources.** W. Bertozzi, *American Journal of Physics* 32, 551 (1964). F. Jüttner, *Annalen der Physik* 34, 856 (1911). J. C. Maxwell, *Philosophical Magazine* 19, 19 (1860).
