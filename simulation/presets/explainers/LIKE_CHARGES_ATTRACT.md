### The question

What if like charges attracted and unlike ones repelled?

### In the scene

The bodies of LIKE_AND_UNLIKE, in a universe that bends A11.81 (`scene.bend("A11.81", False)`). The run stops at 6 s, before they meet.

The two +1 μC bodies of [Like charges push apart](preset:LIKE_AND_UNLIKE) now pull together with 8.98755 mN. Their energy is −k q²/r = −8.98755 mJ. Falling together from rest 1 m apart, they meet at t = (π/2) √(μ r₀³/(2 k q²)), μ = 0.5 kg the reduced mass: 8.284 s. At separation r each moves at √(k q² (1/r − 1/r₀)/m).

### In the scene

The bodies of LIKE_AND_UNLIKE, with `set_like_charges_attract(True)`. The run stops at 6 s, before they meet.

### Look

At t = 0 s, the forces read 8.98755 mN, each toward the other. The flag reads "like charges attract".

At t = 6 s, the bodies are at ±0.314639 m, 0.629278 m apart, each moving inward at 7.2765 cm/s: the calculator's √(8.98755 × 10⁻³ × (1.589128 − 1)) = 7.2765 cm/s. The energy reads −8.98754 mJ.

### What it shows

In such a universe charge would clump: every like charge joins every other, and a lump grows without limit. In ours, unlike charges pair off, atoms are neutral, and the push of like charges keeps matter from collapsing. Gravitation, whose like masses attract, is the force that clumps.

### Try

Give the right body −1 μC: in this universe the unlike pair pushes apart.

### Build it yourself

```python
like_and_unlike(scene)
scene.bend("A11.81", False)  # like charges no longer repel
scene.stop_at_time(decimal("6", SECOND))
```

### Sources

MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
