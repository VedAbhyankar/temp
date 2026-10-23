### The question

On 16 March 1926, at his aunt Effie Ward's farm in Auburn, Massachusetts, Robert Goddard flew the first rocket driven by liquid propellants, gasoline and liquid oxygen. His diary that evening: "It rose 41 feet & went 184 feet in 2.5 secs., after the lower half of the nozzle burned off." The rocket weighed about 10.4 lb (4.7 kg) fuelled, and its thrust is usually quoted as about 9 lb, 40 N. Can a rocket of that thrust fly that flight?

### The calculator's answer

Three bounds, each drawn from the law of motion alone, air left out.

The rise. A body that rises 41 ft, 12.50 m, from rest and comes back to the ground, pushed by a thrust that never points down, has a vertical acceleration of at least −g at every moment. Its descent from the top, where it moves level, takes at least √(2H/g) = √(2 × 12.50/9.820) = 1.595 s; its climb, which must end at rest in height, takes as long at least, since it can lose its upward speed no faster than g. The whole flight takes at least 3.19 s. Goddard timed 2.5 s: the record asks, for part of the flight, for a push downward, a thrust pointing below the horizontal.

The range. From rest, with an acceleration of size at most a, a body covers at most a t²/2 in t. To cover 184 ft, 56.08 m, in 2.5 s it needs a ≥ 2 × 56.08/2.5² = 17.9 m/s². A 40 N thrust on 3.8 kg gives at most 10.5 m/s², enough for 32.7 m in 2.5 s with every newton of it horizontal.

The lift-off. A rocket on its stand leaves it when its thrust passes its weight. A 40 N thrust lifts 40/9.820 = 4.073 kg: the rocket of 4.7 kg had to burn about 0.6 kg on the stand first, and it flew at a thrust barely above its weight. Its mass was falling, and the law of a body that sheds mass, m dv/dt = u dm/dt + m g, governs the flight from its first instant.

### In the scene

A plane, stepped every 0.002 s, with the Earth's real pull. Two rockets start at rest on the ground at the moment of lift-off, 4.073 kg each: 3.5 kg of rocket and 0.573 kg of propellant, burning 0.1 kg/s (an assumed flow). "40 N, the estimate" throws its exhaust out at 400 m/s, a thrust of 40 N; "117 N, the record" at 1 170 m/s, a thrust of 117 N. Both thrusts start 93.42° above the +x axis, 3.42° past the vertical, and turn at −1.4184 rad/s, so the thrust passes the horizontal at 1.15 s and points 110° below the +x axis at 2.5 s: the rocket turning over. The second rocket's thrust, start angle and turning rate were chosen so that its flight matches the record's three figures, its height, its range and its time: three numbers fitted to three figures, so its match tests no more than that a thrust turning over can fly it. The scene stops at 2.5 s.

### Look

At t = 0.5 s, the record's rocket is 2.26 m up and climbing at 8.63 m/s; the estimate's has sunk 0.03 m, its thrust tilting off its weight.

At t = 1.5 s, the record's rocket is 12.01 m up, 17.20 m along, moving at 30.90 m/s, 30.58 m/s along and 4.42 m/s up; its highest point, 12.39 m, comes at 1.664 s, 22.55 m along. The estimate's is 3.15 m below the ground it left: the run keeps going, since the scene has no ground.

At t = 2.5 s, the record's rocket is back at the ground, 0.16 m below it, 55.82 m along: the record's 12.50 m, 56.08 m and 2.5 s, matched within 1%. It moves at 51.1 m/s, 40.38 m/s along and 31.36 m/s down. The estimate's rocket is 19.08 m along from its start and 20.24 m below. The Evidence page sets each rocket's highest point and distance beside the diary's 41 ft and 184 ft: undecided, since the diary prints no uncertainty. Both have burnt 0.25 kg, and each engine's stepped gain lies within its bracket: 74.111 m/s within [74.111, 74.115] for the record's, 25.337 within [25.337, 25.338] for the estimate's.

### What it shows

Goddard's figures and the 9 lb thrust cannot both hold for a flight without air: the range alone needs at least 68 N, and the reconstruction needs 117 N, three times the estimate, with the thrust turning over. The record supports the turning: Goddard's account of the next day has the rocket rise "slowly until it cleared the frame, and then at express train speed, curving over to the left"; its motor sat at its top, fed by pipes down to tanks below, and with the nozzle's lower half burned off the jet could have swung. Each figure is Goddard's, read by eye and by stopwatch, and none carries a printed uncertainty: 41 ft and 184 ft are paced or estimated, and 2.5 s is timed by hand. A flight of 3.5 s would ask only half the acceleration for the same range, 9.2 m/s², below the 10.5 m/s² a 40 N thrust gives. The verdict "40 N cannot fly the record" holds for the figures as written, with that caution.

Drag, estimated. The rocket's frame of tubes, about 3.4 m long, presents perhaps 0.02 m² to the air at a drag coefficient near 1 (an assumed figure, no source): at 30 m/s that is ½ × 1.2 × 1 × 0.02 × 900 = 11 N at its fastest, 30% of its weight and 10% of its thrust. Drag would lengthen the descent and shorten the range, raising the thrust the record needs further; the climb's drag, downward, helps the 2.5 s little at these speeds.

### Try

Set both thrusts to point up, with no turning: the record's rocket climbs out of sight and is still rising at 2.5 s. Or give the estimate's rocket a flow of 0.03 kg/s, the stand's 0.6 kg burnt in 20 s before lift-off (an assumed time: Goddard wrote only that the rocket rose "after a number of seconds"): the mass falls 0.075 kg in the flight, against 0.25 kg here, and the reconstructed thrust changes by under 4%.

### Build it yourself

```python
FLOW = KILOGRAM / SECOND
RATE = DIMENSIONLESS / SECOND
REST = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
UP = Vector2(0.0 * DIMENSIONLESS, decimal("1", DIMENSIONLESS))
scene.set_axes(2)
scene.set_step_size(decimal("0.002", SECOND))
scene.set_planet("earth")
for name, thrust, x in (("40 N, the estimate", "40", "-10"), ("117 N, the record", "117", "0")):
    rocket = scene.add_rocket(
        name,
        x=Vector2(decimal(x, METRE), 0.0 * METRE),
        v=REST,
        payload=decimal("3.5", KILOGRAM),
        direction=UP,
    )
    flow = decimal("0.1", FLOW)
    scene.add_stage(
        rocket.id,
        dry_mass=0.0 * KILOGRAM,
        propellant=decimal("0.573", KILOGRAM),
        flow=flow,
        exhaust_speed=decimal(thrust, NEWTON) / flow,
    )
    scene.set_thrust_turning(rocket.id, decimal("1.6304", DIMENSIONLESS), decimal("-1.4184", RATE))
scene.stop_at_time(decimal("2.5", SECOND))
```

### Sources

Goddard's diary, 16 March 1926, and his description of 17 March 1926, Clark University Archives and Special Collections; printed in E. C. Goddard and G. E. Pendray (eds.), The Papers of Robert H. Goddard, McGraw-Hill, 1970, vol. 2 (page TO_READ). The diary entry and the account of 17 March are quoted as printed by This Day in Aviation, "16 March 1926" (https://www.thisdayinaviation.com/16-march-1926/, read 2026-10-11). The fuelled "approximately 10.4 pounds" and the "estimated 9 pounds (40 newtons)" of thrust are that page's own figures, with no source named, to be checked against the Papers; none carries a printed σ, and each is used with caution for that reason. The flow of 0.1 kg/s, the time on the stand and the drag area are assumed. The three figures of the flight are held as statements (`simulation/datasets/goddard.py`, GODDARD_1926), σ unknown, so the Evidence page sets the run beside them with the verdict undecided (docs/guides/data.md).
