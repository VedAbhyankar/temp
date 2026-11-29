### The question

A cue strikes a pool ball level with its centre. The blow passes through the centre, so the ball leaves at 2 m/s without spin, and at first it slides over the cloth. A rolling ball turns as it goes, its lowest point at rest on the cloth. How does the sliding ball come to roll, when, where, and how fast is it going once it does?

### The calculator's answer

Take the ball's motion along the table as v, its spin as ω (positive for a forward roll, which seen from the side with the ball moving right is clockwise), its radius R and its mass m. The ball's lowest point moves over the cloth at v − ω R. At the start that is 2 m/s forward, so the cloth's sliding friction acts backward on the ball at that point, with the size μ N = μ m g, while the ball slides. Two things follow from the one force, Newton's second law for the centre and Tier 6's torque law for the spin:

m dv/dt = −μ m g,   I dω/dt = μ m g R.

A solid ball has I = (2/5) m R² (Tier 6's notes, Re-openings, item 4), so

v(t) = v₀ − μ g t,   ω(t) R = (5/2) μ g t.

The sliding speed v − ω R falls at (7/2) μ g and reaches zero at

t₁ = 2 v₀ / (7 μ g),

when the speed is v₀ − μ g t₁ = (5/7) v₀. From then on the lowest point is at rest on the cloth and the friction has nothing to oppose: the ball rolls at (5/7) v₀ with ω = v/R.

The 5/7 holds for any μ. A shorter way to it shows why. Friction acts at the contact point, so its moment about any point on the cloth's surface is zero; the pull of the planet and the push of the cloth are equal and opposite on one vertical line. The ball's angular momentum about a point on the cloth is then kept: m v R + I ω = m v₀ R at the start, and with ω = v/R at the end, v (m R + (2/5) m R) = m v₀ R, so v = (5/7) v₀. The same law with a starting spin ω₀ gives

v_roll = (5 v₀ + 2 R ω₀) / 7,

which is the whole of follow and draw ([Follow, stun and draw](preset:FOLLOW_STUN_DRAW)).

The ball covers d = v₀ t₁ − ½ μ g t₁² = 12 v₀² / (49 μ g) while it slides. Its kinetic energy falls from ½ m v₀² to ½ m v² + ½ I ω² = (7/10) m (5 v₀/7)² = (5/7) × ½ m v₀²: friction turns 2/7 of it into heat, whatever μ is.

On the scene's numbers: v₀ = 2 m/s, μ = 0.2, g = GM/R_E² = 9.82022 m/s² for the Earth without its turning. Then t₁ = 4 / (7 × 0.2 × 9.82022) = 0.290945 s, v = 1.42857 m/s, ω = −1.42857 / 0.028575 = −49.9938 rad/s (clockwise), d = 48 / (49 × 0.2 × 9.82022) = 0.498763 m, and the heat is (2/7) × 0.34 J = 0.0971429 J.

### In the scene

The table seen from the side: the Earth's pull, a bed of cloth 4 m long whose top is at y = 0, and a ball of radius 0.028575 m (2¼ inches) and mass 0.17 kg (6 ounces), the size and weight of a pool ball, resting on it at x = −1.5 m and moving at 2 m/s. Contacts are solved with friction (Tier 8's solver), the cloth and the ball sliding at μ = 0.2 and gripping at the same value. The step is 1 ms, and the scene stops at 0.4 s.

The ball is a `shapes.Ball`: in the plane of the view it is the disc through its centre, and it turns about the axis at right angles to that plane with I = (2/5) m R². A flat disc, I = ½ m R², would roll at 2/3 of its speed, 1.33333 m/s, by the same law.

### Look

At t = 0. The ball moves at 2 m/s with ω = 0. Its angular momentum about the origin, a point on the cloth's surface, is −m v R = −0.0097155 kg m²/s.

At t = 0.29 s. Still sliding: v = 1.43043 ± 0.0039 m/s and ω = −49.8314 ± 0.34 rad/s. By the formulas, v = 2 − 0.2 × 9.82022 × 0.29 = 1.43043 m/s and ω R = (5/2) × 0.2 × 9.82022 × 0.29, ω = −49.8314 rad/s.

At t = 0.292 s. Rolling: v = 1.42857 ± 0.0056 m/s, ω = −49.9938 ± 0.2 rad/s, the 5/7 of 2 m/s and the ω = v/R of the calculator. The ball's centre is at x = −0.999444 ± 0.0026 m: it slid 0.498763 m to t₁ and has rolled 1.42857 × (0.292 − 0.290945) = 0.0015 m since, which puts it at −0.99973 m, within the range. The angular momentum about the origin reads −0.0097155 ± 4.8e-5 kg m²/s, kept, as the moment of the friction about a point on the cloth is zero. The momentum has fallen from 0.34 to 0.242857 ± 0.00095 kg m/s: the cloth took it.

At t = 0.4 s. The ball still rolls at 1.42857 ± 0.0056 m/s, its range the one it had at 0.292 s: each step's solve takes back the error its rows' geometry adds, along the direction the rows push (Tier 8, A8.8 and A8.23). The mechanical energy reads 0.290562 ± 0.002 J against 0.387704 J at the start, 0.097142 J less: the 2/7 of the 0.34 J of motion.

### What it shows

A ball struck at the height of its centre slides first and rolls after, and the change comes at a speed that friction does not choose: the friction sets how soon (0.291 s at μ = 0.2) and how far (0.4988 m), and the shape alone sets the 5/7, through the 2/5 in its moment of inertia. The heat is 2/7 of the ball's energy for the same reason.

What the engine leaves out: a rolling ball on cloth slows by rolling resistance, the cloth dented ahead of the ball, about a hundredth of the weight; here the rolling ball keeps 1.42857 m/s for good. Spin about the vertical axis (side spin, English) and spin about the line of motion need rotation in three axes, which the engine does not have (A6.5). A cue striking above or below the centre is a contact the scene would need the cue for; the start with a spin given stands for it.

### Try

Set μ to 0.1 in the friction table: the ball rolls at 1.42857 m/s still, at 0.58189 s, after 0.997525 m. Change the ball to a `shapes.Disc`: it rolls at 2/3 of 2 m/s, 1.33333 m/s, at 0.339436 s, and loses 1/3 of its energy. Give the ball a backspin of 5 v₀/(2R) = 174.978 rad/s at the start (counterclockwise, above zero in the scene): v_roll = (5 v₀ − 5 v₀)/7 = 0, and the ball slides to a stop and stays there.

### Build it yourself

```python
_table_from_the_side(scene)
_cloth(scene, "Cloth", 0.0 * METRE)
start = decimal("2", METRE_PER_SECOND)  # struck at its centre's height: no spin
_ball(scene, "Cue ball", decimal("-1.5", METRE), 0.0 * METRE, start, 0.0 * RADIAN_PER_SECOND)
scene.stop_at_time(decimal("0.4", SECOND))
```

`_table_from_the_side`, `_cloth` and `_ball` are in `simulation/presets/tier7_billiards.py`: the Earth's pull, contacts with friction at μ = 0.2 between cloth and ball, a bed of cloth, and a ball of radius 0.028575 m and mass 0.17 kg.

### Sources

G.-G. Coriolis, *Théorie mathématique des effets du jeu de billard* (Paris, 1835), the first mathematical account of the cue ball's sliding, rolling and spin (unread here, `docs/project/sources/TO_READ.md`). MIT 8.01 Fall 1999 (Lewin), Lecture 24, "Rolling Motion - Gyroscopes". The ball's size and weight, and μ = 0.2, are the scene's choices near a pool ball's, untraced (`docs/project/sources/TO_READ.md`). IERS Conventions (2010), table 1.1, for GM.
