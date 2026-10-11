# Ice spheres in Saturn's rings

An ice sphere of radius 2.75 cm and mass 0.1 kg is dropped onto a fixed ice floor from a height of 1.27 µm above
its lowest point's contact. Earth's pull (9.82 m/s² at the floor) gives it the first impact at 0.50 cm/s. Its
coefficient of restitution is not a number here: at each impact the engine reads e from the impact's own normal
speed v_n, by the law of Bridges, Hatzes and Lin.

## The law

Bridges, Hatzes and Lin (Nature 309, 333, 1984) measured the coefficient of restitution of frost-covered and
uncontrolled ice spheres of 2.75 cm radius, at impact speeds from about 0.05 to 2 cm/s. Their fit, as Hatzes,
Bridges and Lin (MNRAS 231, 1091, 1988) quote it, is

    e(u) = 0.32 u^(-0.24),   u the normal impact speed in cm/s, for u above 0.05 cm/s.

Written with the critical speed v_c, the speed at which the fit reaches 1, it is e = (v/v_c)^(-p) with p = 0.24 and
v_c = 0.32^(1/0.24) = 0.00867 cm/s. Below v_c the law is 1, as an elastic contact. The fit's constants are printed
to two figures, so each is held to half a unit of its last digit (0.32 ± 0.005, 0.24 ± 0.005); the papers' scatter
about the fit is not entered (see `simulation/datasets/ice_restitution.py`).

The law is stated for impacts above 0.05 cm/s. The fourth impact below falls at 0.052 cm/s, the last one this run
shows. Below the stated speeds, the engine keeps the monotone bounds only: e lies between the law at 0.05 cm/s and 1
(A7.23). That is why the run stops there.

## The bounces

The run's impacts, read from the contact log (`tools/run_preset.py`), against the law at the same v_n:

| Impact | Time (µs) | v_n (cm/s) | e read | Law at v_n | Speed after (cm/s) | Rebound height (µm) | Ratio of heights |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 510 | 0.5008 | 0.3778 | 0.3778 | 0.1892 | 0.1823 | 0.144 (from the drop, 1.27 µm) |
| 2 | 894 | 0.1879 | 0.4781 | 0.4780 | 0.0898 | 0.0411 | 0.225 |
| 3 | 1078 | 0.0909 | 0.5692 | 0.5690 | 0.0517 | 0.0136 | 0.331 |
| 4 | 1184 | 0.0524 | 0.6497 | 0.6495 | 0.0340 | 0.0059 | 0.434 |

Each e read agrees with the law at the impact's speed to 0.0003: the engine's contact step reads the law at every
impact (A7.23), and the difference is the step's rounding of the speed before the impact. The height after a bounce
is e² times the height before it, so the ratio of heights is the square of e. The heights fall as the impacts slow: at 0.5 cm/s the sphere keeps 14% of its height at each
bounce, at 0.05 cm/s 43%. So the sequence of heights is not geometric.

## Why Saturn's rings are nearly elastic at small speeds, and lose energy when fast

The rings' particles collide at speeds of millimetres to centimetres a second. At 0.05 cm/s the law keeps 0.64 of the
normal speed in the bounce, and it falls as the speed rises: a faster impact loses more of its energy. Bridges,
Hatzes and Lin applied their measured law to a dynamical model of the rings and deduced a thickness below 5 m, with
the Voyager bound of 150 m as the earlier limit. That thinness is their deduction from this law. The preset gives the law's bounces only.

## Build it yourself

The sphere is built by `ice_spheres_and_saturns_rings` in `simulation/presets/tier7_ice.py`: a Scene with Earth's
pull, contacts, the ice law as the scene's restitution (`ice_law()`), a floor box whose top lies at zero, and one disc
of radius 0.0275 m at height 0.0275 m + 1.27 µm.
