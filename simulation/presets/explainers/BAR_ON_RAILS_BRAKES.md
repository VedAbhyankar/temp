**The question.** A copper bar of 0.1 kg and 0.2 m slides on two rails through a field of 0.5 T, the circuit closed through 0.01 Ω. Launched at 2 m/s, how far does it go?

**The calculator's answer.** The bar's charges ride with it at v and feel q v × B: an EMF B ℓ v = 0.2 V at the start, a current B ℓ v/R = 20 A, and a push on the current −B² ℓ² v/R (A11.20). Newton's law m dv/dt = −(B² ℓ²/R) v gives v(t) = v₀ e^(−t/τ), τ = m R/(B² ℓ²) = 0.1 s. It coasts v₀ τ = 0.2 m in all, and the heat R I² adds to its whole kinetic energy, 0.2 J (A11.27).

**In the scene.** A flat scene, no planet. The bar is a body with a mass at the origin moving at 2 m/s along x; the rails brake it with −(B ℓ)² v/R, set for each step from the bar's speed at the step's start (A11.30). The scene steps every 0.1 ms and stops at 0.5 s.

**Look.**

*t = 0.1 s.* v = 0.736127 m/s against the calculator's 2/e = 0.735759 m/s; x = 0.126587 m against 0.126424 m. The heat 0.173047 J equals the work the brake took, and the account is kept.

*t = 0.2 s.* v = 0.270671 m/s; x = 0.173133 m against 0.172933 m.

*t = 0.5 s.* v = 0.0134557 m/s against 0.0134759 m/s; x = 0.198854 m of the 0.2 m it will coast. Heat 0.200091 J against the calculator's 0.199991 J: the run's one-step lag in the brake, h/τ = 10⁻³, shows as 0.05%.

**What it shows.** The linear eddy brake in its exact form: a push that grows with speed and vanishes at rest, so the bar never quite stops, and every joule it loses is heat.

**Try.** Halve the step: the gaps to the calculator shrink with it. Double the field: τ falls fourfold and the bar coasts 5 cm.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
bar = scene.add_body(
    "Bar",
    Vector2(0.0 * METRE, 0.0 * METRE),
    Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    decimal("0.1", KILOGRAM),
)
scene.add_bar_on_rails(
    "Rails", bar.id, decimal("0.2", METRE), decimal("0.5", TESLA), decimal("0.01", OHM)
)
scene.stop_at_time(decimal("0.5", SECOND))
```

**Sources.** MIT 8.02 Spring 2002 (W. Lewin), Lecture 17; Purcell and Morin, Electricity and Magnetism, ch. 7.
