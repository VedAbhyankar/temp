### The question

On 10 June 2000 London's Millennium Bridge opened, and as the crowd on it grew, the deck began to sway sideways, so much that people held the rails. No wind was strong and no march kept step. Where did the energy come from, and why did it start only above a certain crowd?

### The calculator's answer

A span's sideways mode is an oscillator: a modal mass M on a stiffness k, losing energy to its own damping c = 2ζMω, with ω = √(k/M). A walker on a swaying deck widens the stance and pushes sideways in step with the deck's velocity. Arup's tests found each walker's push to act, on average, as a damping of −c_w, c_w = 300 N s/m, "over the frequency range 0.5 to 1.0 Hz" (Dallard et al. 2001, p. 27). With N walkers the net damping is c − N c_w, and the deck moves as

  x(t) = A e^(−(c − N c_w) t/(2M)) cos(ω_d t + φ).

Below N_c = 2ζωM/c_w the sway dies; above it the sway grows, at the deck's own frequency, from any small start. This is resonance's counterfeit: no outside rhythm drives it. The deck feeds itself through the walkers, so its growth is exponential, where a drive at resonance grows a swing linearly.

### Which critical crowd

N_c = 2ζωM/c_w puts every walker at the mode's antinode, where the deck's displacement is greatest and a walker's push counts in full. Dallard et al. (pp. 27–28) give N_L = 8πfMζ/k, with k = c_w here, for walkers spread evenly over a sinusoidal mode: a walker at a point where the mode's shape is φ counts φ², the mean of sin² over the span is 1/2, and twice as many walkers are needed. So N_L = 2 N_c = 4ζωM/c_w. The scene puts every walker's dashpot on the one modal body, so its threshold is the antinode form, N_c; Dallard's N_L for the same mode is twice it.

### In the scene

Two copies of a sideways mode like the south span's first, which Dallard et al. measured at 0.80 Hz (Table 3, p. 33), each a body of M = 500 t (chosen) on a spring of 1.17034 × 10⁷ N/m (0.770001 Hz, a little below the measured 0.80 Hz) and a dashpot of 48 381 kg/s, a damping ratio of 1% (chosen). The dashpot is 1% of critical damping, 2 × 0.01 × M × ω = 48 380.6 kg/s, rounded to 48 381 kg/s, and sets the threshold near 161: the bridge's measured damping was 0.6 to 0.8% of critical (p. 21) and the design had assumed 0.5%. On this model's mass those would put the antinode threshold at 96.8 to 129.0 walkers and at 80.6. Each crowd is a dashpot of −N × 300 N s/m whose source is named, "walkers" (A9.3): 120 walkers on one deck, 200 on the other. The model's threshold, in the antinode form, is 48 381/300 = 161.3 walkers (Dallard's form for the same mode, 322.5). Both decks start 1 cm aside, at rest. Stepped every 10 ms by velocity Verlet; each deck is alone on its line, so the oscillator's closed form, with a damping below zero where the walkers win, is checked at every step (A9.25).

### Look


At t = 10 s. The decks are near their balance in the swing: 120 walkers at x = −2.713 mm, 200 at −3.396 mm, each within its range of the closed form's −2.753 mm and −3.446 mm.

At t = 30 s. The 120-walker deck is at 5.53 mm, the 200-walker deck at 11.33 mm: the second already swings wider than its start.

At t = 60 s. The 120-walker deck sways within 4.76 mm, e^(−0.01238 × 60) × 10 mm as the formula gives; the 200-walker deck within 20.1 mm, e^(0.01162 × 60) × 10 mm. The Laws table names the walkers as the outside source that feeds the energy (A9.18).

### Evidence

The mode's frequency, 0.770001 Hz, beside Dallard et al.'s measured 0.80 Hz for the south span: undecided, since the figure is printed without an uncertainty (A0.40). No row sets the model's threshold beside a measured crowd: the figure of about 165 walkers is in none of the sources read (it is listed as untraced in docs/project/sources/TO_READ.md), and the threshold rests on the modal mass and damping, both chosen here.

### What it shows

A damping below zero turns a decaying swing into a growing one, at the structure's own frequency. The threshold is linear in the structure's damping. The retrofit added 37 viscous dampers (Taylor Devices, their maker; D. E. Newland, ICSV9, 2002, gives the same 37) and tuned mass dampers that the sources count differently: "over 50" (Newland), and 26 pairs for vertical motion, masses of 1 to 3 t (University of Manchester, Structural Concepts, citing Dallard et al.); a count of lateral tuned mass dampers is in no source read. Its design aimed at damping "in excess of 20% of critical" (Dallard et al., synopsis), against the 0.6 to 0.8% measured before it, so the crowd the bridge can carry rises in the same proportion.

### Try

Set the crowd to 161 and to 162: the sway barely changes in a minute, dying in one and growing in the other. Add a dashpot of 200 000 kg/s to the 200-walker deck, as the dampers did: its sway dies at once.

### Build it yourself


```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
mass, stiffness = decimal("500000", KILOGRAM), decimal("11703400", STIFFNESS)
damping = decimal("48381", DAMPING)
walker = decimal("300", DAMPING)
for name, height, crowd in (("120 walkers", "0.5", 120), ("200 walkers", "-0.5", 200)):
    _deck(scene, name, height, mass, stiffness, damping, walker * float(crowd), "walkers",
          decimal("0.01", METRE))  # fmt: skip
scene.stop_at_time(decimal("60", SECOND))
```

`_deck` adds the body, its spring and its dashpot to a fixed point 1 m to its left, and the walkers' dashpot of −N c_w with its source named.

### Sources

P. Dallard, A. J. Fitzpatrick, A. Flint, S. Le Bourva, A. Low, R. M. Ridsdill Smith and M. Willford, "The London Millennium Footbridge", The Structural Engineer 79(22), 17–33 (2001): the frequencies (Table 3, p. 33), the damping (p. 21), the force per walker and the critical number (pp. 27–28); MIT 8.03 (Walter Lewin), Lecture 2, damped free oscillations; MIT 18.03 (Arthur Mattuck), Lecture 10.
