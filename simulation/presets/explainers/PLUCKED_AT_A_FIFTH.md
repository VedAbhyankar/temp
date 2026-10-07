### The question

A guitarist plucks a string a fifth of the way along it. Which notes sound, and which are missing? And can a computer step a wave forward with no error at all?

### The calculator's answer

A string fixed at both ends, under a tension T with μ kilograms a metre, carries waves at c = √(T/μ), and its shape is a sum of sine modes sin(nπs/L), the n-th swinging at f_n = n c/(2L). A pluck into a triangle of height h, centred at a and falling to zero w either side, puts into the n-th mode the amplitude

  b_n = (2/L) h sin(k a) · 2(1 − cos(k w))/(k² w),  k = nπ/L.

With a = L/5, sin(nπ/5) = 0 for n = 5, 10, 15: those harmonics are silent, whatever the width (Young's rule). For n = 1 the formula gives 0.6824 mm.

The scene steps the string by leapfrog at the Courant number r = c dt/ds = 1. There the step u_j^(n+1) = u_(j+1)^n + u_(j−1)^n − u_j^(n−1) is d'Alembert's solution on the nodes: a shape F let go at rest is, n steps later, (F(j + n) + F(j − n))/2, F extended past each fixed end by an upside-down image (A9.9, A9.10). The pluck is drawn on a grid of 2⁻⁴⁰ m, so every sum of the step is a float with no rounding, and the string's rounding radius stays zero (A9.8). After 2L/c, one period of the fundamental, the shape is back.

### In the scene

A string of 0.65 m on 65 cells of 1 cm, its waves at 143 m/s (chosen, a guitar's A string: 5 g/m under 102 N, its fundamental 143/(2 × 0.65) = 110 Hz). The step is ds/c = 69.9301 µs, so r = 1. It is plucked 3 mm at 0.13 m, a fifth of its length, the triangle reaching zero at the fixed end and at 0.26 m.

### Look


At t = 0 s. The modes read, in mm: 0.68257, 0.99955, 0.84241, 0.40527, 0.00000, −0.18082, −0.15594, −0.06321, −0.00856, 0.00000, 0.00577, 0.02853, 0.04629, 0.03427, 0.00000. The 5th, 10th and 15th are zero; the first is the formula's 0.6824 mm within the sum over 65 nodes. The peak is 2.9999999997 mm, the 3 mm drawn on the grid.

At t = 0.00230769 s. After 33 steps the pulse has split in two, each half as high, 1.5 mm, running apart at 143 m/s. The energy reads 0.00673819 J, and it has the same digits at every later step: the leapfrog's own energy is kept exactly. The largest slope is 0.0115, inside the linear wave equation's domain of 0.1 (A9.11).

At t = 0.00461538 s. After 66 steps the halves have met the ends, turned upside down, and joined: the node at 0.52 m reads −2.769 mm, the pluck mirrored about the middle. The nodes differ from d'Alembert's solution by 0 m, and the rounding radius is 0 m.

At t = 0.00909 s. After 130 steps, one period of 9.09091 ms, the string has its starting shape again, every node exactly.

### What it shows

A sharp pluck sounds many harmonics, and the place of the pluck silences those with a node there. The step at r = 1 makes no error at all on the nodes: the chain of masses that the grid is, stepped at exactly the time sound takes to cross one cell, is the string. At r below 1 the step disperses short waves, and above 1 it blows up.

### Try

Pluck at the middle, 0.325 m: every even harmonic falls silent. Set the Courant number to 0.9 and the step to 0.9 ds/c: the pulse sheds a ringing tail, the radius grows from the rounding, and the string no longer keeps to d'Alembert's solution.

### Build it yourself


```python
scene.set_axes(2)
scene.set_integrator("velocity verlet")
length, speed = decimal("0.65", METRE), decimal("143", METRE_PER_SECOND)
scene.set_step_size(length * (1.0 / 65) / speed)
scene.add_string(
    "String",
    length,
    65,
    speed,
    ends=("fixed", "fixed"),
    mass_per_length=decimal("0.005", KILOGRAM / METRE),
)
scene.pluck("String", decimal("0.13", METRE), decimal("0.13", METRE), decimal("0.003", METRE))
scene.stop_at_time(decimal("0.00909", SECOND))
```

### Sources

T. Young, "Outlines of experiments and inquiries respecting sound and light", Phil. Trans. R. Soc. 90, 106 (1800), on a string plucked at a node (passage to read); J. le R. d'Alembert (1747); R. Courant, K. Friedrichs and H. Lewy, Math. Ann. 100, 32 (1928); MIT 8.03 (Walter Lewin), Lectures 7 and 8; MIT 18.303, the wave equation, lectures 10 to 15.
