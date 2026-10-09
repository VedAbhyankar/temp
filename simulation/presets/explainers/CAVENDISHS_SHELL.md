**The question.** A test charge sits inside a uniformly charged shell, halfway between the centre and the wall. What force does it feel?

**The calculator's answer.** None, when the force falls as 1/r². The shell's charge nearer the test charge pulls harder but there is less of it in the cone it subtends; under the inverse square the two match exactly, and the potential inside is k Q/R everywhere. For a force 1/r^(2+δ) the potential inside is k Q [(R + r)^(1−δ) − (R − r)^(1−δ)]/(2 R r (1 + δ)(1 − δ)), which is flat only when δ = 0. Cavendish found no charge on an inner sphere joined to a charged outer one: δ is small. Plimpton and Lawton's bound of 1936, |δ| < 2 × 10⁻⁹, would leave a field at R/2 of at most 0.197224 δ k Q/R² = **3.94 × 10⁻¹⁰ k Q/R²**.

**In the scene.** A flat scene stepped every 0.01 s. The **Shell, +1 μC**, of radius 0.1 m, is a fixed source at the origin. The **Test charge, +1 nC**, of 1 g, starts at rest at (0.05, 0) m. The run stops at 1 s.

**Look.**

*t = 0.* The test charge reads an electric force of (0, 0) N. The energy reads q k Q/R = 8.98755 × 10⁻⁵ J.

*t = 1.* The test charge is at (0.05, 0) m, at rest.

**What it shows.** No field inside a closed charged surface, the root of the Faraday cage. The evidence rows set δ = 0 beside the three bounds, each "allowed".

**Try.** Bend the exponent to 2.02: [A universe where the force falls as 1/r^2.02](preset:COULOMB_EXPONENT_BENT).

**Build it yourself.**

```python
_shell_scene(scene, None)
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
