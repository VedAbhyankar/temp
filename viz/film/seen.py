"""What an observer sees, beside what is: the `seen from` view line of a space shot of an action world
(viz/film/bodies.py). The frame is split at one lab clock T. The left half draws the scene as it is at T in the lab.
The right half draws it as the observer sees it at T: every corner of every surface where the light reaching her at
T left it, at its own retarded time t_r, the root of c (T - t_r) = |x_obs(T) - x(t_r)|, found by Newton's method on
the run's logged places (before the run's start a body stands as it started: such light is drawn grey and labelled
as from before the run). c is the world's own (a `speed_of_light` row).

The surfaces are the shot's scene rows (viz/film/shapes.py): `box`, `wheel` and `dial` lines a body carries,
`shape` lines fixed in the lab. A body's surfaces are drawn in its own frame and placed in the lab shorter by 1/gamma
along its velocity; a point at offset o in the body's frame keeps the body's own time tau - v.o/c^2 (the relativity
of simultaneity), which turns its wheels and the hands of its dials. Each corner placed at its retarded time makes
a moving box look turned rather than shortened (Terrell, Phys. Rev. 116, 1041, 1959; Penrose, Proc. Camb. Phil.
Soc. 55, 137, 1959).

An observer who rides a body (`seen from BODY`) moves: the direction of each ray is carried into her frame by the
aberration of light, k'_par = (k_par - beta) / (1 - beta k_par), k'_perp = k_perp / (gamma (1 - beta k_par)), so the
scene ahead crowds forward. The Doppler factor is D = gamma_o (1 - beta_o . k) / (gamma_s (1 - beta_s . k)), k the
ray's direction from the source to the observer.

The colour is computed from spectra (simulation/colour.py). A lit window and a lamp are 2700 K black bodies of stated
luminance, a clock face lit from behind a 6500 K black body of 40 cd/m^2; the sky is a 9000 K black body of 20 cd/m^2.
Every other surface reflects by a reflectance built from its colour (a picture): the sky dome by its cosine factor on
the face's outward normal and the street's albedo 0.15, and the light of the windows and lamps by the inverse square
law, wavelength by wavelength (viz/film/lamplight.py; a fixed surface only). Each corner's spectrum is seen shifted,
lambda -> lambda / D, and scaled by D^3 (I_nu / nu^3 is invariant), and turned into a colour by the CIE 1931 functions
and the sRGB matrix. The frame is shown by one stated curve: an exposure that puts the sky at Y = 0.5, Reinhard's
L / (1 + Y), a clip to the display's gamut, and the sRGB encoding; no bloom, fog, rim light, floor or grid.
Not modelled: a moving surface is lit as if by the lab's sky in its own frame (the sky's aberration and shift on the
light that falls on it are left out), and the windows' and lamps' light does not reach it; no shadows; the sky seen
riding is its zenith's colour at D = gamma. A `pulse` row's shell is drawn in the lab half where it cuts the plane of
its flash, radius c (t - t0); the light of a pulse does not light the scene. The places, times and factors are the
run's and these formulas.
"""

import math
from array import array

from simulation import colour as colour_model
from viz.film import lamplight, render3d, shapes
from viz.film.wire_film import _font, smooth

SKY_T, SKY_LUMINANCE = 9000.0, 20.0  # K, cd/m^2: the dusk sky, a black body at 9000 K of luminance 20 cd/m^2 (stated)
WINDOW_T, WINDOW_LUMINANCE = 2700.0, 100.0  # K, cd/m^2: a lit window, a 2700 K black body (stated), times glow / 1.5
FACE_T, FACE_LUMINANCE = 6500.0, 40.0  # K, cd/m^2: a clock face lit from behind, a 6500 K black body (stated)
LAMP_LUMINANCE = 3000.0  # cd/m^2: a lamp face (glow 6), 2700 K; a red lamp through a long-pass filter at 610 nm
GROUND_ALBEDO = 0.15  # the street's share of the sky's light sent back up onto a face looking down (stated)
EXPOSURE = 0.5 * 683.0 / SKY_LUMINANCE  # the sky maps to Y = 0.5 before Reinhard's curve: 0.33 on the screen
COMPUTED = [  # what each element of a `seen` frame is computed from, and what is a picture (the film's README)
    ("Places of every corner", "the run's logged places, each corner at its own retarded time, c (T - t_r) = |x_obs - x(t_r)| "
     "by Newton's method; a body's corners contracted by 1/gamma along its velocity in the lab (gamma from the run's v)"),
    ("Clock hands", "the body's proper time from the run, the integral of sqrt(1 - v^2/c^2) dt, at each point's own time "
     "tau - v.o/c^2 (the relativity of simultaneity)"),
    ("Aberration (riding)", "k'_par = (k_par - beta) / (1 - beta k_par), k'_perp = k_perp / (gamma (1 - beta k_par)), beta the "
     "ridden body's from the run"),
    ("Colour of each corner", "its spectrum shifted lambda -> lambda / D and scaled by D^3 (D from the run's velocities), "
     "through the CIE 1931 functions (dataset CIE_xyz_1931_2deg) and the sRGB matrix (simulation/colour.py)"),
    ("Emitters", "black bodies of stated temperature and luminance: windows and lamps 2700 K, a clock face 6500 K at 40 cd/m^2"),
    ("Sky", "a 9000 K black body of 20 cd/m^2; seen riding, its zenith at D = gamma"),
    ("Surface reflectance", "picture: a smooth three-band reflectance built from the material's colour"),
    ("Light on surfaces", "the sky dome's cosine factor on the outward normal; windows and lamps on fixed surfaces by the "
     "inverse square law, wavelength by wavelength (viz/film/lamplight.py); no shadows; moving surfaces lit by the sky alone"),
    ("Light shells (pulse rows)", "the circle where the sphere of radius c (t - t0) about the flash's place cuts its plane: "
     "a stated law of light (c is the world's), drawn as a diagram line"),
    ("Gamut", "the share of surface points outside the sRGB gamut, printed on each frame; they are clipped"),
    ("Lattice layout, materials, camera paths", "picture: the program's rows"),
    ("Tone", "linear radiance times one exposure, Reinhard's L / (1 + Y), clip, sRGB encoding; no bloom, blur, grain, grid or stars"),
    ("Type", "the run's numbers; captions state the run's values"),
]
PHYSICAL_LIGHT = {"sun": (0.0, 1.0, 0.0), "sunColour": (0.0, 0.0, 0.0), "skyColour": (1.0, 1.0, 1.0),
                  "groundColour": (GROUND_ALBEDO,) * 3, "fogColour": (0.0, 0.0, 0.0), "fogFar": 1e12,
                  "rimShare": 0.0}  # a face's light: the sky dome by its cosine factor and the street's share; nothing else


def speed_of_light(film):
    p = film.system.p(False)
    return float(getattr(p.c, "value", p.c)) if hasattr(p, "c") else 299792458.0


def velocity(film, j, clock):
    k, _ = film.index(clock)
    a, b = k, min(k + 1, len(film.times) - 1)
    if a == b:
        a = max(0, b - 1)
    dt = film.times[b] - film.times[a] or 1.0
    return [(q - p) / dt for p, q in zip(film.places[a][j], film.places[b][j])]


def proper_times(film):
    """[[tau at each logged step] per body]: the trapezoid of sqrt(1 - v^2/c^2) over the logged speeds."""
    c = film.light
    out = []
    for j in range(len(film.names)):
        taus = [0.0]
        for k in range(1, len(film.times)):
            r0 = math.sqrt(max(0.0, 1.0 - (film.speeds[k - 1][j] / c) ** 2))
            r1 = math.sqrt(max(0.0, 1.0 - (film.speeds[k][j] / c) ** 2))
            taus.append(taus[-1] + 0.5 * (r0 + r1) * (film.times[k] - film.times[k - 1]))
        out.append(taus)
    return out


def _prepare(film):
    """The run read once for the seen frames: velocities at each logged step (central differences), proper times,
    and each body's roll, the integral of v_x dtau (how far its wheels have rolled in its own frame)."""
    if hasattr(film, "rolls"):
        return
    film.light = speed_of_light(film)
    film.taus = proper_times(film)
    n = len(film.times)
    film.velocities = []
    for k in range(n):
        a, b = max(0, k - 1), min(n - 1, k + 1)
        dt = film.times[b] - film.times[a] or 1.0
        film.velocities.append([[(q - p) / dt for p, q in zip(film.places[a][j], film.places[b][j])]
                                for j in range(len(film.names))])  # fmt: skip
    film.rolls = []
    for j in range(len(film.names)):
        rolls = [0.0]
        for k in range(1, n):
            dtau = film.taus[j][k] - film.taus[j][k - 1]
            rolls.append(rolls[-1] + 0.5 * (film.velocities[k - 1][j][0] + film.velocities[k][j][0]) * dtau)
        film.rolls.append(rolls)


def state(film, j, t):
    """(place, velocity, tau, roll) of body j at lab time t, interpolated between logged steps."""
    times = film.times
    if t <= times[0]:
        v = film.velocities[0][j]
        dt = t - times[0]
        gamma_inv = math.sqrt(max(0.0, 1.0 - sum(x * x for x in v) / film.light ** 2))
        return ([a + b * dt for a, b in zip(film.places[0][j], v)], list(v), dt * gamma_inv, v[0] * dt * gamma_inv)
    k, f = film.index(t)
    k1 = min(k + 1, len(times) - 1)
    p0, p1 = film.places[k][j], film.places[k1][j]
    v0, v1 = film.velocities[k][j], film.velocities[k1][j]
    return ([a + f * (b - a) for a, b in zip(p0, p1)], [a + f * (b - a) for a, b in zip(v0, v1)],
            film.taus[j][k] + f * (film.taus[j][k1] - film.taus[j][k]),
            film.rolls[j][k] + f * (film.rolls[j][k1] - film.rolls[j][k]))  # fmt: skip


def proper_at(film, j, t):
    return state(film, j, t)[2]


def contracted(offset, v, c):
    """An offset in the body's own frame as it stands in the lab: shorter by 1/gamma along v."""
    v2 = v[0] * v[0] + v[1] * v[1] + v[2] * v[2]
    if v2 == 0.0:
        return offset
    shrink = 1.0 - math.sqrt(max(0.0, 1.0 - min(v2 / (c * c), 0.999999)))
    along = (offset[0] * v[0] + offset[1] * v[1] + offset[2] * v[2]) / v2 * shrink
    return (offset[0] - along * v[0], offset[1] - along * v[1], offset[2] - along * v[2])


def corner_place(corner, body_state, c):
    """A corner of a body's surfaces in the lab, the body at body_state (place, velocity, tau, roll)."""
    offset, _, _, motion, centre = corner
    x, v, tau, roll = body_state
    if motion:
        lag = (v[0] * offset[0] + v[1] * offset[1] + v[2] * offset[2]) / (c * c)  # its own time is tau - v.o/c^2
        if motion == shapes.WHEEL:
            angle = (roll - v[0] * lag) / centre[3]
        else:
            angle = 2.0 * math.pi * (tau - lag) / centre[3]
        ca, sa = math.cos(angle), math.sin(angle)
        dx, dz = offset[0] - centre[0], offset[2] - centre[2]
        offset = (centre[0] + ca * dx + sa * dz, offset[1], centre[2] - sa * dx + ca * dz)
    o = contracted(offset, v, c)
    return (x[0] + o[0], x[1] + o[1], x[2] + o[2])


def retarded_corner(film, j, corner, clock, eye, guess):
    """(place, velocity, t_r) of a corner of body j as the light reaching `eye` at `clock` left it: Newton's method
    on c (clock - t) - |eye - x(t)|, whose slope -c + v.n is below -c (1 - beta), from the time `guess`."""
    c = film.light
    t = guess
    for _ in range(8):
        s = state(film, j, t)
        p = corner_place(corner, s, c) if corner is not None else s[0]
        d = (eye[0] - p[0], eye[1] - p[1], eye[2] - p[2])
        r = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]) or 1e-9
        f = c * (clock - t) - r
        slope = -c + (d[0] * s[1][0] + d[1] * s[1][1] + d[2] * s[1][2]) / r
        step = -f / slope
        t += step
        if abs(step) < 1e-7:
            break
    s = state(film, j, t)
    return (corner_place(corner, s, c) if corner is not None else s[0]), s[1], t


def retarded(film, j, clock, observer, offset=None):
    """(place, velocity, t_r) of body j (its place, or a rigid point at `offset` in its frame) as the light reaching
    `observer` at `clock` left it."""
    _prepare(film)
    corner = None if offset is None else (tuple(offset), (0, 0, 0), 0.0, 0, None)
    guess = clock - math.dist(state(film, j, clock)[0], observer) / film.light
    return retarded_corner(film, j, corner, clock, observer, guess)


def doppler(film, place, v, observer, v_obs=(0.0, 0.0, 0.0)):
    """D = gamma_o (1 - beta_o . k) / (gamma_s (1 - beta_s . k)), k the unit ray from the source to the observer."""
    c = film.light
    k = [o - x for o, x in zip(observer, place)]
    size = math.sqrt(sum(x * x for x in k)) or 1.0
    k = [x / size for x in k]
    bs = [x / c for x in v]
    bo = [x / c for x in v_obs]
    gs = 1.0 / math.sqrt(max(1e-12, 1.0 - min(sum(x * x for x in bs), 0.999999)))
    go = 1.0 / math.sqrt(max(1e-12, 1.0 - min(sum(x * x for x in bo), 0.999999)))
    return go * (1.0 - sum(a * b for a, b in zip(bo, k))) / (gs * (1.0 - sum(a * b for a, b in zip(bs, k))))


def aberrated(eye, place, b_obs):
    """The place drawn for a source at `place` seen from `eye` by an observer moving at b_obs (v/c): along the ray's
    direction in her frame, at the same distance."""
    d = (place[0] - eye[0], place[1] - eye[1], place[2] - eye[2])
    r = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]) or 1e-9
    k = (-d[0] / r, -d[1] / r, -d[2] / r)
    b = math.sqrt(b_obs[0] ** 2 + b_obs[1] ** 2 + b_obs[2] ** 2)
    if b == 0.0:
        return place, 1.0
    u = (b_obs[0] / b, b_obs[1] / b, b_obs[2] / b)
    kp = k[0] * u[0] + k[1] * u[1] + k[2] * u[2]
    gamma = 1.0 / math.sqrt(1.0 - b * b)
    den = 1.0 - b * kp
    par = (kp - b) / den
    perp = [(k[i] - kp * u[i]) / (gamma * den) for i in range(3)]
    k2 = [par * u[i] + perp[i] for i in range(3)]
    return (eye[0] - r * k2[0], eye[1] - r * k2[1], eye[2] - r * k2[2]), gamma * den


def unknown(film, j, t_r):
    """Whether light from body j at t_r left before the run's first step from a body the run moves: the run holds
    no history there, and the body is drawn as it started, a stand-in. A body at rest through the whole run (the
    tower) is taken to have stood there before it as well."""
    if t_r >= film.times[0]:
        return False
    moves = film.__dict__.setdefault("_moves", {})
    if j not in moves:
        moves[j] = any(step[j] > 0.0 for step in film.speeds)
    return moves[j]


def before_run(colour, t_r, film, j):
    """A colour drawn grey where unknown(film, j, t_r): light from before the run, the body drawn as it started."""
    if not unknown(film, j, t_r):
        return colour
    grey = 0.3 * (colour[0] + colour[1] + colour[2]) / 3.0 + 0.08
    return (grey, grey, grey * 1.05)


# --- the scene's surfaces --------------------------------------------------------------------------------------------


def _surfaces(film, view):
    """(fixed surfaces, {body index: surfaces}) of a view, built once."""
    cache = film.__dict__.setdefault("_surfaces", {})
    key = (id(view.get("shapes")), id(view.get("parts")))
    if key not in cache:
        fixed = shapes.build(view.get("shapes") or [], cell=4.0, flat_cell=1.5)
        bodies = {}
        for part in view.get("parts") or []:
            if part["body"] in film.names:
                bodies.setdefault(film.names.index(part["body"]), []).append(part)
        cache[key] = (fixed, {j: shapes.build(parts, cell=1.2) for j, parts in bodies.items()})
    return cache[key]


def _lights(film, view):
    """(static G per fixed corner, {moving body: lumped patches}) of a view, built once: the fixed windows and those of
    a body at rest through the whole run (placed where it stands) light the fixed corners once; a moving body's
    windows and lamps are lumped (viz/film/lamplight.py) and placed at each frame."""
    cache = film.__dict__.setdefault("_lights", {})
    key = (id(view.get("shapes")), id(view.get("parts")))
    if key not in cache:
        fixed, bodies = _surfaces(film, view)
        patches = lamplight.emitters(fixed)
        moving = {}
        for j, surfaces in bodies.items():
            own = lamplight.emitters(surfaces)
            if not own:
                continue
            if any(step[j] > 0.0 for step in film.speeds):
                moving[j] = lamplight.lumped(own)
            else:
                x = film.places[0][j]
                patches += [((x[0] + o[0], x[1] + o[1], x[2] + o[2]), n, w, kind) for o, n, w, kind in own]
        static = lamplight.static_light(fixed, patches)
        grid = {}
        for i, corner in enumerate(fixed.corners):
            if fixed.normals[i] is not None and corner[2] <= 0.0:
                grid.setdefault((math.floor(corner[0][0] / 10.0), math.floor(corner[0][1] / 10.0)), []).append(i)
        cache[key] = (static, moving, grid)
    return cache[key]


def _fixed_colour(fixed, static, i, d=1.0):
    """The radiance of fixed corner i seen with Doppler factor d: an emitter's own; a reflector's sky light by the
    dome's factor on its outward normal, plus the fixed windows' light reflected (viz/film/lamplight.py)."""
    corner = fixed.corners[i]
    rgb, glow = radiance(corner[1], corner[2], d)
    if glow < 0.0:
        return rgb
    f = lamplight.ambient(fixed.normals[i], GROUND_ALBEDO)
    out = [f * x for x in rgb]
    for kind, g in (static[i] or {}).items():
        refl = lamplight.reflected_rgb(corner[1], kind, 1.0, d)
        for q in range(3):
            out[q] += g * refl[q]
    return out


def _moving_terms(film, view, clock, eye, at_eye, d_out=None):
    """{fixed corner: added linear sRGB} from the moving bodies' windows and lamps, each corner at the lab time its
    light is taken: `clock` (at_eye False: the lab at one instant) or clock - |x - eye| / c (the light reaching the
    eye at `clock`). d_out: {corner: Doppler factor to the eye} for a moving eye, else 1."""
    fixed, _ = _surfaces(film, view)
    static, moving, grid = _lights(film, view)
    c = film.light
    added = {}
    for j, lumps in moving.items():
        span = (lamplight.CUT_MOVING + lamplight.HALF_LENGTH) * 1.95
        cells = set()
        back = 0.0
        while True:  # the body's path over the times whose light the corners in view can carry
            x = state(film, j, clock - back)[0]
            for gx in range(math.floor((x[0] - span) / 10.0), math.floor((x[0] + span) / 10.0) + 1):
                for gy in range(math.floor((x[1] - span) / 10.0), math.floor((x[1] + span) / 10.0) + 1):
                    cells.add((gx, gy))
            if not at_eye or back > 12.0:
                break
            back += 2.0
        for cell in cells:
            for i in grid.get(cell, ()):
                x = fixed.corners[i][0]
                t = clock - math.dist(x, eye) / c if at_eye else clock
                terms = lamplight.moving_light(film, j, lumps, x, fixed.normals[i], t)
                if not terms:
                    continue
                dd = 1.0 if d_out is None else d_out.get(i, 1.0)
                acc = added.setdefault(i, [0.0, 0.0, 0.0])
                colour = fixed.corners[i][1]
                for kind, pairs in terms.items():
                    for g, dop in pairs:
                        refl = lamplight.reflected_rgb(colour, kind, dop, dd)
                        for q in range(3):
                            acc[q] += g * refl[q]
    return added


def _fixed_mesh(film, view, places, colours, added):
    """The fixed surfaces' triangles at `places` with `colours`, each drawn as given (glow -1: lit here, not by the
    mesh pass), the moving bodies' light `added` on top."""
    fixed, _ = _surfaces(film, view)
    if added:
        colours = list(colours)
        for i, extra in added.items():
            base = colours[i]
            colours[i] = (base[0] + extra[0], base[1] + extra[1], base[2] + extra[2])
    data = array("f")
    _triangles(data, fixed, places, colours, [-1.0] * len(colours), film.unit)
    return data


def _fixed_rest(film, view):
    """Each fixed corner's radiance at rest (d = 1), built once."""
    cache = film.__dict__.setdefault("_fixed_rest", {})
    key = id(view.get("shapes"))
    if key not in cache:
        fixed, _ = _surfaces(film, view)
        static, _, _ = _lights(film, view)
        cache[key] = [_fixed_colour(fixed, static, i) for i in range(len(fixed.corners))]
    return cache[key]


def _triangles(data, surfaces, places, colours, glows, unit):
    """Append the surfaces' triangles to `data` (ten floats a corner), the corners at `places` (metres, lab), in
    the picture's axes (x, z up, -y), each with its face's normal."""
    pic = [(p[0] / unit, p[2] / unit, -p[1] / unit) for p in places]
    for i, j, k in surfaces.triangles:
        a, b, c = pic[i], pic[j], pic[k]
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        n = math.sqrt(nx * nx + ny * ny + nz * nz)
        if n == 0.0:
            continue
        nx, ny, nz = nx / n, ny / n, nz / n
        for q in (i, j, k):
            p = pic[q]
            col = colours[q]
            data.extend((p[0], p[1], p[2], nx, ny, nz, col[0], col[1], col[2], glows[q]))


def _spectrum(colour, glow):
    """(spectrum, emitter) of a corner: a lit window or a lamp is a 2700 K black body; any other corner reflects
    the sky by the reflectance of its colour (simulation/colour.py)."""
    if glow > 0.0:
        temperature = WINDOW_T
        if glow >= 6.0:
            luminance = LAMP_LUMINANCE
        elif glow < 1.0:  # a clock face lit from behind
            luminance, temperature = FACE_LUMINANCE, FACE_T
        else:
            luminance = WINDOW_LUMINANCE * glow / 1.5
        body = colour_model.black_body(temperature)
        scale = luminance / (683.0 * colour_model.seen_xyz(body)[1])
        lamp = colour_model.black_body(temperature, scale)
        if colour[1] < 0.3:  # the red lamp: a long-pass filter, half-transmitting at 610 nm, 10 nm wide
            return colour_model.filtered(lamp, lambda lam: 1.0 / (1.0 + math.exp(-(lam * 1e9 - 610.0) / 10.0))), True
        return lamp, True
    sky = _sky()
    return colour_model.reflected(colour_model.reflectance_of(colour), lambda nu: math.pi * sky(nu)), False


_tables = {}
_sky_spectrum = []


def _sky():
    if not _sky_spectrum:
        body = colour_model.black_body(SKY_T)
        _sky_spectrum.append(colour_model.black_body(SKY_T, SKY_LUMINANCE / (683.0 * colour_model.seen_xyz(body)[1])))
    return _sky_spectrum[0]


def radiance(colour, glow, d=1.0):
    """(linear sRGB radiance in units of the sky's 1/683 cd/m^2 scale, mesh glow) of a corner seen with Doppler
    factor d: its spectrum shifted lambda -> lambda / d and scaled by d^3, through the CIE 1931 functions. An emitter
    has glow -1 (the mesh pass draws it unlit); a reflector glow 0 (lit by the sky dome's cosine factor)."""
    key = (tuple(colour), glow > 0.0 and glow, )
    if key not in _tables:
        spectrum, emitter = _spectrum(colour, glow)
        _tables[key] = (colour_model.Table(spectrum), emitter)
    table, emitter = _tables[key]
    return colour_model.linear_srgb(table(d)), (-1.0 if emitter else 0.0)


def sky_colour(d=1.0):
    """The sky's linear sRGB radiance seen with Doppler factor d."""
    if "sky" not in _tables:
        _tables["sky"] = colour_model.Table(_sky())
    return colour_model.linear_srgb(_tables["sky"](d))


def gamut_share(mesh):
    """The share of a mesh's corners whose displayed colour (the exposure, Reinhard's curve, the sky's full cosine
    factor for a reflector) lies outside the sRGB gamut, a channel above 1 or below 0, and is clipped."""
    count = out = 0
    for k in range(0, len(mesh), 30):  # one corner a triangle
        rgb = [EXPOSURE * mesh[k + 6 + i] for i in range(3)]
        y = max(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2], 1e-12)
        count += 1
        out += any(c / (1.0 + y) > 1.0 or c < 0.0 for c in rgb)
    return out / count if count else 0.0


def _base(surfaces, d=1.0):
    """Each corner's radiance and glow at rest (d = 1): the colour of a surface in its own frame."""
    found = [radiance(c[1], c[2], d) for c in surfaces.corners]
    return [f[0] for f in found], [f[1] for f in found]


def observer_of(film, view, clock):
    """(eye place, eye velocity, facing, fov, the body ridden or None) of the `seen from` line at `clock`."""
    seen = view["seen"]
    if isinstance(seen, list):  # an older view: a place
        seen = {"at": {"point": seen}, "offset": None, "toward": None, "fov": None}
    at = seen["at"]
    offset = seen.get("offset") or [0.0, 0.0, 0.0]
    if "body" in at:
        j = film.names.index(at["body"])
        x, v, _, _ = state(film, j, clock)
        eye = [a + b for a, b in zip(x, offset)]
        ridden = j
    else:
        eye, v, ridden = [a + b for a, b in zip(at["point"], offset)], [0.0, 0.0, 0.0], None
    toward = seen.get("toward") or [0.0, 60.0, 3.0]
    fov = math.degrees(seen["fov"]) if seen.get("fov") else 80.0
    return eye, v, toward, fov, ridden


def scene_lab(film, view, clock, skip):
    """The mesh of the scene as it is at `clock` in the lab, and each body's corners (for its label)."""
    fixed, bodies = _surfaces(film, view)
    added = _moving_terms(film, view, clock, None, False)
    data = _fixed_mesh(film, view, [c[0] for c in fixed.corners], _fixed_rest(film, view), added)
    where = {}
    for j, surfaces in bodies.items():
        if j == skip:
            continue
        s = state(film, j, clock)
        places = [corner_place(c, s, film.light) for c in surfaces.corners]
        colours, glows = _base(surfaces)
        _triangles(data, surfaces, places, colours, glows, film.unit)
        where[j] = places
    return data, where


def scene_seen(film, view, clock, eye, v_eye, skip):
    """The mesh of the scene as the observer at `eye` (moving at v_eye) sees it at `clock`, each body's corners as
    drawn, and its Doppler factor at its centre."""
    c = film.light
    fixed, bodies = _surfaces(film, view)
    b_eye = [x / c for x in v_eye]
    moving = any(b_eye)
    if moving:  # every fixed corner along its ray in her frame, its light shifted by its factor
        static, _, _ = _lights(film, view)
        places, colours, d_out = [], [], {}
        for i, corner in enumerate(fixed.corners):
            drawn, d = aberrated(eye, corner[0], b_eye)
            places.append(drawn)
            colours.append(_fixed_colour(fixed, static, i, d))
            d_out[i] = d
    else:  # a fixed shape seen by an observer at rest is where it is, in its own colour
        places, colours, d_out = [corner[0] for corner in fixed.corners], _fixed_rest(film, view), None
    data = _fixed_mesh(film, view, places, colours, _moving_terms(film, view, clock, eye, True, d_out))
    where, factors = {}, {}
    for j, surfaces in bodies.items():
        if j == skip:
            continue
        _, _, t_centre = retarded_corner(film, j, None, clock, eye, clock - math.dist(state(film, j, clock)[0], eye) / c)
        places, cols, gls = [], [], []
        for corner in surfaces.corners:
            p, v, t_r = retarded_corner(film, j, corner, clock, eye, t_centre)
            d = doppler(film, p, v, eye, v_eye)
            if moving:
                p, _ = aberrated(eye, p, b_eye)
            places.append(p)
            col, g = radiance(corner[1], corner[2], d)
            cols.append(before_run(col, t_r, film, j))
            gls.append(g)
        _triangles(data, surfaces, places, cols, gls, film.unit)
        centre, v, t_r = retarded_corner(film, j, None, clock, eye, t_centre)
        where[j] = places
        factors[j] = (doppler(film, centre, v, eye, v_eye), t_r)
    return data, where, factors


# --- labels clear of the bodies --------------------------------------------------------------------------------------


def _box_of(view, proj, places, w, h, half, unit):
    """A body's bounding rectangle on screen (x0, y0, x1, y1), from at most 160 of its corners, or None."""
    step = max(1, len(places) // 160)
    xs, ys = [], []
    for p in places[::step]:
        q = render3d.project(view, proj, (p[0] / unit, p[2] / unit, -p[1] / unit), w, h, half)
        if q is not None:
            xs.append(q[0])
            ys.append(q[1])
    if not xs:
        return None
    box = (max(min(xs), half[0]), max(min(ys), 0.0), min(max(xs), half[0] + half[2]), min(max(ys), h))
    return box if box[0] < box[2] and box[1] < box[3] else None


def _overlap(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def place_labels(painter, items, half, s, h, keep_out=()):
    """Labels set clear of every body and of each other, each with a leader line to its body: items are
    (body rectangle on screen, text). The first free place is taken from a ring of candidates round the body."""
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QColor, QPen

    font = _font(20 * s)
    painter.setFont(font)
    m = painter.fontMetrics()
    rects = [r for r, _ in items] + list(keep_out)
    placed = []
    pad = 8 * s
    for rect, text in items:
        tw, th = m.horizontalAdvance(text) + 2 * pad, m.height() + pad
        cx, cy = 0.5 * (rect[0] + rect[2]), 0.5 * (rect[1] + rect[3])
        best, score = None, None
        for gap in (24 * s, 60 * s, 110 * s, 170 * s):
            for gx, gy in ((0.0, -1.0), (1.0, -1.0), (-1.0, -1.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 1.0),
                           (-1.0, 1.0)):  # fmt: skip
                x = cx - tw / 2 if gx == 0 else (rect[2] + gap if gx > 0 else rect[0] - gap - tw)
                y = cy - th / 2 if gy == 0 else (rect[1] - gap - th if gy < 0 else rect[3] + gap)
                cand = (x, y, x + tw, y + th)
                inside = half[0] + 8 * s <= x and x + tw <= half[0] + half[2] - 8 * s and 124 * s <= y and y + th <= h - 200 * s
                bad = sum(_overlap(cand, r) for r in rects) + sum(_overlap(cand, r) for r in placed)
                bad += 0.0 if inside else 1e9
                bad += gap * 0.5
                if score is None or bad < score:
                    best, score = cand, bad
            if score is not None and score < 1e3:
                break
        placed.append(best)
        x0, y0, x1, y1 = best
        ax = min(max(0.5 * (x0 + x1), rect[0]), rect[2])
        ay = min(max(0.5 * (y0 + y1), rect[1]), rect[3])
        lx = min(max(ax, x0), x1)
        ly = y1 if ay > y1 else (y0 if ay < y0 else 0.5 * (y0 + y1))
        if y0 <= ay <= y1:
            lx = x0 if ax < x0 else x1
        painter.setPen(QPen(QColor(235, 238, 246, 200), 1.5 * s))
        painter.drawLine(QPointF(ax, ay), QPointF(lx, ly))
        painter.setBrush(QColor(235, 238, 246))
        painter.drawEllipse(QPointF(ax, ay), 3.0 * s, 3.0 * s)
        painter.setBrush(QColor(8, 10, 20, 170))
        painter.setPen(QPen(QColor(235, 238, 246, 90), 1.0 * s))
        painter.drawRoundedRect(QRectF(x0, y0, x1 - x0, y1 - y0), 6 * s, 6 * s)
        painter.setPen(QColor(240, 242, 250))
        painter.drawText(QPointF(x0 + pad, y0 + pad / 2 + m.ascent()), text)


def pulses(painter, film, view, clock, eye, halves, left, right, s, riding=False):
    """The `pulse` rows: on the left, each flash's shell in the lab, the circle where the sphere of radius
    c (clock - t0) about its place cuts the plane y = its y; on the right, a ring at the flash's place while its light
    reaches an observer at rest (for 0.25 s of lab time after c (clock - t0) passes her distance); none for a rider."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QColor, QPen

    w, h, u, c = film.width, film.height, film.unit, film.light
    painter.setFont(_font(17 * s))
    for pulse in view.get("pulses") or []:
        x0, t0 = pulse["at"], pulse["t"]
        r = c * (clock - t0)
        if r <= 0.0:
            continue
        vm, pm = left
        points = []
        for k in range(181):
            a = 2.0 * math.pi * k / 180
            p = (x0[0] + r * math.cos(a), x0[1], x0[2] + r * math.sin(a))
            q = render3d.project(vm, pm, (p[0] / u, p[2] / u, -p[1] / u), w, h, halves[0])
            points.append(None if q is None else QPointF(q[0], q[1]))
        painter.setPen(QPen(QColor(250, 250, 250, 230), 1.6 * s))
        painter.setClipRect(halves[0][0], 112 * s, halves[0][2], h)
        for a, b in zip(points, points[1:]):
            if a is not None and b is not None:
                painter.drawLine(a, b)
        top = points[135 if x0[0] < 0.0 else 45]
        if top is not None:
            text = f"r = c (t − {t0:g} s) = {r:.1f} m"
            dx = -painter.fontMetrics().horizontalAdvance(text) - 6 * s if x0[0] < 0.0 else 6 * s
            painter.drawText(QPointF(top.x() + dx, top.y() - 6 * s), text)
        painter.setClipping(False)
        arrive = math.dist(x0, eye) / c
        if not riding and arrive <= clock - t0 <= arrive + 0.25:
            vm, pm = right
            q = render3d.project(vm, pm, (x0[0] / u, x0[2] / u, -x0[1] / u), w, h, halves[1])
            if q is not None:
                painter.setPen(QPen(QColor(250, 250, 250), 2.0 * s))
                painter.setBrush(QColor(0, 0, 0, 0))
                painter.drawEllipse(QPointF(q[0], q[1]), 14 * s, 14 * s)
                text = f"flash of {t0:g} s"
                painter.drawText(QPointF(q[0] - painter.fontMetrics().horizontalAdvance(text) / 2, q[1] + 36 * s), text)


# --- the frame -------------------------------------------------------------------------------------------------------


def frame(film, time, clock, view, camera, text, alpha):
    """The split frame: the lab at `clock` (left), the light at the observer (right)."""
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QColor, QFont, QPainter, QPen

    from viz.film.bodies import PALETTE

    _prepare(film)
    w, h, s, u = film.width, film.height, film.s, film.unit
    halves = (0, 0, w // 2, h), (w // 2, 0, w - w // 2, h)
    eye, v_eye, toward, fov, ridden = observer_of(film, view, clock)
    fixed, bodies = _surfaces(film, view)
    pic_eye = (eye[0] / u, eye[2] / u, -eye[1] / u)
    ahead = (pic_eye[0] + toward[0] / u, pic_eye[1] + toward[2] / u, pic_eye[2] - toward[1] / u)
    near = 0.25 / u
    seen_camera = render3d.Camera(pic_eye, ahead, fov=fov, near=near)
    riding = any(m.get("move") == "ride" for m in view.get("camera") or [])
    if riding:
        camera = render3d.Camera(pic_eye, ahead, fov=fov, near=near)
    else:
        camera = render3d.Camera(camera.eye, camera.target, fov=camera.fov, near=0.02 * camera.distance())
    lab_mesh, lab_where = scene_lab(film, view, clock, ridden if riding else None)
    seen_mesh, seen_where, factors = scene_seen(film, view, clock, eye, v_eye, ridden)
    lab, light = [], []
    now = film.at(clock)
    for j, name in enumerate(film.names):  # a body with no surfaces is a lit ball
        if j in bodies or j == ridden:
            continue
        colour = PALETTE[j % len(PALETTE)]
        r = max(0.12, 1.5 * film.radius[j])
        x, y, z = film.projected(now[j], 0.0)
        rest, _ = radiance(colour, 0.0)
        lab.append((x, y, z, r, *rest, 0.0))  # a body with no surfaces: a ball of its colour's reflectance (a picture)
        there, v, t_r = retarded(film, j, clock, eye)
        d = doppler(film, there, v, eye, v_eye)
        if any(v_eye):
            there, _ = aberrated(eye, there, [x / film.light for x in v_eye])
        sx, sy, sz = film.projected(there, 0.0)
        moved, _ = radiance(colour, 0.0, d)
        light.append((sx, sy, sz, r, *before_run(moved, t_r, film, j), 0.0))
        lab_where[j], seen_where[j] = [now[j]], [there]
        factors[j] = (d, retarded(film, j, clock, eye)[2])
    lit = PHYSICAL_LIGHT
    gamma_eye = 1.0 / math.sqrt(max(1e-12, 1.0 - sum(x * x for x in v_eye) / film.light**2))
    sky_lab = (sky_colour(1.0),) * 2  # the sky's own colour; seen riding, the zenith's light at D = gamma
    sky_seen = (sky_colour(gamma_eye),) * 2
    ground = None  # no grid or floor is drawn: the scene's own surfaces alone
    left = film.renderer.draw(camera, lab, (), ground=ground, viewport=halves[0], sky=sky_lab, mesh=lab_mesh, light=lit)
    right = film.renderer.draw(seen_camera, light, (), ground=ground, viewport=halves[1], sky=sky_seen, mesh=seen_mesh,
                               light=lit)  # fmt: skip
    film.last_camera = camera
    image = film.renderer.finish(focus=camera.distance(), range_=max(60.0, camera.distance()), bokeh=0.0,
                                 exposure=EXPOSURE, bloom=0.0, physical=True)  # fmt: skip
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    after = smooth((time - 1.0) / 0.8) if time < 2.0 else 1.0
    painter.setOpacity(after)
    shown = [j for j in range(len(film.names)) if j != ridden and (j in seen_where)]
    for half, (vm, pm), where, seen_side in ((halves[0], left, lab_where, False), (halves[1], right, seen_where, True)):
        items = []
        for j in shown:
            if j not in where:
                continue
            rect = _box_of(vm, pm, where[j], w, h, half, u)
            if rect is None:
                continue
            name = film.names[j]
            if seen_side:
                d, t_r = factors[j]
                if unknown(film, j, t_r):  # light from before the run: the run has no clock reading to show
                    text = f"{name}   light from t = {t_r:.2f} s, before the run (drawn grey, as it started)".replace("-", "−")
                else:
                    text = f"{name}   τ = {proper_at(film, j, t_r):.2f} s   D = {d:.2f}"
            else:
                text = f"{name}   τ = {proper_at(film, j, clock):.2f} s"
            items.append((rect, text))
        place_labels(painter, items, half, s, h)
    pulses(painter, film, view, clock, eye, halves, left, right, s, any(v_eye))
    painter.fillRect(QRectF(0, 0, w, 112 * s), QColor(14, 16, 22, 235))  # a plain band under the titles and readouts
    painter.setFont(_font(26 * s, QFont.Weight.DemiBold))
    painter.setPen(QColor(240, 242, 250))
    speed = math.sqrt(sum(x * x for x in v_eye)) / film.light
    left_title = "AS IT IS: the lab at one instant" + (", from her place" if riding else "")
    right_title = ("AS SEEN: the light now reaching the observer" if ridden is None
                   else f"AS SEEN riding {film.names[ridden]}, at {speed:.2f} c")  # fmt: skip
    painter.drawText(QPointF(40 * s, 56 * s), left_title)
    painter.drawText(QPointF(w / 2 + 40 * s, 56 * s), right_title)
    painter.setFont(_font(22 * s))
    painter.drawText(QPointF(40 * s, 92 * s), f"t = {clock:.2f} s      c = {film.light:g} m/s      τ: each body's own clock")
    painter.setFont(_font(17 * s))
    painter.drawText(QPointF(w / 2 + 40 * s, 92 * s), f"colour from spectra: λ → λ/D, radiance × D³; "
                     f"{100.0 * gamut_share(seen_mesh):.0f} % of surface points outside the screen's gamut, clipped")
    painter.setPen(QPen(QColor(255, 255, 255, 110), 2.0 * s))
    painter.drawLine(QPointF(w / 2, 0), QPointF(w / 2, h))
    painter.setOpacity(1.0)
    painter.end()
    return image
