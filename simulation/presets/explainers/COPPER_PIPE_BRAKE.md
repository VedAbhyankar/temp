### The question

Levin, da Silveira and Rizzato (American Journal of Physics 74, 815, 2006) dropped a small neodymium magnet down a copper pipe 1.7 m long. It took 22.9 s to come out of the bottom, where a stone would take 0.6 s. Why does it fall so slowly, and how slowly does Faraday's law say it should?

### The calculator's answer

As the magnet falls, the flux through each ring of the pipe's wall changes, and each ring carries a current by Faraday's law. By Lenz's law the currents push back on the magnet, with a force proportional to its speed: F = −k v (A11.29). The magnet speeds up until k v equals its weight, and then it falls at the terminal speed v_t = M g / k. Its brake time M/k is a few milliseconds, so it falls almost the whole pipe at v_t. The time of passage is then L / v_t.

The coefficient k comes from the stack of rings that make up the pipe's wall (`physics/electromagnetism/induction/eddy.py`). It depends on the square of the magnet's moment. The pipe is as Levin printed it (the record `INDUCTION`): length 1.7 m, inner radius 7.85 mm, wall 1.9 mm, resistivity 1.75 × 10⁻⁸ Ω m. So is the magnet: mass 6 g, radius r = 6.35 mm, height d = 6.35 mm. Levin measured the field at the centre of a flat face with a Phywe teslameter, 393 mT (Table I). A uniformly magnetized cylinder has the face field B = (μ₀M/2) d/√(d² + r²) (Levin's eq. (11)), so its moment M πr²d is p = 2π B r² √(d² + r²)/μ₀ = 0.7115 A m² (his eq. (12) times d; `stack_moment(1)`). The predicted time scales as p², and so as B²: a face field of 431 mT would bring the run's time up to Levin's.

### In the scene

The scene is a plane on the Earth (`set_planet("earth")`), and the magnet falls under the planet's own pull; the scene has no uniform g. It is a body of 6 g carried from rest at the top of the pipe, at y = 1.7 m. The pipe's brake acts along its axis with the coefficient k the ring stack gives. The step is 2 ms, under a quarter of the brake time, and the run stops when the magnet reaches y = 0, the bottom.

### Look

Every figure below is read from the run.

The brake's coefficient is k = 0.6597 ± 0.005 kg/s, and the brake time M/k is 9.1 ms. Within a few hundredths of a second the magnet reaches its terminal speed. It leaves the bottom at 0.08931 m/s, which is M g / k = 0.08931 ± 0.00068 m/s with the Earth's pull at the surface, g = G M / R² = 9.82022 m/s² (Tier 5's Earth).

The magnet reaches the bottom at t = 19.044 s. The run flags the event's window: the calculator's moment lies outside its proven window. The drag step and the calculator differ there by a few milliseconds, which is small beside the 19 s of the passage.

The ledger: the pushes have done −0.10016 J of work on the magnet, and the pipe's heat is 0.10016 ± 0.00076 J. The magnet's loss of potential energy has gone into heating the pipe, and its kinetic energy at the end is 2.39 × 10⁻⁵ J.

Levin measured 22.9 s, printed with no uncertainty. The evidence row sets the run's 19.044 s beside it and gives no verdict: a statement decides nothing (A0.40). The run's time is 17 % short of it. A point dipole is the limit of a magnet short beside the pipe's radius, and this magnet, 6.35 mm high in a pipe of radius 7.85 mm, is not short: Levin's two-pole model, which keeps the faces apart, gives 23.3 s for it (Chapter 18 of the book).

### What it shows

A magnet in a pipe that conducts falls at a steady speed, and its potential energy goes into heat in the pipe's wall, and its own motion stays steady. The time of passage rests on the square of the moment, read here from the measured face field, and on the point dipole, which a magnet as tall as this one strains.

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
scene.carry_magnet("Magnet's moment", stack_moment(1), magnet.id)  # Levin's eq. (12) from the measured 393 mT
scene.add_copper_tube("Magnet's pipe", "Magnet's moment", PIPE_INNER, PIPE_OUTER,
                      conductivity=PIPE_CONDUCTIVITY, axis=Vector2(0.0 * METRE, 1.0 * METRE))
scene.stop_when(scene.watch_position(magnet.id, 0.0 * METRE, axis=1))
```

### Sources

Levin, Y., da Silveira, F. L. and Rizzato, F. B., 2006, "Electromagnetic braking: a simple quantitative model", American Journal of Physics 74, 815–817, arXiv physics/0603270v2, section III and Table I, read in its LaTeX source. The figures are held as statements in the record `INDUCTION`, each with its least count; the paper gives no uncertainty.
