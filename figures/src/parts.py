"""All encoder parts as meshes, in STEP assembly coordinates (mm).

Coordinates (from 'Full sensor assembly.step'):
  z up; sensor/magnet axis through (0,0); wheel-axle axis through (18,0)
  lower part z -15..6, upper part z 0.8..9.8, PCB top face z = -3
"""
import os, math, numpy as np
from yxr import *

REPO = '/home/claude/repo/src/stl/pod v2/'
_cache = {}


def stl(name):
    if name not in _cache:
        _cache[name] = load_stl(REPO + name)
    return _cache[name]


# ---------------------------------------------------------------- printed parts
def lower_part():
    return stl('encoder v2 body lower part.stl')


def upper_part():
    return stl('encoder v2 body upper part.stl')


def spacer1():
    return stl('encoder v2 body spacer 1.stl')


def spacer2(side=+1):
    m = stl('encoder v2 body spacer 2 (x2).stl')          # STL sits at y = +15.32
    return m if side > 0 else m.moved([0, -30.64, 0])


# STEP transform of the driving gear (Driving gear assembly:1)
T_DRIVING = np.array([[0.991444861, 0.130526192, 0, 18.0],
                      [0.130526192, -0.991444861, 0, 0.0],
                      [0, 0, -1, 6.0],
                      [0, 0, 0, 1]])


def driving_gear_local():
    return stl('encoder v2 driving gear.stl')


def driving_gear():
    return driving_gear_local().transform(T_DRIVING)


def _driven_split():
    key = '_driven_split2'
    if key not in _cache:
        m = stl('encoder v2 driven gear.stl')
        C = m.V[m.F]; r = np.hypot(C[..., 0], C[..., 1]); z = C[..., 2]
        bad = ((r > 7.05) | ((z > 6.01) & (r > 4.27)) | ((z > 9.19) & (z < 9.36) & (r > 4.27))).any(1)
        _cache[key] = (m.submesh(~bad), m.submesh(bad))
    return _cache[key]


def driven_gear(with_support=False):
    g, s = _driven_split()
    return merge([g, s]) if with_support else g


def driven_support():
    return _driven_split()[1]


# ---------------------------------------------------------------- purchased parts
def square_nut(s=5.5, m=1.8, d=3.0):
    """DIN 562 M3 low square nut, centred at origin, axis z, z in [-m/2, m/2]."""
    outer = [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)]
    return prism(outer, [circle_pts(0, 0, d / 2, 28)], -m / 2, m / 2)


def bearing(d=6.0, D=10.0, B=3.0, seg=72):
    """MR106ZZ, axis z, z in [0,B]. returns list of (mesh, colorkey)"""
    rs = D / 2; ri = d / 2
    # outer ring as a hollow lathe: build as a closed profile ring via two lathes merged
    def ring(r_in, r_out, z0, z1, ch=0.1):
        prof = [(r_in, z0 + ch), (r_in + ch, z0), (r_out - ch, z0), (r_out, z0 + ch),
                (r_out, z1 - ch), (r_out - ch, z1), (r_in + ch, z1), (r_in, z1 - ch)]
        return revolve_closed(prof, seg)
    outer = ring(rs - 0.8, rs, 0, B)
    inner = ring(ri, ri + 0.75, 0, B)
    shield_t = ring(ri + 0.75, rs - 0.8, 0.18, B - 0.18, ch=0.0)
    return [(outer, 'steel'), (inner, 'steel'), (shield_t, 'shield')]


def revolve_closed(prof, seg=72):
    """revolve a closed (r,z) polygon (CCW in r-z plane) around z."""
    P = np.asarray(prof, float)
    n = len(P)
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    V = np.array([[r * math.cos(t), r * math.sin(t), z] for (r, z) in P for t in th])
    F = []
    for i in range(n):
        i2 = (i + 1) % n
        for j in range(seg):
            j2 = (j + 1) % seg
            a, b, c, d = i * seg + j, i * seg + j2, i2 * seg + j, i2 * seg + j2
            F += [[a, b, d], [a, d, c]]
    return Mesh(V, F).fix_orientation()


def iso7380_2(L=12.0, d=3.0, dk=5.7, dc=6.9, k=1.65, seg=56):
    """ISO 7380-2 button head with collar, M3xL. Bearing face at z=0, head up,
    shank down to z=-L. returns list of (mesh,colorkey)"""
    prof = [(0, -L), (d / 2 - 0.25, -L), (d / 2, -L + 0.25), (d / 2, 0)]
    prof += [(dc / 2, 0), (dc / 2, 0.3)]
    # dome from collar to top
    for t in np.linspace(0, 1, 9):
        r = dk / 2 * (1 - t) + 1.25 * t
        z = 0.3 + (k - 0.3) * math.sin(t * math.pi / 2)
        prof.append((r, z))
    prof.append((0, k))
    head = lathe(prof, seg)
    hexs = prism(circle_pts(0, 0, 1.0 / math.cos(math.pi / 6), 6, a0=0), (), k - 0.02, k + 0.03)
    return [(head, 'screw_bh'), (hexs, 'chip')]


def din965(L=20.0, d=3.0, dk=5.6, seg=56):
    """DIN 965 countersunk M3xL, Phillips. head top face at z=0, shank down."""
    k = (dk - d) / 2 / math.tan(math.radians(45))
    prof = [(0, -L), (d / 2 - 0.25, -L), (d / 2, -L + 0.25), (d / 2, -k), (dk / 2, -0.1), (dk / 2 - 0.1, 0), (0, 0)]
    head = lathe(prof, seg)
    w, l = 0.45, 2.6
    c1 = box(-l / 2, -w / 2, -0.01, l / 2, w / 2, 0.03)
    c2 = box(-w / 2, -l / 2, -0.01, w / 2, l / 2, 0.03)
    return [(head, 'steel'), (c1, 'chip'), (c2, 'chip')]


def magnet(r=1.92, h=2.0, diametric=False):
    if not diametric:
        return [(cylinder(r, 0, h, 48), 'magnet')]
    halves = []
    for k, (a0, col) in enumerate([(-90, 'magnet'), (90, 'magnetS')]):
        t = np.radians(np.linspace(a0, a0 + 180, 25))
        pts = np.c_[r * np.cos(t), r * np.sin(t)]
        halves.append((prism(pts, (), 0, h), col))
    return halves


# ---------------------------------------------------------------- AS5600 breakout
# pad rows as on the common module (checked against the shop photo):
# one edge DIR · SCL · SDA · GPO, opposite edge VCC · OUT · GND
_R180 = lambda p: (-p[0], -p[1]) + tuple(p[2:])      # board turned 180° to match the shop photo
PADS4 = [_R180(p) for p in [(-6.75, -4.10, 'DIR'), (-6.75, -1.56, 'SCL'), (-6.75, 0.99, 'SDA'), (-6.75, 3.52, 'GPO')]]
PADS3 = [_R180(p) for p in [(6.75, -2.36, 'VCC'), (6.75, 0.19, 'OUT'), (6.75, 2.72, 'GND')]]
PADS_SIG = PADS3                 # VCC, OUT, GND: the three wired pads
PAD_DIR = PADS4[0]
R4_POS = _R180((-3.775, 7.53))
PADS = PADS4 + PADS3
MOUNT = [(-8, -8), (8, -8), (8, 8), (-8, 8)]
RES = [_R180(p) for p in [(-3.775, 7.53), (-0.175, 7.53), (3.425, 7.53), (-3.375, -5.58)]]
CAPS = [_R180(p) for p in [(-0.375, -5.58), (3.025, -5.58)]]
PIN1 = _R180((1.11, -1.82))


def as5600_board(z_top=0.0, pads_on='both'):
    """returns list of (mesh, colorkey); board top face at z_top (component side up)."""
    t = 1.6
    z0 = z_top - t
    holes = [circle_pts(x, y, 3.55 / 2, 28) for x, y in MOUNT] + [circle_pts(x, y, 0.45, 12) for x, y, _ in PADS]
    pcb = prism(rrect_pts(23.2, 22.65, 2.0, 7), holes, z0, z_top)
    out = [(pcb, 'pcb')]
    for x, y, _ in PADS:
        for zz in ([z_top, z_top + 0.035], [z0 - 0.035, z0]):
            ring_ = prism(circle_pts(x, y, 0.78, 24), [circle_pts(x, y, 0.45, 12)], zz[0], zz[1])
            out.append((ring_, 'pad'))
    # SOIC-8 body
    out.append((box(-1.95, -2.45, z_top + 0.25, 1.95, 2.45, z_top + 1.9), 'chip'))
    out.append((cylinder(0.25, z_top + 1.9, z_top + 1.93, 16, cx=PIN1[0], cy=PIN1[1]), 'term'))
    for sx in (-1, 1):
        for y in (-1.905, -0.635, 0.635, 1.905):
            prof = [(1.95, 0.75), (2.45, 0.75), (2.75, 0.0), (3.1, 0.0), (3.1, 0.18), (2.85, 0.18), (2.55, 0.93), (1.95, 0.93)]
            pts = [(sx * a, b) for a, b in prof]
            # extrude lead profile (x,z) along y
            m = prism(pts, (), y - 0.2, y + 0.2)   # in (x, z, y) space
            m = Mesh(m.V[:, [0, 2, 1]] + [0, 0, z_top], m.F[:, ::-1]).fix_orientation()
            out.append((m, 'term'))
    for (x, y) in RES:
        out.append((box(x - 0.62, y - 0.6, z_top, x + 0.62, y + 0.6, z_top + 0.5), 'res'))
        out.append((box(x - 0.62, y + 0.6, z_top, x + 0.62, y + 1.0, z_top + 0.55), 'term'))
        out.append((box(x - 0.62, y - 1.0, z_top, x + 0.62, y - 0.6, z_top + 0.55), 'term'))
    for (x, y) in CAPS:
        out.append((box(x - 0.62, y - 0.6, z_top, x + 0.62, y + 0.6, z_top + 1.2), 'cap'))
        for s in (-1, 1):
            out.append((box(x - 0.62, y + (0.6 if s > 0 else -1.0), z_top, x + 0.62, y + (1.0 if s > 0 else -0.6), z_top + 1.25), 'term'))
    return out


# ---------------------------------------------------------------- XH 2.5 mm connector
def xh_female_3p():
    """XHP-3 housing (female, crimp) — simplified. mating face at z=0, wires exit +z.
    local x across pins (pitch 2.5), y thickness."""
    w, th, h = 9.9, 4.8, 6.0
    body = prism(rrect_pts(w, th, 0.3, 3), [rrect_pts(1.3, 1.3, 0.2, 2, cx=x) for x in (-2.5, 0, 2.5)], 0, h)
    rib = box(-w / 2 + 0.8, th / 2, 1.0, w / 2 - 0.8, th / 2 + 0.6, h - 0.8)   # locking ramp side
    return [(body, 'xh'), (rib, 'xh')]


def xh_male_3p():
    """B3B-XH-A header (male) — simplified shroud + 3 pins. board face z=0."""
    w, th, h = 9.9, 5.75, 7.0
    shroud = prism(rrect_pts(w, th, 0.3, 3), [rrect_pts(w - 1.6, th - 1.6, 0.2, 3)], 0.8, h)
    base = box(-w / 2, -th / 2, 0, w / 2, th / 2, 0.8)
    slot = box(-1.0, th / 2 - 0.02, 3.0, 1.0, th / 2 + 0.01, h)  # polarising slot mark
    pins = [box(x - 0.32, -0.32, -3.4, x + 0.32, 0.32, h - 1.0) for x in (-2.5, 0, 2.5)]
    out = [(base, 'xh'), (shroud, 'xh')] + [(p, 'pad') for p in pins]
    return out


# ---------------------------------------------------------------- positions in the assembly
BEARING_POS = {'axle_low': (18, 0, -3), 'axle_up': (18, 0, 6), 'magnet_gear': (0, 0, 6)}
HOUSING_SCREWS = [(-15.6, -15.32), (-15.6, 15.32), (6.6, -15.32), (6.6, 15.32)]
NUT_CAVITY_Z = (-8.0, -5.85)       # captured square nuts in the lower part
PCB_NUT_Z = (-15.0, -12.5)         # square recesses on the bed face of the lower part
NUT_IN_GEAR = None


def driving_gear_nut_T():
    # STEP: M3 square nut:1 within Driving gear assembly: origin (0.05,-4.9,2.95), z->(0,1,0), x->(1,0,0)
    Tn = np.eye(4)
    Tn[:3, 0] = [1, 0, 0]; Tn[:3, 2] = [0, 1, 0]; Tn[:3, 1] = np.cross(Tn[:3, 2], Tn[:3, 0]); Tn[:3, 3] = [0.05, -4.9, 2.95]
    return T_DRIVING @ Tn


def nut_in_driving_gear():
    # global bbox centre from STEP analysis: x 14.68..20.37, y 2.72..5.22, z 0.3..5.8
    T = driving_gear_nut_T()
    R = T[:3, :3]
    c = np.array([(14.68 + 20.37) / 2, (2.72 + 5.22) / 2, (0.3 + 5.8) / 2])
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = c
    return square_nut().transform(M)


def wire_paths(exit_len=14.0, spread=True):
    """three wires from the PCB underside pads (VCC, OUT, GND) toward the board
    centre, down through the floor window and out under the housing."""
    paths = {}
    zb = -4.6
    names = ['VCC', 'OUT', 'GND']
    for i, (x, y, nm) in enumerate(PADS_SIG):
        dy = (i - 1) * 1.6
        ctrl = [(x, y, zb + 0.2), (x, y, zb - 1.0), (x * 0.70, y * 0.6, zb - 2.2), (-1.5, dy * 0.8, -9.5),
                (-0.5, dy, -13.5), (0.0, dy, -16.5), (1.0 if spread else 0, dy - 3.0, -19.0),
                (2.0, dy - exit_len * 0.5, -20.0), (2.5, dy - exit_len, -20.2)]
        paths[nm] = smooth_path(ctrl, 90)
    return paths


def frame_from(z_dir, x_hint=(0, 0, 1)):
    z = np.asarray(z_dir, float); z /= np.linalg.norm(z)
    x = np.asarray(x_hint, float); x = x - z * np.dot(x, z)
    if np.linalg.norm(x) < 1e-6:
        x = np.array([1., 0, 0]) - z * z[0]
    x /= np.linalg.norm(x); y = np.cross(z, x)
    M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = z
    return M


def harness(conn_pos, conn_dir, via=(), x_hint=(0, 0, 1), board_z_bottom=-4.6, with_board_part=True,
            connector=True, gap=0.0, sleeve=False, loose_end=None, loose_dir=(0, -1, 0)):
    """Three wires (VCC, OUT, GND) from the PCB underside pads to an XH female
    housing. conn_pos = centre of the housing mating face; conn_dir = direction
    the mating face points (away from the encoder). via = extra control points
    after leaving the housing window. returns list of (mesh, colorkey).
      connector=False -> bare wires ending at loose_end (+ stripped tips), no housing
      gap>0           -> housing pulled off by `gap` mm along conn_dir; wires end in
                         crimp contacts (exploded 'insert the contacts' view)
      sleeve=True     -> heat-shrink sleeve on the bundle behind the contacts"""
    d = np.asarray(conn_dir, float); d /= np.linalg.norm(d)
    M = frame_from(-d, x_hint)            # local +z (wire exit) points back toward the encoder
    M[:3, 3] = conn_pos
    out = []
    if connector:
        Mh = M.copy(); Mh[:3, 3] = np.asarray(conn_pos, float) + d * gap
        out += [(m.transform(Mh), ck) for m, ck in xh_female_3p()]
    pins = [M[:3, :3] @ np.array([x, 0, 6.0]) + M[:3, 3] for x in (-2.5, 0, 2.5)]
    cols = ('red', 'yellow', 'black')
    for i, (x, y, nm) in enumerate(PADS_SIG):
        dy = (i - 1) * 1.5
        ctrl = [(x, y, board_z_bottom + 0.1), (x, y, board_z_bottom - 0.9), (x * 0.67, y * 0.55, board_z_bottom - 2.0),
                (-0.8, dy * 0.8, -9.5), (0.0, dy, -13.0), (0.0, dy, -16.0)]
        ctrl += [tuple(np.asarray(v, float) + np.array([0, dy, 0])) for v in via]
        if not connector:
            ld = np.asarray(loose_dir, float); ld /= np.linalg.norm(ld)
            end = np.asarray(loose_end, float) + np.array([0, 0, dy * 0.9]) + np.array([dy * 0.6, 0, 0])
            ctrl += [tuple(end - ld * 5.0), tuple(end)]
            out.append((tube(smooth_path(ctrl, 140), 0.55, 12), cols[i]))
            out.append((tube(np.array([end - ld * 0.2, end + ld * 2.4]), 0.30, 10), 'term'))   # stripped tip
            continue
        if sleeve:
            ctrl += [tuple(pins[i] + (-d) * 16.0)]
        ctrl += [tuple(pins[i] + (-d) * 6.0), tuple(pins[i])]
        out.append((tube(smooth_path(ctrl, 140), 0.55, 12), cols[i]))
        if gap > 0:   # crimp contact on the wire end, pointing at the housing
            Mc = M.copy(); Mc[:3, 3] = pins[i]
            c = box(-0.55, -0.55, -5.0, 0.55, 0.55, 0.0).transform(Mc)       # local -z = toward housing
            out.append((c, 'term'))
    if sleeve and connector:
        prof = [(3.15, 0.0), (3.5, 0.0), (3.5, 6.0), (3.15, 6.0)]
        sl = revolve_closed(prof, 48)
        Ms = M.copy(); Ms[:3, 3] = pins[1] + (-d) * 8.0
        out.append((sl.transform(Ms), 'shrink'))
    return out
