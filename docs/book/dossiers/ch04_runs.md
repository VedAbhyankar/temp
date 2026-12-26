# Chapter 4 simulation blocks: the current figures (run 2026-12-26)

| World | Run | Figures |
|---|---|---|
| `MERCURY_ELLIPSE` (`python tools/run_preset.py MERCURY_ELLIPSE`) | 1056 steps, to 7 603 200 s | angular momentum 8.95588e38 kg m^2/s, kept; Mercury crosses y = 0 at 3.798e6 ± 3.6e3 s and 7.596e6 ± 7.2e3 s; T as a^(3/2) against the planets' periods 1.49902 ± 0.0006: 1.63 sigma, agrees; T as a^2 (inverse cube): 835 sigma, disagrees |
| `KEPLER_THIRD_LAW` (`python tools/run_preset.py KEPLER_THIRD_LAW`) | 352 steps, to 7 603 200 s | 2 pi sqrt(a^3/GM_sun), planet's mass left out, against JPL's sidereal periods: Mercury 7.60056e6 s (0.12 sigma), Venus 1.94143e7 s (0.42), Earth 3.15583e7 s (0.27), Mars 5.93562e7 s (0.95), all agree; Jupiter 3.74523e8 against 3.74355e8 s (22.8 sigma) and Saturn 9.29411e8 against 9.29308e8 s (5.6 sigma) disagree, the planet's mass being left out |
| `GALILEOS_MOONS_1610` (`python tools/world.py run worlds/examples/GALILEOS_MOONS_1610.scene`) | to 867 600 s (7 to 16 January 1610) | 34 readings agree, none disagrees, 1 undecided (Callisto's synodic period, 16.75 days against Galileo's 15.0); the 19 offsets from Jupiter on the drawn nights all agree |
