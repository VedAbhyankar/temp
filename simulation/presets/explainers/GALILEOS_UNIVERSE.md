### The question

A what if: keep Galileo's relativity at every speed, velocities adding as u + v and Newton's F = m a holding exactly. What does the spec's electron do, and what would Michelson and Morley have seen?

### The calculator's answer

Newton's acceleration is e E/m = 1.75882 × 10¹⁷ m/s². The electron reaches c after c/a = 1.70451 ns, 0.255499 m into the field, and leaves the 1 m field at √(2 a × 1 m) = 1.97836 c. Relativity's speed for the same momentum is lower by the share γ − 1 = √(1 + u²/c²) − 1, the model error of Newton's mechanics (A13.13); it passes 10⁻³ at u = 0.044733 c.

In an ether through which the Earth moves at β = 10⁻⁴, Galileo's sum of velocities makes light's round trip along an arm of length L take 2 L γ²/c and across it 2 L γ/c. Turning the interferometer through a right angle reverses the difference, and the fringes move 4 D (γ² − γ) ≈ 2 D β² = 0.40 of a fringe for D = 2 × 10⁷ wavelengths.

### In the scene

A Newtonian scene in a plane, stepped every 10 ps. The electron, of CODATA's mass, starts at rest; a force of 1.602177 × 10⁻¹³ N acts along x. One watch asks when its velocity reaches c, another when it reaches 1 m; the scene stops at the second.

### Look

At t = 0.08 ns s, the Assumptions panel's Newton's domain row flags the electron: its velocity 1.40706 × 10⁷ m/s, 0.0469 c, gives a model error past the tolerance of 10⁻³ (A13.13, A13.19).

At t = 1.71 ns s, the velocity watch fires, validated: the electron reaches c, and nothing in Newton's mechanics stops it.

At t = 3.38 ns s, the electron leaves the field at 5.94481 × 10⁸ m/s, 1.98 c; its model error is 1.22.

The Evidence panel sets the ether's 0.40 fringe beside Michelson and Morley's bound, "less than the twentieth part" of it, 0.02: excluded. Lorentz's transformation predicts no shift: allowed.

### What it shows

A universe that keeps Galileo's rule at every speed is ruled out twice: by Bertozzi's electrons and by an interferometer that does not move its fringes. Our universe keeps the principle of relativity and counts the speed of light among its laws.

### Try

Load [An electron through a megavolt stays below c](preset:ELECTRON_THROUGH_A_MEGAVOLT), the same scene in Einstein's mechanics. Set the model tolerance to 10⁻⁶: the flag comes at the first step, 10 ps.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-11", SECOND))
electron = scene.add_body("Electron", Vector2(ZERO, ZERO), STILL, ELECTRON_MASS)
scene.set_force(
    electron.id, "e E", Vector2(ELEMENTARY_CHARGE * FIELD, 0.0 * (ELEMENTARY_CHARGE * FIELD))
)
scene.watch_velocity(electron.id, C, axis=0)
out = scene.watch_position(electron.id, decimal("1", METRE), axis=0)
scene.stop_when(out)
```

### Sources

A. A. Michelson and E. W. Morley, Am. J. Sci. 34, 333 (1887); MIT 8.20, the Michelson–Morley experiment; Taylor and Wheeler, Spacetime Physics, chapter 3.
