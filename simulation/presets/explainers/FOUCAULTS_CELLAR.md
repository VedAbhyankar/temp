**The question.** On 3 February 1851 Léon Foucault described his first pendulum to the Académie des sciences: a brass sphere of 5 kg on a wire of 2 m, set swinging in the arcs of 15 to 20 degrees in a cellar. Its plane drifted to the observer's left, and the trace of the plane, he wrote, "ne fait pas un tour entier dans les vingt-quatre heures". The note states the sine law and prints no rate. How fast does the plane of that pendulum turn, and does the cellar's one measured statement allow it?

**The calculator's answer.** The scene stands on the Earth turning at Ω = 7.292115 × 10⁻⁵ rad/s (IERS 2010) at the Observatoire's latitude, 48° 50′ 11″ N = 48.83639°, because the note prints no latitude for the cellar (`datasets/foucault_1851.py`). The plane of a pendulum hanging along the plumb line turns at Ω sin φ_a = 7.292115 × 10⁻⁵ × 0.752833 = 5.48975 × 10⁻⁵ rad/s, which is 11.3234 degrees an hour, clockwise seen from above, a full turn in 31.79 h. A bob let go from rest 0.6 m from the bottom carries the floor's motion and swings on a thin ellipse of minor axis b = Ω sin φ_a a/ω, with ω = √(g/L) = 2.2159 rad/s: b = 5.48975 × 10⁻⁵ × 0.6/2.2159 = 14.86 μm. The ellipse's axis turns back at (3/8) ω a b/L² (Airy, 1851) = 1.8528 × 10⁻⁶ rad/s, 3.375% of the sine law. The prediction is 11.3234 × (1 − 0.03375) = 10.9412 degrees an hour. Foucault's bound is 360°/24 h = 15 degrees an hour.

**In the scene.** The catalogue's Foucault pendulum on the turning Earth (`set_planet("earth", turning=True, latitude=…)`, A5.30) with the wire and the mass the note prints, L = 2 m and m = 5 kg. The bob starts at rest 0.6 m east of the point below the pivot, an angle of arcsin(0.3) = 17.46°, inside the note's 15 to 20 degrees. The note gives the arcs as a range, so 17.5° is chosen. RK4 steps every 20 ms for 100 s, 35 swings, with a shadow run at 10 ms for Richardson's estimate (A10.10). The turning is read from the logged steps: the direction from each turning point of the swing to the next, fitted in time by least squares (`plane_rate` in `simulation/presets/tier10_history.py`).

**Look.** The Systems tab shows the pendulum; the Evidence panel sets the plane's turning beside Foucault's bound.

*t = 0.* x = 0.6 m, z = 0, at rest. The momentum conjugate to x reads 1531.96 kg m/s, 5 kg × Ω R cos φ: it holds the ground's own eastward motion, and the bob is still.

*t = 1.42.* The far end of the first swing: x = −0.599929 m, z = −6.4899 mm. The swing passes through the point the plumb line marks on the sphere, south of the pivot's foot on the radius, as in [Foucault's pendulum in the Panthéon](preset:FOUCAULT_PANTHEON).

*t = 2.84.* Back near the start, x = 0.599717 m, z = −0.0925 mm, after one swing of about 2.85 s. The amplitude correction 1 + θ₀²/16 = 1.0058 lengthens the small-swing period 2π/ω = 2.8355 s.

*t = 100.* The end of the run: the fit of the direction of the swing over 100 s gives −10.9382 degrees an hour, clockwise: 0.304° in the run. The prediction above is 10.9412, within 0.03%, the remainder being the next order in a/L. The sine law alone, 11.3234 degrees an hour, is 3.5% above the run. The Evidence panel reads the rate as 5.303 × 10⁻⁵ rad/s, 0.7292 of Foucault's bound of 7.27221 × 10⁻⁵ rad/s: allowed. H drifts by −2.4 × 10⁻⁶ J of −234 684.6 J.

**What it shows.** The turning of the plane comes from L in the ground's coordinates, with no Coriolis force typed. The cellar's pendulum turns at the sine law less Airy's share, which is large for a short wire swung widely: (3/8)(a/L)² = 3.4% at 0.6 m on 2 m, against 0.075% at the Panthéon. Foucault's one measured statement, a turn of less than 15 degrees an hour, allows the run and every rate from zero to 15 degrees an hour; it prints no measured rate and no latitude, so no measured rate of 1851 stands beside the run. The bob's mass cancels from the turning: the preset's 5 kg is the note's figure and changes only the momentum column. The limits of the idealization are named: the wire is massless and stiff to bending, the bob a point, and the pull of the Earth acts at once (A5).

**Try.** Let go at 0.3 m: Airy's share falls to 0.84%, a quarter of 3.4%, and the rate rises toward 11.3234. Let go with the bob moving south at Ω sin φ_a a (the stars' rest, as in [Kamerlingh Onnes's short pendulum](preset:KAMERLINGH_ONNES_1879)): Airy's ellipse vanishes and the rate meets the sine law. Give the wire 11 m: the Observatoire's pendulum of the same note, in [Foucault's 11 m pendulum](preset:FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE).

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.02", SECOND))
scene.set_planet("earth", turning=True, latitude=decimal("0.8523557808954864", DIMENSIONLESS))
start = ([decimal("0.6", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 2)
wire = {"length": decimal("2", METRE), "mass": decimal("5", Dimension(mass=1))}
scene.add_lagrangian_system("Cellar pendulum", "foucault pendulum", start, wire)
scene.set_system_integrator("Cellar pendulum", "rk4")
scene.stop_at_time(decimal("100", SECOND))
```

**Sources.** L. Foucault, "Démonstration physique du mouvement de rotation de la terre au moyen du pendule", Comptes rendus 32, 135-138 (1851), p. 137 for the cellar's wire, sphere and arcs, p. 138 for the bound (`datasets/foucault_1851.py`); G. B. Airy, "On the vibration of a free pendulum in an oval differing little from a straight line", Mem. R. Astron. Soc. 20, 121 (1851); the Observatoire's latitude from French Wikipedia, a secondary source (docs/sources/TO_READ.md); MIT 8.09 (Fall 2014), lecture 7, rotating frames.
