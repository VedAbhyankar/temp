### The question

Achilles runs at 10 m/s from the origin. Four tortoises start 100 m ahead of him, at 5, 2, 1 and 0.1 m/s. When does he reach each, and what do the four times say about Zeno's race?

### The calculator's answer

He meets a tortoise of speed $v$ when

$$
10t = 100 + vt
⇔ t = 100/(10 − v)
$$

in seconds. Zeno's stages form a geometric series of ratio $r = v/10$ summing to the same moment:

$$ 10 s + 10r s + 10r² s + … = 10 s / (1 − r) $$

| $v$, m/s | 5 | 2 | 1 | 0.1 |
|---|---|---|---|---|
| $r$ | 0.5 | 0.2 | 0.1 | 0.01 |
| $t$, s | 20 | 12.5 | 11.111 | 10.101 |

As $r → 0$ the meeting falls toward 10 s, Achilles's time for the first 100 m; as $r → 1$ it recedes without end.

### In the scene

Achilles at the origin at 10 m/s; four tortoises at 100 m at 5, 2, 1 and 0.1 m/s, each pair with a meeting watch. The run stops at 21 s. The step is 1 ms.

### Look

::: figure run
mark: 10.101 | t = 10.101 s: past the 0.1 m/s tortoise
mark: 12.5 | t = 12.5 s: past the 2 m/s tortoise
mark: 20 | t = 20 s: past the 5 m/s tortoise
caption: Achilles's line and the four tortoises' against time, read from the run: the steep line crosses each shallower one in turn, the slower the tortoise the sooner.
:::

At $t = 10 s$, Achilles is at 100 m, and the tortoises at 150, 120, 110 and 101 m.

At $t = 10.101 s$, he passes the 0.1 m/s tortoise, at 101.01 m.

At $t = 11.111 s$, he passes the 1 m/s tortoise, at 111.11 m.

At $t = 12.5 s$, he passes the 2 m/s tortoise, at 125 m.

At $t = 20 s$, he passes the 5 m/s tortoise, at 200 m; the run stops at 21 s, with Achilles 5 m ahead of it.

### What it shows

::: figure plot
xlabel: ratio r = v / 10
ylabel: meeting, s
curve: t = 10 s / (1 − r) | 10/(1 - x) | 0 | 0.6
point: the run's meetings | 0.01 | 10.101
point: the run's meetings | 0.1 | 11.111
point: the run's meetings | 0.2 | 12.5
point: the run's meetings | 0.5 | 20
caption: The meeting against the series' ratio: the sum $10 s / (1 − r)$ rises from 10 s and grows without bound as $r$ nears 1. The dots are the run's four meetings.
:::

Every one of Zeno's races ends, and the ratio $r$ sets when: the series has infinitely many stages and a finite sum, $10 s / (1 − r)$.

### Try

Set a tortoise to 10 m/s, $r = 1$: the meeting equation has no root and the watch fires nothing (CHASE_AT_EQUAL_SPEEDS).

### Where the model stops

The runners are points at steady speeds (A0.13).

### Sources

Zeno's race of Achilles and the tortoise, as Aristotle reports it (*Physics* VI.9, 239b). The speeds are labelled assumptions chosen so that the ratios r span two decades; the millimetre cut for the stages is labelled too.
