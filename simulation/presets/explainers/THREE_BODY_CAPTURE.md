### The question

FLYBY_CANNOT_CAPTURE shows that the Earth alone cannot keep a body that arrives from far away. Can the Earth and the Moon together?

### The calculator's answer

Yes, when the visitor passes close to the Moon at the right moment. With three bodies the visitor's two-body energy about the Earth, ε = v·v/2 − μ/|r|, is no longer conserved: the Moon's pull does work on the visitor, and the total energy of the three is what stays fixed. Far from the Moon, the visitor's energy m ε and the Earth–Moon pair's energy μ_EM ε_EM (μ_EM the pair's reduced mass, 7.2565 × 10²² kg) trade between themselves, their sum changing by the visitor's energy of interaction with the Moon, −G M_Moon m/d, and by a term from the Earth's own motion about the pair's centre, −m (v − V)·u − ½ m |u|², with V the pair's centre's velocity and u = V − v_Earth, 12.4 m/s (the derivation is in the lesson). A pass just ahead of the Moon in its motion pulls the visitor backward and lowers its ε below zero: the visitor is left bound to the Earth, and the Earth–Moon pair is a little less bound than before (A5.51, A5.9).

The meeting is planned. The visitor's state at the meeting was chosen, 4000 km from the Moon's centre and moving at 1600 m/s relative to it, and the three bodies were run backward 20 days under velocity Verlet at the same 600 s step (the method is symmetric in time, so the run backward retraces the run forward); the scene starts from the state that run reached, each figure kept to seven digits. The three readings are osculating: the conic the Earth and the visitor alone would follow from that instant.

### In the scene

Stepped every 600 s under velocity Verlet, with gravitation between the three, the centre of mass at rest at the origin. The Earth and the Moon are given by their G M; the visitor is a body of 10²⁰ kg, about two fifths of Vesta's mass, heavy enough for its energy to show in the Moon's. It starts 1.54 × 10⁹ m from the Earth. The scene stops at 45 days, 3 888 000 s. Its 6480 steps of three bodies with the World's estimate take longer than a preset may (decision 6), so the run is saved and played from its file; `tools/run_preset.py THREE_BODY_CAPTURE --saved` prints its readings.

### Look

At the start, 1 541 090 km from the Earth: ε = 9968.05 J/kg, above zero, |e| = 1.01883: a hyperbola about the Earth, the speed far away √(2ε) = 141 m/s.

From day 0 to day 18 the Moon's pull moves ε between 7683 and 85 804 J/kg while the visitor falls in: the osculating conic changes, and e turns from (0.9698, 0.3124) to (1.1313, 0.3015).

At t = 1 728 000 s, day 20, the meeting: the visitor 4000.08 km from the Moon's centre, 1888 km above its surface.

At day 21.67, 88 706 km past the Moon: ε = −899 015 ± 7100 J/kg, |e| = 0.702 ± 0.015, the verdict "bound". The eccentricity vector has turned to (−0.689, 0.132): the near point now lies on the far side of the Earth.

At the stop, day 45, after one and a half turns: ε = −932 523 ± 23 000 J/kg, |e| = 0.688 ± 0.051, a = −μ/(2ε) = 213 700 km. Between the readings the Moon's pulls at each later pass move ε by a few thousand J/kg and turn e by a degree or so.

The trade, from the saved run: the visitor's energy changed by 10²⁰ kg × (−932 523 − 9968) J/kg = −9.42 × 10²⁵ J, and the Earth–Moon pair's ε_EM rose from −525 510 to −524 178 J/kg, 7.2565 × 10²² kg × 1332 J/kg = +9.67 × 10²⁵ J. The two differ by 2.36 × 10²⁴ J. The interaction with the Moon, −G M_Moon m/d, changed by −1.55 × 10²⁴ J (d from 1 909 720 km to 271 885 km), and the Earth's-motion term by −8.2 × 10²³ J; the four changes sum to −1 × 10²¹ J, the size of the terms of order m/M_Earth left out, inside the Moon's range of ±29 J/kg × μ_EM = ±2.1 × 10²⁴ J. The system's mechanical energy, −3.81324 × 10²⁸ J, holds its start within its range of 1.2 × 10²⁵ J. The lesson's figure plots the two changes against time.

### What it shows

A third body takes up the energy that a two-body orbit cannot shed. The capture needs a meeting placed and timed to within a few thousand kilometres; a visitor arriving at random passes the Moon too far away and leaves. The capture also lasts only while later passes leave ε below zero: in the three-body problem a capture from far away is in general temporary, and the time-reversed run, which leaves, is as lawful as this one. 2020 CD3, a rock a few metres across, was held by the Earth and the Moon in this way as a temporary satellite, and left in 2020 (Fedorets et al. 2020).

### Try

Make the visitor 1000 kg: its path is all but the same, captured as before, and the Moon's change of ε, 1.3 × 10⁻¹⁴ J/kg, lies far below the Moon's range: the energy is still traded, too little to read. Stop the run after the capture, reverse every velocity and run it again: the visitor retraces its path, meets the Moon and leaves, an escape as lawful as the capture.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(decimal("4.698120e5", METRE), decimal("-4.607405e6", METRE)),
    v=Vector2(decimal("12.409504", METRE_PER_SECOND), decimal("1.247936", METRE_PER_SECOND)),
    gm=EARTH_GM,
    radius=EARTH_RADIUS,
)
scene.add_body(
    "Moon",
    x=Vector2(decimal("-3.776163e7", METRE), decimal("3.766433e8", METRE)),
    v=Vector2(
        decimal("-1009.572976", METRE_PER_SECOND), decimal("-102.211158", METRE_PER_SECOND)
    ),
    gm=MOON_GM,
    radius=MOON_RADIUS,
)
scene.add_body(
    "Visitor",
    x=Vector2(decimal("-3.190656e8", METRE), decimal("-1.512207e9", METRE)),
    v=Vector2(decimal("494.562690", METRE_PER_SECOND), decimal("553.307464", METRE_PER_SECOND)),
    mass=decimal("1e20", KILOGRAM),
)
scene.stop_at_time(decimal("3888000", SECOND))
```

### Sources

J. Chazy, "Sur l'allure finale du mouvement dans le problème des trois corps", *Ann. Sci. École Norm. Sup.* 39, 29 (1922); C. D. Murray and S. F. Dermott, *Solar System Dynamics* (Cambridge, 1999), chapter 3 (the restricted three-body problem); G. Fedorets et al., "Establishing Earth's minimoon population through characterization of asteroid 2020 CD3", *Astron. J.* 160, 277 (2020); H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed., §3.9.
