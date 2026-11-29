"""06 Application (encoder in the odometry pod) and 07 specification figures."""
import sys, math
sys.path.insert(0, '.')
from yxr import *
import parts as P, scene as S
from ann import *
from fig_2d import write as write2d

G = S.asm_groups()
MECH = [k for k in G if not k.startswith('wire')]


def app_pod():
    T = Tt(-15.406, 6.542, 0) @ Tz(45)            # encoder pose inside 'Odometry pod assembly.step'
    I = [Inst(m.transform(T), PAL.get(ck, ck)) for k in MECH for m, ck in G[k]]
    pod = load_stl(P.REPO + 'pod v2 body.stl')
    I.append(Inst(pod, '#D8CDBE'))
    t = np.linspace(0, 2 * np.pi * 78, 78 * 14)
    x = -85.0 + (t / t[-1]) * 50.5
    helix = np.c_[x, 6.35 + 2.2 * np.cos(t), 12.6 + 2.2 * np.sin(t)]
    I.append(Inst(tube(helix, 0.32, 6, cap=True), '#9AA3AD', lw_scale=0.6, feature_deg=60))
    cam = Camera(az=-62, el=32)
    f = Figure('app_pod', I, cam, scale=0.15, margin=1.0)
    f.render()
    Tp = lambda p: tuple((T @ np.r_[p, 1])[:3])
    f.add(leader(f, Tp((-8, -12, 9.8)), r'\textbf{YUXI encoder}', -2.4, 2.2))
    f.add(leader(f, (-40, -35.3, 0), r'odometry pod body', -1.4, -1.0))
    f.add(leader(f, (-15.6, -15.32, 15.8), r'pivot (encoder corner hole)', 1.6, 1.4))
    f.add(leader(f, (-62, 6.35 - 2.2, 12.6), r'extension spring 5×50', -0.8, 1.6))
    f.add(leader(f, Tp((18, 0, 9.8)), r'6 mm wheel axle passes through\\the 24 T gear (wheel not shown)', 1.6, 1.0))
    x0, y0, x1, y1 = f.bounds()
    f.add(r'\node[yx note, anchor=north west] at (%.3f,%.3f) {\parbox{11cm}{Encoder as placed in the repository model "Odometry pod assembly". Two pods are used per robot: one for X, one for Y.}};' % (x0, y0 - 0.1))
    f.write_tex()


def spec_dimensions():
    s = 0.20
    names = [k for k in MECH]
    views = {}
    for key, d in (('top', (0, 0, 1)), ('front', (0, -1, 0)), ('right', (1, 0, 0))):
        f = Figure('spec_dim_' + key, S.insts(G, names), Camera(ortho_dir=d), scale=s, margin=0.4)
        f.render()
        views[key] = f
    gap = 2.4
    off = {'front': (0.0, 0.0), 'top': (0.0, (10.55 + 19.32) * s + gap), 'right': ((31.0 + 19.32) * s + gap + 0.6, 0.0)}

    def Q(view, a, b):  # model coords in view plane (u,v) -> paper
        ox, oy = off[view]
        return '(%.3f,%.3f)' % (a * s + ox, b * s + oy)

    B = []
    for k, f in views.items():
        B.append(f.body(*off[k]))
    cl = r'\draw[yx ext, dash pattern=on 6pt off 2pt on 1pt off 2pt, draw=yxaccent!70] %s -- %s;'
    dim = r'\draw[yx dim] %s -- %s node[midway, yx dimtext%s] {%s};'
    ext = r'\draw[yx ext] %s -- %s;'
    # ---- front view (u=x, v=z)
    B.append(cl % (Q('front', 0, -17), Q('front', 0, 13)))
    B.append(cl % (Q('front', 18, -17), Q('front', 18, 13)))
    B.append(ext % (Q('front', -19.6, -15), Q('front', -26.5, -15))); B.append(ext % (Q('front', -19.6, 9.8), Q('front', -26.5, 9.8)))
    B.append(dim % (Q('front', -25.5, -15), Q('front', -25.5, 9.8), ', rotate=90', '24.8'))
    B.append(ext % (Q('front', 31, 0), Q('front', 36, 0))); B.append(ext % (Q('front', 31, 6), Q('front', 36, 6)))
    B.append(dim % (Q('front', 35, 0), Q('front', 35, 6), ', rotate=90', '6'))
    B.append(dim % (Q('front', 0, -19.5), Q('front', 18, -19.5), '', '18.0'))
    B.append(ext % (Q('front', -19.6, -15.5), Q('front', -19.6, -25.5))); B.append(ext % (Q('front', 25.49, -15.5), Q('front', 25.49, -25.5)))
    B.append(ext % (Q('front', 31.0, -1), Q('front', 31.0, -28.5)))
    B.append(dim % (Q('front', -19.6, -24.5), Q('front', 25.49, -24.5), '', '45.1'))
    B.append(dim % (Q('front', -19.6, -27.5), Q('front', 31.0, -27.5), '', '50.6 (with gear)'))
    B.append(r'\node[yx note, anchor=north] at %s {sensor axis}; \node[yx note, anchor=north] at %s {wheel-axle axis};' % (Q('front', 0, 15.6), Q('front', 18, 15.6)))
    B.append(r'\node[yx tag, anchor=south west] at %s {FRONT};' % Q('front', -19.6, 12.2))
    # ---- top view (u=x, v=y)
    B.append(cl % (Q('top', 0, -22), Q('top', 0, 22))); B.append(cl % (Q('top', 18, -22), Q('top', 18, 22)))
    B.append(cl % (Q('top', -22, 0), Q('top', 34, 0)))
    B.append(ext % (Q('top', -15.6, 15.32), Q('top', -15.6, 25))); B.append(ext % (Q('top', 6.6, 15.32), Q('top', 6.6, 25)))
    B.append(dim % (Q('top', -15.6, 24), Q('top', 6.6, 24), '', '22.2'))
    B.append(ext % (Q('top', -15.6, 15.32), Q('top', -25, 15.32))); B.append(ext % (Q('top', -15.6, -15.32), Q('top', -25, -15.32)))
    B.append(dim % (Q('top', -24, -15.32), Q('top', -24, 15.32), ', rotate=90', '30.64'))
    B.append(ext % (Q('top', 25.5, 19.32), Q('top', 38, 19.32))); B.append(ext % (Q('top', 25.5, -19.32), Q('top', 38, -19.32)))
    B.append(dim % (Q('top', 37, -19.32), Q('top', 37, 19.32), ', rotate=90', '38.65'))
    B.append(r'\node[yx label, anchor=west] (h) at %s {4× M3 countersunk};' % Q('top', 26, 26))
    B.append(r'\draw[yx leader] %s -- (h.west);' % Q('top', 6.6 + 1.5, 15.32 + 1.5))
    B.append(r'\node[yx label, anchor=west] (b) at %s {Ø6 axle, bearings Ø10};' % Q('top', 34, 9))
    B.append(r'\draw[yx leader] %s -- (b.west);' % Q('top', 18 + 3.4, 2.6))
    B.append(r'\node[yx tag, anchor=south west] at %s {TOP};' % Q('top', -19.6, 21.0))
    # ---- right view (u=y, v=z)
    B.append(cl % (Q('right', -22, 3), Q('right', 22, 3)))
    B.append(ext % (Q('right', 19.32, -15), Q('right', 25, -15))); B.append(ext % (Q('right', 19.32, 3), Q('right', 25, 3)))
    B.append(dim % (Q('right', 24, -15), Q('right', 24, 3), ', rotate=90', '18'))
    B.append(r'\node[yx note, anchor=west] at %s {gear mid-plane};' % Q('right', 25.5, 5.2))
    B.append(r'\node[yx tag, anchor=south west] at %s {RIGHT};' % Q('right', -19.32, 12.2))
    B.append(r'\node[yx title, anchor=south west] at %s {YUXI encoder — main dimensions (mm)};' % Q('top', -27, 31))
    write_composite('spec_dimensions', B)


def spec_max_rpm():
    b = r'''
\begin{axis}[name=ax, width=11.5cm, height=7.4cm, xmode=log, ymode=log, xmin=10, xmax=10000, ymin=1000, ymax=300000,
  xlabel={time between two readings of OUT, \textit{T} [µs]}, ylabel={max. wheel speed without skipping [rpm]},
  label style={font=\small}, tick label style={font=\footnotesize}, grid=both, grid style={yxgrey!20}, major grid style={yxgrey!35},
  xtick={10,100,1000,10000}, xticklabels={10,100,1\,000,10\,000}, ytick={1000,10000,100000}, yticklabels={1\,000,10\,000,100\,000}]
  \addplot[yxblue, line width=1.8pt, domain=150:10000, samples=60] {15e6/x};
  \addplot[yxblue, line width=1.8pt, domain=10:150] {1e5};
  \addplot[yxaccent, only marks, mark=*, mark size=3pt] coordinates {(1000,15000)};
  \node[font=\small, anchor=north east, text=yxaccent, align=right, fill=white, inner sep=1.5pt] at (axis cs:850,13000) {YUXI firmware (\textit{T} < 1 ms):\\\textbf{≥ 15 000 rpm}};
  \draw[yxgrey, dashed, line width=0.6pt] (axis cs:150,1000) -- (axis cs:150,300000);
  \node[font=\footnotesize, text=yxgrey, rotate=90, anchor=south] at (axis cs:150,12000) {AS5600 updates every 150 µs};
\end{axis}
\begin{scope}[shift={(12.6,3.0)}]
  \draw[line width=0.8pt, yxdark] (0,0) circle (1.4);
  \fill[yxblue!15] (0,0) -- (90:1.4) arc[start angle=90, end angle=-60, radius=1.4] -- cycle;
  \draw[yxblue, line width=1pt] (0,0) -- (90:1.4); \draw[yxblue, line width=1pt] (0,0) -- (-60:1.4);
  \fill[yxblue] (90:1.4) circle (2.2pt) node[above, font=\scriptsize] {reading \textit{k}};
  \fill[yxblue] (-60:1.4) circle (2.2pt) node[below right, font=\scriptsize] {reading \textit{k}+1};
  \node[font=\small, text=yxblue] at (15:0.7) {Δθ};
  \node[font=\footnotesize, align=center, anchor=north] at (0,-1.9) {magnet must turn\\less than 180° between\\two readings};
\end{scope}
\node[yx note, anchor=north west] at (0,-1.3) {\parbox{15cm}{\raggedright Limit set by the counting rule: the magnet must advance less than half a turn between two readings, i.e. the wheel (24 T gear) less than a quarter turn, so n\textsubscript{wheel,max} = 15 / \textit{T} (rpm, \textit{T} in seconds). Readings faster than the AS5600 update interval (150 µs) do not help. Example: 15 000 rpm on a 50 mm wheel ≈ 39 m/s — far above any robot speed; the real limit is mechanical (printed gears, bearings).}};
'''
    write2d('spec_max_rpm', b)


if __name__ == '__main__':
    which = sys.argv[1:] or ['app_pod', 'spec_dimensions', 'spec_max_rpm']
    for w in which:
        globals()[w]()
        print('done', w)
