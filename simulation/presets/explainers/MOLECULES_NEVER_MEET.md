### The question

Maxwell's distribution of speeds is what collisions make of any start. What if molecules never collided: if two argon atoms that touched passed through each other? Would the gas still have a pressure, a temperature, and Maxwell's spread?

### The calculator's answer

A specular wall reverses one part of a velocity and keeps its size; with no meetings (A12.3 bent) nothing else acts. So every atom keeps the speed it started with for ever. 400 atoms started at one speed, the speed of 273.15 K in a plane, v = √(2 k T / m) = √(2 × 1.380649 × 10⁻²³ × 273.15 / 6.6335 × 10⁻²⁶) = 337.2 m/s, keep 337.2 m/s. Their temperature, the mean kinetic energy per axis, is 273.15 K still (A12.1). Their pressure is the momentum the walls receive per unit time and length (A12.2): each atom strikes a wall at a rate set by its own velocity, so P L² = N k T holds with no collisions at all, in the dilute limit and with points; the atoms' size, which raises Z above 1 in our universe through their meetings, now adds nothing.

### In the scene

400 argon atoms of diameter 0.34 nm in a square 42.6 nm a side, at a packing of 0.020, started at one speed in random directions, in a universe whose molecules pass through one another (A12.3 bent). Snapshots of the speeds are taken every 48 ps after 96 ps.

### Look

At t = 0 s, 400 atoms, each at 337.2 m/s.

At t = 1 ns, 4052 events, every one a wall or a cell's edge; 0.00 meetings an atom. The pressure gives Z = 1.0018 ± 0.0160, agreeing with the ideal gas's 1 and, at this packing, with Henderson's 1.0420 too. The speeds set against Maxwell and Boltzmann's distribution: every speed in one bin, chi-squared 144 000 on 20 degrees, disagrees. Against the shell of fixed energy, the finite gas's law: the same, disagrees.

### What it shows

Pressure and temperature need no collisions: they are means over the atoms' motion, and the walls read them. The distribution of speeds needs collisions: each meeting trades energy between two atoms along their line of centres, and after a few meetings an atom's speed has forgotten its start. In [our universe](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED) the same atoms reach Maxwell's spread within a few collision times. A gas whose atoms never meet holds whatever distribution it is given, and the second law's drift toward the most probable state never begins. The same holds for heat engines: in [an engine of atoms that never meet](preset:ENGINE_WITHOUT_COLLISIONS) the piston changes one axis's motion alone, and equipartition fails.

### Try

[One speed becomes Maxwell](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED); [grains no molecule kicks](preset:GRAINS_NO_MOLECULE_KICKS).

### Build it yourself

```python
scene.bend("A12.3", False)
scene.set_axes(2)
scene.set_step_size(decimal("10e-12", SECOND))
side = decimal("42.6e-9", METRE)
scene.add_gas(
    "Argon that never meets", 400, Vector(side, side), decimal("273.15", KELVIN),
    decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=1, start="one speed",
    settle=decimal("96e-12", SECOND),
)
scene.set_gas_snapshots("Argon that never meets", decimal("48e-12", SECOND))
scene.stop_at_time(decimal("1e-9", SECOND))
```

### Sources

J. C. Maxwell, *Phil. Mag.* 19, 19 (1860) and *Phil. Trans.* 157, 49 (1867). L. Boltzmann, *Wiener Berichte* 66, 275 (1872). Feynman, *Lectures on Physics* I, ch. 39 and 40.
