### The question

The visitor of FLYBY_CANNOT_CAPTURE arrives again, from the same place at the same speed, but now through a thin medium, a gas filling the space round the Earth, that drags it back. Is it captured?

### The calculator's answer

Yes. The drag −b v does work −b v·v dt in every step, never positive, so the energy per kilogram falls at the rate dε/dt = −(b/m) v·v. With b/m = 10⁻⁶ per second and the visitor moving at 2 to 4 km/s near the Earth for a few days, it loses of the order of (b/m) ∫ v·v dt ≈ 10⁻⁶ s⁻¹ × 1.5 × 10¹² m²/s = 1.5 × 10⁶ J/kg, twice the 747 720 J/kg it arrives with. Once ε is below zero the two-body conic is an ellipse; the drag keeps acting, so the ellipse shrinks on (A9.3). The Earth here is the planet of `set_planet("earth")`, its real pull G M/r² toward its centre 6371 km below the origin, held fixed (A5.27).

### In the scene

The planet Earth; one visitor of 1000 kg at (−3 × 10⁸, 10⁸) m moving at (2000, 0) m/s, as in the flyby, with a linear drag of 0.001 kg/s. Stepped every 120 s under velocity Verlet; stops at 600 000 s. The drag is Tier 9's (A9.3), uniform over the whole plane: a medium with an edge, thin far out and thicker near the Earth, waits for a drag that depends on the place.

### Look

At the start, 318 300 km from the Earth's centre: ε = v·v/2 − G M/r = 747 720 J/kg, positive.

At t = 120 000 s, 77 638 km from the centre, near its closest: ε = 85 521 J/kg, still above zero; the heat so far 6.62205 × 10⁸ J.

At t = 180 000 s, 102 624 km out: ε = −669 377 J/kg, below zero: bound. Heat 1.4171 × 10⁹ J.

At the stop, t = 600 000 s, 336 850 km out at 406.8 m/s: ε = −1 100 600 J/kg. The heat reads 1.84829 × 10⁹ ± 4.4 × 10⁴ J, and the mechanical energy has fallen by the same, 6.33124 × 10¹⁰ − 6.14642 × 10¹⁰ J: the ledger is kept, every joule lost by the motion found as heat. Per kilogram, 747 720 + 1 100 600 = 1 848 320 J/kg, the heat over 1000 kg.

### What it shows

A loss to heat breaks the conservation that made the flyby leave: the conic is no longer fixed, and its energy can cross zero. The same medium that captures the visitor keeps taking energy from it after the capture, so its orbit decays: in a real gas the capture is lasting only if the gas thins or clears, as the capture of irregular moons in the gas round a young planet is proposed to have run (Pollack, Burns and Tauber 1979).

### Try

Halve the drag to 0.0005 kg/s: the pass loses about half as much, and whether ε crosses zero is read from the run. Double it to 0.002 kg/s: the visitor is captured sooner and sinks to the ground within 6 days.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("120", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
visitor = scene.add_body(
    "Visitor",
    x=Vector2(decimal("-3e8", METRE), decimal("1e8", METRE)),
    v=Vector2(decimal("2000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
)
scene.set_drag(visitor.id, decimal("0.001", KILOGRAM / SECOND))
scene.stop_at_time(decimal("600000", SECOND))
```

### Sources

J. B. Pollack, J. A. Burns and M. E. Tauber, "Gas drag in primordial circumplanetary envelopes: a mechanism for satellite capture", *Icarus* 37, 587 (1979); H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed., §1.5 (dissipation, Rayleigh's function) and §3.7 (the Kepler problem).
