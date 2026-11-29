"""Tier 15a: clocks in gravity, the weak-field metric of a static potential.

- metric.py: the potential of a fixed mass, the weak-field metric's two components, and the
  weak-field check (A15a.1, A15a.2).
- clocks.py: a clock's rate at rest, the first-order redshift with its truncation bound, and the
  proper time along a path (A15a.3, A15a.4).
- schwarzschild.py: the exact static form √(1 - r_s/r) beside the weak-field rate.
- assumptions.py: A15a.1 to A15a.4, those the engine enforces.

Derivation: docs/notes/tier_notes/tier15a.md.

Tier 15b: geodesics in the Schwarzschild metric, the equatorial timelike orbit and its perihelion.

- orbit.py: the orbit equation u'' + u = GM/L^2 + 3GM u^2/c^2 with u = 1/r as a function of φ,
  its first integral, the perihelion's initial state, and one Runge-Kutta step (A15b.1, A15b.2).
- perihelion.py: the perihelia of a run, the advance per orbit and per century, the closed form
  6πGM/(c^2 a(1-e^2)), and the step-doubling estimate of the integrator's error (A15b.4).
- assumptions.py: A15b.1 to A15b.4, those the engine enforces.

Derivation: docs/notes/tier_notes/tier15b.md.

Tier 15c: light. Null geodesics of the Schwarzschild metric and the deflection of a ray grazing the Sun.

- deflection.py: the null orbit d²u/dφ² + u = 3GM u²/c² integrated by Tier 15b's Runge-Kutta step,
  the deflection for an impact parameter b, the first-order closed form 4GM/(c² b), the second-order
  term, and Soldner's Newtonian value 2GM/(c² b) for a massive particle at speed c.
- shapiro.py: the Shapiro delay of a radar round trip past the Sun, integrated along the null geodesic and set
  against the chord between the endpoints in isotropic coordinates; the metric's PPN γ.

Derivation: docs/notes/tier_notes/tier15c.md.

Tier 15d: gravitational waves, the orbit-averaged inspiral of a binary by quadrupole radiation.

- inspiral.py: the Peters-Mathews period derivative dP_b/dt, its eccentricity factor f(e), the
  chirp mass, the masses from the timing's ω̇ and γ, and the propagated range (A15d.1, A15d.2).
- PSR B1913+16's measured masses, period, eccentricity, ω̇ and γ are in the record
  simulation/datasets/hulse_taylor.py (rule 3), which the presets and tests read.
- assumptions.py: A15d.1 and A15d.2, the assumptions this tier's formulas bring.

Derivation: docs/notes/tier_notes/tier15d.md.
"""
