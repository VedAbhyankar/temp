### The question

Two ships pass, each at 60 m/s, one east and one west. Seen from either, how fast is the other going? Galileo's subtraction gives 120 m/s, for any speeds at all (A1.13). This world bends A1.13 to a universe with a limiting speed of 100 m/s, which no body reaches: a preview of Tier 13a's relativity, where the limit is the speed of light.

### The calculator's answer

With a limiting speed $c′$, a body at $u$ seen from a frame moving at $v$, along one line, moves at

$$ w = (u − v) / (1 − uv/c′²) $$

For the two pairs, with $c′ = 100 m/s$:

$$
u = +60, v = −60 m/s:   w = 120 / (1 + 3600/10 000) m/s = 120/1.36 m/s = 88.24 m/s
u = +6, v = −6 m/s:   w = 12 / (1 + 36/10 000) m/s = 12/1.0036 m/s = 11.957 m/s
$$

against Galileo's 120 and 12. The departure from the subtraction is a part in $uv/c′²$.

::: figure plot
xlabel: each ship's speed s, m/s
ylabel: one ship's speed read from the other, m/s
curve: Galileo, 2s | 2*x | 0 | 100 | 4 3
curve: limit 100 m/s, 2s/(1 + s²/c′²) | 2*x/(1 + x*x/10000) | 0 | 100
curve: the limit, 100 m/s | 100 + 0*x | 0 | 100 | 2 3
point: the run's pairs and the 90 m/s pair | 6 | 11.957
point: the run's pairs and the 90 m/s pair | 60 | 88.24
point: the run's pairs and the 90 m/s pair | 90 | 99.45
caption: The speed one ship reads of the other against each one's speed: Galileo's straight line and the bent world's curve, which leaves the line as the speeds near the limit and stays below 100 m/s.
:::

### In the scene

A plane with A1.13 bent to a limit of 100 m/s. Ships A and B pass at 60 m/s east and west, C and D at 6 m/s. The ships move as in our universe; only what one reads of another differs. The run stops at 6 s, after A and B have passed. The step is 10 ms.

### Look

At $t = 0 s$, A seen from B moves at 88.24 m/s, against Galileo's 120 m/s; C seen from D at 11.957 m/s, against 12.

At $t = 2 s$, the ships have moved 120 m and 12 m, and every relative reading is the same: the velocities are constant.

At $t = 4.17 s$, A and B are level, 30 m apart across, and at $t = 6 s$, 220 m past each other along $x$, the run stops with the readings as at the start.

### What it shows

The ratio of reading to subtraction separates a world where velocities add from one where they do not, by the size of the speeds against the limit:

$$
88.24 / 120 = 0.735,   11.957 / 12 = 0.996
$$

With the limit at the speed of light, two ships at 60 m/s depart from the subtraction by

$$ uv/c² = 3600 / (2.998 × 10⁸)² = 4 × 10⁻¹⁴ $$

and the subtraction is right to thirteen places: Galileo's ship could not tell. No pair reads a speed above $c′$; two ships at 90 m/s read

$$ 180 / (1 + 8100/10 000) m/s = 180/1.81 m/s = 99.45 m/s $$

### Try

Set the limit to 1000 m/s: the fast pair reads 119.57 m/s. Set it to 70 m/s: 69.2 m/s, just under the limit. Give a ship 100 m/s: refused (A13.4). Set the limit to 0, ours: 120 and 12 m/s again.

### Where the model stops

An alternate universe (A1.13 bent): only the readings follow Lorentz's rule, and the ships' own clocks and lengths, which Tier 13a's relativity also changes, stay Galilean.

### Sources

Galileo, *Dialogue Concerning the Two Chief World Systems*, Second Day (the ship), the subtraction of velocities (A1.13); Einstein's law of composition of velocities, as `physics/relativity/special/lorentz.py` states it (A13.11), which Tier 13a derives; the bend is logged in `docs/notes/tier_notes/tier1.md`, entry 35.
