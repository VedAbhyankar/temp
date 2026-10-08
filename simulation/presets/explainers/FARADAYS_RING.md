**The question.** On 29 August 1831 Faraday wound two coils on an iron ring, joined one to a battery and the other to a galvanometer, and saw the galvanometer swing when the battery's circuit was made, swing the other way when it was broken, and rest while the current was steady. Does a pair of rings in air do the same, and with what numbers?

**The calculator's answer.** Two coaxial copper rings 5 cm in radius and 5 cm apart couple through Maxwell's mutual inductance, M = 24.704 nH, a coupling M/L = 0.0927 (A11.23). Round each ring Kirchhoff's law reads L dI/dt + M dI_other/dt + R I = EMF. A battery of 1 mV in the first drives it toward EMF/R = 0.58000 A; while its current rises, −M dI₁/dt drives the second ring the other way. The charge through the second ring at make is −M ΔI₁/R = −8.31 μC, and +8.31 μC at break: two pulses of equal size and opposite sign, none while the current is steady.

**In the scene.** A line along the common axis. The battery's coil at 0 and the galvanometer's coil at 0.05 m, stepped together by the implicit midpoint rule every 2 μs (A11.28). The battery is joined at t = 0 and broken at 2 ms; the run stops at 4 ms.

**Look.**

*t = 0.0001 s.* The battery's coil carries 0.277 A, rising; the galvanometer's coil −18.28 mA, the pulse at make.

*t = 0.0005 s.* 0.5568 A and −6.82 mA: the pulse dies as the first current settles.

*t = 0.0019 s.* 0.579996 A, steady, and −3.4 μA in the galvanometer's coil: nothing while the current is steady.

*t = 0.0021 s.* The battery broken: its coil's current falls through 0.3006 A, and the galvanometer's coil carries +18.34 mA, the pulse at break, as large as the first and the other way.

*t = 0.004 s.* Both currents below 3 μA. The ledger: the battery gave 1.07035 μJ, the rings made 1.06977 μJ of heat; the gap, 0.58 nJ, is the share the step's straight-line source makes at the moment of the break (A11.30).

**What it shows.** Faraday's pattern exactly: a change of current in one circuit drives the other, a steady current does nothing. Faraday printed no number for his swings, so the run sets the pattern beside his report with no verdict (D11b.1). His iron multiplied M by roughly its permeability, a factor of hundreds by estimate; the air-cored rings keep the pattern and lose the size.

**Try.** Move the galvanometer's coil to 0.02 m: M grows and so do the pulses. Make the battery's coil 10 turns: its L grows a hundredfold, its current rises ten times more slowly, and the pulses spread.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.000002", SECOND))
for name, at in (("Battery's coil", "0"), ("Galvanometer's coil", "0.05")):
    scene.add_ring(name, decimal(at, METRE), decimal("0.05", METRE), decimal("0.001", METRE))
scene.drive_ring(
    "Battery's coil", decimal("0.001", VOLT), switched_off_at=decimal("0.002", SECOND)
)
scene.stop_at_time(decimal("0.004", SECOND))
```

**Sources.** M. Faraday, laboratory diary, 29 August 1831, and "Experimental Researches in Electricity", First Series, Phil. Trans. R. Soc. 122, 125 (1832), §§ 27-30 (read in the Internet Archive's scan philtrans01461252); the diary to read; J. C. Maxwell, A Treatise on Electricity and Magnetism (1873), Vol. 2, art. 701; MIT 8.02 Spring 2002 (W. Lewin), Lecture 20.
