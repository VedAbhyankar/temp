### The question

On 25 February 1991 the Patriot battery at Dhahran had run for about 100 hours. Its computer counted time in tenths of a second and converted the count to seconds with 1/10 held in a 24-bit register. How far behind was its time after 1, 8, 20, 48, 72 and 100 hours, and how far did that move the place where the radar looked for a Scud?

### The calculator's answer

A tenth in base two repeats without end, $0.000110011001100…₂$. The register kept 23 places after the point and cut the rest:

$$ held = 838 860 / 2²³ s = 0.1 × (1 − 2⁻²⁰) s $$

Each tick loses $0.1 × 2⁻²⁰ s = 9.54 × 10⁻⁸ s$, so after $n$ ticks the clock lags by

$$ Δt = n × 0.1 × 2⁻²⁰ s $$

| hours | 1 | 8 | 20 | 48 | 72 | 100 |
|---|---|---|---|---|---|---|
| ticks $n$ | 36 000 | 288 000 | 720 000 | 1 728 000 | 2 592 000 | 3 600 000 |
| lag $Δt$, s | 0.00343 | 0.0275 | 0.0687 | 0.1648 | 0.2472 | 0.3433 |

A Scud at the GAO's Mach 5, 3750 mi/h = 1676.4 m/s, covers in the last lag

$$ uΔt = 1676.4 m/s × 0.3433 s = 575.5 m $$

### In the scene

The line is drawn in the Scud's own frame: the Scud rests at 0, and the Range gate, the place the register's time gives for it, moves at

$$ −1676.4 m/s × 2⁻²⁰ = −1.599 mm/s $$

Seen from the ground both would sit $6 × 10⁸ m$ out, and a gap of hundreds of metres would be a dot's width. The clock register has a tick of 0.1 s in 23 binary places; the scene steps every 360 s to 100 hours. A real Scud flies for minutes: the two lines run for 100 hours to show the gap the battery's uptime had built at each hour.

### Look

::: figure run
caption: The Scud and the range gate against time in the Scud's frame, read from the run: the Scud's flat line at 0 and the gate's straight line falling behind it, 575.5 m after 100 hours. The gap grows in proportion to the count of ticks.
:::

At t = 1 h, the register lags 0.00343 s and the gate trails the Scud by 5.76 m.

At t = 8 h, the lag is 0.0275 s; the gap 46.0 m.

At t = 20 h, 0.0687 s; 115.1 m.

At t = 48 h, 0.1648 s; 276.3 m.

At t = 72 h, 0.2472 s; 414.4 m.

At t = 100 h, the register lags 0.3433 s and the gate stands 575.5 m behind the Scud, which has flown $6 × 10⁸ m$ from the ground. The status bar gives the register's own reading, 359 999.6567 s.

### What it shows

A clock that loses a fixed amount each tick drifts in proportion to its count: $2⁻²⁰$ of the time, about a microsecond each second. The drift was harmless while both times in a velocity estimate were converted alike; Skeel found that a patch had converted one of them more accurately, and the difference then carried the whole lag.

### Try

Set the register to 47 places: the lag after 100 hours falls below $10⁻⁸ s$. Set A0.44 to "nearest" (CLOCK_THAT_ROUNDS) or "exact" (CLOCK_WITHOUT_A_LEAST_COUNT).

### The measurement

GAO's Appendix II prints the lags 0.0034, 0.0275, 0.0687, 0.1648, 0.2472 and 0.3433 s. Each is printed to 0.0001 s, a standard uncertainty of

$$ σ = 0.0001 s / √12 = 2.9 × 10⁻⁵ s $$

and every run lag agrees, from 0.18σ at 48 h to 1.23σ at 20 h.

::: figure plot
xlabel: hours of uptime
ylabel: lag, s
curve: Δt = n × 0.1 × 2⁻²⁰ s | 36000*x*0.1*2**-20 | 0 | 100
point: GAO, Appendix II | 1 | 0.0034 | 0.000029
point: GAO, Appendix II | 8 | 0.0275 | 0.000029
point: GAO, Appendix II | 20 | 0.0687 | 0.000029
point: GAO, Appendix II | 48 | 0.1648 | 0.000029
point: GAO, Appendix II | 72 | 0.2472 | 0.000029
point: GAO, Appendix II | 100 | 0.3433 | 0.000029
caption: The register's lag against the battery's uptime: the straight line of the truncated tenth, and the six lags GAO printed, each on it within its least count.
:::

The report's gate shifts, 7 to 687 m, stand at about 2000 m/s times the lag; at the 3750 mi/h the report states for the Scud the shift is 575.5 m. The report gives no speed for that column, so the shift is left undecided.

### Where the model stops

The Scud flies on a straight line at a steady speed (A0.13); the radar's tracking gate, its geometry and the Scud's descent are left out.

### Sources

U.S. General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia*, GAO/IMTEC-92-26 (1992), Appendix II, p. 15, and pp. 5 to 6 for the Scud's speed (`simulation/datasets/patriot.py`); R. Skeel, "Roundoff Error and the Patriot Missile", *SIAM News* 25, no. 4 (1992), p. 11; MIT 8.01 Fall 1999 (Lewin), Lec. 1 (units and uncertainties).
