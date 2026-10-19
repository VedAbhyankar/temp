### The question

Levin, da Silveira and Rizzato (American Journal of Physics 74, 815, 2006) dropped a small neodymium magnet down a copper pipe 1.7 m long. It took 22.9 s to come out of the bottom, where a stone would take 0.6 s. Why does it fall so slowly, and how slowly does Faraday's law say it should?

### The calculator's answer

As the magnet falls, the flux through each ring of the pipe's wall changes, and each ring carries a current by Faraday's law. By Lenz's law the currents push back on the magnet, with a force proportional to its speed: F = −k v (A11.29). The magnet speeds up until k v equals its weight, and then it falls at the terminal speed v_t = M g / k. Its brake time M/k is a few milliseconds, so it falls almost the whole pipe at v_t. The time of passage is then L / v_t.

The coefficient k comes from the stack of rings that make up the pipe's wall (`engine/tier11b_induction/eddy.py`). It depends on the square of the magnet's moment. The pipe is as Levin printed it (the record `INDUCTION`): length 1.7 m, inner radius 7.85 mm, wall 1.9 mm, resistivity 1.75 × 10⁻⁸ Ω m. So is the magnet: mass 6 g, radius 6.35 mm, height 6.35 mm. The source gives no moment. The scene takes the remanence of a sintered NdFeB magnet of grade N42, B_r = 1.3 T, an assumption, so the moment is B_r V / μ₀ = 0.832 A m². The predicted time scales as B_r², so a remanence 6 % lower would bring the run's time down to Levin's.

### In the scene

The scene is a plane on the Earth (`set_planet("earth")`), and the magnet falls under the planet's own pull; the scene has no uniform g. It is a body of 6 g carried from rest at the top of the pipe, at y = 1.7 m. The pipe's brake acts along its axis with the coefficient k the ring stack gives. The step is 2 ms, a third of the brake time, and the run stops when the magnet reaches y = 0, the bottom.

### Look

Every figure below is read from the run.

The brake's coefficient is k = 0.9024 ± 0.0068 kg/s, and the brake time M/k is 6.6 ms. Within a few hundredths of a second the magnet reaches its terminal speed. It leaves the bottom at 0.06530 m/s, which is M g / k = 0.06530 ± 0.0005 m/s with the Earth's pull at the surface, g = G M / R² = 9.82022 m/s² (Tier 5's Earth).

The magnet reaches the bottom at t = 26.04 s. The run flags the event's window: the calculator's moment lies outside its proven window. The drag step and the calculator differ there by a few milliseconds, which is small beside the 26 s of the passage.

The ledger: the pushes have done −0.10016 J of work on the magnet, and the pipe's heat is 0.10016 ± 0.00076 J. The magnet's loss of potential energy has gone into heating the pipe, and its kinetic energy at the end is 1.3 × 10⁻⁵ J.

Levin measured 22.9 s, printed with no uncertainty. The evidence row sets the run's 26.04 s beside it and gives no verdict: a statement decides nothing (A0.40). The run is 14 % slow, and the assumed remanence is the likeliest cause.

### What it shows

A magnet in a pipe that conducts falls at a steady speed, and its potential energy goes into heat in the pipe's wall, and its own motion stays steady. The time of passage rests on the square of the moment, which the source does not give, so the comparison measures that assumption as much as the theory.

### Try

[One, two and three magnets](preset:COPPER_PIPE_STACKS); [a magnet through a ring](preset:MAGNET_THROUGH_A_RING).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.002", SECOND))
scene.set_planet("earth")
magnet = scene.add_body("Magnet", Vector2(0.0 * METRE, INDUCTION["copper pipe, length"].value),
                        Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                        INDUCTION["neodymium magnet, mass of one"].value)
scene.carry_magnet("Magnet's moment", ONE_MOMENT, magnet.id)  # B_r V / mu0 at an assumed 1.3 T
scene.add_copper_tube("Magnet's pipe", "Magnet's moment", PIPE_INNER, PIPE_OUTER,
                      conductivity=PIPE_CONDUCTIVITY, axis=Vector2(0.0 * METRE, 1.0 * METRE))
scene.stop_when(scene.watch_position(magnet.id, 0.0 * METRE, axis=1))
```

### Sources

Levin, Y., da Silveira, F. L. and Rizzato, F. B., 2006, "Electromagnetic braking: a simple quantitative model", American Journal of Physics 74, 815–817, arXiv physics/0603270. The figures were read from search summaries of the arXiv text and are held as statements in the record `INDUCTION`. The N42 remanence of 1.3 T is a manufacturer's grade figure, an assumption here, and no record holds it.
