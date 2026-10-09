**The question.** In October 1820 Biot and Savart set a magnetic needle near a long straight wire and timed its oscillations at several distances: the force on a pole fell as the reciprocal of the distance, at right angles to the wire. What does the Biot–Savart law give at seven distances from a wire, and how long must the wire be to deserve the word long?

**The calculator's answer.** The law sums the fields of the wire's elements (A11.9): B = (μ₀ I/4π d)(sin α₂ − sin α₁) at the distance d from a straight wire whose ends are seen at angles α₁ and α₂ from the perpendicular. For a wire of length L seen from its middle sin α = (L/2)/√(d² + (L/2)²), so B d = (μ₀ I/2π)(L/2)/√(d² + (L/2)²), and B d tends to μ₀ I/2π as d/L falls to zero. For I = 10 A that is 2.00000 × 10⁻⁶ T m (with CODATA 2018's μ₀, 2.0000000011 × 10⁻⁶ T m). A wire of L = 200 m falls short of it by (d/100)²/2: 5 × 10⁻⁹ at 1 cm and 2.0 × 10⁻⁵ at 0.64 m. A wire of 1 m falls short by 1 − 1/√(1 + (2d/L)²): 0.02% at 1 cm, 4.8% at 16 cm and 38.4% at 0.64 m. B is along circles about the wire.

**In the scene.** A scene in space (A11.7). The **Long wire, 10 A** runs along z from −100 m to 100 m, 1 mm thick. Seven bodies, **Probe at 0.01 m** to **Probe at 0.64 m**, at rest on the x axis at 0.01, 0.02, 0.04, 0.08, 0.16, 0.32 and 0.64 m: each doubles the distance of the one before, 64-fold in all. The sandbox reads B at each (scene.magnetic_field_at), and the field layers draw the same field over the plane.

**Look.**

*t = 0.* B at the probes, along +y: 2.00000 × 10⁻⁴ T at 0.01 m, 1.0000 × 10⁻⁴ T at 0.02 m, 5.0000 × 10⁻⁵ T at 0.04 m, 2.5000 × 10⁻⁵ T at 0.08 m, 1.2500 × 10⁻⁵ T at 0.16 m, 6.24997 × 10⁻⁶ T at 0.32 m and 3.12494 × 10⁻⁶ T at 0.64 m, each with a range below 10⁻¹³ T. Multiplied by d: 1.99999999 × 10⁻⁶, 1.99999996 × 10⁻⁶, 1.99999984 × 10⁻⁶, 1.99999936 × 10⁻⁶, 1.99999744 × 10⁻⁶, 1.99998976 × 10⁻⁶ and 1.99995904 × 10⁻⁶ T m: constant to 2.0 × 10⁻⁵ over the 64-fold span, and the departure is the one the length of the wire predicts.

*t = 0.1.* Nothing has moved; the field is that of the sources where they are now (A11.8).

**What it shows.** B d is the same at every distance for a wire long beside d, which is Biot and Savart's 1/d. Their paper gives the finding; no table of figures has been traced to its page, so the register holds the statement and no number (D11a.8). The law for one element, B ∝ I dl × r̂/r², is what the sum over a long wire must equal; the wire's length is a number, and a reading of 1/d is a reading at distances the wire is long beside. The same readings from a wire of 1 m, with the ends coming into view, give B d at 0.9998, 0.9992, 0.9968, 0.9874, 0.9524, 0.8423 and 0.6156 of μ₀ I/2π.

**Try.** Take the wire away (remove_source) and add a segment from z = −0.5 m to 0.5 m: the ratios above appear, and 1/d fails past 8 cm. Make the wire 2 mm thick: the field outside is unchanged, for the law takes the current along the axis (A11.9). Bring a probe to 0.5 mm, inside the wire's 1 mm radius: the scene refuses the place (A11.9).

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.01", SECOND))
scene.add_wire("Long wire, 10 A", _place("0", "0", "-100"), _place("0", "0", "100"),
               decimal("10", AMPERE), decimal("0.001", M))  # fmt: skip
for d in ("0.01", "0.02", "0.04", "0.08", "0.16", "0.32", "0.64"):
    scene.add_body(f"Probe at {d} m", _place(d, "0", "0"), _speed("0", "0", "0"),
                   decimal("0.001", KILOGRAM))  # fmt: skip
scene.stop_at_time(decimal("0.1", SECOND))
```

**Sources.** J.-B. Biot and F. Savart, read to the Académie des sciences on 30 October 1820, *Annales de chimie et de physique* 15, 222 (1820); the finding as the histories give it, the figures not traced (D11a.8). MIT 8.02, Walter Lewin, Spring 2002: Lecture 14 (the Biot–Savart law). E. M. Purcell and D. J. Morin, *Electricity and Magnetism*, 3rd ed., ch. 6.
