# Tier 10 in the sandbox: one function for every motion

Up to Tier 9 every motion was written force by force: a rod's pull at each joint, a spring's at each end. Tier 10 writes a system as its coordinates and one function, L = T − U, and the engine takes its equations of motion from L by dual numbers. This walkthrough takes the Tier 10 presets in the order that builds the ideas: the integrators that keep H, chaos and its measures, Noether's laws and a bent universe, Kepler's problem in Hamilton's form, coordinates that turn with the Earth, and the three bodies of Lagrange. At each moment it sets the number the sandbox prints beside the number worked from the formula. The physics is argued in `docs/tier_notes/tier10.md`; the hardest parts, run line by line, are on the guide page `docs/guide/tier10_least_action.html`.

**Terms.** The walkthroughs' fixed terms are defined in `docs/walkthrough/tier0.md`. Tier 10 adds these. *A system* is a set of generalized coordinates q with their places, masses and potential, from the catalogue. *Its momentum* p = ∂L/∂q̇, which for a coordinate that turns with the ground holds the ground's motion. *H* is the Legendre transform of L, Jacobi's integral in turning coordinates. *A section* is a surface q_i = c of a system's states; *a mark* is a point where the run crosses it. *A twin* is a copy of a system started a set offset away.

**Where the systems are shown.** A scene that holds a system in generalized coordinates shows the phase view, four panels of the preset's focus system: top left, the system drawn by its places with its trace, its H and drift, its twins' separation and its laws from the Laws table; top right, the phase portrait of its first coordinate, the run's path over H's contours, the run's own level drawn darker; bottom left, its section's marks in the next coordinate and its momentum, shaded blue to red by the run's energy; bottom right, the path through (q₁, q₂, p₁) in three dimensions, the section's marks red where the path pierces their plane, turned by dragging with the mouse. `python tools/run_preset.py KEY` prints every number the view draws.

**The path.**

1. Integrators and H: [Three integrators, one pendulum](preset:HAMILTONIAN_KEPT), [A cloud of states keeps its area](preset:LIOUVILLE_BLOB)
2. Chaos measured: [Twin double pendulums part](preset:DOUBLE_PENDULUM_TWINS), [Chaos measured on Poincaré's sections](preset:DOUBLE_PENDULUM_SECTIONS)
3. Coordinates of your choosing: [The quickest way down](preset:BRACHISTOCHRONE_RACE), [A bead climbs a spinning hoop](preset:BEAD_ON_A_SPINNING_HOOP)
4. Symmetry and a bent universe: [Orbits in other universes](preset:INVERSE_CUBE_UNIVERSE), [A broken symmetry loses its law](preset:NOETHER_WITH_A_BENT_LAW)
5. Hamilton's form for a planet: [The Earth's orbit in Hamilton's form](preset:KEPLER_IN_HAMILTONS_FORM)
6. The turning Earth: [Foucault's pendulum in the Panthéon](preset:FOUCAULT_PANTHEON)
7. Three bodies: [The Sun, Jupiter and the Trojans](preset:LAGRANGE_POINTS)
8. The limit: two charged pith balls

## 1. Integrators and H

Load **Three integrators, one pendulum**. Three 1 m pendulums let go at 60°, stepped every 0.05 s by forward Euler, RK4 and Störmer–Verlet. Play to 100 s and read each H in the top-left panel: Euler's has climbed past the top, RK4's drifts steadily down, Verlet's swings in a band of 0.56% that does not grow. Then load **A cloud of states keeps its area**: the phase portrait draws a loop of 64 states about the release; under Verlet it shears into a thin curl and keeps its area, under Euler it swells. Both come from one fact, the symmetric Hessian of H (the lesson, "Phase space and the Hamiltonian").

## 2. Chaos measured

Load **Twin double pendulums part**: at 10 s the twins are 3.77 × 10⁻⁴ apart, at 15 s 1.04, the horizon; λ = ln(30 784)/8 = 1.29 s⁻¹ from 2 s to 10 s. Then load **Chaos measured on Poincaré's sections**. Two double pendulums, from 10° and from 120°, each with a twin and a section at θ₁ = 0 crossed rightward. Play to 40 s, about two minutes. The bottom-left panel shows the chaotic pendulum's 17 marks spread over the whole circle of θ₂ and p₂ from −5.12 to 8.08 kg m²/s. The regular pendulum's 15 marks, which `run_preset.py` prints, keep within 0.071 rad of θ₂ = 0, p₂ between 0.803 and 0.922, one small loop. Its twin is 4.65 × 10⁻⁹ away at 40 s; the chaotic twin is 75.3 away. Drag the 3D panel: the red marks lie on the plane θ₁ = 0, the blue path threading them. Each mark's window, under 1.3 × 10⁻⁸ s, is printed beside it.

## 3. Coordinates of your choosing

Load **The quickest way down**: the bead on the cycloid reaches the bottom at 0.708883 s, the bead on the straight wire at 0.840351 s, though the wire is shorter. Load **A bead climbs a spinning hoop**: below 4.43175 rad/s the bead swings about the bottom; at 6 rad/s it settles to swing about 56.937°. The hoop's turning is a given function of time inside the places, and the Laws table shows Jacobi's integral kept while the bead's energy T + U is not: the motor works on it.

## 4. Symmetry and a bent universe

Load **Orbits in other universes** for r⁻², r⁻²·¹ and r⁻³ side by side. Then load **A broken symmetry loses its law**. The scene bends gravitation's power to 3 before the run (the Universe tab shows A5.3 bent). At t = 0 the top-left panel already lists the laws: the energy function and p_φ "kept", promised by L's form; the eccentricity vector unpromised, "(A5.3 bent)". Play: at 5 s r = 1.22577 m and the eccentricity vector reads 0.1871 at 97.97°, its law now "changes, as L allows"; at 15 s r = 2.35 m, the vector 0.5806 at −65.36°, while p_φ still reads 1.01 and h holds within 10⁻¹³ J. Unbend A5.3 in the Universe tab and reset: every law is kept and the vector stays at 0.0201 and 0°.

## 5. Hamilton's form for a planet

Load **The Earth's orbit in Hamilton's form**. Two Earths from the J2000 mean elements, stepped every 4 days for 50 years, by the implicit midpoint rule (each step proven by Krawczyk's test) and by RK4. The phase portrait in (r, p_r) is a closed loop. After 25 years the midpoint rule's H is within 1.3 × 10⁻⁶ J of −443 562 776.132 J and RK4's has climbed 0.842 J. The perihelion, read as the eccentricity vector's angle, tells the other half: the midpoint rule's turns 3.554° in 25 years by its own error, RK4's 0.0017°. Set the step to one day: the midpoint rule's turning falls sixteen-fold.

## 6. The turning Earth

Load **Foucault's pendulum in the Panthéon**. The Environment shows the Earth turning, the origin's plumb line at 48.8462° N (A5.30), the sphere's origin at the geocentric 48.748068° whose plumb line points there (A10.12). The pendulum, 28 kg on 67 m, is let go at rest 3 m east. At 8.2 s it is at the far end, x = −3.00001 m, z = −0.227919 m: it swings through the point the plumb line marks, 0.1148 m south of the point below the pivot. At 16.4, 32.9, 49.3 and 65.7 s it is back near x = 3 m with z = −0.0027093, −0.0054257, −0.0081149 and −0.0108153 m: the plane turns clockwise at 11.317° an hour. The sine law at the stated latitude says 11.3251°, and Airy's ellipse takes 0.0752%: 11.3166°. The momentum conjugate to x reads 8577.3 kg m/s with the bob at rest: the ground's motion, 306.33 m/s. Try `set_planet("earth")` with the pendulum in the scene: the scene refuses it, since it stands on a turning ground.

## 7. Three bodies

Load **The Sun, Jupiter and the Trojans**. Three bodies in axes turning with the Sun and Jupiter, stepped at 1/200 of Jupiter's 11.86-year orbit for 474.5 years. The body at L4 stays at 60.0000°. The tadpole from 80° swings between 44.455° and 80.244° in about 150 years. The body 2% farther out falls behind on a horseshoe and passes within 0.0305 a of Jupiter at 216 years. The Evidence tab sets three predictions beside JPL's 10 633 numbered Trojans: the point at 60° against the L4 cloud's mean lead, 63.266° ± 0.149°, disagrees at 22σ; the run's tadpole, 64.281°, at 6.8σ; the restricted problem's mirror, as many behind as ahead, against 6697 to 3936, at 20.5σ. The explainer says what each disagreement shows.

## 8. The limit: two charged pith balls

Two 1 g balls on 0.5 m threads, each given 50 nC, would hang 0.13139 m apart, each thread at 7.5499°. No U(q, t) of Tier 10 holds charge, and the one equilibrium the engine proves hangs both threads straight down; a magnetic push, which bends opposite velocities opposite ways, has no U(q, t) at all. `tests/test_tier10_charged_pith_balls.py` records the failure. Tier 11a adds charge.

Next: Tier 11a, charges and their fields, whose walkthrough is still to be written.
