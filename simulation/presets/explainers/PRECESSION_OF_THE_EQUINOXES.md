### The question

Hipparchus, comparing his star places with those of Timocharis a century and a half before, found that the equinoxes move backward along the zodiac. Ptolemy quotes him: "not less than 1/100th of a degree" a year, 36 arcseconds. The modern rate of the precession of the equator is 5038.481507″ a century, 50.385″ a year. Newton gave the cause in the *Principia*: the Sun and the Moon pull on the Earth's equatorial bulge. Does that torque turn the spin axis at that rate?

### The calculator's answer

The Earth is a body with C − A = J₂ M R², and IERS gives J₂ = 1.0826359 × 10⁻³ and the dynamical flattening H = (C − A)/C = 3273795 × 10⁻⁹ (A6.19). A point mass at distance a turns a spinning oblate body by MacCullagh's torque, and averaged over its circle it acts as a ring that turns the spin axis round the ring's pole at

dψ/dt = −(3/2) Σ (G M / a³) H cos ε / ω  (A6.20),

with ω = 7.292115 × 10⁻⁵ rad/s and ε = 84381.406″. The Sun gives G M / a³ = 1.32712442099 × 10²⁰ / (1.495978707 × 10¹¹)³ = 3.964 × 10⁻¹⁴ s⁻²; the Moon (m/M) n² / (1 + m/M) = 8.608 × 10⁻¹⁴ s⁻², two thirds of the whole. The calculator gives −7.76783169 × 10⁻¹² ± 2.8 × 10⁻²⁴ rad/s: 50.5625″ a year, against the turn.

### In the scene

The Earth is a body in space, its spin axis tilted by ε about the scene's x axis from the pole of the ecliptic, spinning at ω. The Sun and the Moon circle it in the ecliptic, the Sun at 1 au, the Moon at the sidereal month and Kepler's radius. It is stepped every 900 s for a Julian year, 365.25 days, and sampled every quarter day, so that the 1461st sample ends the year. The day-by-day azimuth of the spin axis round the ecliptic's pole is fitted with a straight line and the half-yearly and half-monthly nods of the axis, the terms at twice each orbit's rate.

At t = 365.25 days, the fitted rate is −7.76781096 × 10⁻¹² rad/s, 50.5624″ a year, three parts in a million from the calculator's averaged rate. L has turned from (0, −2.33047136, 5.37528823) × 10³³ to (−5.74 × 10²⁹, −2.33046878, 5.37528933) × 10³³ kg m²/s, and its size is unchanged within 2 × 10⁻⁹.

### What it shows

The torque of the Sun and the Moon on the bulge turns the axis at 50.56″ a year, above Hipparchus's least rate of 36″ as his statement requires and 0.18″ a year above the IERS rate. Against IERS's σ of 0.0004″ a century the Evidence panel reads "disagrees". The model sets the Sun and the Moon on circles in the ecliptic, and four corrections, counted by hand from NASA's Moon and Earth Fact Sheets (a hand estimate), close nearly all of the gap. The Moon's mean distance is 384 400 km, 348 km inside Kepler's radius for its month, since the Sun's pull on its orbit weakens the Earth's hold: +0.094″ a year. The Moon's orbit is tilted 5.145° to the ecliptic, and averaged over the 18.6-year turning of its nodes its share falls by the factor 1 − (3/2) sin² i = 0.98795: −0.419″. Its eccentricity, 0.0549, raises its mean torque by (1 − e²)^(−3/2) = 1.00454: +0.156″. The Earth's eccentricity, 0.0167, raises the Sun's share by 1.00042: +0.007″. The sum, 50.400″ a year, lies 0.015″ above IERS's rate, the size of the terms of the next order that this count leaves out, among them the planets' pull and the relativistic precession of the Earth's frame. The precession commonly quoted as 50.3″ a year is the general precession, which also counts the slow turning of the ecliptic itself. Hipparchus's figure is a bound with no uncertainty, so its row is undecided.

### Try

Remove the Moon from the build: the rate falls to a third, 15.9″ a year, the Sun's share. Set H to zero: a round Earth does not precess.

### Build it yourself

```python
def precession_of_the_equinoxes(scene):
    scene.set_step_size(DAY * 0.25)
    j2, h = DATA["The Earth's J2"].value, DATA["The Earth's dynamical flattening H"].value
    tilt = DATA["The obliquity of the ecliptic at J2000.0"].value
    mass = Quantity(EARTH_GM.value / G.value, KILOGRAM)
    moments = InertiaTensor.oblate(mass, EARTH_RADIUS, j2, h).moments
    scene.add_body_in_space(
        "Earth", mass, moments, Vector3(0.0 * EARTH_SPIN, 0.0 * EARTH_SPIN, EARTH_SPIN),
        decimal("900", SECOND), orientation=Quaternion.about(UNIT_X, tilt),
        orbiters=_earths_torquers(), watch="pole")
    scene.stop_at_time(DAY * 365.25)
```

### Sources

IERS Conventions (2010), Table 1.1 and eq. (5.39); Ptolemy, *Almagest* VII.2, tr. Toomer (1998), p. 328, quoting Hipparchus (read as quoted in a secondary source, `simulation/datasets/rotation_in_space.py`). I. Newton, *Principia*, Book III, Proposition 39. D. R. Williams, NASA's Moon Fact Sheet (semimajor axis 0.3844 × 10⁶ km, inclination to the ecliptic 5.145°, eccentricity 0.0549) and Earth Fact Sheet (eccentricity 0.0167), read 2026-10-08.
