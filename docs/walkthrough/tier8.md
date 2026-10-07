# Tier 8 in the sandbox: friction and a stack that rests

Tier 7 found where shapes touch and pushed them apart there, each step afresh and only along the normal. A stack of
three boxes sank and turned, and a steel block slid off a 30° steel slope. Tier 8 gives each contact a memory and a
grip. This walkthrough takes the two slope scenes that frame Coulomb's law, the stack with and without its memory,
then history, the everyday and a world that grips twice, and ends with what Tier 8 cannot do: a block that will not
bounce on a joint. At each moment it sets the number the sandbox prints beside the number worked by hand.

## Terms

The walkthroughs' fixed terms are defined in `docs/walkthrough/tier0.md` and used here as there. Tier 8
adds these. *A constraint* is a condition on the bodies' velocities, J w = target, kept by an impulse along Jᵀ; *its
row* J holds the coefficients. *A surface* is a name given to a body ("mild steel"); *the friction table* is the table that gives each
pair of surfaces a static coefficient μ_s, the most friction can give at rest per newton of push, and a kinetic one
μ_k, the friction while sliding per newton of push. *The angle of slip* is atan μ_s, the steepest slope a block stays
on. *Warm starting* starts each step's solve from the impulses of the step before.

## Where it is shown

Each preset's scene names its surfaces and its friction table; Tier 8's solver is chosen by
choosing friction, a joint or warm starting. The Laws table reads energy `changes` once friction slides, its work
turned to heat (A8.17).

## The path


1. Coulomb's ceiling not reached: [A steel block holds on a 30° steel slope](preset:BLOCK_HOLDS_ON_A_SLOPE)
2. Past the angle of slip: [A steel block slides down a 40° steel slope](preset:BLOCK_SLIDES_DOWN_A_SLOPE)
3. The memory: [Three stacked boxes rest, remembered](preset:STACK_RESTS)
4. Without it: [Three stacked boxes, solved with no memory](preset:STACK_WITHOUT_MEMORY)
5. History: [Amontons's greased third on a 30° slope](preset:AMONTONS_GREASED_THIRD)
6. The everyday: [A skate's blade on an icy slope](preset:SKATE_ON_AN_ICY_SLOPE)
7. A world bent: [A world whose surfaces grip twice as hard as they press](preset:A_WORLD_THAT_GRIPS_TWICE)

## 1. The block holds

Load the first preset. The block, 1 kg, rests on a slope tilted 30°. Its weight's part along the slope is
m g sin 30° = 9.82022 × 0.5 = 4.91011 N, and its push into the slope m g cos 30° = 8.50456 N. Static friction can give
0.74 × 8.50456 = 6.29337 N. Run to 0.2 s: the block reads (−0.275, 0.476314) m at every moment, its velocity
±8.2e-15 m/s. The force friction gives is 4.91011 N, what keeps the block still, below its ceiling. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| to a body's acceleration: 0.0339 m/s² for a body at rest, 0.34% of its pull, and 1.458e-4 m/s² more for each m/s of its speed; the ranges are the model's and leave it out.

## 2. The block slides

The second preset tilts the same steel to 40°. Now the block needs m g sin 40° = 6.31232 N and the ceiling is
0.74 × 7.52273 = 5.56682 N: it slides, and kinetic friction gives 0.57 × 7.52273 = 4.28796 N. At t = 0.001 the
velocity reads (−0.00155075, −0.00130123) m/s, whose length, 0.00202437 m/s, is a dt with
a = g (sin 40° − 0.57 cos 40°) = 2.02437 m/s². At t = 0.2 it reads 0.404872 m/s along the slope against the law's
0.404874 m/s, inside the range. The first step began with the point sticking; its friction reached the ceiling with
the point still moving, so it slid from the step's start, at μ_k (A8.2).

## 3. and 4. The stack, with and without its memory

STACK_RESTS runs Tier 7's three boxes under Tier 8's solver. At t = 0.001 Box 3 moves down at 0.00208264 m/s: the
first step remembers nothing. From then on each step starts from the impulses of the step before, 0.0147303 N s at
each floor corner, and the boxes rest. At t = 1 Box 3 reads 0.499994 m, 6 micrometres below its start, ±3.8e-5 m.

STACK_WITHOUT_MEMORY turns warm starting off. At t = 0.2 Box 3 reads 0.499494 m: 0.506 mm down, Tier 7's figure, its
range ±9.8 mm. The same solver and the same passes; the memory is the difference.

## 5. to 7. A greased third, a skate, a sticky world

Amontons's third cannot hold a block on a 30° slope (tan 30° = 0.577): it slides at
g (sin 30° − cos 30° / 3) = 2.07526 m/s², and the run reads 0.415052 m/s at 0.2 s. A skate's 0.0046 takes
0.0391 m/s² from the frictionless 4.91011 m/s², and the run reads 0.974197 m/s at 0.2 s against 0.974198 m/s worked by
hand. With μ_s = 2 a block holds on a 60° slope: it needs 8.50456 N and can be given 9.82022 N.

## What Tier 8 cannot do

`tests/test_tier8_hung_from_a_spring.py` hangs a block on a distance joint where a 100 N/m spring would hang it,
pulls it 5 cm down and lets go. A spring would bounce it with the period 2π √(m / k) = 0.62832 s. A joint is rigid,
and soft constraints are forbidden at Tier 8: the block does not bounce. Tier 9 adds the spring.
