### The question

In the Third Day of the *Two New Sciences* Salviati describes how the Author tested the law of fall on a slope, which slows the motion enough to time it: a piece of scantling "about 12 cubits long, half a cubit wide, and three finger-breadths thick", a channel in its edge "very straight, smooth, and polished" and lined with parchment, a hard, smooth, round bronze ball, and one end raised "one or two cubits" (pp. 178 to 179). Does the ball cover spaces in proportion to the squares of the times? The record says the quarter of the channel took "precisely" one half of the time of the whole, and that other fractions agreed "a full hundred times". How does a run of the same plank compare, and what does the steeper plank do?

### The calculator's answer

The ball starts from rest with a constant acceleration a along the plank, so s = ½ a t² and t = √(2 s / a). A part f of the length takes t_f = √f T, with T the time for the whole: the quarter takes ½ T, the half 0.7071 T, two thirds 0.8165 T, three quarters 0.8660 T. On a plank of length L lifted by h the pull along it is g h / L (sin θ = h / L exactly), so the acceleration of the sliding ball is 0.8184 m/s² at one cubit of lift and 1.6367 m/s² at two. With the cubit taken as 0.5 m (the translation gives no conversion), L = 6 m and T = √(2 × 6 / 0.8184) = 3.829 s at one cubit, T / √2 = 2.708 s at two.

### In the scene

A line, stepped every millisecond. Two balls start at rest at the top of the channel, x = 0 m, along the plank. The first has acceleration 0.8184 m/s² (the plank lifted one cubit), the second 1.6367 m/s² (two cubits); both are the Earth's pull at its surface times the slope, and the uniform field's model error is carried. Each has watches at the quarter, half, two thirds, three quarters and the whole of 6 m, and the scene stops when the first ball reaches the end. The scene has no end of the plank (a stop is Tier 7's), so the second ball runs on past 6 m while the first finishes. A rolling ball gains (5/7) g sin θ against a sliding ball's g sin θ, since part of the energy goes into turning; the Third Day takes the slide, and so does this run. Rolling is Tier 6's.

### Look

At t = 1.354 s, the steeper ball passes the quarter of the plank, 1.5 m.

At t = 1.915 s, the shallower ball passes its quarter, 1.5 m, in a window 1.914 to 1.916 s that holds the calculator's moment, so the event is validated; the steeper ball passes its half, 3 m, in the same window. The quarter took 1.915 s of 3.830 s: one half, to the millisecond.

At t = 2.211 s the steeper ball passes two thirds, 4 m. At t = 2.345 s it passes three quarters, 4.5 m.

At t = 2.708 s the shallower ball passes its half, 3 m, and the steeper ball reaches the end, 6 m, in 3.830 / 2.708 = 1.414 = √2 times less time: the plank twice as steep gives the time over √2.

At t = 3.127 s the shallower ball passes two thirds, at 3.317 s three quarters, and at 3.830 s the whole 6 m (its position reads 6.0006 ± 0.0016 m, the calculator's 6.0022 m), moving at 3.134 m/s. The scene stops. The steeper ball is at 12.0012 m, moving at 6.269 m/s: it never stopped at 6 m, since nothing ends the plank.

### What it shows

The ratios of the times, 0.5, 0.707, 0.816, 0.866, are the square roots of the fractions, so the spaces are as the squares of the times. The Evidence panel sets (t / T)² of each part beside the fraction the Third Day claims: 0.2503, 0.5003, 0.6670 and 0.7501 against ¼, ½, ⅔ and ¾, each within 0.02 σ. The σ is a model of the record's: a timing is read to within one tenth of a pulse beat (p. 179), a bound with no distribution, taken as uniform on that half-width, σ_t = 0.1 pulse / √3, the pulse taken as 1 s because the text gives none, and the ratio's σ by propagation (σ of 0.017 at the quarter to 0.035 at three quarters). The text prints no reading, only the claim, so this tests the run's arithmetic and the 1 ms step against the claim, not Galileo's plank: no number of his could disagree with it.

### Try

Change the lift of the first ball to three cubits: its time falls to 3.830 / √3 = 2.211 s, the same as the steeper ball's two thirds. Set the cubit to 0.3 m: every time scales by √0.6 = 0.775, and every ratio is the same, which is why the text could leave the cubit unstated. Add a watch for the half at the second ball and read its window: 1.915 s, the shallower ball's quarter. Switch the scene to two or three axes: the same motion runs along x with y and z at zero, and every reading along x is unchanged.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
pull = surface_pull("earth")  # the Earth's pull at its surface
for lift in ("1", "2"):
    slope = decimal(lift, DIMENSIONLESS) * CUBIT / PLANK  # sin(theta) = lift / length
    ball = scene.add_object(f"Ball, plank lifted {lift}", x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=pull * slope)
    for part in ("1/4", "1/2", "2/3", "3/4", "1"):
        scene.watch_position(ball.id, fraction(part) * PLANK)
```

### Sources

G. Galileo, *Dialogues Concerning Two New Sciences*, trans. H. Crew and A. de Salvio (New York: Macmillan, 1914), the Third Day, pp. 178 to 179 (read from the scan at https://archive.org/details/dialoguesconcern010660mbp; the dossier is `docs/lab/experiments/GALILEO_PLANE.md`); the original is *Discorsi e dimostrazioni matematiche* (Leiden, 1638), unread. The water clock of p. 179 (weighing the water that ran out) is not simulated.
