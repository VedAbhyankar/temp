**The question.** In 1772 Lagrange found that three bodies can keep the shape of an equilateral triangle as they orbit. A small body 60° ahead of Jupiter on its orbit, or 60° behind, then keeps its place with the Sun and Jupiter. In 1906 Max Wolf, at Heidelberg, found the first asteroid there, (588) Achilles. Where do the points lie, what does a body near one do, and where are the ten thousand Trojans known today?

**The calculator's answer.** The restricted problem of three bodies: the Sun and Jupiter on circles about their barycentre, G M = 1.32712440041279 × 10²⁰ and 1.267127641 × 10¹⁷ m³/s² (DE440), a = 7.7834082 × 10¹¹ m apart (5.20288700 au, Standish), and a body too light to move them. In axes turning with them at Ω = √(G(M + m_J)/a³), one turn in 11.8623 years, the Sun sits at (−μa, 0) and Jupiter at ((1 − μ)a, 0), μ = m_J/(M + m_J) = 9.5388 × 10⁻⁴. The body's places are named in the turning axes (A10.12): T from the inertial places brings the centrifugal and Coriolis terms, and U has no t, so Jacobi's integral is kept (A10.5). The points are where U_eff = U − ½ m Ω² |y|² is stationary: L4 is proven by Krawczyk's test at 60° from Jupiter seen from the Sun, within 10⁻⁹ degree (`tests/test_tier10_frames.py`). L4 is stable for μ below 0.0385 (Routh): a body near it swings about it on a tadpole, its small swings taking T_J/√(27μ/4) = 147.8 years.

**In the scene.** Three catalogue "sun and jupiter" systems, each 1 kg, stepped by RK4 at 1/200 of Jupiter's year, 1.87172 × 10⁶ s: **At L4**, at rest in the turning axes at the point; **Tadpole, from 80 degrees**, at rest on Jupiter's circle 20° ahead of L4; **Near L4, 2% farther out**, at rest at L4's angle but 2% farther from the Sun. The scene stops after 40 of Jupiter's years, 474.5 years.

**Look.**

*t = 0.* At L4: (x, y) = (3.88427965 × 10¹¹, 6.74062923 × 10¹¹) m. Tadpole: 80° ahead of Jupiter. Near L4: at 60°, at 1.02 a.

*t = 474.5 years.* At L4: still at 60.0000°, at a from the Sun, its velocity in the turning axes 1.6 × 10⁻¹⁰ m/s, Jacobi's integral unchanged: the triangle holds. Tadpole: its lead over Jupiter has swung between 44.455° and 80.244°, its distance from the Sun between 0.9827 a and 1.0177 a; the least lead came at 73.4, 225.6 and 373.8 years, a swing of about 150 years against the small-swing 147.8; its mean lead over the run, 64.281°. Jacobi's integral drifted 1.2 × 10⁻⁵ J of 2.6 × 10⁸ J. Near L4, 2% out: a horseshoe. At rest 2% too far out it moves too slowly to keep up with the turning axes, so it drifts back: its lead 47.15° at 5 years, 21.0° at 20 years, then round the far side of the Sun, 118.6° at 50 years and −130.2° at 100. At 216.3 years it came within 0.1 a of Jupiter, and at its closest 0.0305 a; after that pass its run is untrustworthy, Richardson's estimate 1.3 × 10¹⁰ m and Jacobi's integral 1235 J off.

**The measured Trojans.** JPL's Small-Body Database lists 10 633 numbered Jupiter Trojans (retrieved 2026-10-07); at the epoch 2026 June 9, 6697 lie ahead of Jupiter and 3936 behind (`simulation/datasets/trojans.py`). The evidence rows:

- the point L4, 60°, beside the L4 cloud's mean lead, 63.266° ± 0.149° (the standard error from the cloud's 12.16° scatter): 22.0σ apart, disagrees;
- the run's tadpole, its mean lead 64.281°, beside the same: 6.8σ, disagrees;
- the restricted problem's mirror, as many at L5 as at L4, beside the clouds' ratio 1.7015 ± 0.0342: 20.5σ, disagrees.

**What it shows.** Lagrange's points are where the turning axes make the pulls and the centrifugal term balance, and L4 holds a body for as long as the run goes. The Trojans sit where the theory says, in two clouds 60° from Jupiter, and the three verdicts say what the model leaves out, each a different thing. A tadpole is lopsided: it swings 16° toward Jupiter and 20° away, so a cloud of bodies caught at random moments of their swings has its mean beyond 60°. The cloud's 63.27° lies between the point (no swing) and this run's tadpole (a 36° swing); the cloud's mean is set by the spread of the Trojans' swings, which a single body cannot give, so the first two rows test the point and one tadpole, and neither is the cloud. The third row says the restricted problem cannot hold the asymmetry: its equations are unchanged by the mirror y → −y with t → −t, so it predicts no preference between the clouds; the catalogue's 1.70 holds the history of the Trojans' capture and the surveys' own bias, which the model does not contain.

**Try.** Start the tadpole from 65°: a smaller swing, its period closer to 147.8 years and its mean lead closer to 60°. Start a body at L1, 0.0667 a short of Jupiter (proven by the same test as L4): nudged, it drifts away, L1 being a saddle of U_eff. Read Jacobi's integral in the Systems panel: kept by every body until a close pass to Jupiter.

**Build it yourself.**

```python
scene.set_step_size(decimal("1.87172e+06", SECOND))
for name, x, y in (("At L4", "388427965362.021", "674062922922.411"),
                   ("Tadpole, from 80 degrees", "134415020358.805", "766516074021.88"),
                   ("Near L4, 2% farther out", "396211373562.021", "687544181380.859")):
    start = ([decimal(x, METRE), decimal(y, METRE)], [0.0 * METRE_PER_SECOND] * 2)
    scene.add_lagrangian_system(name, "sun and jupiter", start)
    scene.set_system_integrator(name, "rk4")
scene.stop_at_time(decimal("1.49738e+10", SECOND))
```

**Sources.** J.-L. Lagrange, "Essai sur le problème des trois corps", *Prix de l'Académie royale des sciences de Paris* 9 (1772); E. J. Routh, *Proc. London Math. Soc.* 6, 86 (1875), the stability of L4; C. D. Murray and S. F. Dermott, *Solar System Dynamics* (1999), chapter 3, tadpoles and horseshoes; V. Szebehely, *Theory of Orbits* (1967), chapter 4; JPL Small-Body Database Query API and JPL Horizons, retrieved 2026-10-07.
