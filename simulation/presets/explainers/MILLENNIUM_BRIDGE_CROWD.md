### The question

On 10 June 2000 London's Millennium Bridge opened, and as the crowd on it grew, the deck began to sway sideways, so much that people held the rails. No wind was strong and no march kept step. Where did the energy come from, and why did it start only above a certain crowd?

### The calculator's answer

A span's sideways mode is an oscillator: a modal mass M on a stiffness k, losing energy to its own damping c = 2ζMω, with ω = √(k/M). A walker on a swaying deck widens the stance and pushes sideways in step with the deck's velocity. Arup's tests (Dallard et al.) found each walker's push to act, on average, as a damping of −c_w, c_w = 300 N s/m. With N walkers the net damping is c − N c_w, and the deck moves as

  x(t) = A e^(−(c − N c_w) t/(2M)) cos(ω_d t + φ).

Below N_c = 2ζωM/c_w the sway dies; above it the sway grows, at the deck's own frequency, from any small start. This is resonance's counterfeit: no outside rhythm drives it. The deck feeds itself through the walkers, so its growth is exponential, where a drive at resonance grows a swing linearly.

### In the scene

Two copies of the south span's first sideways mode, 0.77 Hz as Arup measured it, each a body of M = 500 t (chosen) on a spring of 1.17034 × 10⁷ N/m (0.770001 Hz) and a dashpot of 48 381 kg/s, a damping ratio of 1% (chosen). Each crowd is a dashpot of −N × 300 N s/m whose source is named, "walkers" (A9.3): 120 walkers on one deck, 200 on the other. The model's threshold is 48 381/300 = 161.3 walkers. Both decks start 1 cm aside, at rest. Stepped every 10 ms by velocity Verlet; each deck is alone on its line, so the oscillator's closed form, with a damping below zero where the walkers win, is checked at every step (A9.25).

### Look

At t = 10, the decks are near their balance in the swing: 120 walkers at x = −2.713 mm, 200 at −3.396 mm, each within its range of the closed form's −2.753 mm and −3.446 mm.

At t = 30, the 120-walker deck is at 5.53 mm, the 200-walker deck at 11.33 mm: the second already swings wider than its start.

### Evidence

The mode's frequency, 0.770001 Hz, beside Arup's 0.77 Hz: undecided, since the figure is printed without an uncertainty (A0.40). The model's threshold, 161.3 walkers, beside the 165 Strogatz et al. report, unverified until their paper is read: undecided for the same reason, and the threshold rests on the modal mass and damping, both chosen here.

### Evidence

The mode's frequency, 0.770001 Hz, beside Arup's 0.77 Hz: undecided, since the figure is printed without an uncertainty (A0.40). The model's threshold, 161.3 walkers, beside the 165 Strogatz et al. report: undecided for the same reason, and the threshold rests on the modal mass and damping, both chosen here.

### What it shows

A damping below zero turns a decaying swing into a growing one, at the structure's own frequency. The threshold is linear in the structure's damping: Arup's fix of 2001 to 2002 fitted 37 viscous dampers and some 50 tuned mass dampers, raising the damping and with it the crowd the bridge can carry.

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
    _deck(
        scene,
        name,
        height,
        mass,
        stiffness,
        damping,
        walker * float(crowd),
        "walkers",
        decimal("0.01", METRE),
    )
scene.stop_at_time(decimal("60", SECOND))
```

`_deck` adds the body, its spring and its dashpot to a fixed point 1 m to its left, and the walkers' dashpot of −N c_w with its source named.

### Sources

P. Dallard, A. J. Fitzpatrick, A. Flint, S. Le Bourva, A. Low, R. M. Ridsdill Smith and M. Willford, "The London Millennium Footbridge", The Structural Engineer 79(22), 17 (2001); S. H. Strogatz, D. M. Abrams, A. McRobie, B. Eckhardt and E. Ott, "Crowd synchrony on the Millennium Bridge", Nature 438, 43 (2005); I. Belykh et al., Nature Communications 12, 7223 (2021); MIT 8.03 (Walter Lewin), Lecture 2, damped free oscillations; MIT 18.03 (Arthur Mattuck), Lecture 10.
