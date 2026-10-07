**The question.** A magnet of 1 A m² is carried at 1 m/s along the axis of a ring of copper wire, 5 cm in radius, bent from wire 1 mm in radius. In Tier 11a the ring is a loop whose current is whatever the user types, and it sits dark. Faraday asked in 1831 whether a magnet could make a current. Does the ring answer, and how hard does it push back?

**The calculator's answer.** With the magnet z from the ring's plane the flux through the ring is Φ(z) = μ₀ p a²/(2 (a² + z²)^(3/2)): 1.12397 μWb at z = 10 cm. Faraday's law gives the EMF round the ring, −dΦ/dt = −Φ′(z) dz/dt, 26.9753 μV in size at 10 cm and at most 215.802 μV at z = a/2 = 2.5 cm (A11.20). The ring's resistance is ρ 2πa/(πb²) = 1.72414 mΩ with the annealed-copper standard, its self-inductance μ₀ a (ln(8a/b) − 7/4) = 0.26650 μH, and its time constant L/R = 0.15457 ms (A11.22). That is short beside the 0.05 s the magnet takes to cross a ring's radius, so the current follows EMF/R: 15.646 mA at 10 cm, 125.165 mA at 2.5 cm, lagging by at most (L/R²) max|dEMF/dt| = 1.35 mA. The current pushes the magnet back with I Φ′(z), 0.42205 μN at 10 cm, and the ring turns the work against that push into heat (Lenz's law, A11.21).

**In the scene.** A line along the ring's axis. The magnet is a body without a mass, carried at −1 m/s from 0.2 m; the ring sits at 0. The scene steps every 20 μs: the ring takes its exact step for the EMF held through the step, its EMF's change declared in the current's range (A11.24), and the magnet's push for the next step is the current times the flux's slope (A11.30). The run stops at 0.175 s, with the magnet at z = 2.5 cm.

**Look.**

*t = 0.1 s.* The magnet at 0.1 m. The ring reads I = −15.5687 ± 0.010 mA, EMF = −26.9753 μV and flux 1.12397 μWb, the calculator's numbers. The current trails EMF/R = 15.646 mA by 0.077 mA, which is τ times the current's own rate of change, the lag of a coil. The ledger: heat 7.559 nJ, the field's energy ½ L I² = 32.30 pJ, and −7.589 nJ of work by the push on the magnet; the gap, −2 pJ, is inside its range, and the account is kept (A11.31).

*t = 0.175 s.* The magnet at z = 2.5 cm, where the EMF peaks: −215.802 μV, and I = −125.157 ± 0.0011 mA against EMF/R = 125.165 mA; at the peak the EMF stands still for a moment and the lag closes. The heat has reached 647.6 nJ and the push's work −649.5 nJ; the field holds 2.087 nJ. The quasi-static ratio reads l/(c T) = 0.1 m/(c × 0.05 s) = 6.67 × 10⁻⁹: the field of the magnet's present place is the field everywhere in the scene, to that share (A11.26).

**What it shows.** A changing flux drives a current, and the current pushes back on what changed it. Every joule the ring turns into heat is a joule of work done against the push by whatever carries the magnet: the ledger closes to a few parts in 10⁴ of its rows, the share of the one step between an EMF and its push.

**Try.** Halve the step: the ledger's gap and the declared range on the current shrink. Set the ring superconducting: its current becomes −Φ/L, no heat is made, and the push stores its work in the ring's field. Reverse Lenz's law ([LENZ_REVERSED](preset:LENZ_REVERSED)).

**Build it yourself.**

```python
scene.set_step_size(decimal("0.00002", SECOND))
magnet = scene.add_object(
    "Magnet",
    decimal("0.2", METRE),
    decimal("-1", METRE_PER_SECOND),
    0.0 * METRE_PER_SECOND_SQUARED,
)
scene.add_ring("Ring", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE))
scene.carry_magnet("Magnet", decimal("1", AMPERE_METRE_SQUARED), magnet.id)
scene.stop_at_time(decimal("0.175", SECOND))
```

**Sources.** M. Faraday, "Experimental Researches in Electricity", First Series, Phil. Trans. R. Soc. 122, 125 (1832); MIT 8.02 Spring 2002 (W. Lewin), Lecture 16; Feynman, Lectures Vol. II, ch. 17.
