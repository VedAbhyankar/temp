**The question.** A double pendulum let go from 10° and one let go from 120° obey the same L. How does a run tell order from chaos, with numbers a reader can check?

**The calculator's answer.** Two measures, each read from the run. The first is Poincaré's section: each time the upper rod passes straight down moving to the right, θ₁ = 0 (mod 2π) with θ̇₁ > 0, the run marks the lower rod's angle θ₂ and its momentum p₂. The motion keeps H, so the marks lie on one energy surface, and a section of a two-coordinate system at one energy is a plane. A regular motion keeps a second quantity besides H and its marks fall on a closed curve; a chaotic one keeps nothing more and its marks scatter over a region. The second measure is a twin, started 10⁻⁹ rad away in θ₁: in a regular motion the separation grows at most in proportion to the time; in a chaotic one as e^(λt), λ the largest Lyapunov exponent. Each crossing is placed on the step's interpolant of order five, and the distance to the cubic's root is its window (A10.14).

**In the scene.** Two catalogue double pendulums, 1 kg bobs on 1 m rods in the Earth's real pull: **Regular, from 10 degrees** and **Chaotic, from 120 degrees**, both rods at rest at that angle. Each is stepped by RK4 in substeps of 5 ms on a 10 ms clock, each has a twin 10⁻⁹ rad further round in θ₁, and each has a section `add_section(…, 0, 0.0, upward=True, period=2π)`. The scene stops at 40 s.

**Look.**

*t = 0.* H = −29.0131036577 J for the regular pendulum and 14.7303360011 J for the chaotic one, the zero of U at the pivot's height.

*t = 2 s.* The twins are 5.84 × 10⁻⁹ apart (regular) and 1.22 × 10⁻⁸ apart (chaotic). The regular pendulum's first mark: θ₂ = −0.0201353 rad, p₂ = 0.804637 kg m²/s, its window 2 × 10⁻¹¹ s.

*t = 5 s.* Twins 3.73 × 10⁻⁹ and 1.64 × 10⁻⁷ apart. The regular separation has shrunk again: it swings, bounded, with the two pendulums' slow drift of phase.

*t = 10 s.* Twins 4.53 × 10⁻⁹ and 3.84 × 10⁻⁴. The chaotic pair grew 31 357 times from 2 s to 10 s, ln(31 357)/8 s = 1.29 s⁻¹: λ read from the run, as in [Twin double pendulums part](preset:DOUBLE_PENDULUM_TWINS). Four regular marks so far: (θ₂, p₂) = (−0.0201, 0.8046), (−0.0126, 0.9219), (0.0301, 0.8066) and (−0.0710, 0.8526), four points of one small loop.

*t = 15 s.* The chaotic twins are 0.664 apart, the size of the motion: the horizon. The regular pair: 5.76 × 10⁻⁹.

*t = 20 s.* Chaotic twins 16.9 apart: the lower rods have turned different numbers of times. The chaotic section has six marks: (0.680, 8.08), (−0.859, 5.85), (1.015, 2.50), (−0.336, −4.50), (−0.964, −5.12) and (−2.510, −0.24), θ₂ read on its circle (1.015 rad is 13.581 rad less two turns): no curve joins them.

*t = 40 s.* 15 regular marks, every one within 0.071 rad of θ₂ = 0 and with p₂ between 0.803 and 0.922 kg m²/s, going round the same loop again; the twins 4.65 × 10⁻⁹ apart. 17 chaotic marks spread over the whole circle of θ₂, from −3.01 to 3.14 rad, and over p₂ from −5.12 to 8.08 kg m²/s; the twins 75.3 apart. RK4 keeps H to 9.4 × 10⁻¹⁰ J in the regular run and lets it fall by 3.4 × 10⁻⁴ J in the chaotic one: the step's error, as the twins' separation, grows fastest where the motion is chaotic. Each mark's window lies between 3 × 10⁻¹⁴ s and 1.3 × 10⁻⁸ s. The whole run takes about two minutes.

**What it shows.** Chaos is a property of a motion, measured from it, and the double pendulum has both kinds at different energies. The regular motion's marks lie on a closed curve: it keeps a second quantity, which no formula names, and its twins stay at their first distance. The chaotic motion's marks fill a region: nothing besides H confines them, and its twins part as e^(1.29 t). Sections show this in the plane the eye can read; the 3D panel of the view shows the same marks as dots where the path pierces the plane θ₁ = 0 in (θ₁, θ₂, p₁). Measured exponents of real double pendulums belong to their own arms: Shinbrot and co-workers' 7.5 ± 1.5 s⁻¹ (*Am. J. Phys.* 60, 491 (1992)) is for an apparatus whose moments of inertia are not printed, so no row sets it beside this run.

**Try.** Release from 60° and 60°, H = −14.73 J, between the two energies, and see whether its marks keep to a curve. Run to 200 s: the regular loop fills in, and the chaotic marks cover their region. Step at 2.5 ms: the regular marks move by less than their windows, the chaotic ones by everything after 15 s, though the region they fill stays the same.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.01", SECOND))
for name, degrees in (("Regular, from 10 degrees", 10.0), ("Chaotic, from 120 degrees", 120.0)):
    start = ([Quantity(math.radians(degrees))] * 2, [0.0 * (DIMENSIONLESS / SECOND)] * 2)
    scene.add_lagrangian_system(name, "double pendulum", start)
    scene.set_system_integrator(name, "rk4", decimal("0.005", SECOND))
    scene.add_twin(f"Twin of the {name.split(',')[0].lower()}", name, "theta_1", 1e-9)
    cut = f"Section, {name.split(',')[0].lower()}"
    scene.add_section(cut, name, 0, 0.0, upward=True, period=2.0 * math.pi)
scene.stop_at_time(decimal("40", SECOND))
```

**Sources.** H. Poincaré, *Les méthodes nouvelles de la mécanique céleste*, vol. 3 (1899), the surface of section; M. Hénon and C. Heiles, *Astron. J.* 69, 73 (1964); MIT 8.09 (Fall 2014), Chapter 7, chaos and Poincaré sections; J. R. Taylor, *Classical Mechanics* (2005), section 12.9; T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a double pendulum", *Am. J. Phys.* 60, 491 (1992).
