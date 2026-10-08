### The question

In our universe a spring pulls its ends back toward its rest length: its stiffness k is surely positive (A9.1). This universe lets a stiffness take either sign. Two 1 kg blocks each hang on a spring of rest length 1 m from a fixed point, and each is let go from rest 1 mm beyond that rest length. One spring has k = +100 N/m, our universe's kind; the other has k = −100 N/m. What does each block do?

### The calculator's answer

Write s for the stretch, the block's distance from its anchor less 1 m. Newton's second law along the line is m s̈ = −k s.

For k = +100 N/m this is the harmonic oscillator, ω = √(k/m) = 10 rad/s, and from rest at s₀ = 1 mm the block swings as s = s₀ cos 10t, within 1 mm of the rest length for ever.

For k = −100 N/m the same law reads s̈ = λ² s with λ = √(|k|/m) = 10 s⁻¹. Its solutions are e^(λt) and e^(−λt), and the one that starts from rest at s₀ is

s = s₀ cosh λt,  ṡ = s₀ λ sinh λt.

At t = 0.5 s, λt = 5: cosh 5 = 74.2099 and sinh 5 = 74.2032, so the stretch is 74.2099 mm and the speed 0.742032 m/s. The stretch grows by e = 2.718 every 0.1 s, the time 1/λ.

Energy is still kept. The spring's stored energy is ½ k s², which is below zero for k < 0, and ½ m ṡ² + ½ k s² = ½ m s₀² λ² (sinh² − cosh²) = −½ m λ² s₀² = −5 × 10⁻⁵ J at every moment. The block gains kinetic energy as the spring's energy falls without a floor.

Velocity Verlet at a step h follows the same law exactly in a modified form: from rest it gives s_n = s₀ cosh(nθ) with cosh θ = 1 + (λh)²/2. At h = 0.1 ms, θ falls short of λh by (λh)³/24 = 4 × 10⁻¹¹, and the stretch at 0.5 s falls short of the law by at most s₀ sinh(λt) λt (λh)²/24 = 1.5 × 10⁻⁸ m: below every figure quoted here.

### In the scene

A flat scene with no planet and no field, stepped every 0.1 ms by velocity Verlet. The scene bends A9.1 to "either sign" before the run. Block "Pulls back" sits at (1.001, 0.5) m on a +100 N/m spring anchored at (0, 0.5) m; block "Pushes away" sits at (1.001, −0.5) m on a −100 N/m spring anchored at (0, −0.5) m. Both start at rest. The run stops at 0.5 s.

### Look

At t = 0. The Universe panel shows A9.1 in purple: a spring's stiffness is of either sign. The springs' table gives "Pushes away spring" a tension of −0.1 N: it pushes. The system's mechanical energy is 0 J, the +5 × 10⁻⁵ J of the first spring and the −5 × 10⁻⁵ J of the second.

At t = 0.25 s. "Pulls back" is at x = 0.999199 m, inside its swing; its calculator, the harmonic closed form, reads 0.999199 m and the two agree. "Pushes away" is at 1.00613 m: its stretch, 6.13229 mm, is 1 mm cosh 2.5 = 6.13229 mm. It has no calculator: a spring that pushes away has no harmonic closed form, and the scene says "no closed form" for it.

At t = 0.5 s. "Pushes away" is at x = 1.07421 m, the stretch 0.0742099 m within 2.7 × 10⁻⁸ m, and its speed 0.742032 m/s within 1.1 × 10⁻⁷ m/s: the law's 74.2099 mm and 0.742032 m/s. Its spring stores −0.275356 J. "Pulls back" is at 1.00028 m, still within 1 mm of its rest length. The system's energy reads 6.9 × 10⁻⁸ ± 4.8 × 10⁻⁷ J against its start of 0 J, and the Laws table reads kept.

### What it shows

Every law this scene promises is kept, and still nothing in it can stand. A body rests in balance only at a minimum of its potential energy, where U″ = k > 0: a nudge then raises the energy and the force pushes back. With k < 0 the balance is a maximum, and a nudge of any size, a thermal jiggle of 10⁻¹⁰ m included, grows by e every 1/λ. From 10⁻¹⁰ m to 1 m takes ln 10¹⁰ / λ = 2.3 s here. A solid built of such springs would fly apart in that time, so a world whose matter holds its shape needs springs that pull back. Hooke's law with k > 0 is the statement that matter sits at the bottom of its energy (Tier 9's notes, "Why Hooke's law is everywhere").

Engineers do build negative stiffness: a buckled beam pressed past its snap point, or a pair of repelling magnets. It always sits inside a stiffer frame whose positive stiffness outweighs it, so the whole has k > 0 and stays in balance.

### Try

Set the "Pushes away" stiffness to −1 N/m: λ = 1 s⁻¹ and the stretch at 0.5 s is 1 mm cosh 0.5 = 1.128 mm. Add a +150 N/m spring to the same block from the other side: the total stiffness is +50 N/m, and the block swings at √50 = 7.07 rad/s. Unbend A9.1 with the −100 N/m spring in the scene: the scene refuses and names the spring.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_integrator("velocity verlet")
scene.bend("A9.1", "either sign")
for name, height, stiffness in (("Pulls back", "0.5", "100"), ("Pushes away", "-0.5", "-100")):
    block = scene.add_body(
        name,
        x=Vector2(decimal("1.001", METRE), decimal(height, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.add_spring(
        f"{name} spring",
        block.id,
        decimal(stiffness, STIFFNESS),
        anchor=Vector2(0.0 * METRE, decimal(height, METRE)),
        rest_length=decimal("1", METRE),
    )
scene.stop_at_time(decimal("0.5", SECOND))
```

### Sources

R. Hooke, "Lectures de Potentia Restitutiva, or of Spring" (London, 1678). MIT 8.01 (Walter Lewin, Fall 1999), Lecture 10: Hooke's law and simple harmonic motion. MIT 8.03 (Walter Lewin, Fall 2004), Lecture 1: the potential near its minimum. R. S. Lakes, T. Lee, A. Bersie and Y. C. Wang, "Extreme damping in composite materials with negative-stiffness inclusions", Nature 410, 565 (2001): negative stiffness held inside a stiffer matrix.
