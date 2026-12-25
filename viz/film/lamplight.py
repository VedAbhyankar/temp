"""The light of the windows and lamps on the street's surfaces, for the `seen from` view (viz/film/seen.py).

Each emitter is a flat Lambertian patch: a lit window a 2700 K black body of luminance 100 cd/m^2 times glow / 1.5, a
lamp 3000 cd/m^2 at 2700 K, the red lamp through a long-pass filter at 610 nm, a clock face lit from behind 40 cd/m^2 at 6500 K (all
stated, seen.py). A patch of area A and spectral radiance L_nu lights a surface point at distance r with the spectral
irradiance

    E_nu = L_nu A cos(theta_e) cos(theta_r) / r^2,

theta_e the ray's angle from the patch's outward normal and theta_r from the surface's (the inverse square law of a
small source; a patch's sides are at most 1.6 m, so at r = 5 m the point formula is within 3 % of the patch's exact
form factor). The surface sends back L_nu = R(lambda) E_nu / pi (Lambert), R its reflectance (simulation/colour.py,
reflectance_of: a stated three-band picture). The product R E is taken wavelength by wavelength, so a warm lamp on a
blue wall makes the colour the two spectra make.

A moving emitter (a lamp or a window of the train) lights a surface by light that left it at the retarded time t_r,
c (t - t_r) = r: the patch is placed there (seen.retarded_corner), its spectrum shifted lambda -> lambda / D and scaled
by D^3 (I_nu / nu^3 invariant; Rybicki and Lightman 1979, section 4.9), D the Doppler factor from the patch to the
surface at rest, theta_e taken in the patch's own frame by the aberration of the ray. The solid angle is the patch's
own area at the retarded distance: the change of a moving patch's apparent size by aberration is left out. A train
car's windows on one face are lumped into one patch at their centre with their summed area (a car face is 11 m long:
within 10 m of it the lump is a stated approximation, the pool's shape but not its total).

Left out, and said so on the film: shadows (no surface blocks another's light), light reflected more than once, and
the light of the windows and lamps on a moving body (a moving body is lit by the sky alone, seen.py). Windows beyond
CUT_STATIC and train patches beyond CUT_MOVING are left out: one pane at 30 m gives 0.25 lx, 0.4 % of the sky's 63 lx;
one lamp at 25 m gives 0.9 lx, 1.5 %.
"""

import math

from simulation import colour as colour_model

CUT_STATIC = 30.0  # m: a fixed window's light is summed on surfaces within this distance
CUT_MOVING = 25.0  # m: a train patch's light is summed on surfaces within this distance of its retarded place
HALF_LENGTH = 26.0  # m: the farthest a moving body's patch lies from its centre (the train: 23.6 m, contracted less)
WARM_T = 2700.0  # K: the windows' and lamps' black body (seen.WINDOW_T)
FACE_LUMINANCE, FACE_T = 40.0, 6500.0  # cd/m^2, K: a clock face lit from behind, glow 0.9 (seen.py)

_unit = {}


def unit_spectrum(kind):
    """The spectrum of an emitter of luminance 1 cd/m^2 before its filter: 'warm' a 2700 K black body, 'red' the
    same through the red lamp's long-pass filter (half at 610 nm, 10 nm wide), 'face' a 6500 K black body."""
    if kind not in _unit:
        temperature = FACE_T if kind == "face" else WARM_T
        body = colour_model.black_body(temperature)
        scale = 1.0 / (683.0 * colour_model.seen_xyz(body)[1])
        warm = colour_model.black_body(temperature, scale)
        if kind == "red":
            _unit[kind] = colour_model.filtered(warm, lambda lam: 1.0 / (1.0 + math.exp(-(lam * 1e9 - 610.0) / 10.0)))
        else:
            _unit[kind] = warm
    return _unit[kind]


def luminance_of(glow):
    """The luminance (cd/m^2, before a filter) of a patch of mesh glow `glow` (seen.py's stated values)."""
    if glow >= 6.0:
        return 3000.0
    if glow < 1.0:
        return FACE_LUMINANCE
    return 100.0 * glow / 1.5


def kind_of(colour, glow=1.5):
    if glow < 1.0:
        return "face"
    return "red" if colour[1] < 0.3 else "warm"


def emitters(surfaces):
    """[(centre, outward normal, A L / (1 cd/m^2) in m^2, kind)] of a surfaces' glowing triangles that face one way."""
    out = []
    for i, j, k in surfaces.triangles:
        ci, cj, ck = surfaces.corners[i], surfaces.corners[j], surfaces.corners[k]
        n = surfaces.normals[i]
        if n is None or ci[2] <= 0.0 or cj[2] <= 0.0 or ck[2] <= 0.0:
            continue
        a, b, c = ci[0], cj[0], ck[0]
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        cross = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        area = 0.5 * math.sqrt(sum(x * x for x in cross))
        centre = tuple((a[q] + b[q] + c[q]) / 3.0 for q in range(3))
        out.append((centre, n, area * luminance_of(ci[2]), kind_of(ci[1], ci[2])))
    return out


def lumped(patches, size=11.0):
    """Patches merged by kind, normal and a cell of `size` metres: (weighted centre, normal, summed weight, kind)."""
    groups = {}
    for centre, n, w, kind in patches:
        key = (kind, n, tuple(math.floor(x / size) for x in centre)) if kind == "warm" else (kind, n, centre)
        g = groups.setdefault(key, [0.0, 0.0, 0.0, 0.0])
        for q in range(3):
            g[q] += w * centre[q]
        g[3] += w
    return [((g[0] / g[3], g[1] / g[3], g[2] / g[3]), key[1], g[3], key[0]) for key, g in groups.items() if g[3] > 0]


def normal_of(surfaces, i):
    return surfaces.normals[i]


def static_light(surfaces, patches):
    """For each corner of the fixed `surfaces`: {kind: G}, G = sum of A (L / 1 cd/m^2) cos_e cos_r / r^2 over the
    `patches` within CUT_STATIC (m^2 sr / m^2, the irradiance per 1 cd/m^2 of the unit spectrum), the corners at rest."""
    cell = CUT_STATIC
    grid = {}
    for p in patches:
        grid.setdefault(tuple(math.floor(x / cell) for x in p[0]), []).append(p)
    out = []
    for i, corner in enumerate(surfaces.corners):
        n = surfaces.normals[i]
        if n is None or corner[2] > 0.0:
            out.append(None)
            continue
        x = corner[0]
        home = tuple(math.floor(c / cell) for c in x)
        sums = {}
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for centre, ne, w, kind in grid.get((home[0] + dx, home[1] + dy, home[2] + dz), ()):
                        d = (x[0] - centre[0], x[1] - centre[1], x[2] - centre[2])
                        r2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
                        if r2 > cell * cell or r2 < 1e-6:
                            continue
                        r = math.sqrt(r2)
                        ce = (ne[0] * d[0] + ne[1] * d[1] + ne[2] * d[2]) / r
                        cr = -(n[0] * d[0] + n[1] * d[1] + n[2] * d[2]) / r
                        if ce > 0.0 and cr > 0.0:
                            sums[kind] = sums.get(kind, 0.0) + w * ce * cr / r2
        out.append(sums or None)
    return out


_reflected = {}


def reflected_rgb(colour, kind, d_in=1.0, d_out=1.0):
    """Linear sRGB (in seen.py's units: XYZ in W m^-2 sr^-1 through the sRGB matrix) of a surface of colour `colour`
    under unit irradiance G = 1 of `kind`'s spectrum arriving shifted by d_in, seen shifted by d_out. Cached on a grid of
    1 % in ln D."""
    key = (colour, kind, round(math.log(d_in) / 0.01), round(math.log(d_out) / 0.01))
    if key not in _reflected:
        a, b = math.exp(key[2] * 0.01), math.exp(key[3] * 0.01)
        source = unit_spectrum(kind)
        refl = colour_model.reflectance_of(colour)
        incoming = (lambda nu: a**3 * source(nu / a)) if key[2] else source
        spectrum = colour_model.reflected(refl, incoming)
        _reflected[key] = colour_model.linear_srgb(colour_model.seen_xyz(spectrum, b))
    return _reflected[key]


def ambient(normal, ground):
    """The sky dome's factor on a face of outward normal `normal`: 1 facing up, `ground` (the street's albedo)
    facing down, linear in n_z between (the factor the mesh pass uses, seen.PHYSICAL_LIGHT)."""
    nz = 0.0 if normal is None else normal[2]
    return ground + (1.0 - ground) * (0.5 + 0.5 * nz)


def moving_light(film, j, lumps, corner_place, corner_normal, t_receive, cut=CUT_MOVING):
    """{kind: [(G, D)]} on a fixed point at `corner_place` with outward `corner_normal` at lab time `t_receive`, from
    body j's lumped patches: each at its retarded place, D its Doppler factor to the point at rest, theta_e in its own
    frame. Empty when the body is farther than its length and the cut."""
    from viz.film import seen

    c = film.light
    x = corner_place
    body = seen.state(film, j, t_receive)
    reach = cut + HALF_LENGTH
    if math.dist(body[0], x) > reach * 1.95:  # its light then left it at most reach / c ago, 0.95 reach away
        return {}
    centre, _, guess = seen.retarded_corner(film, j, None, t_receive, x, t_receive - math.dist(body[0], x) / c)
    if math.dist(centre, x) > reach:
        return {}
    out = {}
    for centre, ne, w, kind in lumps:
        p, v, _ = seen.retarded_corner(film, j, (centre, (0, 0, 0), 0.0, 0, None), t_receive, x, guess)
        d = (x[0] - p[0], x[1] - p[1], x[2] - p[2])
        r2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
        if r2 > cut * cut or r2 < 1e-6:
            continue
        r = math.sqrt(r2)
        k = (d[0] / r, d[1] / r, d[2] / r)
        cr = -(corner_normal[0] * k[0] + corner_normal[1] * k[1] + corner_normal[2] * k[2])
        if cr <= 0.0:
            continue
        b = (v[0] / c, v[1] / c, v[2] / c)
        bb = math.sqrt(b[0] ** 2 + b[1] ** 2 + b[2] ** 2)
        if bb > 0.0:  # the ray's direction in the patch's frame (aberration from the lab to the source)
            u = (b[0] / bb, b[1] / bb, b[2] / bb)
            kp = k[0] * u[0] + k[1] * u[1] + k[2] * u[2]
            gamma = 1.0 / math.sqrt(1.0 - min(bb * bb, 0.999999))
            den = 1.0 - bb * kp
            par = (kp - bb) / den
            k = tuple(par * u[q] + (k[q] - kp * u[q]) / (gamma * den) for q in range(3))
        ce = ne[0] * k[0] + ne[1] * k[1] + ne[2] * k[2]
        if ce <= 0.0:
            continue
        dop = seen.doppler(film, p, v, x)
        out.setdefault(kind, []).append((w * ce * cr / r2, dop))
    return out
