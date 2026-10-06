### The question

Boltzmann derived his H-theorem, entropy that never falls, from laws of motion that run equally well backwards. Loschmidt (1876) asked how an irreversible law can come from reversible ones. Mark Kac built a model (1956) in which both sides of the argument can be computed exactly.

### The calculator's answer

N = 2000 balls sit on a ring of 2000 sites, all white. Each of the ring's edges is marked with chance 0.1; here m = 200 are marked. Each tick every ball moves one site clockwise, and a ball that crosses a marked edge changes colour (A12.78).

Boltzmann's way of counting: a ball's chance of crossing a mark is μ = m/N = 0.1, whatever its colour. Then a share μ of the black balls turns white and μ of the white turns black, and the difference δ = (black − white)/N shrinks each tick by 1 − 2μ:

    δ(t) = (1 − 2μ)^t δ(0) = −0.8^t,

−0.8 at t = 1, −0.64 at 2, −0.107 at 10, approaching zero for ever. This assumption, that crossing a mark is independent of colour, is Boltzmann's Stosszahlansatz.

The exact motion says otherwise. After N = 2000 ticks every ball has gone round once and crossed every one of the 200 marks: an even number of colour changes. Every ball is white again at t = 2000, and the ring repeats.

### In the scene

The ring, its marks drawn from seed 1, one move a tick, for 4100 ticks. The upper plot shows δ, the dashed curve Boltzmann's −0.8^t; the lower plot ln W = ln C(N, black).

### Look

At t = 1 s, δ = −0.800, as Boltzmann's count gives: in the first tick each ball's colour and its mark are independent.

At t = 3 s, δ = −0.550 beside the count's −0.512.

At t = 10 s, δ = −0.058 beside −0.107, ln W = 1378.9; the most probable value, at δ = 0, is ln C(2000, 1000) = 1382.3.

From t = 20 to 1990 s, δ wanders within a few hundredths of zero.

At t = 1999 s, δ = −0.800 again: the run mirrors its first ticks.

At t = 2000 s, δ = −1, ln W = 0: every ball is white.

### What it shows

The colours even out as the second law says, and the exact motion returns. Both are true. Boltzmann's count fails once the balls carry a memory of the marks they crossed, correlations the count throws away; for t much less than N the memory hardly matters, and the count is a good description. The arrow lies in the start (all white, a state of one arrangement in 2²⁰⁰⁰) and in the short times we watch; the recurrence time grows with N. [Kac's ring run backwards](preset:KAC_RING_BACKWARDS) turns every ball round.

### Try

Mark 30 percent of the edges: δ falls as 0.4^t, faster, and returns at the same 2000 or 4000 ticks, set by the parity of the marks.

### Build it yourself

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_kac_ring("Ring of 2000", 2000, 0.1, seed=1)
scene.stop_at_time(decimal("4100", SECOND))
```

### Sources

M. Kac, "Probability and Related Topics in Physical Sciences" (1959), chapter III; J. Loschmidt, "Sitzungsberichte der Akademie der Wissenschaften Wien" 73, 128 (1876). G. A. Gottwald and M. Oliver, 'Boltzmann's dilemma: an introduction to statistical mechanics via the Kac ring', "SIAM Review" 51, 613 (2009). Stanford Statistical Mechanics (Susskind), Lec. 7.
