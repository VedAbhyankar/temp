### The question

A GPS satellite circles the Earth on an orbit of semi-major axis 26 561.75 km. How much does its clock lose a day to its speed?

### The calculator's answer

On a circular orbit the speed is √(G M/a) = 3873.83 m/s, with G M = 3.986004418 × 10¹⁴ m³/s² (IERS 2010). A clock at that speed runs slow by 1 − 1/γ ≈ v²/(2c²) = 8.3486 × 10⁻¹¹, and loses 7.2131 μs a day against a clock at rest in the Earth's centred frame.

### In the scene

A relativistic scene in a plane, stepped every minute. The satellite's clock moves at the orbit's speed in a straight line: the clock's rate depends on its speed alone (A13.10), and Tier 13b keeps gravitation out of a relativistic scene (A13.16). A ground clock is at rest. The scene stops after a day.

### Look

At t = 1 day s, the satellite's clock reads 7.2104 ± 0.0031 μs behind the scene's, a range that holds the calculator's 7.2131 μs.

### What it shows

Special relativity gives a GPS clock's loss to its speed. Ashby (2003) reports that the satellites' clocks gain 38 μs a day in all: the 45.7 μs a day they gain by their height in the Earth's potential is general relativity's, outside the spec. That gain is Tier 14's trigger.

### Try

Set the speed to 7660 m/s, the International Space Station's: its clock loses 28.2 μs a day.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("60", SECOND))
scene.set_relativity(True)
orbit = RELATIVITY["GPS orbit's semi-major axis"].value
v = Vector2(sqrt(EARTH_GM / orbit), 0.0 * METRE_PER_SECOND)
scene.add_object("Satellite clock", Vector2(ZERO, orbit), v, NO_ACCELERATION)
scene.add_object("Ground clock", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
scene.stop_at_time(DAY)
```

### Sources

N. Ashby, "Relativity in the Global Positioning System", Living Rev. Relativity 6, 1 (2003); IERS Conventions 2010, table 1.1.
