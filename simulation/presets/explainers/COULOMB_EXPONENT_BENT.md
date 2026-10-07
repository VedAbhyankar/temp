### The question

Suppose the electric force fell as 1/r^2.02, at the edge of what Cavendish could rule out in 1773. What would the shell's inside look like?

### In the scene

The shell of [No field inside a charged shell](preset:CAVENDISHS_SHELL), in a universe whose Coulomb exponent is 2.02 (`scene.bend("A11.3", 0.02)`, docs/UNIVERSES.md). Every reading of the charges flags the bent law.

The scene's bent law is k q (r₀/r)^δ/r², δ = 0.02, r₀ = 1 m, the length at which it agrees with ours (A11.18). Inside the shell the field at R/2 is 3.956 × 10⁻³ k Q (r₀/R)^δ/R², pointing inward. With k Q/R² = 8.98755 × 10⁵ V/m and (r₀/R)^δ = 10^0.02 = 1.04713, it is 3722.9 V/m, a force of 3.72295 μN on 1 nC.

### In the scene

The shell of [No field inside a charged shell](preset:CAVENDISHS_SHELL), in a universe whose Coulomb exponent is 2.02 (`set_coulomb_exponent(2.02)`). Every reading of the charges flags the bent law.

### Look

At t = 0 s, the test charge reads a force of (−3.72295 μN, 0): toward the centre. The flag reads "Coulomb's exponent is 2 + 0.02".

At t = 1 s, the test charge is at 4.81544 cm, moving inward at 3.66 mm/s; the force has eased to 3.53609 μN nearer the centre, where it vanishes by symmetry. Energy is kept, 9.23512 × 10⁻⁵ J: the bent law still has a potential.

### What it shows

A shell with a field inside is a universe Cavendish's apparatus would have caught: charge would flow onto his inner sphere. The evidence rows set δ = 1/50 beside the bounds: "allowed" by Cavendish's own 1/50, at the bound, and "excluded" by Maxwell and MacAlister's 1/21600 (432 times past it) and by Plimpton and Lawton's 2 × 10⁻⁹ (10⁷ times).

### Try

Set the exponent to 1.98: the field inside points outward, and the test charge drifts toward the wall.

### Build it yourself

```python
_shell_scene(scene, "0.02")
```

### Sources

MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
