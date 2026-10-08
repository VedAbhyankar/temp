### The question

Take a pendulum, a 1 kg bob on a 1 m rod in the Earth's real pull, and start it from a whole loop of states at once: 64 states round an ellipse in the plane of θ and its momentum p, centred on a release at rest at 60°, 0.2 rad wide in θ and 0.6 J s in p. Step every state by one integrator. What happens to the area the loop encloses?

### The calculator's answer

Liouville's theorem: Hamilton's flow keeps area in phase space. Its velocity field (∂H/∂p, −∂H/∂q) has divergence ∂²H/∂q∂p − ∂²H/∂p∂q = 0, because the mixed second derivatives of one function are equal. So the exact motion carries the loop into a sheared, stretched shape of the same area, π × 0.2 × 0.6 = 0.37699 J s. A symplectic step keeps area exactly as well: its Jacobian has determinant 1. Forward Euler's Jacobian for a swing near the bottom has determinant 1 + (ω h)², so it multiplies area by that each step; at ω h = 0.1 that is 1.01, and 2.70 times in 100 steps for a small swing.

### In the scene

Two copies of the catalogue's pendulum, Verlet and Euler, let go at 60°, each stepped every 0.0319 s (ω h = 0.0999, with ω = √(g/ℓ) = 3.13372 rad/s) by its integrator. About each, a phase cloud of 64 states, stepped by the same integrator (A10.19). A cloud's area is the loop integral of p dq round its polygon; its estimate is Richardson's, from the polygon of every other point. The scene stops at 3.19 s, 100 steps, one and a half swings.

### Look

At t = 0 s, both clouds enclose 0.376386 ± 0.0006 J s: the 64-sided polygon's area, 0.16% below the ellipse's, inside its estimate.

At t = 0.319 s, ten steps. Verlet's cloud: 0.376385 J s. Euler's: 0.398759 J s, up 5.9%; its pendulum's H has risen 0.387 J.

At t = 1.595 s, fifty steps. Verlet's cloud: 0.376369 J s, inside its estimate of its start, though the flow has carried its points round at different rates, the far side of the swing slower. Euler's: 0.522252 J s, up 39%.

At t = 3.19 s, a hundred steps. Verlet's cloud encloses 0.376347 ± 0.00064 J s, 3.8 × 10⁻⁵ from its start, a sixteenth of its estimate, and the check of the step's Jacobian finds it symplectic. Euler's encloses 0.699290 ± 0.0012 J s, 1.858 times its start, and its pendulum's H has risen 5.59 J, from −4.910 J to +0.680 J.

### What it shows

Phase space is an incompressible fluid under Hamilton's flow, and a symplectic step is an incompressible map: it shears a cloud of states but keeps its area, and that is the root of its kept band of H (HAMILTONIAN_KEPT). Forward Euler's map expands area every step. A 60° swing spends time where cos θ is small, so its stretch per step averages less than a small swing's: 1.858 in 100 steps, a rate of 1.0062 a step, beside 1.01 for a swing near the bottom. The same incompressibility, run backward, is why a cloud of states cannot be squeezed onto one: a crowd of states cannot shrink its volume in phase space, which Tier 12's statistical mechanics builds on.

### Try

Shrink the cloud to 0.01 rad and 0.03 J s about a release at 1°: Euler's area ratio after 100 steps approaches 1.01¹⁰⁰ = 2.70. Swap Verlet for RK4: the area falls a little each step, the error growing with the time.

### Build it yourself

```python
scene.set_step_size(decimal("0.0319", SECOND))
start = ([Quantity(math.radians(60.0))], [0.0 * (DIMENSIONLESS / SECOND)])
for name, method in (("Verlet", "stormer-verlet"), ("Euler", "forward-euler")):
    scene.add_lagrangian_system(name, "pendulum", start)
    scene.set_system_integrator(name, method)
    scene.add_phase_cloud(f"{name}'s cloud", name, 0.2, 0.6, 64)
scene.stop_at_time(decimal("3.19", SECOND))
```

### Sources

L. Susskind, *Classical Mechanics* (Stanford, Fall 2011), Lec. 7, the flow in phase space and Liouville's theorem; L. D. Landau and E. M. Lifshitz, *Mechanics*, §46; E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed., ch. VI.
