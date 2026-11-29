### The question

In our universe a body's inertia is one number, its mass, whichever way it is pushed (A2.21), so a net force gives an acceleration along itself. Ernst Mach suggested that inertia comes from the distant matter of the universe; Giuseppe Cocconi and Edwin Salpeter pointed out in 1958 that the Galaxy's matter lies mostly toward its centre, so inertia might then differ along that direction. This universe bends A2.21: inertia along y is 1.5 times inertia along x, the mass a tensor M = m (1 + δ ŷŷ) with δ = 0.5. Three 1 kg bodies at rest are pushed with 1 N: along x, along y, and at 45° between them. Where does each go?

### The calculator's answer

The second law becomes F = M a, so a = M⁻¹ F. ŷŷ projects a vector onto y, and (1 + δ ŷŷ)⁻¹ = 1 − δ / (1 + δ) ŷŷ, as multiplying the two out shows. So

a = (F − ŷ (F · ŷ) δ / (1 + δ)) / m.

Along x the push meets m: a = 1 m/s². Along y it meets 1.5 m: a = 0.66667 m/s². At 45°, F = (0.70711, 0.70711) N gives a = (0.70711, 0.47140) m/s², at atan(1 / 1.5) = 33.69° from x: the body does not go where it is pushed. A constant force on each, so x = x₀ + ½ a t², the calculator's closed form with this a.

| t | along x | along y | at 45° |
|---|---|---|---|
| 1 s | (0.5, 0) m | (0, −0.66667) m | (0.35355, −1.76430) m |
| 2 s | (2, 0) m | (0, 0.33333) m | (1.41421, −1.05719) m |

The bodies start at y = 0, −1 and −2 m. The work the 45° push does by 2 s is F · Δx = 0.70711 × 1.41421 + 0.70711 × 0.94281 = 1.66667 J, and the energy that matches it is ½ v · M v = ½ (1.41421² + 1.5 × 0.94281²) = 1.66667 J; the reading ½ m v² gives 1.44444 J.

### In the scene

Three bodies with a mass, each with a constant push, in a plane with no field, stepped by velocity Verlet at 10 ms, exact for a constant force. The scene bends A2.21 to δ = 0.5 before the run, and the World steps every body on a = M⁻¹ F, the calculator following each. It stops at 2 s.

### Look

At t = 0. The Universe panel shows A2.21 in purple: inertia 1.5 m along y. The Laws table promises no law: each body is pushed from outside. Without the pushes, A2.21 would still withdraw them: the kept quantities would be M v and ½ v · M v, which the readings are not.

At t = 1 s. The body pushed along x is at (0.5, 0) m; along y at (0, −0.666667) m, a third less far; at 45° at (0.353553, −1.7643) m, its velocity (0.707107, 0.471405) m/s pointing 33.69° from x.

At t = 2 s. The 45° body is at (1.41421, −1.05719) m, the calculator's place to 10⁻¹⁴ m. Its kinetic energy reads 1.44444 J where its push has done 1.66667 J of work.

### Set beside the measurement

Hughes, Robinson and Beltran-Lopez (1960) and Drever (1961) watched the spins of lithium-7 nuclei precess in a magnetic field as the Earth's turning swung the field's direction against the Galaxy. A nucleon whose inertia differed by direction would split the nucleus's resonance into lines that wander through the sidereal day; none appeared. Rañada's review (arXiv:gr-qc/0402120, 2004) quotes Drever's bound on the anisotropy as Δm / m below 5 × 10⁻²³, with no confidence level, and a bound's verdict reads allowed or excluded (docs/guides/data.md). The evidence rows read this universe's δ from the run, a_x / a_y − 1 = 0.5, which the bound excludes by 10²² times; ours, 0, it allows.

### What it shows

With one inertia in every direction, F = m a points the acceleration along the force, ½ m v² is the energy the work builds, and m v the momentum the third law keeps. With a mass tensor the same laws hold for M v and ½ v · M v, but space has a preferred direction: turning an experiment changes its result, and the conservation of angular momentum, which comes from that freedom to turn, is lost. The Hughes-Drever experiments test that freedom to 23 decimal places, and today count among the sharpest tests of the isotropy of space and of Lorentz invariance.

### Try

Bend A2.21 to −0.4: inertia along y falls to 0.6 m and the 45° body runs at 59.04° from x. Bend it back to 0: all three go where they are pushed.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.bend("A2.21", decimal("0.5", DIMENSIONLESS))
half = decimal("0.70710678118654752", NEWTON)
pushes = {
    "Along x": (decimal("1", NEWTON), 0.0 * NEWTON),
    "Along y": (0.0 * NEWTON, decimal("1", NEWTON)),
    "At 45 degrees": (half, half),
}
for row, (name, push) in enumerate(pushes.items()):
    body = scene.add_body(
        name,
        x=Vector2(0.0 * METRE, decimal(str(-row), METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(body.id, "push", Vector2(*push))
scene.stop_at_time(decimal("2", SECOND))
```

### Sources

G. Cocconi and E. E. Salpeter, Nuovo Cimento 10, 646 (1958); V. W. Hughes, H. G. Robinson and V. Beltran-Lopez, Phys. Rev. Lett. 4, 342 (1960); R. W. P. Drever, Phil. Mag. 6, 683 (1961); A. F. Rañada, arXiv:gr-qc/0402120 (2004); MIT 8.01 Fall 1999 (Lewin), Lecture 6 (Newton's laws); docs/notes/UNIVERSES.md for the bend.
