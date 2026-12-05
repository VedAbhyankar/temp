### The question

Achilles runs at 10 m/s from the start; a tortoise 100 m ahead walks at 1 m/s. Each speed and the tortoise's place carry the least count of a speedometer or a tape: 10.0 ± 0.1 m/s, 1.0 ± 0.05 m/s, 100.0 ± 0.5 m. When do they meet, and how sure is the answer?

### The calculator's answer

With the central values they meet at $100/9 s = 11.11 s$. The meeting time is the gap over the closing speed, $t = d/(v_A − v_T)$, and the inputs bound both:

$$
t_{min} = 99.5 m / (10.1 − 0.95) m/s = 10.874 s
t_{max} = 100.5 m / (9.9 − 1.05) m/s = 11.356 s
$$

The meeting is a moment somewhere in

$$ t = 11.115 ± 0.241 s $$

### In the scene

Achilles at $x = 0$ with $10.0 ± 0.1 m/s$; the Tortoise at $100.0 ± 0.5 m$ with $1.0 ± 0.05 m/s$. A watch stops the run at the meeting. The step is 1 ms.

### Look

::: figure run
caption: The two runners' positions against time, read from the run; each carries a band, its range, too narrow to show at this scale. The bands first touch at 10.874 s and the run stops at 11.112 s.
:::

At $t = 0 s$, the gap is $100 ± 0.5 m$.

At $t = 10.874 s$, the earliest moment the inputs allow, the two bands on the $x$–$t$ graph first touch.

At $t = 11.112 s$, the run stops with Achilles at $111.12 ± 1.2 m$ and the tortoise at $111.112 ± 1.1 m$. The meeting's window is $11.115 ± 0.24 s$.

::: figure ranges
unit: s
xlabel: moment of meeting, s
range: the inputs' window | 10.874 | 11.356
point: central, 100/9 s | 11.111
point: the run stops | 11.112
caption: The meeting on a line of time: a window half a second wide, from 10.874 to 11.356 s, with the central values' 11.11 s inside it.
:::

### What it shows

Here the range is the answer: the least counts of the instruments make the meeting a stretch of half a second. A single moment, 11.11 s, would claim a precision the measurements do not have.

### Try

Halve each input's least count: the window's radius halves too, to about 0.12 s.

### Where the model stops

The speeds hold steady, each at one unknown value inside its range (A0.13); a runner whose speed wanders within the range is another problem.

### Sources

Zeno's race as Aristotle's *Physics* VI.9 reports it. The calculator's arithmetic is the project's, and the ranges are labelled assumptions, the least counts of a speedometer and a tape.
