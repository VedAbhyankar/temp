### The question

A boat faster than the waves it makes drags a wedge of ripples behind it, and an aircraft faster than sound drags a cone of sound. Light in glass or water travels at c/n, slower than c, and a charge can pass it. What does a charge leave behind when it moves faster than light does in its medium, and at what angle?

### The calculator's answer

Take a charge moving at v = β c along a line through a medium of index n, where light travels at c/n. Each point of its path emits a wavelet that spreads as a circle (Huygens) at c/n. After a time T the first wavelet has radius (c/n) T and the charge has moved v T. The wavelets have a common tangent, a cone, only where the charge outruns them, v > c/n, that is n β > 1. The tangent from the charge's place to the first circle makes the angle α with the path where sin α = (c/n) T/(v T) = 1/(n β). The light leaves the cone's surface at right angles to it, at an angle θ to the path with

  cos θ = 1/(n β).

For n = 2 and β = 0.8 that is cos θ = 0.625 and θ = 51.31781°. For β = 0.4, n β = 0.8 is under 1: the wavelets nest inside one another and no cone forms (A11.87).

### In the scene

One wave bench, "Cherenkov", with two experiments: "Charge at 0.8 c" and "Charge at 0.4 c", each in a medium of index 2 typed at the call and so labelled chosen. A charge starts at the origin and moves along x with a velocity vector, 0.8 c or 0.4 c. The plot shows the picture 1 ns after the first wavelet: the path, five wavelet circles from points of the path, and, for the fast charge, the two lines of the cone from the charge to the first circle. The pattern is steady (A11.82); the clock of 2 ms gives the scene its stop.

### Look

At t = 0 s, the fast charge's plot shows the circles nested to the left, each larger than the next, and two straight lines from the charge's place touching the circles: the cone. The slow charge's plot shows the circles nested with the charge inside every one of them.

At t = 0.002 s, the scene stops. For the fast charge n β is 1.6 ± 4 × 10⁻¹⁶, the light's speed in the medium 0.5 c, the light's angle to the path 51.31781° ± 3 × 10⁻¹³, and the cone's half angle at the charge, its complement α, 38.68219°. The largest gap between a wavelet's radius and its distance to the cone's line is 2.8 × 10⁻¹⁷ ± 3 × 10⁻¹⁵ m, a range that holds 0: each circle touches the cone, which is Huygens's construction made to agree with the closed form. For the slow charge n β is 0.8, and the reading says "no cone: the charge is slower than light in the medium". No evidence row stands here: the angle is a closed form, with no measurement beside it.

### What it shows

The cone is the wave's counterpart of a shock wave. Below c/n the wavelets never add, and the scene draws no cone. The same geometry with sound waves gives the Mach cone, with sin α = 1/Mach number.

### Try

Add a charge of another name at 0.5 c: n β is exactly 1, the threshold, and the reading says no cone. At 0.9 c the angle is 56.25101° ± 3 × 10⁻¹³, acos(1/1.8). A charge at 0.8 c in a medium of index 1.5, where light travels at 0.6666667 c, leaves a cone of 33.55731°.

### Build it yourself

```python
from mathematics.geometry.vector import Vector2
from simulation.optics import LIGHT_SPEED
from simulation.presets.tier11d_bench import d, m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Cherenkov")
start = Vector2(m("0"), m("0"))
along = Vector2(d("1"), d("0"))
scene.add_charge("Cherenkov", "Charge at 0.8 c", start, 0.8 * LIGHT_SPEED * along, d("2"))
scene.add_charge("Cherenkov", "Charge at 0.4 c", start, 0.4 * LIGHT_SPEED * along, d("2"))
```

### Sources

J. D. Jackson, *Classical Electrodynamics*, 3rd ed., section 13.4. MIT 8.03 (Lewin), Fall 2004.
