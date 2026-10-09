**The question.** Light is a wave, and in 1887 every wave known moved through something. If light's medium, the ether, stands still while the Earth runs through it at 30 km/s round the Sun, light along the Earth's motion should take longer to go out and back than light across it. Michelson and Morley built arms whose light paths were about 11 m, 2 × 10⁷ wavelengths of yellow light, floated them on mercury, and turned them. How far should the fringes move?

**The calculator's answer.** Along the wind, light goes out at c − v and back at c + v: 2L/c × 1/(1 − β²), β = v/c. Across it, light must aim upstream, and its speed across is c√(1 − β²): 2L/c × 1/√(1 − β²). Turning the arms through a right angle swaps them, and the fringes move by

  ΔN = (4L/λ)(1/(1 − β²) − 1/√(1 − β²)) ≈ 2Lβ²/λ.

With L = 11 m, λ = 11 m/(2 × 10⁷) = 550 nm and β = 10⁻⁴, their own figures, ΔN = **0.400 fringe**. Michelson and Morley found "the actual displacement was certainly less than the twentieth part of this", under **0.02** (the RELATIVITY dataset).

**In the scene.** A table in air 24 m across holds two arms at right angles: a mirror 11 m along x, facing back, and one 11 m along y. A ray of 550 nm light starts 0.5 m from the corner along each arm and returns from its mirror. Light here runs at c/n in still air on a still table: the scene holds no ether.

**Look.**

*t = 40 ns.* The two fronts stand at 9.5116 m along each arm, side by side.

*t = 80 ns.* The scene stops. Each ray was reflected at its mirror and ran back past the corner; each path has optical length 33.50915 m and takes 111.77 ns, equal to the last digit: no fringe moves when the table turns. The evidence row sets the still ether's 0.400 fringe beside the bound of 0.02: every value it allows lies 20 times above the bound, **excluded**.

**What it shows.** The ether's prediction is 20 times larger than the bound, and the experiment has been repeated since with far finer instruments. Light's speed is the same along and across the Earth's motion. Galileo's rule for adding speeds, which gives c − v and c + v, fails for light; Maxwell's equations, which fix c with no reference to any frame, hold as written in every frame moving steadily. Reconciling the two is the work of Tier 13b: Einstein's two postulates, the Lorentz transformation, and clocks and rods that depend on the frame.

**Try.** Read the readings' travel times: each arm's light takes 2L n/c and the two agree. Tier 13b carries the same arms at 30 km/s under Galileo's transformation and under Lorentz's.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from simulation.presets.tier11d import at, colours, heading

scene.set_step_size(decimal("1e-9", SECOND))
scene.stop_at_time(decimal("8e-8", SECOND))
scene.add_optical_table("Michelson's arms", size=decimal("12", METRE))
scene.add_mirror("Michelson's arms", "Mirror along the motion", at("11", "0"),
                 Vector2(decimal("-1", DIMENSIONLESS), decimal("0", DIMENSIONLESS)),
                 decimal("0.05", METRE))
scene.add_mirror("Michelson's arms", "Mirror across the motion", at("0", "11"),
                 Vector2(decimal("0", DIMENSIONLESS), decimal("-1", DIMENSIONLESS)),
                 decimal("0.05", METRE))
scene.add_ray("Michelson's arms", "Along the Earth's motion", at("0.5", "0"), heading("0"),
              colours("550e-9"))
scene.add_ray("Michelson's arms", "Across it", at("0", "0.5"), heading("90"), colours("550e-9"))
```

**Sources.** A. A. Michelson and E. W. Morley, *Am. J. Sci.* 34, 333 (1887) (the RELATIVITY dataset). A. P. French, *Special Relativity* (1968).
