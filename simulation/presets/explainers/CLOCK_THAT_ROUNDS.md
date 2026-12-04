### The question

The Patriot battery at Dhahran held a tenth of a second in a register of 23 binary places and cut the rest off (A0.44): after 100 hours its clock stood 0.343 s behind, and its range gate 575.5 m behind the Scud. What if the register rounded to the nearest place instead?

### The calculator's answer

In units of $2⁻²³ s$, a tenth of a second is

$$ 0.1 × 2²³ = 838 860.8 $$

A cut keeps 838 860, rounding 838 861:

$$
cut: 0.8 × 2⁻²³ s = 9.54 × 10⁻⁸ s short each tick
nearest: 0.2 × 2⁻²³ s = 2.38 × 10⁻⁸ s long each tick
$$

The rounding clock runs ahead by a quarter of the cut's lag. Over the $3.6 × 10⁶$ ticks of 100 h:

$$
Δt = 3.6 × 10⁶ × 2.38 × 10⁻⁸ s = 0.0858 s
uΔt = 1676.4 m/s × 0.0858 s = 143.9 m
$$

### In the scene

The PATRIOT_CLOCK scene with A0.44 bent to "nearest": a Scud and the range gate fly side by side on one axis, the gate's speed scaled by the register's tick over 0.1 s. Steps of 360 s; the run stops at 100 h.

### Look

At t = 1 h, the clock is 0.86 ms ahead and the gate 1.44 m ahead of the Scud; the cut of PATRIOT_CLOCK is 3.43 ms and 5.76 m behind.

At t = 20 h, 17.2 ms and 28.8 m ahead; the cut's 68.7 ms and 115.1 m behind.

At t = 100 h, the clock is 85.8 ms and the gate 143.9 m ahead; PATRIOT_CLOCK's cut is 343.3 ms and 575.5 m behind. The position readings, printed to six figures at $6.03504 × 10⁸ m$, hide the gap; the register's lag reading shows it.

::: figure plot
xlabel: hours of uptime
ylabel: clock ahead of true time, s
curve: nearest, +0.2 × 2⁻²³ s a tick | 36000*x*0.2*2**-23 | 0 | 100
curve: cut, −0.8 × 2⁻²³ s a tick | -36000*x*0.8*2**-23 | 0 | 100
point: the run, nearest | 1 | 0.00086
point: the run, nearest | 20 | 0.0172
point: the run, nearest | 100 | 0.0858
caption: The clock's error against uptime for the two rules: straight lines of opposite sign, the rounding clock's a quarter as steep as the cut's. The dots are the run's readings at 1, 20 and 100 h.
:::

### What it shows

The drift is the fraction the register cannot hold, made ten times a second for 100 hours. The rule chosen sets its size and sign: rounding cuts it by four, and 143.9 m is still a missed intercept.

### Try

Set the places to 24: $0.1 × 2²⁴ = 1 677 721.6$, so a cut drops 0.6 of a unit, a rounding adds 0.4, and their ratio is 1.5. Set the register to "exact" for CLOCK_WITHOUT_A_LEAST_COUNT.

### Where the model stops

An alternate universe (A0.44 bent); the Patriot's register cut toward zero, and its measured lag belongs to PATRIOT_CLOCK.

### Sources

United States General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia*, GAO/IMTEC-92-26 (1992), the lag table and the Scud's speed; rounding to nearest, IEEE 754-2019 section 4.3.1; this bend, `docs/notes/tier_notes/tier0.md`, entry 39.
