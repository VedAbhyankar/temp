**The question.** Millikan held charged drops of oil still between two plates, the electric push balancing the weight. What does the balance tell about the charge?

**The calculator's answer.** A drop of mass m carrying q hangs still when q E = m g. The drop here has a radius of 1 μm and a density of 900 kg/m³, chosen: m = (4/3) π r³ ρ = 3.7699 × 10⁻¹⁵ kg. It carries 3 e. In the Earth's pull below the origin, g = G M/R² = 9.82022 m/s², so E = m g/(3 e) = **7.70226 × 10⁴ V/m**. Millikan found the charges of his drops to be whole multiples of one charge: e = (4.774 ± 0.009) × 10⁻¹⁰ esu (1913), (1.59244 ± 0.00300) × 10⁻¹⁹ C at 1 C = 2 997 924 580 esu.

**In the scene.** A flat scene in the Earth's pull (`set_planet("earth")`), stepped every 0.01 s. The **Oil drop, 3 e** starts at rest at the origin between the **Plates**, whose field is E = m g/(3 e) upward. The run stops at 1 s.

**Look.**

*t = 0.* The electric force reads 3.70213 × 10⁻¹⁴ N upward, the drop's weight to its range.

*t = 1.* The drop is at the origin, its velocity (0, 0 ± 5.3 × 10⁻⁹) m/s: held.

**What it shows.** The balance weighs a charge. Millikan's drops fell freely and then rose in the field, each at a terminal speed set by Stokes's drag, and the two speeds gave the charge. Beside the SI's exact e = 1.602176634 × 10⁻¹⁹ C, his figure lies 5.621σ low: it disagrees. His ± 0.009 × 10⁻¹⁰ esu is a limit of uncertainty (p. 143), so its σ is a/√3. The viscosity of air he used was too low; X-ray measurements of the 1930s raised e. Drag on a charged drop is Tier 9's, and a body held by the charges' step takes none here (A11.15).

**Try.** Change the drop's charge to 2 e: it falls, the net force m g/3 downward, 1.0 m in the first 0.78 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_planet("earth")
drop = scene.add_body("Oil drop, 3 e", _place("0", "0"), _speed("0", "0"), DROP_MASS)
scene.set_charge(drop.id, DROP_CHARGE)
g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)  # the pull at the ground below the origin
scene.add_uniform_electric_field(
    "Plates", Vector2(decimal("0", VOLT_PER_METRE), DROP_MASS * g / DROP_CHARGE)
)
scene.stop_at_time(decimal("1", SECOND))
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
