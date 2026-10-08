**The question.** The Moon's orbit is an ellipse whose long axis turns: its perigee comes round about three degrees later each revolution. In the *Principia* (1687), Book I, Proposition 45, Newton asked what law of force would turn an apse by a given angle, and answered for orbits close to a circle. His second corollary reads the Moon's three degrees backwards into a law of force, and then asks how much of the turn the Sun's pull explains. What does each of his two forces do to an orbit run step by step?

**The calculator's answer.** In a pull F₀ (a/r)ⁿ a nearly circular orbit swings in r at ω_r and goes round at ω_φ, with ω_r/ω_φ = √(3 − n) (see [Orbits in other universes](preset:INVERSE_CUBE_UNIVERSE)). From one perigee to the next it goes round 360°/√(3 − n). Newton's text, in Motte's translation: an apse that advances three degrees a revolution makes this angle 363°, so 3 − n = (360/363)² and n = 2.0164606. He prints the force "inversely as A^(2 4/243)", 2 + 4/243 = 2.0164609, "very nearly". Run forward, n = 2 + 4/243 turns the apse

360° (√(243/239) − 1) = 3.00005° a revolution.

For the Sun he takes a force of the form k/r² − c r, the Earth's inverse square less the Sun's pull along the radius, the latter 1/357.45 of the former at the Moon's mean distance (ε = c a³/k = 1/357.45). His rule for a force (b Aᵐ − c Aⁿ)/A³ gives a turn from perigee to perigee of 360° √((1 − ε)/(1 − 4ε)), here 1.52457° = 1°31′28.4″ a revolution. Newton prints 1°31′28″ and concludes that "the apsis of the moon is about twice as swift": the Sun's first-order pull explains half the motion he set out to explain.

The register's figure "3°3′ a revolution" is corrected here to Newton's three degrees (`docs/sources/TO_READ.md`, D10.14): (360/363)² reproduces his 4/243 to the seventh digit, where 363°3′ gives n = 2.01673.

**In the scene.** Three bodies of 1 kg about a fixed centre pulling 1 N at 1 m, in units where a circular orbit at 1 m goes round once in 2π s. Each starts at r = 1 m moving out at 0.01 m/s and round at the circular rate, an orbit 1% from a circle: **Inverse square**, the catalogue's "central power" with n = 2; **Newton's 2 4/243**, the same with n = 2.0164609; **Inverse square less the Sun's share**, a typed system, T = ½ m (ṙ² + r² φ̇²) and U = −k/r − ε k r²/(2a³), whose slope is k/r² − ε k r/a³ with ε = 100/35745. Each is stepped by RK4 every 0.02 s to 120 s, about 19 revolutions. The apse turn is read from the run: φ at each least r, located by a parabola through three logged steps, the mean step from one to the next, less 360°.

**Look.**

*t = 0.* Each body at (1, 0) m. H = −0.49995 J for the inverse square.

*t = 120 s.* The inverse square's perigee has turned −4.0 × 10⁻⁷ degrees a revolution: closed, within the reading's own error. Newton's r^-(2 4/243) has turned 3.00013° a revolution, against the near-circle theory's 3.00005°; the difference is the orbit's own eccentricity, 0.01, entering at second order. The inverse square less the Sun's share has turned 1.52496° a revolution, 1°31′29.9″, against the theory's 1°31′28.4″ and Newton's printed 1°31′28″.

The Evidence panel sets each run beside Newton's figure. Newton gives his figures without an uncertainty, so each comparison is undecided (A0.40).

**What it shows.** Newton's arithmetic holds: the exponent he printed turns the apse by three degrees, and the Sun's pull, as he modelled it, turns it by half that. The missing half stayed a problem for sixty years. Clairaut in 1749 found that the second-order terms of the Sun's pull, which Newton's corollary leaves out, supply nearly all of it, and Newton's law kept its inverse square. The run shows why a small change in the exponent is so visible: 4/243 of a power, 1.6%, turns the orbit 3° every revolution, a full turn in 120 revolutions, about nine years of the Moon's.

**Try.** Start each body 5% from a circle (0.05 m/s outward) and watch the turn per revolution move away from the near-circle formula. Set n to 2.1: the apse turns 19.473° a revolution. Set ε to 4/357.45: the turn grows faster than ε, as √((1 − ε)/(1 − 4ε)) does.

**Build it yourself.**

```python
kilogram = decimal("1", Dimension(mass=1))
newton = decimal("1", Dimension(mass=1, length=1, time=-2))
units = {"pull": newton, "scale": decimal("1", METRE), "mass": kilogram}
rate = DIMENSIONLESS / SECOND
scene.set_step_size(decimal("0.02", SECOND))
for name, exponent in (("Inverse square", 2.0), ("Newton's 2 4/243", 2.0 + 4.0 / 243.0)):
    start = ([decimal("1", METRE), 0.0 * DIMENSIONLESS],
             [decimal("0.01", METRE_PER_SECOND), decimal("1", rate)])
    scene.add_lagrangian_system(name, "central power", start, {**units, "exponent": exponent})
    scene.set_system_integrator(name, "rk4")
share = decimal("100", DIMENSIONLESS) / decimal("35745", DIMENSIONLESS)
scene.add_typed_system(
    "Inverse square less the Sun's share",
    [("r", METRE), ("phi", DIMENSIONLESS)],
    {**units, "share": share},
    "0.5*mass*(r_dot^2 + r^2*phi_dot^2)",
    "-pull*scale^2/r - share*pull*r^2/(2*scale)",
    ([decimal("1", METRE), 0.0 * DIMENSIONLESS],
     [decimal("0.01", METRE_PER_SECOND), decimal("0.998600223278014", rate)]),
)
scene.set_system_integrator("Inverse square less the Sun's share", "rk4")
scene.stop_at_time(decimal("120", SECOND))
```

**Sources.** I. Newton, *Philosophiae Naturalis Principia Mathematica* (London, 1687), Book I, Section IX, Prop. 45, Cor. 2, read in A. Motte's translation as printed in New York, 1846 (D10.14); A. C. Clairaut, "Du système du monde dans les principes de la gravitation universelle", *Hist. Acad. Roy. Sci.* (1745, printed 1749), cited from secondary accounts and unread; S. Chandrasekhar, *Newton's Principia for the Common Reader* (1995), on Prop. 45.
