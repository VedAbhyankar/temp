### The question

On 10 June 2000 the south span of London's Millennium Bridge swayed sideways as the crowd on it grew. Dallard et al. measured that span's first sideways mode at 0.80 Hz, with a modal mass of 160 t and a damping of 0.6 to 0.8% of critical. How many walkers does that mode take to grow, and was the opening-day crowd above that number?

### The calculator's answer

The mode is an oscillator with M = 160 t, ω = 2π × 0.80 Hz = 5.0265 rad/s and stiffness k = Mω² = 4.0426 × 10⁶ N/m. Its own damping is c = 2ζMω. A walker pushes sideways in step with the deck. Dallard et al. measured that push as approximately 300 N s/m times the local deck velocity, "over the frequency range 0.5 to 1.0 Hz" (p. 27), so each walker adds a negative damping.

Dallard et al.'s limiting number is N_L = 8πfMζ/k (their equation 9, p. 28). It assumes the walkers are spread uniformly over the whole span, and that the mode is sinusoidal and normalised to unity, so that the squared mode shapes of the walkers sum to N/2 (p. 28). The walkers' negative damping is then kN/2, and N_L is the number at which it equals the mode's damping c = 4πfMζ. Below N_L the sway dies. Above it the sway grows at the mode's own frequency, from any small start, at the rate σ = (kN/2 − c)/(2M). The force follows the deck's velocity, so no outside rhythm drives the growth.

N_L is twice the antinode number 2ζωM/k, since walkers spread over a sine count half as much each: 32.2 walkers at 0.6% damping, against N_L = 64.34.

At 0.6% damping, N_L is 64.34 walkers, and with no walkers the mode's sway dies with an e-folding time of 1/(ζω) = 33.2 s. At 0.8%, N_L is 85.79 walkers and the e-folding time is 24.9 s.

### In the scene

Three decks, each a body of 160 t on a spring of k = 4.0426 × 10⁶ N/m, each alone on its line, so that the closed form is checked at every step (A9.25). Each starts 1 cm to the side, at rest, is stepped every 10 ms by velocity Verlet, and stops at 10 s.

Empty deck: damping 2 × 0.006 × M × ω = 9 651 kg/s, and no walkers.

Low crowd: the same damping, and the walkers' dashpot of −(N/2) × 300 N s/m with N = 1.3 × 432 m² = 561.6 walkers, that is −84 240 kg/s.

High crowd: damping 2 × 0.008 × M × ω = 12 868 kg/s, and N = 1.5 × 432 m² = 648 walkers, that is −97 200 kg/s.

The walkers' dashpot is a named source, "walkers" (A9.3).

The walker count comes from the opening day as Dallard et al. report it: a maximum of 2000 people on the deck at any one time, at a density of 1.3 to 1.5 people per square metre (p. 20). The south span is 108 m long and the deck is 4 m wide (p. 17), so 432 m² at that density holds 561.6 to 648 people if spread evenly. As a check, 2000 people spread over the three spans, 333 m by 4 m, is 1.50 per m², and the south span's share of the 2000 by length is 649.

### Look

At t = 2 s the Empty deck is at −7.645 mm (the calculator's −7.651 mm), the Low crowd at −12.557 mm (−12.567 mm) and the High crowd at −13.318 mm (−13.328 mm).

At t = 5 s they are at 8.600 mm, 32.100 mm and 37.391 mm.

At t = 10 s the Empty deck is at 7.397 mm, which is the envelope 10 mm × e^(−0.3016) = 7.396 mm; the Low crowd is at 102.98 mm and the High crowd at 139.67 mm.

The Low crowd's growth rate is σ = 0.2331 /s and the High crowd's 0.2635 /s, so their sways multiply by e every 4.3 s and every 3.8 s.

### Evidence

No row of the evidence panel sets a threshold beside a measurement, because Dallard et al. print no measured N_L. The comparison is an inequality. The opening-day crowd on the south span, 562 to 648 walkers, is 6.5 to 10 times N_L (64 to 86). The formula says the sway grows, and Dallard et al. saw it grow: the movement built up while many people were on the affected spans and died down when they stopped walking (p. 21).

Turned round, the damping that keeps the opening-day crowd stable, ζ = Nk/(8πfM), is 5.2% of critical for 562 walkers and 6.0% for 648. That is 6.5 to 10 times the 0.6 to 0.8% measured. The retrofit was designed for damping "in excess of 20% of critical" (Dallard et al., synopsis).

### What it shows

With damping at its measured 0.6 to 0.8%, the south span's sway grows once 64 to 86 walkers are on it, and the opening-day density put 562 to 648 on it. The growth is exponential at the mode's frequency, with an e-folding time of 3.8 to 4.3 s.

The law was measured only to 30 mm of amplitude (Figs 10 and 12, pp. 21–24). The envelope 10 mm × e^(σt) passes 30 mm at 4.7 s for the Low crowd and at 4.2 s for the High crowd; the sway itself touches the envelope once a half period, every 0.625 s, so it first exceeds a level within that time after these instants. Past that the run carries the law on, and what it shows there is the law extended beyond its measurements. Dallard et al. give the maximum lateral acceleration on the bridge as 200 to 250 milli-g (p. 21). If that maximum were on this mode at 0.80 Hz, it would be an amplitude of 78 to 97 mm. The Low crowd's envelope reaches 78 mm at 8.8 s and 97 mm at 9.7 s; the High crowd's reaches them at 7.8 s and 8.6 s.

### Try

Give the Low crowd N = 0.14 × 432 = 60.5 walkers, with its dashpot at −(N/2) × 300 N s/m: its sway dies, with an e-folding time of 553 s. Give it N = 0.16 × 432 = 69.1 walkers and it grows, with an e-folding time of 446 s. The threshold, N_L/432 = 0.149 per m², lies between.

Add a dashpot of 100 000 kg/s to the High crowd, as a damper would. That is 6.2% of critical on this mode, above the 6.0% that 648 walkers need, and its sway dies with an e-folding time of 20.4 s.

### Build it yourself

```python
rows = find("OSCILLATORS").measurements
frequency = rows["Millennium Bridge, south span, lateral"].value
mass = rows["Millennium Bridge, south span, modal mass, measured"].value
walker = rows["Millennium Bridge, damping per walker"].value
low = rows["Millennium Bridge, damping ratio measured, low end"].value
high = rows["Millennium Bridge, damping ratio measured, high end"].value
lower = rows["Millennium Bridge, opening day, lower density"].value
upper = rows["Millennium Bridge, opening day, upper density"].value
length = rows["Millennium Bridge, south span, length"].value
width = rows["Millennium Bridge, deck width"].value
omega = 2 * PI * frequency
stiffness = mass * omega * omega
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
sway = decimal("0.01", METRE)
_deck(scene, "Empty deck", "0.6", mass, stiffness, 2 * low * mass * omega, None, None, sway)
_deck(scene, "Low crowd", "0", mass, stiffness, 2 * low * mass * omega,
      lower * length * width / 2 * walker, "walkers", sway)  # fmt: skip
_deck(scene, "High crowd", "-0.6", mass, stiffness, 2 * high * mass * omega,
      upper * length * width / 2 * walker, "walkers", sway)  # fmt: skip
scene.stop_at_time(decimal("10", SECOND))
```

`_deck` adds the body, its spring and its dashpot to a fixed point 1 m to its left, and the walkers' dashpot, −(N/2) × 300 N s/m for N walkers, with its source named. The code reads each figure from the dataset by its page, as the preset does.

### Sources

P. Dallard, A. J. Fitzpatrick, A. Flint, S. Le Bourva, A. Low, R. M. Ridsdill Smith and M. Willford, "The London Millennium Footbridge", The Structural Engineer 79(22), 17–33 (2001): pp. 17 (spans, deck), 20 (opening day), 21 (movement, damping, accelerations), 24–25 (pedestrian tests), 27 (force coefficient), 28 (equation 9 and N_L), 33 (Table 3), and the synopsis (the retrofit's damping); MIT 8.03 (Walter Lewin), Lecture 2, damped free oscillations; MIT 18.03 (Arthur Mattuck), Lecture 10.
