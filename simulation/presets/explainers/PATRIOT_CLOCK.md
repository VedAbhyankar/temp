**The question.** On 25 February 1991 the Patriot battery at Dhahran had run for about 100 hours. Its computer counted time in tenths of a second and turned the count into seconds by multiplying by 1/10, held in a register 24 bits wide. How far behind was its time after 1, 8, 20, 48, 72 and 100 hours, and how far did that move the place where the radar looked for a Scud?

**The calculator's answer.** One tenth in base two repeats without end, 0.000110011001100…₂. The register kept 23 places after the point and dropped the rest:

held = ⌊2²³/10⌋ / 2²³ = 838860 / 8388608 s = 0.1 × (1 − 2⁻²⁰) s = 0.0999999046 s.

Each tick loses 0.1 × 2⁻²⁰ s = 9.54 × 10⁻⁸ s. After n ticks the register's time is n × held, and it lags the true time by

Δt = n × 0.1 × 2⁻²⁰ s.

An hour is 36 000 ticks, so Δt = 36 000 × 9.537 × 10⁻⁸ = 0.0034332 s; after 100 hours, 3 600 000 ticks, Δt = 360 000/2²⁰ s = 0.343322754 s. A target closing at speed u is then u Δt from where the register's time puts it. The GAO gives the Scud's speed as Mach 5, about 3750 miles an hour: 3750 × 1609.344 m / 3600 s = 1676.4 m/s, and u Δt = 575.55 m after 100 hours.

**In the scene.** A line, its clock stepped every 360 s, a tenth of an hour, to 100 hours. The scene keeps a clock register: tick 0.1 s, held in 23 binary places (`set_clock_register`). The **Scud** moves at 1676.4 m/s; the **Range gate** moves at 1676.4 m/s times held/0.1, the place the register's time gives for the same target. The two lines run for 100 hours to show the gap grow in proportion to the time; a real Scud flies for minutes, and the gap at any moment is the one the battery's uptime had built.

**Look.**

*t = 1 h.* The register's lag is 0.00343 s; GAO's Appendix II prints 0.0034 s. The gate trails the Scud by 5.76 m.

*t = 8 h.* Lag 0.0274658 s, printed 0.0275 s; gap 46.04 m.

*t = 20 h.* Lag 0.0686646 s, printed 0.0687 s; gap 115.11 m.

*t = 48 h.* Lag 0.164795 s, printed 0.1648 s; gap 276.26 m.

*t = 72 h.* Lag 0.247192 s, printed 0.2472 s; gap 414.39 m.

*t = 100 h.* Lag 0.343323 s, printed 0.3433 s. The Scud is at 6.03504 × 10⁸ m and the gate 575.546 m behind it. The Evidence panel sets each lag beside the GAO's figure: every one agrees to the last digit printed. Its verdicts read undecided, since the report states no uncertainty for its figures (A0.40).

**What it shows.** A clock that loses a fixed amount each tick drifts in proportion to its count: 2⁻²⁰ of the time, a microsecond a second. The GAO's column of range-gate shifts, 7, 55, 137, 330, 494 and 687 m, stands at about 2000 m/s times the lag (687/0.3433 = 2001 m/s); at the report's 3750 mph the shift is 575.5 m. The report does not say which closing speed its column used, and the preset keeps the speed it states. The drift alone was harmless while both times in a velocity estimate were converted the same way: Skeel found that a patch converted one of them more accurately, and the difference then carried the whole lag.

**Try.** Set the register to 47 places: the tenth is then short by 0.8 × 2⁻⁴⁷ s a tick, and the lag after 100 hours falls to 2.05 × 10⁻⁸ s; at 48 places it is 7.67 × 10⁻⁹ s. Set the step to 0.25 s and read the register's time: it is refused, since 0.25 s is no whole number of ticks (A0.48).

**Build it yourself.**

```python
scene.set_step_size(decimal("360", SECOND))
scene.set_clock_register(decimal("0.1", SECOND), 23)
speed = scud_speed()
scene.add_object("Scud", x=0.0 * METRE, v=speed, a=0.0 * METRE_PER_SECOND_SQUARED)
held = scene.clock_register()[1] / decimal("0.1", SECOND)
scene.add_object(
    "Range gate", x=0.0 * METRE, v=speed * held, a=0.0 * METRE_PER_SECOND_SQUARED
)
scene.stop_at_time(decimal("100", DIMENSIONLESS) * HOUR)
```

**Sources.** U.S. General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia*, GAO/IMTEC-92-26 (1992), Appendix II, p. 15, and p. 6 for the Scud's speed, "approximately MACH 5 (3750 mph)" (`simulation/datasets/patriot.py`); R. Skeel, "Roundoff Error and the Patriot Missile", *SIAM News* 25, no. 4 (1992), p. 11; MIT 8.01 Fall 1999 (Lewin), Lec. 1 (units and uncertainties).
