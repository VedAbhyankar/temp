"""A wire of driven charges and the test charges its field pushes (Tier 11c's moving fields, Tier 13b's motion).

A Wire is a lattice of point charges along x: `rings` rings of positive ions at rest, `around` ions to a ring at
`radius` from the axis, one ring every `spacing` metres, each ring turned by half a step from the one before; and as
many electrons on the axis, each of charge -`charge`, `spacing` / `around` apart, drifting at `drift` along x. The
lattice holds as many electrons as ions per metre, so the wire is neutral in its own frame (A11.54, checked on the
line that makes it). Every charge moves uniformly for all time, so its field is Heaviside's from its present place,
exactly Lienard and Wiechert's from its retarded place (A11.43, A11.48).

A lattice drawn may stand for a real wire: given `current`, its charge per metre is the current over the drift,
λ = I / V, the figure the closed forms of physics/relativity/special/wire.py read; the lattice's own sum is then a
picture of it.

A TestCharge is a point charge q of mass m whose motion is the Lorentz force of the scene's driven charges and
wires on it, q (E + v × B), by dp/dt = F with p = γ m v (A13.5), so it never reaches the limiting speed. Its own field
does not act on it (A11.46), and it pushes nothing back: a test charge (A11.54). Its path is stepped on the scene's
clock by the classical Runge-Kutta rule in binary64, a labelled estimate; the frame check of
simulation/observables/wire_readings.py works its force at the start with proven ranges.
"""

import math

from physics.electromagnetism.fields_that_move import retarded

K = retarded.K_RANGE[0]  # Coulomb's constant, N m^2/C^2: ours in every universe here (decision of the film)


class Wire:
    """The lattice; every length in m, every charge in C, every speed in m/s, as floats."""

    def __init__(self, name, charge, spacing, rings, around, radius, drift, centre, current=None):
        if rings < 1 or around < 1:
            raise ValueError(f"a wire has at least one ring of at least one ion, not {rings} of {around}")
        if not charge > 0.0 or not spacing > 0.0:
            raise ValueError("a wire's ion charge and spacing are above zero")
        if current is not None and drift == 0.0:
            raise ValueError("a wire that stands for a current has electrons that drift (λ = I / V)")
        self.name, self.charge, self.spacing = name, charge, spacing
        self.rings, self.around, self.radius = rings, around, radius
        self.drift, self.centre, self.current = drift, tuple(centre), current
        cx, cy, cz = self.centre
        self.ions = []
        for k in range(rings):
            x = cx + (k - 0.5 * (rings - 1)) * spacing
            turn = 0.5 * (k % 2)  # each ring turned by half a step from the one before
            for j in range(around):
                angle = 2.0 * math.pi * (j + turn) / around
                place = (x, cy + radius * math.cos(angle), cz + radius * math.sin(angle)) if radius else (x, cy, cz)
                self.ions.append(place)
        count = rings * around
        step = spacing / around
        self.electrons0 = [(cx + (j - 0.5 * (count - 1)) * step, cy, cz) for j in range(count)]
        if len(self.electrons0) != len(self.ions):  # A11.54: as many electrons as ions, the wire neutral at rest
            raise ValueError("a wire holds as many electrons as ions (A11.54)")

    @property
    def line_density(self):
        """λ, the size of each species' charge per metre: I / V for a wire that stands for a current, else the
        lattice's own, charge × around / spacing."""
        if self.current is not None:
            return self.current / abs(self.drift)
        return self.charge * self.around / self.spacing

    def electrons_at(self, t):
        return [(x + self.drift * t, y, z) for x, y, z in self.electrons0]

    def charges(self):
        """Every charge as (charge, place at t = 0, speed along x): the ions, then the electrons."""
        q = self.charge
        return [(q, p, 0.0) for p in self.ions] + [(-q, p, self.drift) for p in self.electrons0]

    def field(self, x, t, c):
        """(E, B) at x and t, floats: each ion's Coulomb field, each electron's Heaviside field (A11.48) with
        B = u x̂ × E / c^2. An estimate in binary64 for the path; the proven sum is physics/relativity/special/wire.py."""
        px, py, pz = x
        ex = ey = ez = 0.0
        kq = K * self.charge
        for ix, iy, iz in self.ions:
            dx, dy, dz = px - ix, py - iy, pz - iz
            r2 = dx * dx + dy * dy + dz * dz
            s = kq / (r2 * math.sqrt(r2))
            ex += s * dx
            ey += s * dy
            ez += s * dz
        squash = 1.0 - (self.drift / c) ** 2  # 1 - β^2
        shift = self.drift * t
        fx = fy = fz = 0.0
        for jx, jy, jz in self.electrons0:
            dx, dy, dz = px - jx - shift, py - jy, pz - jz
            q2 = dx * dx + squash * (dy * dy + dz * dz)
            s = -kq * squash / (q2 * math.sqrt(q2))
            fx += s * dx
            fy += s * dy
            fz += s * dz
        u = self.drift / (c * c)
        return (ex + fx, ey + fy, ez + fz), (0.0, -u * fz, u * fy)


class TestCharge:
    """A charge pushed by the fields, unpushing (A11.54, A13.31); its state (t, x, p) in floats, its history kept."""

    def __init__(self, name, charge, mass, place, velocity, c):
        if not mass > 0.0:
            raise ValueError(f"a test charge's mass is above zero, not {mass}")
        speed2 = sum(v * v for v in velocity)
        if not speed2 < c * c:  # A13.4: no body reaches the limiting speed
            raise ValueError(f"a test charge at {math.sqrt(speed2)} m/s reaches the limiting speed {c} m/s (A13.4)")
        self.name, self.charge, self.mass = name, charge, mass
        self.start = (tuple(place), tuple(velocity))
        self.reset(c)

    def reset(self, c):
        place, velocity = self.start
        g = 1.0 / math.sqrt(1.0 - sum(v * v for v in velocity) / (c * c))
        self.t, self.x = 0.0, list(place)
        self.p = [g * self.mass * v for v in velocity]
        self.history = []  # (t, place, velocity, force), each step's end

    def velocity(self, p, c):
        """v = p / (m √(1 + p^2 / (m c)^2)), below c whatever p is (A13.5)."""
        mc = self.mass * c
        g = math.sqrt(1.0 + sum(a * a for a in p) / (mc * mc))
        return [a / (g * self.mass) for a in p]

    def force(self, x, v, t, field):
        E, B = field(x, t)
        q = self.charge
        return [q * (E[0] + v[1] * B[2] - v[2] * B[1]), q * (E[1] + v[2] * B[0] - v[0] * B[2]),
                q * (E[2] + v[0] * B[1] - v[1] * B[0])]  # fmt: skip

    def step_to(self, time, field, c):
        """One classical Runge-Kutta step of (x, p) from its time to `time`, under `field(x, t) -> (E, B)` (A13.31)."""
        h = time - self.t
        if h <= 0.0:
            return

        def rate(x, p, t):
            v = self.velocity(p, c)
            return v, self.force(x, v, t, field)

        x0, p0, t0 = self.x, self.p, self.t
        k1x, k1p = rate(x0, p0, t0)
        k2x, k2p = rate([a + 0.5 * h * b for a, b in zip(x0, k1x)], [a + 0.5 * h * b for a, b in zip(p0, k1p)],
                        t0 + 0.5 * h)  # fmt: skip
        k3x, k3p = rate([a + 0.5 * h * b for a, b in zip(x0, k2x)], [a + 0.5 * h * b for a, b in zip(p0, k2p)],
                        t0 + 0.5 * h)  # fmt: skip
        k4x, k4p = rate([a + h * b for a, b in zip(x0, k3x)], [a + h * b for a, b in zip(p0, k3p)], t0 + h)
        self.x = [a + h / 6.0 * (b + 2.0 * c2 + 2.0 * d + e) for a, b, c2, d, e in zip(x0, k1x, k2x, k3x, k4x)]
        self.p = [a + h / 6.0 * (b + 2.0 * c2 + 2.0 * d + e) for a, b, c2, d, e in zip(p0, k1p, k2p, k3p, k4p)]
        self.t = time
        v = self.velocity(self.p, c)
        if not self.history:
            v0 = self.velocity(p0, c)
            self.history.append((t0, tuple(x0), tuple(v0), tuple(self.force(x0, v0, t0, field))))
        self.history.append((time, tuple(self.x), tuple(v), tuple(self.force(self.x, v, time, field))))
