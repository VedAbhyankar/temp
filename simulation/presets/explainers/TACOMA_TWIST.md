### The question

On 7 November 1940 the Tacoma Narrows bridge twisted itself apart in a wind of about 19 m/s. Textbooks long told it as resonance: the wind's vortices beating at the deck's own frequency. Farquharson, who was on the bridge, timed the twist with a stopwatch at 12 cycles a minute, 0.2 Hz. Can a steady wind drive a twist at 0.2 Hz by resonance, and if it cannot, what did?

### The calculator's answer

The twisting mode is an oscillator of its own frequency ω₀ = 2π × 0.2 rad/s. A force at another frequency Ω, starting from rest, gives a steady swing of F₀/(m(ω₀² − Ω²)) plus a transient at ω₀. Vortices shed at 1 Hz, five times the mode's frequency, reach the deck at Ω = 5ω₀, and the steady swing is F₀/k × 1/(1 − 25) = −1/24 of the static twist: the deck barely follows. A wind that pushes in step with the deck's own twisting rate acts as a damping below zero. Then

  x(t) = A e^(σt) cos(ω_d t + φ),  σ = (c_w − c)/(2m),

growing at the mode's own frequency whatever the wind's rhythm. That is flutter: the motion makes the force that feeds it. Billah and Scanlan (1991) set the record straight: the collapse was this self-excitation, and resonance with the vortices played no part.

### In the scene

Three copies of the twisting mode, each a body of 1000 kg (chosen) standing for the deck's edge, on a spring of 1579.14 N/m (0.2 Hz) and a dashpot of 12.566 kg/s, half a percent of critical (chosen). "Vortices at 1 Hz" starts at rest, driven by 100 N at 2π rad/s: its static twist would be 100/1579.14 = 63.3 mm. "Wind in step" starts 1 cm aside, with a wind dashpot of −50 kg/s, source "wind" (chosen): σ = (50 − 12.566)/2000 = 0.0187 s⁻¹. "Damped" has the same wind and eight times the damping, 100.5 kg/s: σ = −0.0253 s⁻¹. Stepped every 10 ms by velocity Verlet, each checked against its closed form at every step (A9.25).

### Look


At t = 0.5 s. The driven deck is at 4.760 mm, the closed form's 4.758 mm: the steady 1 Hz swing of 2.638 mm and the transient at 0.2 Hz together.

At t = 5 s. The wind-fed deck is back at 10.98 mm after one full period of 5 s; the damped deck at 8.81 mm.

At t = 20 s. The wind-fed deck is at 14.54 mm, its closed form 14.5409 mm, after four periods: e^(0.0187 × 20) = 1.45 times its start. The damped deck is at 6.03 mm.

At t = 40 s. The wind-fed deck reaches 21.14 mm and keeps growing; the damped deck has fallen to 3.64 mm.

### Evidence

The mode's frequency, 0.2 Hz from its spring and mass, beside Farquharson's 12 cycles a minute: undecided, since a stopwatch timing comes with no stated uncertainty (A0.40). The comparison that matters is the kind of growth: the wind-fed twist grows by a fixed factor each period, as the film shows the twist growing, and the vortex-driven one stays small.

### What it shows

Resonance needs a drive at the structure's own frequency, and the vortices of a steady wind come at their own. A damping below zero needs no rhythm at all: the structure picks its own frequency and grows. Engineers now test every long bridge's deck in a wind tunnel for the wind speed at which its aerodynamic damping turns below zero, and stiffen the deck against twisting.

### Try

Drive the first deck at 1.2566 rad/s, its own frequency: its swing grows linearly, by F₀/(2mω₀) = 39.8 mm a second, as true resonance does. Set the wind dashpot to −12.566 kg/s: the damping is zero, and the twist neither grows nor dies.

### Build it yourself


```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
mass, stiffness = decimal("1000", KILOGRAM), decimal("1579.14", STIFFNESS)
damping, still = decimal("12.566", DAMPING), 0.0 * METRE
forced = _deck(scene, "Vortices at 1 Hz", "1", mass, stiffness, damping, None, None, still)
scene.set_driving_force(
    forced.id,
    "Vortices",
    Vector2(decimal("100", NEWTON), 0.0 * NEWTON),
    decimal("6.283185", PER_SECOND),
)
_deck(
    scene,
    "Wind in step",
    "0",
    mass,
    stiffness,
    damping,
    decimal("50", DAMPING),
    "wind",
    decimal("0.01", METRE),
)
_deck(
    scene,
    "Damped",
    "-1",
    mass,
    stiffness,
    damping * 8.0,
    decimal("50", DAMPING),
    "wind",
    decimal("0.01", METRE),
)
scene.stop_at_time(decimal("40", SECOND))
```

`_deck` adds the body, its spring and its dashpot to a fixed point 1 m to its left, and the wind's dashpot of −c_w with its source named.

### Sources

F. B. Farquharson (1949), as cited by D. W. Olson, S. F. Wolf and J. M. Hook, "The Tacoma Narrows Bridge collapse", Physics Today 68(11), 64 (2015); K. Y. Billah and R. H. Scanlan, "Resonance, Tacoma Narrows bridge failure, and undergraduate physics textbooks", Am. J. Phys. 59, 118 (1991); MIT 8.03 (Walter Lewin), Lectures 3 and 4; MIT 18.03 (Arthur Mattuck), Lecture 14 and the course notes' Appendix B.
