### The question

A merry-go-round 2 m in radius turns counterclockwise at 1 rad/s, a turn every 6.28 s. A ball of 0.5 kg slides across it without friction, at 2 m/s, from one edge through the centre to the other. Seen from the ground it runs straight. A child riding the merry-go-round sees it curve. No force pushes it sideways. Which of them sees Newton's first law hold?

### The calculator's answer

On the ground nothing acts on the ball, and it runs at (2, 0) m/s from (−2, 0) m, past the centre at 1 s, to (2, 0) m at 2 s. The child reads along axes that turn with the ride, at the angle θ = ω t. Her coordinates are x' = Rᵀ(θ) x, the scene's vector turned back by θ:

x' = cos θ x − sin θ (k × x),

where k × u is u turned a quarter turn counterclockwise. Differentiating twice by the product rule, with θ̇ = ω and θ̈ = α, and collecting the terms, gives

a' = Rᵀ a + ω² x' − 2 ω k × v' − α k × x'.

Multiplied by m: in the turning frame the second law holds once three forces more are counted. The centrifugal force m ω² x' points out from the axis; the Coriolis force −2 m ω k × v' acts across the velocity, to the right of it for a counterclockwise turn; the Euler force −m α k × x' acts only while the spin changes. Here α = 0 and the ride's centre does not move, so the frame force −m Rᵀ A is zero too.

At 1 s the ball is at the centre, x' = 0, and the centrifugal force vanishes. Its velocity there is v' = Rᵀ v, 2 m/s, and the Coriolis force is 2 × 0.5 × 1 × 2 = 2 N, an acceleration of 4 m/s². At 2 s the ride has turned 2 rad: the ball reads x' = 2 (cos 2, −sin 2) = (−0.8323, −1.8186) m, and v' = Rᵀ v − ω k × x' = (−2.6509, −0.9863) m/s.

### In the scene

A flat scene seen from above, stepped every 10 ms, with no field. The Merry-go-round is a rigid disc of 200 kg and radius 2 m at the origin, turning at 1 rad/s. The Ball, 0.5 kg, starts at (−2, 0) m moving at (2, 0) m/s; it slides above the disc and does not touch it. One call reads the scene from a frame riding the disc and turning with it (`set_frame(ride.id, turning=True)`, A6.13). After every step the scene computes each body's acceleration in that frame twice: by the product rule, and from the forces counted there. The two must agree within their ranges, or the step fails (A6.13). The scene stops at 2 s.

### Look

The Frame tab lists the ball as the child reads it.

At t = 1 s, the ball is at the centre, x' = (8 × 10⁻¹⁶ ± 9.5 × 10⁻¹⁶, −1.3 × 10⁻¹⁵ ± 1.5 × 10⁻¹⁵) m, which holds zero. Its velocity reads (1.0806, −1.68294) m/s, 2 m/s in size; its acceleration (−3.36588, −2.16121) m/s², 4 m/s² in size, all of it the Coriolis force, (−1.68294, −1.0806) N, over 0.5 kg. The real force reads (0, 0) N. What the counted forces leave unexplained, (0 ± 1.3 × 10⁻¹⁴, 0 ± 1.6 × 10⁻¹⁴) m/s², holds zero: the laws hold.

At t = 2 s, in the scene the ball is at (2, 0) m, on the far edge. The child reads it at (−0.832294, −1.81859) m, moving at (−2.65089, −0.986301) m/s, as worked above. The centrifugal force reads (−0.416147, −0.909297) N, 0.5 × 1² × x', and the Coriolis (−0.986301, 2.65089) N. The ride itself reads at rest at its own origin, with every force on it zero.

### In three axes

The sandbox opens this preset stacked through time: the flat scene with x and y across the floor and t on the vertical axis, each body a world line, its places stacked in the order of the clock. The view turns by dragging. The view from the ride stands at the right and the view from the ground at the left, on one scale, so the same motion reads from both frames at once; the Frame tab's "beside the scene's own frame" turns the ground's view off.

Drawn from the ground, the ball's world line is straight, rising from (−2, 0) m at t = 0 to (2, 0) m at t = 2 s, a slope of 2 m/s, and the merry-go-round's is the vertical line through the origin. The red ribbon is the ride's x axis at about 18 moments: it winds once round the vertical line in 6.28 s, and 2 rad of it show by 2 s.

Drawn from the ride, the ride's world line is the same vertical line, and the ball's straight line is twisted by the ground's axes turning the other way. At 0.5 s the ball reads x' = (−0.877583, 0.479426) m, a distance of 1 m from the centre at a bearing of 180° − 0.5 rad (151.4°). At 1.5 s it reads (0.0707372, −0.997495) m, again 1 m from the centre, at the ground's 0° turned back by 1.5 rad (−85.9°). In between it passes the vertical line at t = 1 s. The result is a spiral on the stack, and its shadow on the floor is the curved path the plane view draws. In the slice at 0.5 s the velocity arrow reads (2.23459, −0.0812685) m/s, 2.236 m/s in size, and the Coriolis force arrow stands at right angles to it. The Top button looks down the time axis, where the spiral lies flat.

At constant velocity the same change of frame would be a shear: each horizontal slice of the stack moved sideways in proportion to its time, with the ball's world line straight in both.

#### What it shows

In a frame that turns, a body pushed by nothing runs a curve. Read naively, the first law fails there. It holds again once the centrifugal, Coriolis and Euler forces are counted, each proportional to the body's mass, as the frame force of an accelerating frame is. They are no pushes from any body: they come from the axes turning under the motion, and the product rule finds each one. The Coriolis force turns the winds of a hurricane and the plane of Foucault's pendulum.

#### Try

Untick "count the frame's forces": the ball's unexplained acceleration becomes its whole a', 4 m/s² at 1 s, and the verdict reads that the laws fail for it. Give the merry-go-round a motor, a torque of 400 N m: its moment of inertia is ½ × 200 × 2² = 400 kg m², so it spins up at 1 rad/s², and the Euler force −m α k × x' joins the other two. The verdict holds at every step. Untick "turning with it" and the frame rides the centre without turning: the ball runs straight there, since the centre does not move.

#### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
ride = scene.add_rigid_body(
    "Merry-go-round",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("200", KILOGRAM),
    shape=shapes.Disc(decimal("2", METRE)),
    omega=decimal("1", RADIAN_PER_SECOND),
)
scene.add_body(
    "Ball",
    x=Vector2(decimal("-2", METRE), 0.0 * METRE),
    v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.5", KILOGRAM),
)
scene.set_frame(ride.id, turning=True)
scene.stop_at_time(decimal("2", SECOND))
```

#### Sources

G.-G. Coriolis, "Sur les équations du mouvement relatif des systèmes de corps", Journal de l'École polytechnique 15, 142 (1835); D. Kleppner and R. Kolenkow, An Introduction to Mechanics (2nd ed., 2014), chapter 9, "Noninertial Systems and Fictitious Forces".
