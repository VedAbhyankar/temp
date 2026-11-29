### The question

In the Academy's competition on diffraction, Fresnel sent in 1818 a memoir that treated light as a wave. Poisson, a judge who held light to be particles, worked its mathematics on a round screen and found a consequence he took for an absurdity: a bright spot at the centre of the screen's shadow. François Arago made the test with a screen 2 mm across, stuck to a glass plate with a little soft wax, and saw the spot (OPTICS, D11d.4). A prediction meant as a refutation became the wave theory's proof, and the memoir took the prize in 1819. What intensity does the theory put at the centre, and how far does it run from the open wave's?

### The calculator's answer

Behind a hole of radius a in a screen, lit by a plane wave, the field on the axis at a distance z is, exactly, U_hole = 1 − (z/R) e^(ik(R − z)), with R = √(z² + a²) and 1 the open wave. A disc is the screen with that hole taken away (Babinet): U_disc = 1 − U_hole = (z/R) e^(ik(R − z)). Its intensity is

  I/I₀ = z² / (z² + a²),

which is 0.999999 for a = 1 mm and z = 1 m, and does not depend on the wavelength. Off the axis Fresnel's integral gives the intensity at a distance ρ from it. The ray model gives zero everywhere inside the disc's geometric shadow, ρ < a. The Fresnel number a²/(λ z) is 1.697 for light of 589.3 nm (chosen: Arago's light and distance are unread, docs/project/sources/TO_READ.md); the disc's radius spans 1.697 of Fresnel's zones.

### In the scene

One wave bench, "Arago's disc", with one experiment, "Disc of 2 mm": a round disc of radius 1 mm, light of 589.3 nm, a screen 1 m behind it reaching 1.5 mm from the axis. The pattern is steady (A11.82); the clock of 2 ms gives the scene its stop. The wave's curve is drawn with the ray model's sharp shadow dashed.

### Look

At t = 0 s, the wave's curve starts at 1 on the axis and falls over the first 0.2 mm, then rises and falls again in rings, while the ray model's dashed line lies at zero out to the disc's edge at 1 mm.

At t = 0.002 s, the scene stops. On the axis Fresnel's integral gives 1 ± 3 × 10⁻⁵ and the closed form 0.999999 ± 1 × 10⁻¹⁶: the ranges overlap. The ray model gives 0 ± 0. At the shadow's edge, ρ = 1 mm, the integral gives 0.2984 ± 0.0001. No evidence row stands here: Arago's observation is a bright spot, a statement with no intensity in it, and the only figure of OPTICS for this experiment is the disc's 2 mm.

### What it shows

A theory of rays says the centre of a shadow is dark, and an experiment says otherwise: a test the particle picture failed. The spot is as bright as the open wave because every point of the disc's rim sends light to the axis with the same phase.

### Try

Click the plot to place the probe. It reads 1 on the axis, 0.540986 at 0.1 mm, 0.0301881 at 0.2 mm, 0.13592 at 0.3 mm and 0.0412462 at 0.5 mm. Add a disc of radius 2 mm on the same bench with a screen reaching 1.5 mm: the call is refused, since J0's argument k a ρ/z would pass 25 and the pattern would not be summed (A11.83).

### Build it yourself

```python
from simulation.presets.tier11d_bench import m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Arago's disc")
scene.add_disc("Arago's disc", "Disc of 2 mm", m("1e-3"), m("589.3e-9"), m("1"), m("1.5e-3"))
```

### Sources

A. Fresnel, *Mémoire sur la diffraction de la lumière*, Note I, section 7, *Œuvres* vol. 1 (1866), p. 369, and F. Arago's report, *Ann. chim. phys.* 11, 5 (1819) (OPTICS, D11d.4). M. Born and E. Wolf, *Principles of Optics*, 7th ed., ch. 8. MIT 8.03 (Lewin), Fall 2004, Lecture 21.
