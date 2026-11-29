"""yxr — tiny hidden-surface renderer that turns triangle meshes into
TikZ figures (raster fill layer + vector visible edges + annotations).

Pipeline per figure
  scene = [Inst(mesh, color, ...), ...]
  fig = Figure(name, scene, cam, scale_cm_per_mm)
  fig.render()              -> writes render/<name>_fill.png, collects edges
  fig.add(tikz_code)        -> annotations (use fig.P(x,y,z) for projected coords)
  fig.write_tex()           -> tex/<name>.tex   (standalone, xelatex)
"""
import numpy as np, struct, math, os, json
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX_DIR = os.path.join(ROOT, 'tex')
REN_DIR = os.path.join(ROOT, 'render')

# ----------------------------------------------------------------- colours
PAL = dict(
    housing='#B3C2E2', housing2='#9CAFD8', spacer='#FDBADE',
    gear24='#4F73D9', gear12='#FF9838', magnet='#D9534F', magnetS='#4F7FD9',
    steel='#CDD2D8', steel_dark='#8E959E', shield='#AAB2BB', screw_bh='#8D949C',
    pcb='#7E62AE', chip='#2C2C30', pad='#D9B44A', res='#2F2F33', term='#D5D8DC',
    cap='#C9A26B', red='#D7263D', yellow='#F2C230', black='#38383C', white='#F4F1E8',
    xh='#F2EEE2', shrink='#3A3A40', ghost='#E4E8ED', accent='#F5841F', accent2='#0E318B',
    bed='#E9ECEF',
)


def hex2rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255.


def mix(c, w, t):
    return '#%02x%02x%02x' % tuple(int(round(255 * v)) for v in (hex2rgb(c) * (1 - t) + hex2rgb(w) * t))


# ----------------------------------------------------------------- meshes
class Mesh:
    def __init__(self, V, F):
        self.V = np.asarray(V, float).reshape(-1, 3)
        self.F = np.asarray(F, np.int64).reshape(-1, 3)

    @staticmethod
    def from_tris(T, decimals=4):
        T = np.asarray(T, float).reshape(-1, 3)
        key = np.round(T, decimals)
        uniq, inv = np.unique(key, axis=0, return_inverse=True)
        F = inv.reshape(-1, 3)
        good = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
        return Mesh(uniq, F[good])

    def copy(self):
        return Mesh(self.V.copy(), self.F.copy())

    def transform(self, M):
        M = np.asarray(M, float)
        V = self.V @ M[:3, :3].T + M[:3, 3]
        F = self.F if np.linalg.det(M[:3, :3]) > 0 else self.F[:, ::-1]
        return Mesh(V, F)

    def moved(self, d):
        return Mesh(self.V + np.asarray(d, float), self.F)

    def normals(self):
        a, b, c = (self.V[self.F[:, i]] for i in range(3))
        n = np.cross(b - a, c - a)
        l = np.linalg.norm(n, axis=1, keepdims=True)
        l[l == 0] = 1
        return n / l

    def volume(self):
        a, b, c = (self.V[self.F[:, i]] for i in range(3))
        return np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6

    def fix_orientation(self):
        if self.volume() < 0:
            self.F = self.F[:, ::-1]
        return self

    def bbox(self):
        return self.V.min(0), self.V.max(0)

    def submesh(self, mask):
        F = self.F[mask]
        used, inv = np.unique(F, return_inverse=True)
        return Mesh(self.V[used], inv.reshape(-1, 3))

    def components(self):
        n = len(self.V)
        parent = np.arange(n)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for f in self.F:
            r = [find(int(v)) for v in f]
            for q in r[1:]:
                parent[find(q)] = find(r[0])
        roots = np.array([find(int(f[0])) for f in self.F])
        return [self.submesh(roots == r) for r in np.unique(roots)]


def merge(meshes):
    V, F, off = [], [], 0
    for m in meshes:
        V.append(m.V); F.append(m.F + off); off += len(m.V)
    return Mesh(np.vstack(V), np.vstack(F))


def load_stl(path):
    b = open(path, 'rb').read()
    if b[:5] == b'solid' and b'facet' in b[:400]:
        v = [list(map(float, l.split()[1:])) for l in b.decode().splitlines() if l.strip().startswith('vertex')]
        T = np.array(v)
    else:
        n = struct.unpack('<I', b[80:84])[0]
        a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
        T = a['v'].reshape(-1, 3).astype(float)
    return Mesh.from_tris(T).fix_orientation()


# ---- transforms
def Tz(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    M = np.eye(4); M[:2, :2] = [[c, -s], [s, c]]; return M


def Tx(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; return M


def Ty(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    M = np.eye(4); M[0, 0] = c; M[0, 2] = s; M[2, 0] = -s; M[2, 2] = c; return M


def Tt(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = [x, y, z]; return M


# ---- generators
def lathe(profile, seg=72, a0=0.0):
    """profile: list of (r, z) from bottom axis to top axis, going around the
    OUTSIDE of the solid (r may be 0 at the ends)."""
    P = np.asarray(profile, float)
    th = a0 + np.linspace(0, 2 * np.pi, seg, endpoint=False)
    V, idx = [], []
    for r, z in P:
        if r < 1e-9:
            idx.append([len(V)] * seg); V.append([0, 0, z])
        else:
            row = []
            for t in th:
                row.append(len(V)); V.append([r * math.cos(t), r * math.sin(t), z])
            idx.append(row)
    F = []
    for i in range(len(P) - 1):
        A, B = idx[i], idx[i + 1]
        for j in range(seg):
            k = (j + 1) % seg
            a0_, a1, b0, b1 = A[j], A[k], B[j], B[k]
            if a0_ != a1:
                F.append([a0_, a1, b1])
            if b0 != b1:
                F.append([a0_, b1, b0])
    m = Mesh(V, F)
    m.F = m.F[[len(set(f)) == 3 for f in m.F]]
    return m.fix_orientation()


def _area2(P):
    P = np.asarray(P)
    return np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])


def _seg_intersect(p1, p2, q1, q2):
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = orient(q1, q2, p1), orient(q1, q2, p2)
    d3, d4 = orient(p1, p2, q1), orient(p1, p2, q2)
    return (d1 * d2 < -1e-12) and (d3 * d4 < -1e-12)


def triangulate(outer, holes=()):
    """ear clipping with hole bridging. returns (points, tris)."""
    outer = np.asarray(outer, float)
    if _area2(outer) < 0:
        outer = outer[::-1]
    poly = [tuple(p) for p in outer]
    hs = []
    for h in holes:
        h = np.asarray(h, float)
        if _area2(h) > 0:
            h = h[::-1]
        hs.append([tuple(p) for p in h])
    hs.sort(key=lambda h: -max(p[0] for p in h))
    for hi, h in enumerate(hs):
        mi = int(np.argmax([p[0] for p in h])); M = h[mi]
        others = [hh for hh in hs[hi + 1:]]
        best = None
        order = sorted(range(len(poly)), key=lambda i: (poly[i][0] - M[0]) ** 2 + (poly[i][1] - M[1]) ** 2)
        for i in order:
            P = poly[i]
            ok = True
            for loop in [poly] + others + [h]:
                n = len(loop)
                for j in range(n):
                    a, b = loop[j], loop[(j + 1) % n]
                    if a in (P, M) or b in (P, M):
                        continue
                    if _seg_intersect(M, P, a, b):
                        ok = False; break
                if not ok:
                    break
            if ok:
                best = i; break
        i = best
        hr = h[mi:] + h[:mi]
        poly = poly[:i + 1] + hr + [M, poly[i]] + poly[i + 1:]
    pts = np.array(poly)
    n = len(pts)
    idx = list(range(n))
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        found = False
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[(k - 1) % m], idx[k], idx[(k + 1) % m]
            a, b, c = pts[i0], pts[i1], pts[i2]
            if cross(a, b, c) <= 1e-12:
                continue
            inside = False
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                p = pts[j]
                if (p == a).all() or (p == b).all() or (p == c).all():
                    continue
                if cross(a, b, p) >= -1e-12 and cross(b, c, p) >= -1e-12 and cross(c, a, p) >= -1e-12:
                    inside = True; break
            if not inside:
                tris.append((i0, i1, i2)); idx.pop(k); found = True; break
        if not found:
            # degenerate: clip anyway to avoid infinite loop
            tris.append((idx[-1], idx[0], idx[1])); idx.pop(0)
    if len(idx) == 3:
        tris.append(tuple(idx))
    return pts, np.array(tris)


def prism(outer, holes=(), z0=0.0, z1=1.0):
    outer = np.asarray(outer, float)
    if _area2(outer) < 0:
        outer = outer[::-1]
    H = []
    for h in holes:
        h = np.asarray(h, float)
        H.append(h[::-1] if _area2(h) > 0 else h)
    pts, tri = triangulate(outer, H)
    # unique 2D points
    key, inv = np.unique(np.round(pts, 6), axis=0, return_inverse=True)
    tri = inv[tri]
    n = len(key)
    V = np.vstack([np.c_[key, np.full(n, z0)], np.c_[key, np.full(n, z1)]])
    F = [tri[:, ::-1], tri + n]
    def loop_idx(L):
        ki = np.unique(np.round(L, 6), axis=0, return_inverse=True)
        return [int(np.where((np.round(key, 6) == np.round(p, 6)).all(1))[0][0]) for p in L]
    for L in [outer] + H:
        ii = loop_idx(L)
        for j in range(len(ii)):
            a, b = ii[j], ii[(j + 1) % len(ii)]
            F.append(np.array([[a, b, b + n], [a, b + n, a + n]]))
    return Mesh(V, np.vstack(F)).fix_orientation()


def circle_pts(cx, cy, r, n=32, a0=0.0):
    t = a0 + np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[cx + r * np.cos(t), cy + r * np.sin(t)]


def rrect_pts(w, h, r, n=8, cx=0, cy=0):
    pts = []
    for (sx, sy, a) in [(1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)]:
        ccx, ccy = cx + sx * (w / 2 - r), cy + sy * (h / 2 - r)
        for t in np.linspace(math.radians(a), math.radians(a + 90), n):
            pts.append((ccx + r * math.cos(t), ccy + r * math.sin(t)))
    return np.array(pts)


def box(x0, y0, z0, x1, y1, z1):
    return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (), z0, z1)


def cylinder(r, z0, z1, seg=48, cx=0, cy=0):
    return lathe([(0, z0), (r, z0), (r, z1), (0, z1)], seg).moved([cx, cy, 0])


def tube(path, radius, seg=14, cap=True):
    P = np.asarray(path, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    ref = np.array([0, 0, 1.]) if abs(T[0, 2]) < 0.9 else np.array([1., 0, 0])
    N = [np.cross(T[0], ref)]; N[0] /= np.linalg.norm(N[0])
    for i in range(1, n):
        v = N[-1] - T[i] * np.dot(N[-1], T[i])
        N.append(v / np.linalg.norm(v))
    N = np.array(N); B = np.cross(T, N)
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    V = []
    for i in range(n):
        for t in th:
            V.append(P[i] + radius * (math.cos(t) * N[i] + math.sin(t) * B[i]))
    F = []
    for i in range(n - 1):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            c, d = a + seg, b + seg
            F += [[a, b, d], [a, d, c]]
    V = np.array(V)
    if cap:
        c0 = len(V); V = np.vstack([V, P[0], P[-1]])
        for j in range(seg):
            F.append([c0, (j + 1) % seg, j])
            F.append([c0 + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg])
    return Mesh(V, F).fix_orientation()


def smooth_path(ctrl, n=60):
    """Catmull-Rom through control points."""
    C = np.asarray(ctrl, float)
    C = np.vstack([C[0] * 2 - C[1], C, C[-1] * 2 - C[-2]])
    out = []
    for i in range(1, len(C) - 2):
        p0, p1, p2, p3 = C[i - 1], C[i], C[i + 1], C[i + 2]
        for t in np.linspace(0, 1, max(4, n // (len(C) - 3)), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(C[-2])
    return np.array(out)


# ----------------------------------------------------------------- camera
class Camera:
    def __init__(self, az=-55, el=28, ortho_dir=None):
        if ortho_dir is not None:
            c = np.asarray(ortho_dir, float); c /= np.linalg.norm(c)
        else:
            a, e = math.radians(az), math.radians(el)
            c = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
        self.c = c
        up = np.array([0, 0, 1.]) if abs(c[2]) < 0.999 else np.array([0, 1., 0])
        r = np.cross(up, c); r /= np.linalg.norm(r)
        self.r = r; self.u = np.cross(c, r)

    def proj(self, P):
        P = np.asarray(P, float)
        return np.stack([P @ self.r, P @ self.u, -(P @ self.c)], axis=-1)


# ----------------------------------------------------------------- render
class Inst:
    def __init__(self, mesh, color, name='', edges=True, lw_scale=1.0, feature_deg=32, edge_color='#151C36', shade=True):
        self.mesh, self.color, self.name = mesh, color, name
        self.edges, self.lw_scale, self.feature_deg = edges, lw_scale, feature_deg
        self.edge_color, self.shade = edge_color, shade
        self.cap = None     # (p0, n, colour) -> back-face capping for clipped meshes


def _edge_table(m):
    F = m.F
    E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    fid = np.tile(np.arange(len(F)), 3)
    Es = np.sort(E, axis=1)
    order = np.lexsort((Es[:, 1], Es[:, 0]))
    Es, fid = Es[order], fid[order]
    uniq, start, counts = np.unique(Es, axis=0, return_index=True, return_counts=True)
    f1 = fid[start]
    f2 = np.where(counts >= 2, fid[np.minimum(start + 1, len(fid) - 1)], -1)
    return uniq, f1, f2, counts


class Figure:
    def __init__(self, name, scene, cam, scale=0.3, ppmm=None, margin=1.0, light=(-0.35, -0.55, 0.76),
                 ambient=0.68, diffuse=0.36, lw=0.55, lw_feature=0.32, extra_bounds=None):
        self.name, self.scene, self.cam, self.s = name, scene, cam, scale
        # pixel density: aim ~ 420 dpi on paper
        self.ppmm = ppmm or max(6.0, scale * 10 / 25.4 * 300)
        self.margin = margin
        L = np.asarray(light, float); self.L = L / np.linalg.norm(L)
        self.ambient, self.diffuse = ambient, diffuse
        self.lw, self.lwf = lw, lw_feature
        self.tikz_pre, self.tikz_post = [], []
        self.extra_bounds = extra_bounds
        self.edges_out = []
        self.caps = []   # list of (loops3d, p0, n, color)

    # projected paper coordinates (cm) of a 3D model point
    def P(self, x, y=None, z=None):
        p = np.array([x, y, z], float) if y is not None else np.asarray(x, float)
        q = self.cam.proj(p)
        return (q[0] * self.s, q[1] * self.s)

    def Pc(self, *a):
        u, v = self.P(*a)
        return '(%.3f,%.3f)' % (u, v)

    def render(self, ss=2, clip=None):
        cam = self.cam
        insts = [i for i in self.scene if i.mesh is not None and len(i.mesh.F)]
        allP = np.vstack([cam.proj(i.mesh.V) for i in insts])
        lo = allP[:, :2].min(0) - self.margin; hi = allP[:, :2].max(0) + self.margin
        if self.extra_bounds is not None:
            eb = np.asarray(self.extra_bounds, float)
            lo = np.minimum(lo, eb[0]); hi = np.maximum(hi, eb[1])
        self.lo, self.hi = lo, hi
        ppm = self.ppmm * ss
        W = int(math.ceil((hi[0] - lo[0]) * ppm)); H = int(math.ceil((hi[1] - lo[1]) * ppm))
        zbuf = np.full(H * W, np.inf); tbuf = np.full(H * W, -1, np.int64)
        tri_color, tri_offset = [], [0]
        allpix, alld, allt = [], [], []
        gid = 0
        self._inst_data = []
        for ii, inst in enumerate(insts):
            m = inst.mesh
            Q = cam.proj(m.V)
            X = (Q[:, 0] - lo[0]) * ppm; Y = (hi[1] - Q[:, 1]) * ppm; D = Q[:, 2]
            n = m.normals()
            ndl = np.clip(n @ self.L, 0, 1)
            base = hex2rgb(inst.color)
            if inst.shade:
                sh = self.ambient + self.diffuse * ndl
                cols = np.clip(base[None, :] * sh[:, None] + 0.06 * (1 - sh[:, None]) * 0, 0, 1)
            else:
                cols = np.tile(base, (len(n), 1))
            tri_color.append(cols)
            F = m.F
            x0 = np.floor(np.minimum(np.minimum(X[F[:, 0]], X[F[:, 1]]), X[F[:, 2]])).astype(int)
            x1 = np.ceil(np.maximum(np.maximum(X[F[:, 0]], X[F[:, 1]]), X[F[:, 2]])).astype(int)
            y0 = np.floor(np.minimum(np.minimum(Y[F[:, 0]], Y[F[:, 1]]), Y[F[:, 2]])).astype(int)
            y1 = np.ceil(np.maximum(np.maximum(Y[F[:, 0]], Y[F[:, 1]]), Y[F[:, 2]])).astype(int)
            wb = x1 - x0; hb = y1 - y0
            front_tri = (n @ cam.c) > -1e-9
            facing = np.ones(len(F), bool) if inst.cap is not None else front_tri
            if not hasattr(self, '_front'):
                self._front = []; self._capinfo = []
            self._front.append(front_tri)
            self._capinfo.append(np.full(len(F), len(self._capinfo)))
            for K in (2, 4, 8, 16):
                sel = np.where(facing & (np.maximum(wb, hb) <= K) & (np.maximum(wb, hb) > K // 2 if K > 2 else True))[0]
                if not len(sel):
                    continue
                for chunk in np.array_split(sel, max(1, len(sel) * K * K // 4_000_000 + 1)):
                    ox, oy = np.meshgrid(np.arange(K), np.arange(K))
                    px = x0[chunk, None] + ox.ravel()[None, :] + 0.5
                    py = y0[chunk, None] + oy.ravel()[None, :] + 0.5
                    a, b, c = F[chunk, 0], F[chunk, 1], F[chunk, 2]
                    ax, ay, bx, by, cx, cy = X[a, None], Y[a, None], X[b, None], Y[b, None], X[c, None], Y[c, None]
                    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                    den = np.where(np.abs(den) < 1e-12, 1e-12, den)
                    w0 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den
                    w1 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
                    w2 = 1 - w0 - w1
                    ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (px >= 0) & (py >= 0) & (px < W) & (py < H)
                    d = w0 * D[a, None] + w1 * D[b, None] + w2 * D[c, None]
                    d = d + np.where(front_tri[chunk], 0.0, 0.012)[:, None]
                    pix = (py.astype(int) * W + px.astype(int))
                    allpix.append(pix[ins]); alld.append(d[ins]); allt.append((np.broadcast_to(chunk[:, None], pix.shape) + gid)[ins])
            big = np.where(facing & (np.maximum(wb, hb) > 16))[0]
            for t in big:
                a, b, c = F[t]
                xs = np.arange(max(x0[t], 0), min(x1[t], W)); ys = np.arange(max(y0[t], 0), min(y1[t], H))
                if not len(xs) or not len(ys):
                    continue
                px, py = np.meshgrid(xs + 0.5, ys + 0.5)
                ax, ay, bx, by, cx, cy = X[a], Y[a], X[b], Y[b], X[c], Y[c]
                den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if abs(den) < 1e-12:
                    continue
                w0 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den
                w1 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
                w2 = 1 - w0 - w1
                ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
                d = w0 * D[a] + w1 * D[b] + w2 * D[c] + (0.0 if front_tri[t] else 0.012)
                pix = (py.astype(int) * W + px.astype(int))
                allpix.append(pix[ins]); alld.append(d[ins]); allt.append(np.full(ins.sum(), t + gid))
            self._inst_data.append(dict(inst=inst, X=X, Y=Y, D=D, n=n, gid=gid))
            gid += len(F)
        pix = np.concatenate(allpix); dd = np.concatenate(alld); tt = np.concatenate(allt)
        order = np.lexsort((dd, pix))
        pix, dd, tt = pix[order], dd[order], tt[order]
        first = np.r_[True, pix[1:] != pix[:-1]]
        zbuf[pix[first]] = dd[first]; tbuf[pix[first]] = tt[first]
        cols = np.vstack(tri_color)
        # back-face capping: pixels whose visible triangle is back-facing on a capped instance
        front_all = np.concatenate(self._front); inst_of_tri = np.concatenate(self._capinfo)
        capped = [i for i, d in enumerate(self._inst_data) if d['inst'].cap is not None]
        if capped:
            vis = tbuf >= 0
            pixi = np.where(vis)[0]
            tri = tbuf[pixi]
            back = ~front_all[tri]
            pixi, tri = pixi[back], tri[back]
            extra_cols = []
            for k, ii in enumerate(capped):
                p0, nn, ccol = self._inst_data[ii]['inst'].cap
                nn = np.asarray(nn, float); nn = nn / np.linalg.norm(nn)
                sel = inst_of_tri[tri] == ii
                if not sel.any():
                    extra_cols.append(hex2rgb(ccol)); continue
                pp = pixi[sel]
                yy, xx = pp // W, pp % W
                u = lo[0] + (xx + 0.5) / ppm; v = hi[1] - (yy + 0.5) / ppm
                cn = cam.c @ nn
                if abs(cn) > 1e-6:
                    sdist = (np.dot(p0, nn) - u * (cam.r @ nn) - v * (cam.u @ nn)) / cn
                    zbuf[pp] = -sdist
                capid = len(cols) + len(extra_cols)
                tbuf[pp] = capid
                # close hairline cracks inside the cut face
                mk = np.zeros(H * W, bool); mk[pp] = True; mk = mk.reshape(H, W)
                cl = ndimage.binary_closing(mk, structure=np.ones((3, 3)), iterations=2) & ~mk
                own = np.zeros(H * W, bool)
                tb_ok = tbuf >= 0
                own[tb_ok] = inst_of_tri[np.minimum(tbuf[tb_ok], len(inst_of_tri) - 1)] == ii
                own &= tbuf < len(inst_of_tri)
                cl = cl.ravel() & own
                if cl.any():
                    q = np.where(cl)[0]
                    yy2, xx2 = q // W, q % W
                    u2 = lo[0] + (xx2 + 0.5) / ppm; v2 = hi[1] - (yy2 + 0.5) / ppm
                    if abs(cn) > 1e-6:
                        zbuf[q] = -((np.dot(p0, nn) - u2 * (cam.r @ nn) - v2 * (cam.u @ nn)) / cn)
                    tbuf[q] = capid
                extra_cols.append(np.clip(hex2rgb(ccol) * 0.66 + 0.04, 0, 1))
            cols = np.vstack([cols, np.array(extra_cols)]) if extra_cols else cols
        self._front = []; self._capinfo = []
        self._capmask = (tbuf >= len(np.vstack(tri_color))).reshape(H, W) if capped else None
        if self.caps:
            import cv2
            Rv, Uv, Cv = cam.r, cam.u, cam.c
            capcols = []
            for ci, (loops, p0, nn, ccol) in enumerate(self.caps):
                nn = np.asarray(nn, float); nn = nn / np.linalg.norm(nn)
                cn = Cv @ nn
                if abs(cn) < 1e-6 or not loops:
                    capcols.append(hex2rgb(ccol)); continue
                mask = np.zeros((H, W), np.uint8)
                polys = []
                for L in loops:
                    Q = cam.proj(L)
                    xy = np.c_[(Q[:, 0] - lo[0]) * ppm, (hi[1] - Q[:, 1]) * ppm]
                    polys.append(np.round(xy * 16).astype(np.int32))
                cv2.fillPoly(mask, polys, 255, lineType=cv2.LINE_8, shift=4)
                yy, xx = np.nonzero(mask)
                u = lo[0] + (xx + 0.5) / ppm; v = hi[1] - (yy + 0.5) / ppm
                sdist = (np.dot(p0, nn) - u * (Rv @ nn) - v * (Uv @ nn)) / cn
                dcap = -sdist
                flat = yy * W + xx
                closer = dcap < zbuf[flat]
                zbuf[flat[closer]] = dcap[closer]
                tbuf[flat[closer]] = len(cols) + ci
                capcols.append(np.clip(hex2rgb(ccol) * 0.80, 0, 1))
            cols = np.vstack([cols, np.array(capcols)])
        img = np.zeros((H * W, 4))
        m_ = tbuf >= 0
        img[m_, :3] = cols[tbuf[m_]]; img[m_, 3] = 1
        img = img.reshape(H, W, 4)
        zb = zbuf.reshape(H, W); tb = tbuf.reshape(H, W)
        # downsample (antialias) for the fill layer
        from PIL import Image
        im = Image.fromarray((img * 255).astype(np.uint8), 'RGBA')
        im = im.resize((W // ss, H // ss), Image.LANCZOS)
        os.makedirs(REN_DIR, exist_ok=True)
        self.fill_png = os.path.join(REN_DIR, self.name + '_fill.png')
        im.save(self.fill_png, optimize=True)
        self.W, self.H, self.ppm = W, H, ppm
        self._edges(zb, tb)
        return self

    def _edges(self, zb, tb):
        ppm = self.ppm
        zmin = ndimage.minimum_filter(np.where(np.isfinite(zb), zb, 1e9), size=3)
        H, W = zb.shape
        segs = []  # (x0,y0,x1,y1,lw,color)
        for dat in self._inst_data:
            inst = dat['inst']
            if not inst.edges:
                continue
            m = inst.mesh; X, Y, D, n, gid = dat['X'], dat['Y'], dat['D'], dat['n'], dat['gid']
            E, f1, f2, cnt = _edge_table(m)
            front = (n @ self.cam.c) > 1e-9
            cosf = math.cos(math.radians(inst.feature_deg))
            has2 = f2 >= 0
            dot = np.ones(len(E))
            dot[has2] = np.einsum('ij,ij->i', n[f1[has2]], n[f2[has2]])
            fr1 = front[f1]; fr2 = np.where(has2, front[np.maximum(f2, 0)], False)
            boundary = ~has2 | (cnt > 2)
            sil = has2 & (fr1 != fr2)
            feat = has2 & (dot < cosf) & (fr1 | fr2)
            keep = boundary | sil | feat
            idx = np.where(keep)[0]
            kind = np.where(sil[idx] | boundary[idx], 1, 0)
            bnd = boundary[idx]
            if inst.cap is not None:
                p0c, nc_, _ = inst.cap
                nc_ = np.asarray(nc_, float) / np.linalg.norm(nc_)
                dpl = np.abs((m.V - p0c) @ nc_)
                bnd = (dpl[E[idx, 0]] < 2e-3) & (dpl[E[idx, 1]] < 2e-3)
            else:
                bnd = np.zeros(len(idx), bool)
            capm = getattr(self, '_capmask', None)
            if capm is not None:
                capm = ndimage.binary_erosion(capm, iterations=2)
            for e, k, isb in zip(idx, kind, bnd):
                a, b = E[e]
                xa, ya, da = X[a], Y[a], D[a]; xb, yb, db = X[b], Y[b], D[b]
                L = math.hypot(xb - xa, yb - ya)
                ns = max(2, int(L / 0.7) + 1)
                t = np.linspace(0, 1, ns)
                xs = xa + (xb - xa) * t; ys = ya + (yb - ya) * t; ds = da + (db - da) * t
                ix = np.clip(xs.astype(int), 0, W - 1); iy = np.clip(ys.astype(int), 0, H - 1)
                tol = 0.03 + 1.6 / ppm
                vis = ds <= zmin[iy, ix] + tol
                # also visible if the visible triangle around is one of the edge's faces
                fset = {gid + f1[e]} | ({gid + f2[e]} if f2[e] >= 0 else set())
                tri_here = tb[iy, ix]
                vis |= np.isin(tri_here, list(fset))
                if capm is not None and not isb:
                    vis &= ~capm[iy, ix]
                if not vis.any():
                    continue
                # runs
                v = np.r_[False, vis, False].astype(int)
                st = np.where(np.diff(v) == 1)[0]; en = np.where(np.diff(v) == -1)[0] - 1
                for s_, e_ in zip(st, en):
                    if e_ - s_ < 1 and ns > 2:
                        continue
                    segs.append((xs[s_], ys[s_], xs[e_], ys[e_], k, inst))
        self.segs = segs

    # ------------------------------------------------------------ tikz out
    def px2cm(self, x, y):
        u = self.lo[0] + x / self.ppm; v = self.hi[1] - y / self.ppm
        return u * self.s, v * self.s

    def edges_tikz(self):
        # group by (kind, inst style) and chain
        from collections import defaultdict
        groups = defaultdict(list)
        for x0, y0, x1, y1, k, inst in self.segs:
            lw = (self.lw if k == 1 else self.lwf) * inst.lw_scale
            groups[(round(lw, 3), inst.edge_color)].append((self.px2cm(x0, y0), self.px2cm(x1, y1)))
        out = []
        for (lw, col), S in groups.items():
            polylines = chain(S, tol=0.004)
            col_rgb = hex2rgb(col)
            out.append('\\definecolor{ec}{rgb}{%.3f,%.3f,%.3f}' % tuple(col_rgb))
            out.append('\\begin{scope}[line width=%.2fpt,draw=ec,line cap=round,line join=round]' % lw)
            for pl in polylines:
                pl = simplify(pl, 0.0035)
                out.append('\\draw ' + ' -- '.join('(%.3f,%.3f)' % p for p in pl) + ';')
            out.append('\\end{scope}')
        return '\n'.join(out)

    def body(self, dx=0.0, dy=0.0):
        x0, y0 = self.lo * self.s; x1, y1 = self.hi * self.s
        rel = os.path.relpath(self.fill_png, TEX_DIR)
        b = ['\\begin{scope}[shift={(%.3f,%.3f)}]' % (dx, dy)]
        b.extend(self.tikz_pre)
        b.append('\\node[inner sep=0,anchor=south west] at (%.3f,%.3f) {\\includegraphics[width=%.3fcm,height=%.3fcm]{%s}};'
                 % (x0, y0, x1 - x0, y1 - y0, rel))
        b.append(self.edges_tikz())
        b.extend(self.tikz_post)
        b.append('\\end{scope}')
        return '\n'.join(b)

    def bounds(self):
        return (self.lo[0] * self.s, self.lo[1] * self.s, self.hi[0] * self.s, self.hi[1] * self.s)

    def add(self, code, pre=False):
        (self.tikz_pre if pre else self.tikz_post).append(code)

    def write_tex(self, standalone_border='4pt', extra_preamble=''):
        x0, y0 = self.lo * self.s; x1, y1 = self.hi * self.s
        rel = os.path.relpath(self.fill_png, TEX_DIR)
        body = []
        body.extend(self.tikz_pre)
        body.append('\\node[inner sep=0,anchor=south west] at (%.3f,%.3f) {\\includegraphics[width=%.3fcm,height=%.3fcm]{%s}};'
                    % (x0, y0, x1 - x0, y1 - y0, rel))
        body.append(self.edges_tikz())
        body.extend(self.tikz_post)
        tex = TEMPLATE.replace('%BORDER%', standalone_border).replace('%PRE%', extra_preamble).replace('%BODY%', '\n'.join(body))
        os.makedirs(TEX_DIR, exist_ok=True)
        path = os.path.join(TEX_DIR, self.name + '.tex')
        open(path, 'w').write(tex)
        return path


def write_composite(name, bodies, border='4pt', extra_preamble=''):
    tex = TEMPLATE.replace('%BORDER%', border).replace('%PRE%', extra_preamble).replace('%BODY%', '\n'.join(bodies))
    path = os.path.join(TEX_DIR, name + '.tex')
    open(path, 'w').write(tex)
    return path


def chain(S, tol=0.004):
    """join segments sharing endpoints into polylines"""
    from collections import defaultdict
    key = lambda p: (round(p[0] / tol), round(p[1] / tol))
    adj = defaultdict(list)
    for i, (a, b) in enumerate(S):
        adj[key(a)].append((i, 0)); adj[key(b)].append((i, 1))
    used = np.zeros(len(S), bool)
    out = []
    for i in range(len(S)):
        if used[i]:
            continue
        used[i] = True
        pl = [S[i][0], S[i][1]]
        for direction in (1, 0):
            while True:
                end = pl[-1] if direction == 1 else pl[0]
                nxt = None
                for j, w in adj[key(end)]:
                    if not used[j]:
                        nxt = (j, w); break
                if nxt is None:
                    break
                j, w = nxt; used[j] = True
                p = S[j][1 - w]
                if direction == 1:
                    pl.append(p)
                else:
                    pl.insert(0, p)
        out.append(pl)
    return out


def simplify(pl, eps):
    if len(pl) < 3:
        return pl
    P = np.array(pl)
    keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True
    stack = [(0, len(P) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, b = P[i], P[j]
        ab = b - a; L = np.hypot(*ab)
        seg = P[i + 1:j]
        if L < 1e-12:
            d = np.hypot(*(seg - a).T)
        else:
            w = seg - a
            d = np.abs(ab[0] * w[:, 1] - ab[1] * w[:, 0]) / L
        k = int(np.argmax(d))
        if d[k] > eps:
            keep[i + 1 + k] = True
            stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return [tuple(p) for p in P[keep]]



def clip_mesh(m, p0, n):
    """keep the part of mesh m with (v-p0).n <= 0. returns (mesh, loops)."""
    n = np.asarray(n, float); n = n / np.linalg.norm(n); p0 = np.asarray(p0, float)
    s = (m.V - p0) @ n
    F = m.F; S = s[F]
    kin = S <= 1e-9
    keep_all = kin.all(1); cross_ = kin.any(1) & ~keep_all
    tris = [m.V[F[keep_all]]]
    segs = []
    extra = []
    for f in F[cross_]:
        poly, cut = [], []
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]; sa, sb = s[a], s[b]
            if sa <= 1e-9:
                poly.append(m.V[a])
            if (sa <= 1e-9) != (sb <= 1e-9):
                t = sa / (sa - sb); p = m.V[a] + t * (m.V[b] - m.V[a])
                poly.append(p); cut.append(p)
        for k in range(1, len(poly) - 1):
            extra.append([poly[0], poly[k], poly[k + 1]])
        if len(cut) == 2:
            segs.append((cut[0], cut[1]))
    if extra:
        tris.append(np.array(extra))
    parts_ = [t.reshape(-1, 3, 3) for t in tris if len(t)]
    if not parts_:
        return Mesh(np.zeros((0, 3)), np.zeros((0, 3), int)), chain3d(segs)
    T = np.vstack(parts_)
    mm = Mesh.from_tris(T.reshape(-1, 3))
    loops = chain3d(segs)
    return mm, loops


def chain3d(segs, tol=1e-4):
    from collections import defaultdict
    key = lambda p: tuple(np.round(np.asarray(p) / tol).astype(np.int64))
    adj = defaultdict(list)
    for i, (a, b) in enumerate(segs):
        adj[key(a)].append((i, 0)); adj[key(b)].append((i, 1))
    used = np.zeros(len(segs), bool); loops = []
    for i in range(len(segs)):
        if used[i]:
            continue
        used[i] = True
        L = [segs[i][0], segs[i][1]]
        while True:
            nxt = None
            for j, w in adj[key(L[-1])]:
                if not used[j]:
                    nxt = (j, w); break
            if nxt is None:
                break
            j, w = nxt; used[j] = True; L.append(segs[j][1 - w])
        if len(L) > 3:
            A = np.array(L)
            if np.ptp(A, axis=0).max() > 0.05:
                loops.append(A)
    return loops


def clip_insts(insts, p0, n, cap_color=None):
    """clip a list of Inst; returns (new_insts, caps)."""
    out, caps = [], []
    for it in insts:
        mm, loops = clip_mesh(it.mesh, p0, n)
        if len(mm.F):
            ni = Inst(mm, it.color, it.name, it.edges, it.lw_scale, it.feature_deg, it.edge_color, it.shade)
            ni.cap = (np.asarray(p0, float), np.asarray(n, float), cap_color or it.color)
            out.append(ni)
    return out, caps


TEMPLATE = r'''% Auto-generated by figures/src (yxr). Compile with: xelatex <file>.tex
\documentclass[tikz,border=%BORDER%]{standalone}
\usepackage{fontspec}
\setmainfont{Inter}[UprightFont=*-Regular,BoldFont=*-SemiBold,ItalicFont=*-Italic]
\usepackage{graphicx}
\usepackage{amssymb,amsmath}
\usetikzlibrary{arrows.meta,calc,positioning,shapes.geometric,decorations.pathreplacing,shadows}
\input{yuxi-style.tex}
%PRE%
\begin{document}
\begin{tikzpicture}[x=1cm,y=1cm]
%BODY%
\end{tikzpicture}
\end{document}
'''
