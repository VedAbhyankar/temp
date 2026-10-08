**The question.** A bicycle wheel on a stand is spun up from rest at a steady 4 rad/s². How does the valve on its rim accelerate, along its path and across it, as the wheel gathers speed?

**The calculator's answer.** The valve sits at R = 0.336 m, the radius of a 700×25c tyre's rim and tread (ISO 5775 gives the 622 mm bead seat; the tyre adds about 25 mm each side, so 0.336 m is illustrative to the millimetre). Its angle is θ = ½αt², its rate θ̇ = αt. The general split gives a tangential part dv/dt = Rα = **1.344 m/s²** at every moment, and a normal part v²/ρ = Rθ̇² = R α² t², which grows as the square of the time: **5.376 m/s²** at 1 s, **33.6 m/s²** at 2.5 s, **134.4 m/s²** at 5 s. At 5 s the rim moves at Rαt = **6.72 m/s**. The acceleration starts along the path and swings toward the hub: the angle between a and the inward normal is arctan(Rα / Rθ̇²) = arctan(1/(αt²)), 45° at t = 0.5 s.

**In the scene.** A flat scene with one prescribed path, the **Valve**, on a circle of 0.336 m about the hub at the origin, from rest, read every 10 ms. The pole is the hub. The scene stops at 5 s.

**Look.** Show the tangential and normal parts of the acceleration.

*t = 0.* The valve is at rest at (0.336, 0) m. Its acceleration is (0, 1.344) m/s², along the way it will move. The readings refuse the split: the speed is 0 m/s, so the valve has no direction of motion, and T, N and ρ do not exist there (A1.21). The polar split still holds: a_r = 0 and a_θ = rθ̈ = 1.344 m/s².

*t = 1.* The valve moves at 1.344 m/s. dv/dt = 1.344 m/s², v²/ρ = 5.376 m/s², and ρ = 0.336 m, the wheel's radius. The two parts are drawn at right angles, the normal one four times the longer.

*t = 2.5.* θ̇ = 10 rad/s, v = 3.36 m/s. dv/dt is still 1.344 m/s²; v²/ρ = 33.6 m/s². About the hub, a_r = −33.6 m/s² and a_θ = 1.344 m/s²: on a circle the polar split and the intrinsic split are one split, with N = −ê_r.

*t = 5.* θ̇ = 20 rad/s, v = 6.72 m/s, dv/dt = 1.344 ± 8e-12 m/s², v²/ρ = 134.4 ± 1.1e-11 m/s². The acceleration points almost at the hub.

**What it shows.** dv/dt changes the speed and v²/ρ turns the velocity; the two are independent. A wheel spun up at a steady rate has a constant tangential part and a normal part that grows as t².

**Try.** Spin it up at 1 rad/s²: at 5 s the rim moves at 1.68 m/s, dv/dt = 0.336 m/s² and v²/ρ = 8.4 m/s².

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
hub = Vector2(0.0 * METRE, 0.0 * METRE)
valve = curvilinear.circle(
    hub, decimal("0.336", METRE), Quantity(0.0), 0.0 * SECOND**-1, decimal("4", SECOND**-2)
)
scene.add_path("Valve", valve, pole=hub)
scene.stop_at_time(decimal("5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 5 (tangential and centripetal acceleration). The radius follows ISO 5775's 622 mm rim with a 25 mm tyre, an illustrative figure; the spin-up rate is chosen for the scene.
