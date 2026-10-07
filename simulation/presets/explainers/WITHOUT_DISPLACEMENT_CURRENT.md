**The question.** Before 1861 Ampère's law read curl B = μ₀ J: the magnetic field was fixed by the currents at each instant. Maxwell added a second source, the displacement current ε₀ ∂E/∂t, because charge conservation demands it. What would a universe without his term look like? A charge of 1 nC starts to move at t = 0, speeding up uniformly to 0.1 c along y within 1 ns; a second charge of 1 nC, the watcher, sits 1 m away along x. When does the watcher feel the start?

**The calculator's answer.** Without the displacement current Ampère's and Faraday's laws no longer pass a change back and forth, and no wave carries it: every field is the sources' at the same instant, Coulomb's from the mover's present place. At 1 ns the mover has gone ½ a t² = ½ × (0.1 c / 1 ns) × (1 ns)² = 1.49896 cm, and the watcher's push turns toward it: its y part is −k q² y / r³ = −8.98755 nN × 0.0149896 / (1 + 0.0149896²)^(3/2) = −134.675 pN. In our universe the news of the start leaves at c and needs 1 m / c = 3.33564 ns to arrive: until then the watcher's push is Coulomb's from the mover's old place, with no y part at all.

**In the scene.** The scene bends A11.33 to "no displacement current" with `scene.bend`. The field's formulation is then the instantaneous one, and a retarded or grid field is refused with the bend named (A11.33 bent, A11.51), since nothing can travel. Both charges are driven: their motion is given and their forces read (A11.53). The **Watcher** marks the second charge. The energy law is withdrawn in this universe, named under "(A11.33 bent)": Poynting's theorem needs both of the laws that make a wave.

**Look.**

*t = 0.* The forces are ±8.98755 nN along x, equal and opposite.

*t = 1 ns.* The force on the watcher is (8.98452, −0.134675) nN, its y part −134.675 pN, and the mover's is exactly opposite. The watcher has felt the start 2.33564 ns before light could have reached it.

**What it shows.** Maxwell's term is what makes influence travel. Remove it and electromagnetism returns to Tier 11a and 11b's world of action at a distance: forces paired exactly, no field momentum, no radiation, and a signal that crosses any distance at once. In our universe the same scene, read in the retarded formulation, gives the watcher no y push at 1 ns or at 3.3 ns; at 3.4 ns the news arrives, and the push's y part is −3.05632 nN: the start's acceleration sends a pulse of radiation, whose field falls only as 1/r, ahead of the slow change of the near field.

**Try.** Unbend A11.33 and choose the retarded formulation: the watcher waits 3.33564 ns. Bend A11.33 to "no faraday" on a grid scene: a painted B stays where it was painted, and the ring of E round it grows in place, step after step.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0000000001", SECOND))
scene.bend("A11.33", "no displacement current")
one_nC = decimal("0.000000001", COULOMB)
scene.add_driven_charge(
    "mover", one_nC, Starting((0.0, 0.0, 0.0), (0.0, 0.1 * LIGHT, 0.0), 1e-9)
)
scene.add_driven_charge("watcher", one_nC, Rest((1.0, 0.0, 0.0)))
```

**Sources.** J. C. Maxwell, "On physical lines of force", *Phil. Mag.* 21 and 23 (1861 to 1862), part III, and "A dynamical theory of the electromagnetic field", *Phil. Trans.* 155, 459 (1865); J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §6.1; MIT 8.02 Spring 2002 (W. Lewin), Lecture 18 (the displacement current).
